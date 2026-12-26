#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# L-E-OS (Low-End Operating System) — Debian 13 (trixie) live-build Runner
# ==============================================================================
# Usage:
#   sudo ./build.sh                     # Full profile (LXQt + Firefox ESR + Chromium)
#   sudo ./build.sh --profile lean      # Lean profile (LXQt + Firefox ESR only)
#   sudo ./build.sh --installer         # Include Debian text installer
#   sudo ./build.sh --remove-adwaita    # Also strip Adwaita icon theme completely
#   ./build.sh --assets-only            # Regenerate branding assets without sudo
#   sudo ./build.sh --skip-assets       # Use pre-built assets (for CI / offline)
# ==============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PROFILE="full"
INCLUDE_INSTALLER="false"
REMOVE_ADWAITA="0"
ASSETS_ONLY="0"
SKIP_ASSETS="0"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --profile)
            PROFILE="${2:-}"
            shift 2
            ;;
        --installer)
            INCLUDE_INSTALLER="live"
            shift
            ;;
        --remove-adwaita)
            REMOVE_ADWAITA="1"
            shift
            ;;
        --assets-only)
            ASSETS_ONLY="1"
            shift
            ;;
        --skip-assets)
            SKIP_ASSETS="1"
            shift
            ;;
        -h|--help)
            sed -n '3,13p' "$0" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *)
            echo "[ERROR] Unknown argument: $1" >&2
            exit 1
            ;;
    esac
done

if [[ "$PROFILE" != "full" && "$PROFILE" != "lean" ]]; then
    echo "[ERROR] Invalid --profile '$PROFILE' (use 'full' or 'lean')." >&2
    exit 1
fi

echo "==> L-E-OS v1.1 | Base: Debian 13 (trixie) amd64 | Profile: $PROFILE"

# 1. Regenerate branding assets unless --skip-assets passed
if [[ "$SKIP_ASSETS" == "0" ]]; then
    echo "==> Verifying/building L-E-OS branding assets..."
    python3 "$SCRIPT_DIR/scripts/build_assets.py"
else
    echo "==> Skipping asset regeneration (--skip-assets); using pre-built assets."
fi

if [[ "$ASSETS_ONLY" == "1" ]]; then
    echo "==> --assets-only finished."
    exit 0
fi

# Prevent upstream Debian splash.svg from overriding L-E-OS splash.png
find config/bootloaders -name 'splash.svg' -delete 2>/dev/null || true

# 2. Check root & required tools
if [[ "$(id -u)" -ne 0 ]]; then
    echo "[ERROR] live-build requires root privileges. Run: sudo ./build.sh --profile $PROFILE" >&2
    exit 1
fi

for cmd in lb debootstrap mksquashfs xorriso; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        echo "[ERROR] Missing required tool: '$cmd'" >&2
        echo "        Install with: sudo apt update && sudo apt install live-build debootstrap squashfs-tools xorriso" >&2
        exit 1
    fi
done

# 3. Toggle browser package list by profile
FULL_LIST="config/package-lists/030-browsers-full.list.chroot"
LEAN_LIST="config/package-lists/030-browsers-lean.list.chroot"

if [[ "$PROFILE" == "full" ]]; then
    echo "==> Enabling FULL browser set: Firefox ESR + Chromium (~748 MB uncompressed)"
    echo "    [NOTE] For 4 GB writable installs, run only ONE browser at a time with zRAM."
    [[ -f "${FULL_LIST}.disabled" ]] && mv "${FULL_LIST}.disabled" "$FULL_LIST"
    [[ -f "$LEAN_LIST" ]] && mv "$LEAN_LIST" "${LEAN_LIST}.disabled"
else
    echo "==> Enabling LEAN browser set: Firefox ESR only (saves ~447 MB disk)"
    [[ -f "${LEAN_LIST}.disabled" ]] && mv "${LEAN_LIST}.disabled" "$LEAN_LIST"
    [[ -f "$FULL_LIST" ]] && mv "$FULL_LIST" "${FULL_LIST}.disabled"
fi

# Pass optional Adwaita removal flag into chroot hook environment
# (In Debian live-build, config/environment.chroot MUST be a flat file, not a directory.)
if [[ -d config/environment.chroot ]]; then
    rm -rf config/environment.chroot
fi
cat > config/environment.chroot <<EOF
LEOS_PROFILE=$PROFILE
LEOS_REMOVE_ADWAITA=$REMOVE_ADWAITA
EOF

# 4. Ensure hook & script execute bits
chmod +x auto/config config/hooks/normal/*.hook.chroot config/includes.chroot/usr/local/bin/* 2>/dev/null || true

# 5. Clean previous build artifacts & configure live-build
echo "==> Running lb clean --purge..."
lb clean --purge || true

echo "==> Configuring live-build (Debian 13 trixie, amd64)..."
LEOS_INSTALLER="$INCLUDE_INSTALLER" ./auto/config

# 6. Build ISO
echo "==> Starting lb build..."
lb build 2>&1 | tee "l-e-os-build-${PROFILE}.log"

ISO_SRC="live-image-amd64.hybrid.iso"
ISO_DST="L-E-OS-1.1-${PROFILE}-amd64.hybrid.iso"
if [[ ! -f "$ISO_SRC" ]]; then
    ISO_SRC="$(find . -maxdepth 1 -type f -name '*.hybrid.iso' -printf '%f\n' | sort | head -n 1)"
fi
if [[ -n "$ISO_SRC" && -f "$ISO_SRC" ]]; then
    mv "$ISO_SRC" "$ISO_DST"
    SIZE_MB="$(du -m "$ISO_DST" | awk '{print $1}')"
    sha256sum "$ISO_DST" > "${ISO_DST}.sha256"
    echo "==> SUCCESS! Built $ISO_DST (${SIZE_MB} MB)"
    echo "    SHA256: $(cat "${ISO_DST}.sha256")"
    if [[ "$SIZE_MB" -gt 1400 ]]; then
        echo "    [WARN] ISO is ${SIZE_MB} MB — consider '--profile lean' for ultra-tight 4 GB ROM."
    fi
else
    echo "[ERROR] Expected output ISO '$ISO_SRC' not found. Check l-e-os-build-${PROFILE}.log." >&2
    exit 1
fi
