#!/usr/bin/env bash
# On-demand XeLaTeX + Hebrew/Arabic fonts + poppler-utils (pdftoppm) installer for Linux.
# Run ONLY when XeLaTeX PDF compilation is requested in a cloud session.
set -euo pipefail

if command -v xelatex >/dev/null 2>&1 && command -v pdftoppm >/dev/null 2>&1; then
  echo "XeLaTeX & pdftoppm already installed: $(xelatex --version | head -n 1)"
  exit 0
fi

SUDO=""
if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
  SUDO="sudo"
fi

echo "Installing XeLaTeX, poppler-utils (pdftoppm), and Hebrew/Arabic scholarly fonts (on-demand)..."
$SUDO apt-get update -qq
$SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
  texlive-xetex \
  texlive-latex-extra \
  texlive-fonts-recommended \
  texlive-lang-other \
  texlive-lang-arabic \
  poppler-utils \
  culmus \
  fonts-sil-ezra \
  fonts-hosny-amiri \
  fontconfig

FONT_DIR="${HOME}/.local/share/fonts/hebrew-scholar"
mkdir -p "$FONT_DIR"
if command -v curl >/dev/null 2>&1; then
  curl -fsSL "https://github.com/google/fonts/raw/main/ofl/frankruhllibre/FrankRuhlLibre%5Bwght%5D.ttf" \
    -o "$FONT_DIR/FrankRuhlLibre.ttf" || true
  curl -fsSL "https://github.com/google/fonts/raw/main/ofl/notorashihebrew/NotoRashiHebrew%5Bwght%5D.ttf" \
    -o "$FONT_DIR/NotoRashiHebrew.ttf" || true
fi

fc-cache -f >/dev/null 2>&1 || true
echo "Done: $(xelatex --version | head -n 1)"
