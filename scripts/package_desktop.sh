#!/usr/bin/env bash
# Build portable desktop packages for GeneCoder using PyInstaller.
# Usage: package_desktop.sh <version> (run after installing build dependencies).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
VERSION="${1:-0.0.0}"
if [[ ! "$VERSION" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; then
    echo "Invalid package version: $VERSION" >&2
    exit 2
fi

case "${OSTYPE:-}:${OS:-}" in
    darwin*:*) platform=macos ;;
    msys*:*|cygwin*:*|*:Windows_NT) platform=windows ;;
    *) echo "Desktop packaging supports Windows and macOS only" >&2; exit 2 ;;
esac

cd "$REPO_ROOT"
mkdir -p dist
poetry run python -m PyInstaller --noconfirm --clean --onedir --windowed \
    --name GeneCoder --paths src --collect-data genecoder \
    --collect-all flet_desktop --copy-metadata GeneCoder \
    --collect-submodules plugins --collect-submodules genecoder \
    src/genecoder/flet_app.py

if [[ "$platform" == macos ]]; then
    test -x dist/GeneCoder.app/Contents/MacOS/GeneCoder
    hdiutil create -ov -fs HFS+ -srcfolder dist/GeneCoder.app \
        "dist/GeneCoder-${VERSION}.dmg"
    test -s "dist/GeneCoder-${VERSION}.dmg"
else
    test -f dist/GeneCoder/GeneCoder.exe
    (
        cd dist
        poetry run python -m zipfile -c "GeneCoder-${VERSION}.zip" GeneCoder
        poetry run python -m zipfile -t "GeneCoder-${VERSION}.zip"
    )
    test -s "dist/GeneCoder-${VERSION}.zip"
fi
