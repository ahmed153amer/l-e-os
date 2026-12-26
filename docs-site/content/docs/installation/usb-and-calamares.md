---
title: Flash to USB & Install with Calamares
weight: 2
---

## 1. Verify the Download

Download both the `.iso` and its matching `.sha256` file from [GitHub Releases](https://github.com/ahmed153amer/l-e-os/releases/latest), then verify integrity:

```bash
sha256sum -c L-E-OS-1.1-full-amd64.hybrid.iso.sha256
```

## 2. Write to a USB Drive

{{< callout type="warning" >}}
  Double-check your device name with `lsblk` — writing to the wrong `/dev/sdX` erases that drive.
{{< /callout >}}

```bash
lsblk
sudo dd if=L-E-OS-1.1-full-amd64.hybrid.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

On Windows, use **Rufus** or **balenaEtcher** in **DD / Image mode**.

## 3. Run the Calamares Installer

1. Boot from the USB drive (prefer **UEFI** when available).
2. On the Live desktop, double-click **Install L-E-OS** (L-E-OS logo icon).
3. Choose your language, region, and keyboard layout.
4. Select **Erase disk** (uses `ext4`, `swap: none`, and a **hybrid 8 MiB `bios_grub` + 250 MiB ESP GPT layout**).
5. Create your permanent user account and password.
6. Click **Install** and reboot when finished.

After rebooting, `calamares`, live-only configs, and the `leos` live account are automatically removed so you boot straight into your own account on a clean LightDM screen.
