---
title: Changelog
weight: 8
---

## v1.1 — Theming, Icons & Hybrid Installer Fix

- **Icons:** Installed both `Qogir` (base symlink target) and `Qogir-Dark` (capital `D`), fixed `0120-remove-debian-defaults.hook.chroot` whitelist, and updated `lxqt.conf`, `session.conf`, `pcmanfm-qt`, and GTK3 skel configs.
- **Openbox Theme:** Added flat dark **`L-E-OS-Plasma`** Openbox decorations (`#162338` titlebar, `#3daee9` active border) and patched `/etc/xdg/openbox/lxqt-rc.xml` while keeping stock keybindings.
- **Taskbar:** Removed hardcoded pure-black `#000000` override so `KDE-Plasma` styles the 38 px bottom panel; added `buttonWidth=180`, expanding `spacer`, and right-pinned `statusnotifier`, `tray`, `volume`, `clock` (`HH:mm`), and `showdesktop`.
- **Qt Environment:** Added `QT_QPA_PLATFORMTHEME=lxqt` in `/etc/environment.d/50-l-e-os.conf` and `session.conf`, and copied LXQt defaults into `/etc/skel/.config/` (after lean-mode cleanup).
- **Calamares 3.3 Sidebar:** Migrated `branding.desc` to CapitalCase 3.3 style keys and added `stylesheet.qss` (`#0e1726` Deep Navy sidebar, `#3daee9` current step).
- **Calamares Hybrid BIOS/UEFI GRUB:** Enabled `createHybridBootloaderLayout: true` (8 MiB `bios_grub` + 250 MiB ESP on GPT) and added `grub-common` + `os-prober`.
- **Websites:** Added the Tailwind CSS GitHub Pages homepage (`docs/`) using real upstream Qogir SVG icons and this **Hextra** documentation site (`docs-site/`).

## v1.0 — Initial Release

- Base Debian 13 (`trixie`) `amd64` `live-build` configuration with `full` and `lean` profiles.
- LXQt (`KDE-Plasma`), `zram` `zstd` 125%, `vm.swappiness=180`, and browser low-RAM flags.
- Dedicated GRUB2 UEFI (1024×768), ISOLINUX BIOS (640×480), LightDM background (stock UI), and 12.3 KB Plymouth animation with real systemd status messages and indeterminate progress bar.
- Added `lynx`, `fastfetch` (custom L-E-OS ASCII logo), `neowofetch`, `zip`/`unzip`/`7zip`, `btop`, `ncdu`, `lxqt-archiver`, `lximage-qt`, `screengrab`, and Calamares 3.3 with 5-slide slideshow.
- Fixed `live-config` user creation (`user-setup`, `live-tools`, `keyboard-configuration`, `accountsservice`, `After=live-config.service`) and `config/environment.chroot` flat file handling.
- GitHub Actions CI workflow with automated tag-based Releases (`v*`).
