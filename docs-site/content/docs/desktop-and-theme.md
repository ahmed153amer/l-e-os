---
title: Desktop & Theme
weight: 4
---

L-E-OS v1.2 pairs **LXQt (Qt6)** with the official **`Arch-Colors`** theme from LXQt's themes list, upstream **default panel & Fancy Menu** configuration, a matching flat dark Openbox titlebar theme, offline-bundled **Qogir-Dark** icons, stock **LightDM** with a custom backdrop, and a minimal **Plymouth** boot splash.

## Visual Palette (LXQt Arch-Colors)

| Role | Name | Hex |
| :--- | :--- | :--- |
| Panel / Menu Background | Arch Panel | `#041b27` |
| Elevated Surface | Arch Surface | `#162635` |
| Menu Header / Divider | Arch Menu | `#003d5b` |
| Primary Accent | Arch Blue | `#1899da` |
| Plymouth Matte BG | Plymouth BG | `#0c121c` |
| Started / OK State | Started Mint | `#75d9a8` |
| Foreground Text | Arch Text | `#d7e3e6` |

Applied in `/etc/xdg/lxqt/lxqt.conf` (`theme=Arch-Colors`, `[Palette]` matching `/usr/share/lxqt/palettes/Arch-Colors`) with `QT_QPA_PLATFORMTHEME=lxqt` so Qt6 applications inherit both the palette and `Qogir-Dark` icons.

## LXQt Panel (Taskbar) & Start Menu

`/etc/xdg/lxqt/panel.conf` uses Debian 13's **unmodified upstream `lxqt-panel` default layout** — no classic cascading `mainmenu`, no custom taskbar overrides:

```
plugins=fancymenu,desktopswitch,quicklaunch,taskbar,statusnotifier,tray,mount,volume,worldclock,showdesktop
position=Bottom
```

- **Start menu:** `fancymenu` (LXQt's modern searchable Fancy Menu, with `filterClear=true`, `autoSel=true`).
- **Taskbar:** default `buttonWidth=220`, `closeOnMiddleClick=true`, `groupingEnabled=false`.
- **Quicklaunch:** `pcmanfm-qt`, `qterminal`, `firefox-esr`, and `chromium` on `full` (lean profile removes the Chromium slot in hook `0100`).
- Copied to `/etc/skel/.config/lxqt/panel.conf` so the live user and newly created users get the identical default panel.

## Openbox Window Decorations

The custom **`L-E-OS-Arch`** Openbox theme (`/usr/share/themes/L-E-OS-Arch/openbox-3/themerc`) matches the Arch-Colors palette (`#162635` active titlebar, `#1899da` active border) while preserving all stock LXQt keybindings.

## Qogir-Dark Icon Theme (Bundled Offline)

Debian 13 does not ship `qogir-icon-theme` in `main`. In v1.1, hook `0110` cloned upstream at build time, which could fail inside GitHub Actions' chroot and leave icons unloaded. **v1.2 fixes this permanently:**

- `config/includes.chroot/usr/share/l-e-os/qogir-themes.tar.xz` (3.5 MB) contains the complete **`Qogir` + `Qogir-Dark`** (capital `D`) trees generated from `vinceliuice/Qogir-icon-theme` by `scripts/build_qogir_bundle.py`.
- Hook `0110-install-qogir-icons.hook.chroot` extracts the bundle offline, verifies both `index.theme` files and sample icons, checks for dangling symlinks, and refreshes `GtkIconTheme` caches. No network required.
- `0120-remove-debian-defaults.hook.chroot` strips other icon themes while keeping `Qogir`, `Qogir-Dark`, and `hicolor` (plus minimal `Adwaita/symbolic` unless `--remove-adwaita` is passed).
- `Qogir-Dark` is configured in `lxqt.conf`, `/etc/gtk-3.0/settings.ini`, `/etc/skel/.config/gtk-3.0/settings.ini`, `pcmanfm-qt/lxqt/settings.conf`, and copied to `/etc/skel/.config/lxqt/`.

## LightDM Login Screen

Uses LightDM GTK Greeter's **default UI/layout** with only the custom L-E-OS backdrop:

```ini
[greeter]
background = /usr/share/backgrounds/l-e-os/lightdm-bg.jpg
user-background = false
```

## Plymouth Boot Animation

{{< img src="images/plymouth-preview.gif" alt="Plymouth boot preview" >}}

- Total PNG payload: **12.3 KB**.
- Displays real systemd/kernel status messages (`Starting <service>...` and `<service> Started.`) rather than hardcoded fake text.
- Uses an **indeterminate sliding progress bar** instead of a fake 1–100% meter.

## Bootloader Splashes

{{< img src="images/grub-splash.png" alt="GRUB2 UEFI Boot Menu (1024×768)" >}}

{{< img src="images/isolinux-splash.png" alt="ISOLINUX BIOS Boot Menu (640×480)" >}}
