import type { ApiEnvelope, AuthSession, BackendHealth, PageResponse, Task, TaskInterpretation, UserSummary } from "@/lib/types";
export class ApiError extends Error {
  constructor(message: string, public readonly status: number) { super(message); this.name = "ApiError"; }
}
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, { ...init, credentials: "same-origin", cache: "no-store",
      headers: { "Content-Type": "application/json", ...init?.headers } });
  } catch { throw new ApiError("The application server could not be reached.", 0); }
  const payload = await response.json().catch(() => null) as ApiEnvelope<T> | { message?: string; detail?: string } | null;
  if (!response.ok) {
    const message = payload && typeof payload === "object" && "message" in payload && payload.message
      ? payload.message : payload && typeof payload === "object" && "detail" in payload && payload.detail
        ? payload.detail : \`Request failed (\${response.status}).\`;
    throw new ApiError(String(message), response.status);
  }
  if (payload && typeof payload === "object" && "data" in payload) return payload.data as T;
  if (payload === null) throw new ApiError("The server returned an empty or invalid response.", response.status);
  return payload as T;
}
export const api = {
  backendHealth: () => request<BackendHealth>("/api/health/backend"),
  login: (email: string, password: string) => request<AuthSession>("/api/v1/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  register: (fullName: string, email: string, password: string) => request<UserSummary>("/api/v1/auth/register", { method: "POST", body: JSON.stringify({ fullName, email, password }) }),
  logout: () => request<{ success: boolean }>("/api/v1/auth/logout", { method: "POST" }),
  tasks: (page = 0, size = 10) => request<PageResponse<Task>>(\`/api/v1/tasks?\${new URLSearchParams({ page: String(page), size: String(size) })}\`),
  interpretTask: (text: string) => request<TaskInterpretation>("/api/v1/ai/task-interpretations", { method: "POST", body: JSON.stringify({ text }) })
};
