---
title: Packages & Low-RAM Tuning
weight: 5
---

L-E-OS builds with `--apt-recommends false` and `--chroot-squashfs-compression-type xz` to keep both the ISO and installed footprint tight inside **4–5 GB**.

## Package Lists (`config/package-lists/`)

| File | Purpose | Highlights |
| :--- | :--- | :--- |
| `010-base.list.chroot` | Kernel, Live & core | `linux-image-amd64`, `live-boot`, `live-config`, `live-config-systemd`, `live-tools`, `user-setup`, `keyboard-configuration`, `zram-tools`, `network-manager`, `plymouth` |
| `020-lxqt-desktop.list.chroot` | X11, LightDM & LXQt | `openbox`, `lxqt-core`, `lxqt-themes`, `lxqt-archiver`, `lximage-qt`, `screengrab`, `lxqt-sudo`, `lightdm`, `lightdm-gtk-greeter`, `accountsservice`, `pipewire` |
| `030-browsers-full.list.chroot` | `full` profile | `firefox-esr` (~301 MB), `chromium` (~447 MB) |
| `030-browsers-lean.list.chroot` | `lean` profile | `firefox-esr` only |
| `040-tools.list.chroot` | CLI & archive tools | `lynx`, `fastfetch`, `neowofetch`, `zip`, `unzip`, `7zip`, `tar`, `bzip2`, `gzip`, `ncdu`, `tree`, `file`, `jq`, `rsync`, `tmux`, `btop`, `openssh-client`, `parted`, `dosfstools`, `exfatprogs`, `inxi`, `lsof`, `strace` |
| `050-calamares.list.chroot` | Live installer | `calamares`, `pkexec`, `efibootmgr`, `grub-common`, `grub2-common`, `grub-pc-bin`, `grub-efi-amd64-bin`, `os-prober`, `e2fsprogs`, `squashfs-tools` |

## Memory & Disk Optimizations

- **zRAM (`etc/default/zramswap`):** `zstd` algorithm, **`PERCENT=125`**, priority `100`.
- **Kernel VM (`etc/sysctl.d/99-l-e-os.conf`):** `vm.swappiness=180` (favors fast compressed zRAM), tuned cache pressure.
- **Browser low-RAM configs:** `etc/firefox-esr/l-e-os-lowram.js` and `etc/chromium.d/99-l-e-os-lowram` limit background processes and disk caches.
- **Rootfs slimming (`0900-slim-4gb-rom.hook.chroot`):** strips manpages, docs (keeps `copyright`), non-English locales, APT caches, and caps `journald`.
- **Idle services disabled:** `bluetooth`, `cups`, `cups-browsed`, `ModemManager`, `avahi-daemon`, `exim4`, `cron`.

## Custom `fastfetch` Logo

L-E-OS ships a custom hexagon ASCII emblem in `/usr/share/fastfetch/l-e-os.txt` and config in `/etc/xdg/fastfetch/config.jsonc` (19 compact modules). Run:

```bash
fastfetch
```

or the alternative fetch tool:

```bash
neowofetch
```
