#!/usr/bin/env python3
"""Static verification suite for the L-E-OS Debian 13 live-build tree."""

import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ERRORS: list[str] = []


def check(cond: bool, msg: str) -> None:
    status = "PASS" if cond else "FAIL"
    print(f"[{status}] {msg}")
    if not cond:
        ERRORS.append(msg)


# 1. Shell script syntax checks
sh_scripts = [
    ROOT / "build.sh",
    ROOT / "auto/config",
    *sorted((ROOT / "config/hooks/normal").glob("*.hook.chroot")),
]
for s in sh_scripts:
    check(s.exists(), f"Exists: {s.relative_to(ROOT)}")
    if s.exists():
        interp = "bash" if s.suffix == ".sh" else "sh"
        res = subprocess.run([interp, "-n", str(s)], capture_output=True, text=True)
        check(res.returncode == 0, f"Syntax ({interp} -n): {s.relative_to(ROOT)}")
        if res.returncode != 0:
            print("   ", res.stderr.strip())

# 2. Key image dimensions & formats
expected_images = [
    ("config/bootloaders/isolinux/splash.png", (640, 480)),
    ("config/bootloaders/grub-pc/splash.png", (1024, 768)),
    ("config/includes.chroot/usr/share/images/l-e-os/grub-bg.png", (1024, 768)),
    ("config/includes.chroot/usr/share/backgrounds/l-e-os/leos-plasma.jpg", (1920, 1080)),
    ("config/includes.chroot/usr/share/backgrounds/l-e-os/lightdm-bg.jpg", (1920, 1080)),
    ("config/includes.chroot/usr/share/pixmaps/l-e-os-logo.png", (128, 128)),
    ("config/includes.chroot/usr/share/pixmaps/l-e-os-avatar.png", (128, 128)),
    ("config/includes.chroot/usr/share/pixmaps/l-e-os-menu.png", (64, 64)),
    ("config/includes.chroot/usr/share/plymouth/themes/l-e-os/logo.png", (112, 112)),
    ("config/includes.chroot/usr/share/plymouth/themes/l-e-os/progress_bg.png", (240, 3)),
    ("config/includes.chroot/usr/share/plymouth/themes/l-e-os/progress_bar.png", (72, 3)),
]
for rel, exp_sz in expected_images:
    p = ROOT / rel
    check(p.exists(), f"Image exists: {rel}")
    if p.exists():
        with Image.open(p) as im:
            check(im.size == exp_sz, f"Dimensions {exp_sz}: {rel} (got {im.size})")

# 3. Verify Plymouth preview outputs
check((ROOT / "assets/plymouth-preview.gif").exists(), "Plymouth animated GIF preview exists")
check((ROOT / "assets/plymouth-preview-strip.png").exists(), "Plymouth keyframe strip exists")

# 4. Ensure no stray .face / .face.icon inside includes.chroot
stray_faces = list((ROOT / "config/includes.chroot").rglob(".face*"))
check(len(stray_faces) == 0, f"No .face/.face.icon in includes.chroot (found {len(stray_faces)})")

# 5. Cross-check config files exist
for rel in [
    "config/bootloaders/isolinux/isolinux.cfg",
    "config/bootloaders/isolinux/menu.cfg",
    "config/bootloaders/isolinux/live.cfg.in",
    "config/bootloaders/syslinux_common/live.cfg.in",
    "config/bootloaders/grub-pc/grub.cfg",
    ".github/workflows/build-iso.yml",
    "config/includes.chroot/etc/os-release",
    "config/includes.chroot/etc/lightdm/lightdm-gtk-greeter.conf",
    "config/includes.chroot/etc/lightdm/lightdm.conf.d/50-l-e-os.conf",
    "config/includes.chroot/etc/live/config.conf.d/50-l-e-os.conf",
    "config/includes.chroot/etc/systemd/system/lightdm.service.d/after-live-config.conf",
    "config/includes.chroot/etc/xdg/lxqt/lxqt.conf",
    "config/includes.chroot/etc/xdg/lxqt/panel.conf",
    "config/includes.chroot/etc/xdg/lxqt/session.conf",
    "config/includes.chroot/etc/environment.d/50-l-e-os.conf",
    "config/includes.chroot/usr/share/themes/L-E-OS-Arch/openbox-3/themerc",
    "config/includes.chroot/etc/gtk-3.0/settings.ini",
    "config/includes.chroot/usr/share/l-e-os/qogir-themes.tar.xz",
    "scripts/build_qogir_bundle.py",
    "config/includes.chroot/etc/xdg/pcmanfm-qt/lxqt/settings.conf",
    "config/includes.chroot/etc/default/zramswap",
    "config/includes.chroot/etc/sysctl.d/99-l-e-os.conf",
    "config/includes.chroot/etc/firefox-esr/l-e-os-lowram.js",
    "config/includes.chroot/etc/chromium.d/99-l-e-os-lowram",
    "config/includes.chroot/usr/share/plymouth/themes/l-e-os/l-e-os.plymouth",
    "config/includes.chroot/usr/share/plymouth/themes/l-e-os/l-e-os.script",
    "config/package-lists/040-tools.list.chroot",
    "config/package-lists/050-calamares.list.chroot",
    "config/includes.chroot/etc/calamares/modules/mount.conf",
    "config/includes.chroot/etc/calamares/modules/users.conf",
    "config/includes.chroot/etc/calamares/settings.conf",
    "config/includes.chroot/etc/calamares/branding/l-e-os/branding.desc",
    "config/includes.chroot/etc/calamares/branding/l-e-os/stylesheet.qss",
    "config/includes.chroot/etc/calamares/branding/l-e-os/show.qml",
    "config/includes.chroot/etc/calamares/branding/l-e-os/logo.png",
    "config/includes.chroot/etc/calamares/branding/l-e-os/welcome.png",
    "config/includes.chroot/etc/calamares/branding/l-e-os/slide-hardware.png",
    "config/includes.chroot/etc/calamares/branding/l-e-os/slide-desktop.png",
    "config/includes.chroot/etc/calamares/branding/l-e-os/slide-tools.png",
    "assets/calamares-slideshow-preview.png",
    "config/includes.chroot/usr/share/applications/install-l-e-os.desktop",
    "config/includes.chroot/etc/skel/Desktop/install-l-e-os.desktop",
    "config/includes.chroot/etc/xdg/fastfetch/config.jsonc",
    "config/includes.chroot/usr/share/fastfetch/l-e-os.txt",
    "README.md",
]:
    check((ROOT / rel).exists(), f"Config present: {rel}")

