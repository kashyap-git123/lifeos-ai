import { NextRequest, NextResponse } from "next/server";
const backendUrl = (process.env.LIFEOS_BACKEND_URL ?? "http://localhost:8080").replace(/\/$/, "");
const allowedHeaders = ["accept", "content-type", "x-request-id"];
type RouteContext = { params: Promise<{ path: string[] }> };
async function proxy(request: NextRequest, context: RouteContext) {
  const { path } = await context.params;
  if (!path.length || path.length > 5 || path.some(segment => !/^[a-zA-Z0-9_-]{1,80}$/.test(segment)))
    return NextResponse.json({ success: false, message: "Invalid API path." }, { status: 400 });
  const endpoint = path.join("/");
  if (endpoint === "auth/logout" && request.method === "POST") {
    const response = NextResponse.json({ success: true });
    response.cookies.set("lifeos_access_token", "", { httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", path: "/", maxAge: 0 });
    response.headers.set("Cache-Control", "no-store");
    return response;
  }
  const url = backendUrl + "/api/v1/" + endpoint + request.nextUrl.search;
  const headers = new Headers();
  for (const name of allowedHeaders) { const value = request.headers.get(name); if (value) headers.set(name, value); }
  const token = request.cookies.get("lifeos_access_token")?.value;
  if (token) headers.set("authorization", "Bearer " + token);
  try {
    const upstream = await fetch(url, { method: request.method, headers,
      body: ["GET", "HEAD"].includes(request.method) ? undefined : await request.arrayBuffer(),
      cache: "no-store", signal: AbortSignal.timeout(15000) });
    let loginPayload: Record<string, unknown> | null = null;
    if (endpoint === "auth/login" && upstream.ok)
      loginPayload = await upstream.clone().json().catch(() => null) as Record<string, unknown> | null;
    const responseHeaders = new Headers();
    const contentType = upstream.headers.get("content-type");
    if (contentType) responseHeaders.set("content-type", contentType);
    responseHeaders.set("Cache-Control", "no-store");
    const loginData = loginPayload?.data;
    const accessToken = typeof loginData === "object" && loginData !== null
      ? (loginData as Record<string, unknown>).accessToken
      : undefined;
    if (typeof accessToken === "string" && accessToken.length > 0 && typeof loginData === "object" && loginData !== null) {
      const safeData = { ...(loginData as Record<string, unknown>) };
      delete safeData.accessToken;
      const expires = (loginData as Record<string, unknown>).expiresIn;
      const seconds = typeof expires === "number" && Number.isFinite(expires) ? expires : 900;
      const response = NextResponse.json({ ...loginPayload, data: safeData }, { status: upstream.status, headers: responseHeaders });
      response.cookies.set("lifeos_access_token", accessToken, { httpOnly: true, secure: process.env.NODE_ENV === "production", sameSite: "lax", path: "/", maxAge: Math.max(60, Math.min(seconds, 86400)) });
      return response;
    }
    return new NextResponse(upstream.body, { status: upstream.status, headers: responseHeaders });
  } catch {
    return NextResponse.json({ success: false, message: "Spring Boot backend is unavailable. Check that the Java service is running." },
      { status: 503, headers: { "Cache-Control": "no-store" } });
  }
}
export const GET = proxy;
export const POST = proxy;
export const PUT = proxy;
export const PATCH = proxy;
export const DELETE = proxy;
