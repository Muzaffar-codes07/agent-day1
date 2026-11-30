#!/bin/sh
# Agentic CTF setup check (macOS / Linux).  Usage:  ./check.sh ROLL_NUMBER SETUP_CODE
cd "$(dirname "$0")" || exit 1

if [ ! -x .venv/bin/python ]; then
  echo "Creating .venv (first run only)..."
  PY=$(command -v python3 || command -v python) || {
    echo "[FAIL] Python not found — install Python 3.10 or newer"; exit 1; }
  "$PY" -m venv .venv || exit 1
fi

echo "Installing packages (first run takes a few minutes)..."
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt || {
  echo "[FAIL] Installing packages — check your internet and run again"; exit 1; }

exec .venv/bin/python check_setup.py "$@"
