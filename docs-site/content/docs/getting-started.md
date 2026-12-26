---
title: Getting Started
weight: 2
---

## Hardware Feasibility — Is 1 GB RAM / 4–5 GB ROM Possible?

Yes — **with honest trade-offs**:

- **Architecture:** Debian 13 (`trixie`) dropped official native 32-bit (`i386`) kernels and installers, so L-E-OS targets **64-bit (`amd64`)** PCs.
- **RAM (1 GB):** LXQt idles cleanly around **230–340 MB RAM**. `zram-tools` (`zstd`, `PERCENT=125`, `vm.swappiness=180`) provides compressed in-RAM swap so modern web browsing stays responsive without thrashing slow storage.
- **Browsing rule:** On 1 GB RAM PCs, keep **one GUI browser open at a time** (or use `lynx` for text browsing).

## Choose a Profile: Full vs Lean

| Metric | `full` Profile | `lean` Profile |
| :--- | :--- | :--- |
| **GUI Browsers** | Firefox ESR + Chromium | Firefox ESR only |
| **Terminal Browser** | `lynx` | `lynx` |
| **ISO Size** | ~900 MB – 1.25 GB | ~750 MB – 1.05 GB |
| **Installed Footprint** | ~2.0 – 2.4 GB | ~1.55 – 1.95 GB |
| **Free Space on 4 GB** | ~1.6 – 2.0 GB | ~2.0 – 2.4 GB |
| **Free Space on 5 GB** | ~2.6 – 3.0 GB | ~3.0 – 3.4 GB |

{{< callout type="info" >}}
  For **4 GB** writable disks where you plan to install extra apps or store files, choose **`lean`** — dropping Chromium saves ~447 MB uncompressed disk space.
{{< /callout >}}

## Live Session Credentials

L-E-OS boots with `live-config` auto-login straight into the LXQt desktop. If you log out or switch to a TTY (`Ctrl+Alt+F2`), use:

- **Username:** `leos`
- **Password:** `live`
- **Hostname:** `l-e-os`
- **Sudo:** Enabled for `leos` during the live session.

## Boot Mode Recommendation

L-E-OS boots in both **UEFI** (GRUB2, 1024×768 splash) and **Legacy BIOS** (ISOLINUX, 640×480 splash). Booting in **UEFI mode** is recommended for the best display and firmware experience.
