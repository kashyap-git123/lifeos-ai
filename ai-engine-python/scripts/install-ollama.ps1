$ErrorActionPreference = "Stop"
$model = if ($env:LIFEOS_OLLAMA_MODEL) { $env:LIFEOS_OLLAMA_MODEL } else { "qwen2.5:3b" }
$embeddingModel = if ($env:LIFEOS_EMBEDDING_MODEL) { $env:LIFEOS_EMBEDDING_MODEL } else { "nomic-embed-text" }
$ollamaUrl = if ($env:LIFEOS_OLLAMA_BASE_URL) { $env:LIFEOS_OLLAMA_BASE_URL.TrimEnd("/") } else { "http://127.0.0.1:11434" }

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Ollama..."
    irm https://ollama.com/install.ps1 | iex
}
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    throw "Ollama was not found after installation. Reopen PowerShell and run this script again."
}
try { Invoke-RestMethod -Uri "$ollamaUrl/api/tags" -TimeoutSec 3 | Out-Null }
catch { Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden }
$ready = $false
for ($attempt = 0; $attempt -lt 60; $attempt++) {
    try { Invoke-RestMethod -Uri "$ollamaUrl/api/tags" -TimeoutSec 3 | Out-Null; $ready = $true; break }
    catch { Start-Sleep -Seconds 2 }
}
if (-not $ready) { throw "Ollama server did not become ready at $ollamaUrl." }

Write-Host "Pulling chat model $model..."
ollama pull $model
Write-Host "Pulling embedding model $embeddingModel..."
ollama pull $embeddingModel
$chatPayload = @{
    model = $model; stream = $false; format = "json"
    messages = @(@{ role = "user"; content = 'Return only JSON: {"ok": true}' })
    options = @{ num_ctx = 2048; temperature = 0 }
} | ConvertTo-Json -Depth 8
$chat = Invoke-RestMethod -Method Post -Uri "$ollamaUrl/api/chat" -ContentType "application/json" -Body $chatPayload -TimeoutSec 240
if (($chat.message.content | ConvertFrom-Json).ok -ne $true) { throw "Chat model smoke test failed." }

$embedPayload = @{ model = $embeddingModel; input = @("LifeOS private knowledge retrieval") } | ConvertTo-Json -Depth 5
$embed = Invoke-RestMethod -Method Post -Uri "$ollamaUrl/api/embed" -ContentType "application/json" -Body $embedPayload -TimeoutSec 240
if ($embed.embeddings.Count -ne 1 -or $embed.embeddings[0].Count -ne 768) { throw "Expected a 768-dimensional embedding." }
Write-Host "Verified local chat inference and 768-dimensional embeddings."
