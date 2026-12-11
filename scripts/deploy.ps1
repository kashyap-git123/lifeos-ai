$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) { throw "Missing .env. Copy .env.example to .env and replace placeholders." }
$values = @{}
Get-Content ".env" | ForEach-Object {
  if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') { $values[$matches[1]] = $matches[2] }
}
$current = if ($values["LIFEOS_IMAGE_TAG"]) { $values["LIFEOS_IMAGE_TAG"] } else { "local" }
$previous = if ($values["LIFEOS_PREVIOUS_IMAGE_TAG"]) { $values["LIFEOS_PREVIOUS_IMAGE_TAG"] } else { "previous" }
$running = docker compose --env-file .env ps --status running --services
if ($LASTEXITCODE -eq 0 -and $running -contains "postgres") { ./scripts/backup-postgres.ps1 }
foreach ($image in @("lifeos-frontend","lifeos-backend","lifeos-ai-engine")) {
  docker image inspect "${image}:$current" *> $null
  if ($LASTEXITCODE -eq 0) { docker image tag "${image}:$current" "${image}:$previous" }
}
docker compose --env-file .env config --quiet
if ($LASTEXITCODE -ne 0) { throw "Compose configuration is invalid." }
docker compose --env-file .env build
if ($LASTEXITCODE -ne 0) { throw "Docker image build failed." }
docker compose --env-file .env up -d --wait
if ($LASTEXITCODE -ne 0) {
  Write-Warning "Health checks failed; attempting rollback."
  $env:LIFEOS_IMAGE_TAG = $previous
  docker compose --env-file .env up -d --no-build --wait
  throw "Deployment failed. Rollback was attempted."
}
$port = if ($values["HTTP_PORT"]) { $values["HTTP_PORT"] } else { "8088" }
Write-Host "LifeOS AI is available at http://127.0.0.1:$port"
