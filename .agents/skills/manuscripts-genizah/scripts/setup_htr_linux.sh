#!/usr/bin/env bash
# On-demand lightweight CPU-only Kraken HTR installer for Linux (Antigravity Remote Agents).
# Installs PyTorch CPU wheel (~250 MB instead of 2.5 GB CUDA) + kraken into an isolated venv:
#   ~/.cache/academic-hebrew-scholar/htr_venv
set -euo pipefail

VENV_DIR="${HTR_VENV_DIR:-$HOME/.cache/academic-hebrew-scholar/htr_venv}"
if [ -x "$VENV_DIR/bin/kraken" ]; then
  echo "Kraken HTR venv already installed: $VENV_DIR/bin/kraken"
  exit 0
fi

# Prefer Python 3.12 / 3.11 / 3.10 (best wheel compatibility with PyTorch + Kraken)
PY_BIN=""
for cand in python3.12 python3.11 python3.10 python3; do
  if command -v "$cand" >/dev/null 2>&1; then
    PY_BIN="$(command -v "$cand")"
    break
  fi
done
if [ -z "$PY_BIN" ]; then
  echo "ERROR: python3 not found." >&2
  exit 1
fi

echo "Creating Kraken HTR venv with $PY_BIN at $VENV_DIR..."
mkdir -p "$(dirname "$VENV_DIR")"
"$PY_BIN" -m venv "$VENV_DIR"
"$VENV_DIR/bin/pip" install --upgrade --quiet pip wheel

echo "Installing lightweight CPU-only PyTorch + Kraken..."
"$VENV_DIR/bin/pip" install --quiet --index-url https://download.pytorch.org/whl/cpu torch torchvision
"$VENV_DIR/bin/pip" install --quiet kraken

"$VENV_DIR/bin/kraken" --version
echo "Kraken HTR ready at: $VENV_DIR/bin/kraken"
