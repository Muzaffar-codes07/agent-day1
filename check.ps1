# Agentic CTF setup check (Windows).
# Usage:  powershell -ExecutionPolicy Bypass -File .\check.ps1 ROLL_NUMBER SETUP_CODE
#
# Keep this file ASCII-only: Windows PowerShell 5.1 reads files without a BOM as
# Windows-1252, and characters such as long dashes then break the script.
$ErrorActionPreference = "Continue"
Set-Location -LiteralPath $PSScriptRoot
$venvPy = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$versionOk = "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"

function Test-PythonCommand([string[]]$cmd) {
    # True when the command exists and runs Python 3.11 or newer. The Microsoft Store
    # "python" stub exists but fails to run, so it is skipped.
    if (-not (Get-Command $cmd[0] -ErrorAction SilentlyContinue)) { return $false }
    $rest = @($cmd | Select-Object -Skip 1)
    & $cmd[0] @rest -c $versionOk 2>$null | Out-Null
    return ($LASTEXITCODE -eq 0)
}

if (Test-Path -LiteralPath $venvPy) {
    if (-not (Test-PythonCommand @($venvPy))) {
        Write-Host "Your .venv uses Python older than 3.11; recreating it..."
        Remove-Item -LiteralPath (Join-Path $PSScriptRoot ".venv") -Recurse -Force
    }
}

if (-not (Test-Path -LiteralPath $venvPy)) {
    $python = $null
    foreach ($candidate in @(@("py", "-3"), @("python"), @("python3"))) {
        if (Test-PythonCommand $candidate) { $python = $candidate; break }
    }
    if ($null -eq $python) {
        Write-Host "[FAIL] Python 3.11 or newer not found - install it from python.org, tick 'Add python.exe to PATH', then open a new terminal"
        exit 1
    }
    Write-Host "Creating .venv (first run only)..."
    $rest = @($python | Select-Object -Skip 1)
    & $python[0] @rest -m venv .venv
    if (-not (Test-Path -LiteralPath $venvPy)) {
        Write-Host "[FAIL] Could not create .venv - ask in the help group"
        exit 1
    }
}

Write-Host "Installing packages (first run takes a few minutes)..."
& $venvPy -m pip install -q --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "[FAIL] Installing packages - check your internet and run again"
    exit 1
}

& $venvPy check_setup.py @args
exit $LASTEXITCODE
