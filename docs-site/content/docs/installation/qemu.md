---
title: Testing in QEMU
weight: 1
---

Test L-E-OS on a realistic **1 GB RAM / 4 GB disk** virtual machine before flashing real hardware.

## 1. Create a 4 GB Virtual Disk

```bash
qemu-img create -f qcow2 leos-disk.qcow2 4G
```

## 2. Boot the ISO

{{< tabs >}}
  {{< tab name="BIOS Mode" >}}
```bash
qemu-system-x86_64 -enable-kvm -cpu host -m 1024 -smp 2 \
  -cdrom L-E-OS-1.1-full-amd64.hybrid.iso \
  -drive file=leos-disk.qcow2,format=qcow2 \
  -vga std -boot d
```
  {{< /tab >}}
  {{< tab name="UEFI Mode (OVMF)" >}}
```bash
qemu-system-x86_64 -enable-kvm -cpu host -m 1024 -smp 2 \
  -bios /usr/share/ovmf/OVMF.fd \
  -cdrom L-E-OS-1.1-full-amd64.hybrid.iso \
  -drive file=leos-disk.qcow2,format=qcow2 \
  -vga std -boot d
```
  {{< /tab >}}
{{< /tabs >}}

## 3. Boot from Installed Disk (After Calamares Finishes)

Drop `-cdrom ... -boot d` to verify the installed system boots cleanly:

```bash
qemu-system-x86_64 -enable-kvm -cpu host -m 1024 -smp 2 \
  -drive file=leos-disk.qcow2,format=qcow2 \
  -vga std
```
