$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) { throw "Missing .env" }
$values = @{}
Get-Content ".env" | ForEach-Object { if ($_ -match '^\s*([A-Za-z_][A-Za-z0-9_]*)=(.*)$') { $values[$matches[1]] = $matches[2] } }
$chat = if ($values["LIFEOS_OLLAMA_MODEL"]) { $values["LIFEOS_OLLAMA_MODEL"] } else { "qwen2.5:3b" }
$embedding = if ($values["LIFEOS_EMBEDDING_MODEL"]) { $values["LIFEOS_EMBEDDING_MODEL"] } else { "nomic-embed-text" }
$vision = if ($values["LIFEOS_VISION_MODEL"]) { $values["LIFEOS_VISION_MODEL"] } else { "moondream" }
docker compose --env-file .env up -d ollama
if ($LASTEXITCODE -ne 0) { throw "Could not start Ollama container." }
foreach ($model in @($chat,$embedding,$vision)) {
  docker compose --env-file .env exec ollama ollama pull $model
  if ($LASTEXITCODE -ne 0) { throw "Could not pull model $model" }
}
Write-Host "Local chat, embedding and vision models are pulled."
