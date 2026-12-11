$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) { throw "Missing .env" }
$backupDir = Join-Path (Get-Location) "backups"
New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
$stamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$target = Join-Path $backupDir "lifeos-postgres-$stamp.dump"
$command = 'docker compose --env-file .env exec -T postgres sh -c "pg_dump --format=custom --no-owner --username $POSTGRES_USER --dbname $POSTGRES_DB" > "' + $target + '"'
cmd.exe /d /c $command
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $target) -or (Get-Item $target).Length -eq 0) { throw "PostgreSQL backup failed." }
Write-Host "Backup created: $target"
