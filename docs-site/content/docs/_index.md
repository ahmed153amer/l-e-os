---
title: Documentation
weight: 1
next: /docs/getting-started
sidebar:
  open: true
---

Welcome to the official **L-E-OS (Low-End Operating System)** documentation.

L-E-OS is a super lightweight, open-source Linux distribution based on **Debian 13 (`trixie`) `amd64`**, built reproducibly with Debian `live-build` and supporting **1 GB RAM** and **5 to 16 GB storage**.

{{< img src="images/brand-sheet.png" alt="L-E-OS v1.2 Brand & Asset Overview" >}}

## Quick Links

{{< cards cols="2" >}}
  {{< card link="getting-started" title="Getting Started" subtitle="Minimum specs, Full vs Lean profiles, and live credentials." >}}
  {{< card link="installation" title="Installation Guide" subtitle="QEMU test command, USB flashing, and Calamares 3.3 installer." >}}
  {{< card link="desktop-and-theme" title="Desktop & Theme" subtitle="LXQt Arch-Colors, Qogir-Dark icons, Plymouth & LightDM." >}}
  {{< card link="packages-and-tuning" title="Packages & Low-RAM Tuning" subtitle="zRAM zstd, browser limits, fastfetch & CLI tools." >}}
  {{< card link="building-from-source" title="Build from Source" subtitle="Local live-build runner & GitHub Actions release pipeline." >}}
  {{< card link="troubleshooting" title="Troubleshooting" subtitle="Fixes for common VM, BIOS/UEFI GRUB, and theming issues." >}}
{{< /cards >}}

## Key Facts

| Attribute | Value |
| :--- | :--- |
| **Current Release** | **v1.2** |
| **Base Distribution** | Debian 13 (`trixie`, LTS security updates until June 2030) |
| **Architecture** | `amd64` (64-bit) |
| **Target Hardware** | 1 GB RAM • 5–16 GB storage |
| **32-bit Support** | Planned for **v1.5** (currently `amd64` only) |
| **Desktop / Theme** | LXQt (Qt6) + `Arch-Colors` + stock default panel + `L-E-OS-Arch` Openbox |
| **Icon Theme** | `Qogir-Dark` (+ base `Qogir` + `hicolor` fallback) |
| **Installer** | Calamares 3.3 (firmware-aware BIOS/UEFI partitioning) |
| **Live Session Login** | Username `leos` / Password `live` (auto-login enabled) |
| **License** | MIT (scripts, configs & custom branding assets) |
