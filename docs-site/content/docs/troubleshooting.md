---
title: Troubleshooting
weight: 7
---

Solutions to real issues encountered while building and booting L-E-OS on Debian 13 (`trixie`).

## Missing Desktop / Panel Icons (Text Instead of Icons)

- **Symptom:** `Computer`, `leos` home folder, `QTerminal`, or `Show Desktop` show blank icons or raw text labels.
- **Cause:** Upstream `Qogir-icon-theme/install.sh` creates **`Qogir-Dark`** (capital `D`) whose symlinks point into **`../Qogir/`**. Lowercase `Qogir-dark` caused the debranding hook to remove it.
- **Fix (included in v1.1):** Both `Qogir` and `Qogir-Dark` are installed and whitelisted; `lxqt.conf`, `session.conf`, `pcmanfm-qt/lxqt/settings.conf`, and `gtk-3.0/settings.ini` all reference **`Qogir-Dark`**.

## Calamares Fails with `grub-install --target=i386-pc` Error Code 1

- **Symptom:** Installer completes unpacking and fails at the end on BIOS/Legacy VMs (e.g., GNOME Boxes default) with `grub-install --target=i386-pc --recheck --force /dev/vda returned error code 1`.
- **Cause:** Installing BIOS GRUB onto a GPT disk without a `bios_grub` partition fails (`embedding is not possible`).
- **Fix (included in v1.1):** `partition.conf` sets `createHybridBootloaderLayout: true` (creates an 8 MiB `bios_grub` partition + 250 MiB ESP on GPT), and `050-calamares.list.chroot` includes `grub-common` and `os-prober`.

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
