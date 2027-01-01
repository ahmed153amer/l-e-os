---
title: Changelog
weight: 8
---

## v1.2 — Default LXQt Panel, Offline Qogir Icons & Arch-Colors

- **Default Taskbar & Start Menu:** Restored Debian 13's upstream `/etc/xdg/lxqt/panel.conf` (`fancymenu`, `desktopswitch`, `quicklaunch`, `taskbar`, `statusnotifier`, `tray`, `mount`, `volume`, `worldclock`, `showdesktop`), replacing the classic `mainmenu` and customized taskbar button/spacer/clock overrides.
- **Icons Fixed for Good:** Bundled complete `Qogir` + `Qogir-Dark` icon themes in `config/includes.chroot/usr/share/l-e-os/qogir-themes.tar.xz` (3.5 MB, built by `scripts/build_qogir_bundle.py`); hook `0110` now extracts offline with index/symlink verification and icon-cache rebuild instead of a fragile chroot `git clone`. Added system-wide `/etc/gtk-3.0/settings.ini` and removed the unused `QT_ICON_THEME` key.
- **Arch-Colors Theme:** Switched `lxqt.conf` to the official `Arch-Colors` LXQt theme + matching `[Palette]` (`#041b27`, `#162635`, `#1899da`, `#d7e3e6`), introduced `L-E-OS-Arch` Openbox decorations, and regenerated all v1.2 boot, LightDM, Calamares, Plymouth, and brand-sheet assets in the Arch-Colors palette.
- **CI & Docs:** Bumped `build-iso.yml`, `build.sh`, `auto/config`, OS identity files, Calamares branding, Homepage, and this Hextra documentation site to v1.2.
- **Installer compatibility repair:** Added the missing Qt Quick QML runtime packages, target mount and user configuration, and Calamares 3.3.14-compatible partition/bootloader settings. Fixed slideshow activation and removed the invalid `welcome.conf` GeoIP mapping. Static/schema and QML component checks pass; full BIOS/UEFI installation tests remain required.

## v1.1 — Theming, Icons & Hybrid Installer Fix

- **Icons:** Installed both `Qogir` (base symlink target) and `Qogir-Dark` (capital `D`), fixed `0120-remove-debian-defaults.hook.chroot` whitelist, and updated `lxqt.conf`, `session.conf`, `pcmanfm-qt`, and GTK3 skel configs.
- **Openbox Theme:** Added flat dark **`L-E-OS-Plasma`** Openbox decorations (`#162338` titlebar, `#3daee9` active border) and patched `/etc/xdg/openbox/lxqt-rc.xml` while keeping stock keybindings.
- **Taskbar:** Removed hardcoded pure-black `#000000` override so `KDE-Plasma` styles the 38 px bottom panel; added `buttonWidth=180`, expanding `spacer`, and right-pinned `statusnotifier`, `tray`, `volume`, `clock` (`HH:mm`), and `showdesktop`.
- **Qt Environment:** Added `QT_QPA_PLATFORMTHEME=lxqt` in `/etc/environment.d/50-l-e-os.conf` and `session.conf`, and copied LXQt defaults into `/etc/skel/.config/` (after lean-mode cleanup).
- **Calamares 3.3 Sidebar:** Migrated `branding.desc` to CapitalCase 3.3 style keys and added `stylesheet.qss` (`#0e1726` Deep Navy sidebar, `#3daee9` current step).
- **Calamares Hybrid BIOS/UEFI GRUB:** Added `grub-common` + `os-prober`. The subsequently added `createHybridBootloaderLayout` setting was found unsupported by Calamares 3.3.14 and was removed in the v1.2 installer compatibility repair.
- **Websites:** Added the Tailwind CSS GitHub Pages homepage (`docs/`) using real upstream Qogir SVG icons and this **Hextra** documentation site (`docs-site/`).

## v1.0 — Initial Release

- Base Debian 13 (`trixie`) `amd64` `live-build` configuration with `full` and `lean` profiles.
- LXQt (`KDE-Plasma`), `zram` `zstd` 125%, `vm.swappiness=180`, and browser low-RAM flags.
- Dedicated GRUB2 UEFI (1024×768), ISOLINUX BIOS (640×480), LightDM background (stock UI), and 12.3 KB Plymouth animation with real systemd status messages and indeterminate progress bar.
- Added `lynx`, `fastfetch` (custom L-E-OS ASCII logo), `neowofetch`, `zip`/`unzip`/`7zip`, `btop`, `ncdu`, `lxqt-archiver`, `lximage-qt`, `screengrab`, and Calamares 3.3 with 5-slide slideshow.
- Fixed `live-config` user creation (`user-setup`, `live-tools`, `keyboard-configuration`, `accountsservice`, `After=live-config.service`) and `config/environment.chroot` flat file handling.
- GitHub Actions CI workflow with automated tag-based Releases (`v*`).
