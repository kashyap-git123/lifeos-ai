export type ApiEnvelope<T> = { success?: boolean; message?: string; data: T; timestamp?: string };
export type BackendHealth = { status: "UP" | "DOWN" | "UNKNOWN"; checkedAt: string };
export type UserSummary = { id: number; fullName: string; email: string; roles?: string[] };
export type AuthSession = { tokenType: string; expiresIn: number; user: UserSummary };
export type TaskStatus = "TODO" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED";
export type TaskPriority = "LOW" | "MEDIUM" | "HIGH" | "URGENT";
export type Task = { id: number; title: string; description?: string | null; status: TaskStatus; priority: TaskPriority; dueAt?: string | null; completedAt?: string | null; createdAt?: string; updatedAt?: string };
export type PageResponse<T> = { content: T[]; page: number; size: number; totalElements: number; totalPages: number };
export type TaskSuggestion = { title: string; description?: string | null; priority: TaskPriority; dueAt?: string | null; confidence: number };
export type TaskInterpretation = { suggestions: TaskSuggestion[]; requiresConfirmation: boolean };

export type PlannerPlanRequest = { text: string; planningDate: string; availableMinutes: number; timezone: string; tasks?: Array<{ id?: string; title: string; description?: string | null; priority: TaskPriority; dueAt?: string | null; estimatedMinutes: number; status?: "TODO" | "IN_PROGRESS" }> };
export type PlannedTask = { sourceTaskId?: string | null; title: string; description?: string | null; priority: TaskPriority; dueAt?: string | null; estimatedMinutes: number; startAt?: string | null; endAt?: string | null; rationale: string };
export type PlannerPlanResponse = { model: string; provider: string; generatedAt: string; estimatedInputTokens: number; tasks: PlannedTask[]; summary: string; requiresConfirmation: boolean; warnings: string[] };
