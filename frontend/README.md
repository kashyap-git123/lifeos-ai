# LifeOS AI Frontend

Next.js App Router frontend using TypeScript, Tailwind CSS v4, and a server-side Spring Boot API proxy.

Requirements: Node.js 22 and npm 10. Set LIFEOS_BACKEND_URL in .env.local; do not expose it through a NEXT_PUBLIC variable.

Setup:
1. Enter frontend.
2. Copy .env.example to .env.local.
3. Run npm install.
4. Run npm run dev and open http://localhost:3000.

Quality commands: npm run lint, npm run typecheck, npm run build.

Routes: /dashboard, /tasks, /planner, /login, /register.

The proxy stores successful login access tokens in an HttpOnly, SameSite=Lax cookie (Secure in production), removes the token from browser-readable JSON, and forwards it only server-side. The browser never calls FastAPI directly. Auth APIs are implemented in Phase 7 and public AI task interpretation in Phase 8; unavailable endpoints show real errors rather than fake success.
