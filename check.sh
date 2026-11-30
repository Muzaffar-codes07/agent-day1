#!/bin/sh
# Agentic CTF setup check (macOS / Linux).  Usage:  ./check.sh ROLL_NUMBER SETUP_CODE
cd "$(dirname "$0")" || exit 1
VERSION_OK='import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)'

if [ -x .venv/bin/python ] && ! .venv/bin/python -c "$VERSION_OK" 2>/dev/null; then
  echo "Your .venv uses Python older than 3.11; recreating it..."
  rm -rf .venv
fi

if [ ! -x .venv/bin/python ]; then
  PY=""
  for c in python3.13 python3.12 python3.11 python3 python; do
    if command -v "$c" >/dev/null 2>&1 && "$c" -c "$VERSION_OK" 2>/dev/null; then PY="$c"; break; fi
  done
  if [ -z "$PY" ]; then
    echo "[FAIL] Python 3.11 or newer not found - install it (python.org, or your package manager)"; exit 1
  fi
  echo "Creating .venv (first run only)..."
  "$PY" -m venv .venv || { echo "[FAIL] Could not create .venv (on Debian/Ubuntu: install python3-venv)"; exit 1; }
fi

echo "Installing packages (first run takes a few minutes)..."
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt || {
  echo "[FAIL] Installing packages - check your internet and run again"; exit 1; }

exec .venv/bin/python check_setup.py "$@"
