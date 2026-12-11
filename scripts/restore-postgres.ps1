param([Parameter(Mandatory=$true)][string]$BackupFile)
$ErrorActionPreference = "Stop"
if (-not (Test-Path ".env")) { throw "Missing .env" }
if (-not (Test-Path $BackupFile)) { throw "Backup file not found: $BackupFile" }
Write-Warning "This overwrites database objects in the target LifeOS database."
$confirm = Read-Host "Type RESTORE to continue"
if ($confirm -ne "RESTORE") { throw "Restore cancelled." }
$fullPath = (Resolve-Path $BackupFile).Path
$command = 'docker compose --env-file .env exec -T postgres sh -c "pg_restore --clean --if-exists --no-owner --single-transaction --username $POSTGRES_USER --dbname $POSTGRES_DB" < "' + $fullPath + '"'
cmd.exe /d /c $command
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL restore failed." }
Write-Host "Restore completed. Verify application data and Flyway migration state."
