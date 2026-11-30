# Agentic CTF setup check (Windows).  Usage:  .\check.ps1 ROLL_NUMBER SETUP_CODE
# If PowerShell says running scripts is disabled, use:
#   powershell -ExecutionPolicy Bypass -File .\check.ps1 ROLL_NUMBER SETUP_CODE
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$venvPy = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPy)) {
    Write-Host "Creating .venv (first run only)..."
    if (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m venv .venv }
    elseif (Get-Command python -ErrorAction SilentlyContinue) { python -m venv .venv }
    else {
        Write-Host "[FAIL] Python not found — install Python 3.10+ from python.org and tick 'Add python.exe to PATH'"
        exit 1
    }
}

Write-Host "Installing packages (first run takes a few minutes)..."
& $venvPy -m pip install -q --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "[FAIL] Installing packages — check your internet and run again"
    exit 1
}

& $venvPy check_setup.py @args
exit $LASTEXITCODE
