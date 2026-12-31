#!/usr/bin/env bash
#
# Maintainer helper: rebuild SunCam.apk from an upstream LMC 8.4 R18F1 APK.
# Custom ROM devs should normally use ./tools/fetch_apk.sh instead (no apktool/Java needed).
#
# Usage:
#   ./tools/build_for_rom.sh --base /path/to/LMC8.4_R18F1.apk --mode system
#   ./tools/build_for_rom.sh --base /path/to/LMC8.4_R18F1.apk --mode prebuilt
#
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE_APK=""
MODE="prebuilt"
APKTOOL_VER="2.11.1"
SIGNER_VER="1.3.0"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --base) BASE_APK="$2"; shift 2 ;;
        --mode) MODE="$2"; shift 2 ;;
        *) echo "Unknown arg: $1"; exit 1 ;;
    esac
done

if [[ -z "$BASE_APK" || ! -f "$BASE_APK" ]]; then
    echo "ERROR: Pass --base /path/to/LMC8.4_R18F1.apk"
    exit 1
fi

if [[ "$MODE" != "system" && "$MODE" != "prebuilt" ]]; then
    echo "ERROR: --mode must be 'system' or 'prebuilt'"
    exit 1
fi

mkdir -p "$REPO_DIR/tools"
if [[ ! -f "$REPO_DIR/tools/apktool.jar" ]]; then
    echo "[fetch] Downloading apktool ${APKTOOL_VER}..."
    curl -fL "https://github.com/iBotPeaches/Apktool/releases/download/v${APKTOOL_VER}/apktool_${APKTOOL_VER}.jar" \
        -o "$REPO_DIR/tools/apktool.jar"
fi
if [[ ! -f "$REPO_DIR/tools/uber-apk-signer.jar" ]]; then
    echo "[fetch] Downloading uber-apk-signer ${SIGNER_VER}..."
    curl -fL "https://github.com/patrickfav/uber-apk-signer/releases/download/v${SIGNER_VER}/uber-apk-signer-${SIGNER_VER}.jar" \
        -o "$REPO_DIR/tools/uber-apk-signer.jar"
fi

if [[ "$MODE" == "prebuilt" ]]; then
    OUT_APK="$REPO_DIR/prebuilt/SunCam.apk"
else
    OUT_APK="$REPO_DIR/system-app/SunCam.apk"
fi

python3 "$REPO_DIR/tools/patch_gcam.py" \
    --input "$BASE_APK" \
    --output "$OUT_APK" \
    --icon-dir "$REPO_DIR/assets/icon"

echo ""
echo "[OK] Ready for ROM build ($MODE mode): $OUT_APK"
