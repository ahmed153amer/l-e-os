---
title: Desktop & Theme
weight: 4
---

L-E-OS pairs **LXQt (Qt6)** with the **`KDE-Plasma`** theme, a custom flat dark Openbox titlebar theme, **Qogir-Dark** icons, stock **LightDM** with a custom backdrop, and a minimal **Plymouth** boot splash.

## Visual Palette

| Role | Name | Hex |
| :--- | :--- | :--- |
| Primary Background | Deep Navy | `#0e1726` |
| Plymouth Matte BG | Plymouth BG | `#0c121c` |
| Elevated Panel | Slate Dark | `#162338` |
| Track / Divider | Track Slate | `#223044` |
| Primary Accent | Plasma Cyan | `#3daee9` |
| Started / OK State | Started Mint | `#75d9a8` |
| Foreground Text | Ice White | `#eff0f1` |
| Muted Text | Muted Slate | `#94a9c2` |

## LXQt Panel (Taskbar)

Configured in `/etc/xdg/lxqt/panel.conf` (and copied to `/etc/skel/.config/lxqt/panel.conf`):

- **Height:** `38 px`, `iconSize=22`, `opacity=95` — styled natively by the `KDE-Plasma` theme (no hardcoded pure-black override).
- **Layout:** `mainmenu` (L-E-OS logo) → `quicklaunch` (`pcmanfm-qt`, `qterminal`, `firefox-esr`, `chromium` on `full`) → `taskbar` (`buttonWidth=180`) → expanding `spacer` → `statusnotifier` → `tray` → `volume` → `clock` (`HH:mm`) → `showdesktop`.

## Openbox Window Decorations

The custom **`L-E-OS-Plasma`** Openbox theme (`/usr/share/themes/L-E-OS-Plasma/openbox-3/themerc`) replaces Openbox's default silver gradient titlebars with flat Deep Navy headers (`#162338`) and crisp Plasma Cyan (`#3daee9`) active borders while preserving all stock LXQt keybindings.

## Qogir-Dark Icon Theme

Because Debian 13 does not ship `qogir-icon-theme` in `main`, hook `0110-install-qogir-icons.hook.chroot` installs upstream **`vinceliuice/Qogir-icon-theme`**:

- Installs **both** `-c standard` (`Qogir`) and `-c dark` (`Qogir-Dark`) because `Qogir-Dark` symlinks into `../Qogir/`.
- `0120-remove-debian-defaults.hook.chroot` strips other icon themes while keeping `Qogir`, `Qogir-Dark`, and `hicolor` (plus minimal `Adwaita/symbolic` unless `--remove-adwaita` is passed).
- Configured in `lxqt.conf`, `session.conf`, `pcmanfm-qt/lxqt/settings.conf`, and `gtk-3.0/settings.ini`.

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
