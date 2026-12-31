#!/usr/bin/env bash
#
# Fetch the prebuilt, signed SunCam.apk directly from GitHub Releases
# so custom ROM builders never need LMC8.4_R18F1.apk, apktool, or Java.
#
# Usage:
#   ./tools/fetch_apk.sh --mode prebuilt
#   ./tools/fetch_apk.sh --mode system
#   ./tools/fetch_apk.sh --mode prebuilt --tag v1.0
#   ./tools/fetch_apk.sh --mode system --url https://example.com/SunCam.apk
#
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="devvsid/cmf-phone-1-gcam"
MODE="prebuilt"
TAG="v1.0"
DIRECT_URL=""
EXPECTED_SHA256=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --mode) MODE="$2"; shift 2 ;;
        --tag) TAG="$2"; shift 2 ;;
        --url) DIRECT_URL="$2"; shift 2 ;;
        --sha256) EXPECTED_SHA256="$2"; shift 2 ;;
        *) echo "Unknown arg: $1"; exit 1 ;;
    esac
done

if [[ "$MODE" == "prebuilt" ]]; then
    DEST="$REPO_DIR/prebuilt/SunCam.apk"
elif [[ "$MODE" == "system" ]]; then
    DEST="$REPO_DIR/system-app/SunCam.apk"
else
    echo "ERROR: --mode must be 'prebuilt' or 'system'"
    exit 1
fi

mkdir -p "$(dirname "$DEST")"
TMP="$(mktemp "${DEST}.XXXXXX")"
trap 'rm -f "$TMP"' EXIT

if [[ -n "$DIRECT_URL" ]]; then
    echo "[fetch] Downloading SunCam.apk from URL..."
    curl -fL "$DIRECT_URL" -o "$TMP"
elif command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
    echo "[fetch] Downloading SunCam.apk from release ${TAG} via gh CLI..."
    TMP_DIR="$(mktemp -d)"
    gh release download "$TAG" -R "$REPO" -p "SunCam.apk" -D "$TMP_DIR" --clobber
    mv "$TMP_DIR/SunCam.apk" "$TMP"
    rmdir "$TMP_DIR"
else
    echo "[fetch] Downloading SunCam.apk from public release ${TAG}..."
    curl -fL "https://github.com/${REPO}/releases/download/${TAG}/SunCam.apk" -o "$TMP"
fi

if [[ -n "$EXPECTED_SHA256" ]]; then
    ACTUAL="$(sha256sum "$TMP" | awk '{print $1}')"
    if [[ "$ACTUAL" != "$EXPECTED_SHA256" ]]; then
        echo "ERROR: SHA-256 mismatch! expected=${EXPECTED_SHA256} actual=${ACTUAL}"
        exit 1
    fi
fi

mv "$TMP" "$DEST"
echo "[OK] Ready: $DEST"
echo "     Add to device/nothing/Tetris/lineage_Tetris.mk:"
echo "       TETRIS_GCAM_MODE := $MODE"
echo "       \$(call inherit-product-if-exists, vendor/nothing/tetris-gcam/tetris-gcam.mk)"
