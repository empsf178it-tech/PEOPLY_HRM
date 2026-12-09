# PEOPLY MySQL Backup Script (Windows PowerShell)
param(
    [string]$DbName = "peoply_db",
    [string]$DbUser = "root",
    [string]$BackupDir = "$PSScriptRoot\backups"
)

if (!(Test-Path $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
}

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$OutFile = Join-Path $BackupDir "${DbName}_${Timestamp}.sql"

Write-Host "Backing up $DbName to $OutFile..."
mysqldump -u $DbUser -p --single-transaction --routines --triggers $DbName > $OutFile
if ($LASTEXITCODE -eq 0) {
    Write-Host "Backup completed: $OutFile"
} else {
    Write-Error "Backup failed. Ensure mysqldump is on PATH and credentials are valid."
}

