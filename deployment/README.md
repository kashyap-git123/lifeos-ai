# Phase 16 — Docker, CI/CD and free deployment

## Stack layout
- Nginx is the only application ingress and forwards to Next.js.
- Next.js server-side API routes forward authenticated requests to Spring Boot.
- Spring Boot remains the authentication/business-logic boundary and calls the internal Python AI service.
- Python calls PostgreSQL/pgvector and local Ollama.
- PostgreSQL, Ollama, Java and Python have no public ports. PostgreSQL is bound to loopback for optional local administration.
- Named Docker volumes persist PostgreSQL, Ollama model weights and LangGraph checkpoints.

## First deployment (Windows PowerShell)
1. Install Docker Desktop with WSL2 and verify Docker Compose v2 works.
2. From repository root run `Copy-Item .env.example .env`.
3. Replace every placeholder. Generate URL-safe database password and internal token with `openssl rand -hex 32`; generate the JWT secret with `openssl rand -base64 48`. Keep `LIFEOS_INTERNAL_API_TOKEN` identical for Java and Python.
4. Keep `LIFEOS_IMAGE_TAG=local`; never commit `.env`.
5. Run `./scripts/deploy.ps1`.
6. Pull local models with `./scripts/pull-local-models.ps1`. For 8 GB RAM / 4 GB VRAM start with `qwen2.5:3b`, `nomic-embed-text`, and `moondream`; inference may need CPU/offload.
7. Open `http://127.0.0.1:8088` (or the `HTTP_PORT` selected in .env).

Linux/macOS: `cp .env.example .env`, edit it, then run `bash scripts/deploy.sh` and `bash scripts/pull-local-models.sh`.

The first run downloads base images, Python/Node/Maven dependencies and model weights. It needs internet access and several GB of free disk. No paid API or cloud model is required.

## CI/CD
`.github/workflows/ci.yml` runs Python tests/Ruff, Maven tests, frontend lint/typecheck/build and Playwright browser smoke tests. The container job builds all three images and runs Trivy filesystem/image scans for HIGH/CRITICAL vulnerabilities and misconfiguration. GitHub Actions dependencies are pinned to immutable commit SHAs where used; workflow permissions are read-only by default.

## Backup, restore and rollback
- PowerShell backup: `./scripts/backup-postgres.ps1`
- Linux/macOS backup: `bash scripts/backup-postgres.sh`
- Restore: `./scripts/restore-postgres.ps1 -BackupFile .\\backups\\lifeos-postgres-<timestamp>.dump` or `bash scripts/restore-postgres.sh backups/lifeos-postgres-<timestamp>.dump`. Restore requires typing `RESTORE`.
- Rollback: `./scripts/rollback.ps1` or `bash scripts/rollback.sh`. Deploy automatically backs up PostgreSQL when an existing database container is running, then retains previously tagged local images before replacing the current tag. Image rollback does not reverse Flyway schema migrations; if a new schema is incompatible with the previous app image, restore the pre-deploy database backup or ship a forward-compatible fix.

Backups are database-only. Keep backup files off the application host, encrypt them at rest, and regularly perform a restore drill. Ollama model weights and LangGraph checkpoint volume need separate backup for a full recovery.

## Cloudflare Quick Tunnel
For a temporary demo URL, run `docker compose --env-file .env --profile tunnel up -d cloudflared` and inspect logs with `docker compose --env-file .env --profile tunnel logs -f cloudflared`. Cloudflare prints an ephemeral trycloudflare.com URL. Stop it with `docker compose --env-file .env --profile tunnel stop cloudflared`.

Quick Tunnels are temporary/demo access, not a stable production domain or identity/access-control system. Do not publish a private LifeOS instance containing personal data without additional access controls, TLS/domain policy and a security review. Do not expose PostgreSQL, Ollama, Python or Spring Boot ports publicly.

## Operational caveats
- This is a single-host Compose deployment, not Kubernetes or high availability.
- Phase 15 rate limiting is in-memory and suitable for one backend replica only.
- The repository currently has no npm lockfile, so the frontend image uses `npm install`. Generate and commit `package-lock.json` before claiming fully reproducible frontend builds.
- Optional Whisper/OCR/LoRA dependencies are excluded from the default Python image to keep it smaller. Install `phase13` extras only on a machine with adequate disk/RAM; Tesseract also requires its OS executable.
- Configure backups, host firewall, OS/Docker updates, resource limits, monitoring and incident response before real production use.
