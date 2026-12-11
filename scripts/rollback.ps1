$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) { throw "Missing .env" }
$values = @{}
Get-Content ".env" | ForEach-Object { if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') { $values[$matches[1]] = $matches[2] } }
$previous = if ($values["LIFEOS_PREVIOUS_IMAGE_TAG"]) { $values["LIFEOS_PREVIOUS_IMAGE_TAG"] } else { "previous" }
foreach ($image in @("lifeos-frontend","lifeos-backend","lifeos-ai-engine")) {
  docker image inspect "${image}:$previous" *> $null
  if ($LASTEXITCODE -ne 0) { throw "Missing rollback image ${image}:$previous" }
}
$env:LIFEOS_IMAGE_TAG = $previous
docker compose --env-file .env up -d --no-build --wait
if ($LASTEXITCODE -ne 0) { throw "Rollback failed." }
Write-Host "Rollback completed using image tag $previous."
