#!/usr/bin/env bash
set -e

command -v python3 >/dev/null 2>&1 || { echo "python3 not found" >&2; exit 1; }

python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

echo "OK. Activate with: source .venv/bin/activate"
