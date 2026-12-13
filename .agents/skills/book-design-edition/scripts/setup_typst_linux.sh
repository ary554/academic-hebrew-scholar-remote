#!/usr/bin/env bash
# On-demand Typst + Hebrew/Arabic fonts + poppler-utils (pdftoppm) installer for Linux.
# Fast (~10s) installer; run ONLY when Typst PDF compilation is requested in a cloud session.
set -euo pipefail

SUDO=""
if [ "$(id -u)" -ne 0 ] && command -v sudo >/dev/null 2>&1; then
  SUDO="sudo"
fi

if ! command -v typst >/dev/null 2>&1; then
  echo "Installing Typst (on-demand)..."
  ARCH="$(uname -m)"
  case "$ARCH" in
    x86_64|amd64) TARGET="x86_64-unknown-linux-musl" ;;
    aarch64|arm64) TARGET="aarch64-unknown-linux-musl" ;;
    *) echo "Unsupported architecture: $ARCH" >&2; exit 1 ;;
  esac
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "$TMP_DIR"' EXIT
  URL="https://github.com/typst/typst/releases/latest/download/typst-${TARGET}.tar.xz"
  curl -fsSL "$URL" -o "$TMP_DIR/typst.tar.xz"
  tar -xJf "$TMP_DIR/typst.tar.xz" -C "$TMP_DIR"
  mkdir -p "${HOME}/.local/bin"
  install -m 755 "$TMP_DIR/typst-${TARGET}/typst" "${HOME}/.local/bin/typst"
  if [ -n "$SUDO" ]; then
    $SUDO install -m 755 "$TMP_DIR/typst-${TARGET}/typst" /usr/local/bin/typst || true
  fi
  export PATH="${HOME}/.local/bin:${PATH}"
fi

if ! command -v pdftoppm >/dev/null 2>&1 || ! fc-list : family 2>/dev/null | grep -qiE 'FrankRuehl|Frank Ruhl|Ezra SIL'; then
  echo "Installing poppler-utils and Hebrew/Arabic scholarly fonts..."
  $SUDO apt-get update -qq
  $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    poppler-utils culmus fonts-sil-ezra fonts-hosny-amiri fontconfig || true

  FONT_DIR="${HOME}/.local/share/fonts/hebrew-scholar"
  mkdir -p "$FONT_DIR"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "https://github.com/google/fonts/raw/main/ofl/frankruhllibre/FrankRuhlLibre%5Bwght%5D.ttf" \
      -o "$FONT_DIR/FrankRuhlLibre.ttf" || true
    curl -fsSL "https://github.com/google/fonts/raw/main/ofl/notorashihebrew/NotoRashiHebrew%5Bwght%5D.ttf" \
      -o "$FONT_DIR/NotoRashiHebrew.ttf" || true
  fi
  fc-cache -f >/dev/null 2>&1 || true
fi

echo "Done: $(typst --version)"
