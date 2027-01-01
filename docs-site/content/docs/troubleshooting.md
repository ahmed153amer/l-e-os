---
title: Troubleshooting
weight: 7
---

Solutions to real issues encountered while building and booting L-E-OS on Debian 13 (`trixie`).

## Missing Desktop / Panel Icons (Text Instead of Icons)

- **Symptom:** `Computer`, `leos` home folder, `QTerminal`, or `Show Desktop` show blank icons or raw text labels.
- **Cause (v1.0):** Lowercase `Qogir-dark` was removed by the debranding hook. **Cause (v1.1):** Hook `0110` cloned upstream during `lb build`; chroot networking/TLS failures left the system with no Qogir theme at all.
- **Fix (included in v1.2):** Both `Qogir` and `Qogir-Dark` (capital `D`, whose symlinks point into `../Qogir/`) are now **bundled offline** in `config/includes.chroot/usr/share/l-e-os/qogir-themes.tar.xz`. Hook `0110` extracts and verifies them, rebuilds icon caches, and `lxqt.conf`, `/etc/gtk-3.0/settings.ini`, `/etc/skel/.config/gtk-3.0/settings.ini`, `pcmanfm-qt/lxqt/settings.conf`, and skel configs all reference **`Qogir-Dark`**.

## Calamares Fails with `grub-install --target=i386-pc` Error Code 1

- **Symptom:** The installer can fail at the bootloader step with `grub-install --target=i386-pc --recheck --force /dev/vda returned error code 1`. The Calamares dialog does not show `grub-install` stderr, so the return code alone does not identify the failing operation.
- **Source findings:** The inspected v1.0 SquashFS had no Calamares `mount.conf`, so no local `extraMounts` configuration supplied the target `/dev`, `/proc`, and `/sys` mounts. Calamares 3.3.14 also does not support the formerly used `createHybridBootloaderLayout` setting.
- **Repair in this source tree:** `mount.conf` supplies the upstream target mounts; `partition.conf` lets Calamares choose MBR for BIOS and GPT for UEFI; both GRUB module packages and Debian’s `efiBootloaderId: "debian"` are retained. These are source-backed repairs, not a claim that the original VM failure has been runtime-reproduced. Capture the complete installer and GRUB logs when testing both firmware modes.

## Calamares Slideshow Is Blank

- **Cause:** Debian ships the Qt Quick QML modules separately. The inspected ISO lacked `qml6-module-qtquick` and `qml6-module-qtquick-window`, which are needed by Calamares’ slideshow QML.
- **Repair:** `050-calamares.list.chroot` includes both modules. `show.qml` now starts its timer only when Calamares activates the slideshow and resets to the first slide on activation.

## Calamares Sidebar Renders Solid Black

- **Symptom:** The installer left sidebar is `#000000` with unreadable step labels.
- **Cause:** Calamares **3.3.x** requires **CapitalCase** style keys in `branding.desc` (`SidebarBackground`, `SidebarText`, `SidebarTextCurrent`, `SidebarBackgroundCurrent`). Older lowercase 3.2 keys are ignored.
- **Fix (included in v1.1):** Updated `branding.desc` to CapitalCase keys and added `stylesheet.qss`.

## LightDM Shows `"Other..."` and Rejects Every Password

- **Symptom:** Boot lands on LightDM with no user listed and rejects logins.
- **Cause:** With `--apt-recommends false`, `user-setup` (a *Recommends* of `live-config`) was skipped, so no live user was created. On Debian 13, `lightdm.service` can also race ahead of `live-config.service` (`Bug#1094353`).
- **Fix (included in v1.0+):** Added `user-setup`, `live-tools`, `keyboard-configuration`, `accountsservice`, `/etc/live/config.conf.d/50-l-e-os.conf`, and `After=live-config.service`. Live credentials are **`leos` / `live`**.

## `grep: config/environment.chroot: Is a directory` During `lb build`

- **Cause:** In Debian 13 `live-build`, `config/environment.chroot` must be a **flat file**, not a directory.
- **Fix:** `build.sh` writes `LEOS_PROFILE` and `LEOS_REMOVE_ADWAITA` directly to `config/environment.chroot` (removing any stray directory first).
