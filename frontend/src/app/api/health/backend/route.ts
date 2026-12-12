import { NextResponse } from "next/server";

const backendUrl = (process.env.LIFEOS_BACKEND_URL ?? "http://localhost:8080").replace(/\/$/, "");

export async function GET() {
  try {
    const response = await fetch(backendUrl + "/actuator/health", {
      cache: "no-store",
      signal: AbortSignal.timeout(3500),
    });
    const body = await response.json().catch(() => ({})) as { status?: string };
    const healthy = response.ok && body.status === "UP";

    return NextResponse.json(
      { status: healthy ? "UP" : "DOWN", checkedAt: new Date().toISOString() },
      { status: healthy ? 200 : 503, headers: { "Cache-Control": "no-store" } },
    );
  } catch {
    return NextResponse.json(
      { status: "DOWN", checkedAt: new Date().toISOString() },
      { status: 503, headers: { "Cache-Control": "no-store" } },
    );
  }
}
