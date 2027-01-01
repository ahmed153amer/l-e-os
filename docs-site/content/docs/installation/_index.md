---
title: Installation
weight: 3
sidebar:
  open: true
---

L-E-OS ships as a bootable **hybrid ISO** with the branded **Calamares 3.3** graphical installer built right into the Live desktop (`Install L-E-OS`).

{{< cards cols="2" >}}
  {{< card link="qemu" title="Test in QEMU" subtitle="Boot and install L-E-OS inside a 1 GB RAM / 4 GB disk virtual machine." >}}
  {{< card link="usb-and-calamares" title="USB Flash & Calamares" subtitle="Verify SHA-256, flash to USB, and walk through the hybrid BIOS/UEFI installer." >}}
{{< /cards >}}

## Calamares Installer Highlights

- **Branded with the L-E-OS logo** on the desktop shortcut, app menu, window icon, and sidebar.
- **5-slide slideshow** showcasing hardware targets, desktop theme, included tools, and low-RAM tips.
- **Realistic minimums** (`requiredStorage: 3.5 GB`, `requiredRam: 0.75 GB`) so 1 GB RAM hardware with ~900 MB usable RAM passes the check.
- **No wasted swap partition** (`initialSwapChoice: none`) because `zram` (`zstd` 125%) is pre-enabled.
- **Firmware-aware BIOS + UEFI partitioning:** Calamares 3.3.14 selects **msdos/MBR for BIOS/Legacy** and **GPT for UEFI**, with an EFI system partition in UEFI mode. The unsupported `createHybridBootloaderLayout` option is not used.
- **Automatic cleanup:** removes `calamares`, `live-*` packages, live config drop-ins, and desktop installer shortcuts once installation completes.

{{< img src="images/calamares-slideshow.png" alt="Calamares 3.3 5-slide slideshow preview" >}}
