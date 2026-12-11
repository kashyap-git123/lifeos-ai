$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) { throw "Missing .env" }
docker compose --env-file .env ps
if ($LASTEXITCODE -ne 0) { throw "Could not query Docker Compose services." }
$port = "8088"
Get-Content ".env" | ForEach-Object { if ($_ -match '^HTTP_PORT=(.*)$') { $port = $matches[1] } }
try {
  $response = Invoke-WebRequest -Uri "http://127.0.0.1:$port/login" -UseBasicParsing -TimeoutSec 15
  if ($response.StatusCode -ne 200) { throw "Frontend returned HTTP $($response.StatusCode)" }
} catch { throw "Frontend health check failed: $($_.Exception.Message)" }
Write-Host "Frontend is responding. Confirm backend and AI health with docker compose ps and logs."
