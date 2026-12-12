$ErrorActionPreference = "Stop"
$model = if ($env:LIFEOS_OLLAMA_MODEL) { $env:LIFEOS_OLLAMA_MODEL } else { "qwen2.5:3b" }
$ollamaUrl = if ($env:LIFEOS_OLLAMA_BASE_URL) { $env:LIFEOS_OLLAMA_BASE_URL.TrimEnd("/") } else { "http://127.0.0.1:11434" }

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Ollama..."
    irm https://ollama.com/install.ps1 | iex
}
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    throw "Ollama was not found after installation. Reopen PowerShell and run this script again."
}

try {
    Invoke-RestMethod -Uri "$ollamaUrl/api/tags" -TimeoutSec 3 | Out-Null
} catch {
    Write-Host "Starting Ollama server..."
    Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
}
$ready = $false
for ($attempt = 0; $attempt -lt 60; $attempt++) {
    try {
        Invoke-RestMethod -Uri "$ollamaUrl/api/tags" -TimeoutSec 3 | Out-Null
        $ready = $true
        break
    } catch { Start-Sleep -Seconds 2 }
}
if (-not $ready) { throw "Ollama server did not become ready at $ollamaUrl." }

Write-Host "Pulling $model..."
ollama pull $model
$payload = @{
    model = $model
    stream = $false
    format = "json"
    messages = @(@{ role = "user"; content = 'Return only JSON: {"ok": true, "service": "LifeOS"}' })
    options = @{ num_ctx = 2048; temperature = 0 }
} | ConvertTo-Json -Depth 8
$result = Invoke-RestMethod -Method Post -Uri "$ollamaUrl/api/chat" -ContentType "application/json" -Body $payload -TimeoutSec 180
$parsed = $result.message.content | ConvertFrom-Json
if ($parsed.ok -ne $true) { throw "Ollama returned an unexpected JSON response." }
Write-Host "Ollama inference succeeded with $($result.model)."