# 6. Check Plymouth script image references exist
ply_dir = ROOT / "config/includes.chroot/usr/share/plymouth/themes/l-e-os"
ply_script = (ply_dir / "l-e-os.script").read_text()
import re
for img_name in sorted(set(re.findall(r'Image\("([^"]+)"\)', ply_script))):
    check((ply_dir / img_name).exists(), f"Plymouth script ref exists: {img_name}")

# 7. v1.2 Desktop / Icon / Theme integrity
lxqt_conf = (ROOT / "config/includes.chroot/etc/xdg/lxqt/lxqt.conf").read_text()
check("theme=Arch-Colors" in lxqt_conf, "lxqt.conf selects Arch-Colors theme")
check("icon_theme=Qogir-Dark" in lxqt_conf, "lxqt.conf selects Qogir-Dark icons")
check("[Palette]" in lxqt_conf and "base_color=#052434" in lxqt_conf, "lxqt.conf applies Arch-Colors Qt palette")

panel_conf = (ROOT / "config/includes.chroot/etc/xdg/lxqt/panel.conf").read_text()
check("fancymenu" in panel_conf and "type=fancymenu" in panel_conf, "panel.conf uses LXQt default Fancy Menu")
check(not any(l.strip().startswith(("mainmenu", "[mainmenu")) for l in panel_conf.splitlines()),
      "panel.conf has no classic mainmenu override")
check("buttonWidth=220" in panel_conf and "groupingEnabled=false" in panel_conf, "panel.conf uses default taskbar settings")

hook0110 = (ROOT / "config/hooks/normal/0110-install-qogir-icons.hook.chroot").read_text()
check("qogir-themes.tar.xz" in hook0110, "0110 hook extracts bundled Qogir archive offline")
osrel = (ROOT / "config/includes.chroot/etc/os-release").read_text()
check('VERSION_ID="1.2"' in osrel, "os-release is v1.2")
workflow = (ROOT / ".github/workflows/build-iso.yml").read_text()
check("L-E-OS-1.2-" in workflow, "build-iso.yml produces v1.2 ISOs")

# Calamares 3.3.14 compatibility and firmware-independent GRUB modules.
partition_conf = (ROOT / "config/includes.chroot/etc/calamares/modules/partition.conf").read_text()
check(not any(line.strip().startswith("createHybridBootloaderLayout")
              for line in partition_conf.splitlines()),
      "partition.conf does not use unsupported createHybridBootloaderLayout")
check("efi:" in partition_conf and 'mountPoint: "/boot/efi"' in partition_conf,
      "partition.conf uses the Calamares 3.3 efi block")
check(not any(line.strip().startswith("defaultPartitionTableType")
              for line in partition_conf.splitlines()),
      "partition.conf lets Calamares choose MBR for BIOS and GPT for UEFI")
bootloader_conf = (ROOT / "config/includes.chroot/etc/calamares/modules/bootloader.conf").read_text()
check('efiBootloaderId: "debian"' in bootloader_conf,
      "bootloader.conf uses Debian's expected EFI bootloader ID")
calamares_packages = (ROOT / "config/package-lists/050-calamares.list.chroot").read_text().splitlines()
package_names = {line.strip() for line in calamares_packages
                 if line.strip() and not line.lstrip().startswith("#")}
check("grub-pc-bin" in package_names and "grub-efi-amd64-bin" in package_names,
      "both BIOS and UEFI GRUB module packages are retained")
check("grub-pc" not in package_names and "grub-efi-amd64" not in package_names,
      "conflicting GRUB metapackages are not installed")
check("qml6-module-qtquick" in package_names
      and "qml6-module-qtquick-window" in package_names,
      "Calamares QML slideshow runtime modules are explicitly installed")
show_qml = (ROOT / "config/includes.chroot/etc/calamares/branding/l-e-os/show.qml").read_text()
check("running: presentation.activatedInCalamares" in show_qml,
      "slideshow timer follows Calamares activation state")
check("presentation.currentSlide = 0" in show_qml,
      "slideshow resets to the first slide on activation")
settings_text = (ROOT / "config/includes.chroot/etc/calamares/settings.conf").read_text()
exec_sequence = settings_text.split("- exec:", 1)[1].split("- show:", 1)[0]
check(exec_sequence.index("  - mount") < exec_sequence.index("  - unpackfs")
      < exec_sequence.index("  - removeuser") < exec_sequence.index("  - users"),
      "mounts and live-account cleanup precede installed-account creation")

print(f"\nSummary: {len(ERRORS)} error(s).")
raise SystemExit(1 if ERRORS else 0)
