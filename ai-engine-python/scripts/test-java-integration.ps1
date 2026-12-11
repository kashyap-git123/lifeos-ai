$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if(-not $env:LIFEOS_INTERNAL_API_TOKEN){throw 'Set LIFEOS_INTERNAL_API_TOKEN first'}
javac -d .\integration .\integration\JavaAiServiceSmokeTest.java
java -cp .\integration JavaAiServiceSmokeTest
