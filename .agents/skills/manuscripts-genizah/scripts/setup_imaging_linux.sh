#!/usr/bin/env bash
# On-demand Pillow installer for enhance_manuscript.py on Linux (Antigravity Remote Agents).
set -euo pipefail

if python3 -c "import PIL" >/dev/null 2>&1; then
  echo "Pillow is already installed."
  exit 0
fi

echo "Installing Pillow (on-demand)..."
if command -v pip3 >/dev/null 2>&1; then
  pip3 install --quiet --user pillow || pip3 install --quiet --break-system-packages pillow
elif command -v apt-get >/dev/null 2>&1; then
  SUDO=""
  [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1 && SUDO="sudo"
  $SUDO apt-get update -qq
  $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends python3-pil
fi
python3 -c "import PIL; print('Pillow ready:', PIL.__version__)"
