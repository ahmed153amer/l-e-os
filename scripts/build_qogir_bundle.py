#!/usr/bin/env python3
"""
L-E-OS Qogir Icon Bundle Generator (v1.2)

Builds the deterministic, offline icon-theme bundle used by
config/hooks/normal/0110-install-qogir-icons.hook.chroot.

Why bundle instead of `git clone` inside the live-build chroot?
  - Chroot networking / TLS / GitHub rate limits are the #1 cause of
    "icons still not loaded" in CI-built ISOs.
  - Bundling a single compressed tarball makes every build reproducible
    and removes ~8.8 MB of network transfer per ISO.
  - Upstream Qogir-Dark (capital D) symlinks into ../Qogir/, so both
    variants are shipped together in one archive.

Source: https://github.com/vinceliuice/Qogir-icon-theme (master)
Output: config/includes.chroot/usr/share/l-e-os/qogir-themes.tar.xz

Usage:
    python3 scripts/build_qogir_bundle.py              # uses cached /tmp/qogir-src if present
    python3 scripts/build_qogir_bundle.py --fetch      # always download fresh upstream source
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "config" / "includes.chroot" / "usr" / "share" / "l-e-os" / "qogir-themes.tar.xz"
UPSTREAM = "https://github.com/vinceliuice/Qogir-icon-theme/archive/refs/heads/master.tar.gz"
WORK = Path("/tmp/qogir-src")
TARBALL = Path("/tmp/qogir-master.tar.gz")
STAGING = Path("/tmp/qogir-bundle")

SIZES = ["16", "22", "24", "32", "48", "96", "128", "scalable", "symbolic"]
DARK_COPIES = {
    "16": ["actions", "places", "devices"],
    "22": ["apps", "actions", "places", "devices"],
    "24": ["actions", "places", "devices"],
    "32": ["actions"],
}


def fetch_upstream(force: bool = False) -> None:
    if not force and (WORK / "src" / "index.theme").exists() and (WORK / "links").exists():
        print("==> Using cached upstream source:", WORK)
        return
    print("==> Downloading upstream Qogir-icon-theme...")
    WORK.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(UPSTREAM, TARBALL)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    subprocess.run(
        ["tar", "-xzf", str(TARBALL), "-C", str(WORK), "--strip-components=1"],
        check=True,
    )


def trim_index_theme(path: Path, base: Path) -> None:
    text = path.read_text(encoding="utf-8")
    line = next(l for l in text.splitlines() if l.startswith("Directories="))
    kept = [d for d in line.split("=", 1)[1].split(",") if (base / d).exists()]
    path.write_text(
        re.sub(r"^Directories=.*$", "Directories=" + ",".join(kept), text, flags=re.M),
        encoding="utf-8",
    )


def build_bundle() -> None:
    if STAGING.exists():
        shutil.rmtree(STAGING)
    base = STAGING / "Qogir"
    dark = STAGING / "Qogir-Dark"

    # 1. Base Qogir: links first, then real SVGs (matches upstream install.sh precedence)
    for sz in SIZES:
        (base / sz).mkdir(parents=True, exist_ok=True)
        link_src = WORK / "links" / sz
        if link_src.exists():
            shutil.copytree(link_src, base / sz, symlinks=True, dirs_exist_ok=True)
        shutil.copytree(WORK / "src" / sz, base / sz, symlinks=True, dirs_exist_ok=True)
    shutil.copy(WORK / "src" / "index.theme", base / "index.theme")
    shutil.copy(WORK / "COPYING", base / "COPYING")
    trim_index_theme(base / "index.theme", base)

    # @2x symlinks to their 1x counterparts (low-end hardware is 1x, kept for completeness)
    for sz in SIZES:
        target = base / (sz + "@2x")
        if not target.exists():
            target.symlink_to(sz)

    # 2. Qogir-Dark: recolor panel/action SVGs, symlink everything else into ../Qogir/
    for sz, cats in DARK_COPIES.items():
        (dark / sz).mkdir(parents=True, exist_ok=True)
        for cat in cats:
            shutil.copytree(base / sz / cat, dark / sz / cat, symlinks=True)
            for svg in (dark / sz / cat).rglob("*.svg"):
                if svg.is_file() and not svg.is_symlink():
                    txt = svg.read_text(encoding="utf-8")
                    if "#5d656b" in txt:
                        svg.write_text(txt.replace("#5d656b", "#d3dae3"), encoding="utf-8")
    for sz in SIZES:
        (dark / sz).mkdir(parents=True, exist_ok=True)
        for cat in (base / sz).iterdir():
            if not (dark / sz / cat.name).exists():
                (dark / sz / cat.name).symlink_to("../../Qogir/" + sz + "/" + cat.name)
        d2 = dark / (sz + "@2x")
        if not d2.exists():
            d2.symlink_to(sz)
    shutil.copy(base / "index.theme", dark / "index.theme")
    dark_idx = (dark / "index.theme").read_text(encoding="utf-8")
    (dark / "index.theme").write_text(dark_idx.replace("Name=Qogir", "Name=Qogir-Dark"), encoding="utf-8")
    shutil.copy(WORK / "COPYING", dark / "COPYING")

    # 3. Fix two dangling upstream symlinks in Qogir/symbolic/status
    status = base / "symbolic" / "status"
    for name in ("microphone-sensitivity-muted-symbolic.svg",
                 "microphone-sensitivity-none-symbolic.svg"):
        p = status / name
        if p.is_symlink() and not p.exists():
            p.unlink()
            p.symlink_to("../devices/audio-input-microphone-symbolic.svg")

    # 4. Verify no dangling symlinks anywhere in the bundle
    broken = [str(p) for p in STAGING.rglob("*") if p.is_symlink() and not p.exists()]
    if broken:
        raise RuntimeError("Dangling symlinks in Qogir bundle: " + ", ".join(broken[:10]))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(OUT, "w:xz", preset=6) as tf:
        tf.add(base, arcname="Qogir")
        tf.add(dark, arcname="Qogir-Dark")
    print(f"==> Wrote {OUT} ({OUT.stat().st_size / 1024 / 1024:.2f} MB)")
    print("    Contains Qogir + Qogir-Dark (capital D), zero dangling symlinks, offline-ready.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true", help="Re-download upstream Qogir source")
    args = ap.parse_args()
    fetch_upstream(args.fetch)
    build_bundle()


if __name__ == "__main__":
    main()
