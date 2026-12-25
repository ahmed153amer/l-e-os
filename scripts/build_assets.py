#!/usr/bin/env python3
"""
L-E-OS Branding & Asset Pipeline
Builds all optimized OS branding assets from 4 dedicated master images:
  - assets/master/wallpaper-master.png   -> Desktop wallpapers (1920x1080, 1366x768, 1024x768)
  - assets/master/logo-master.png        -> Transparent L-E-OS logo, hicolor icon scale, wordmark, panel icon
  - assets/master/boot-bg-master.png     -> ISOLINUX (640x480) & GRUB2 (1024x768) boot selection backgrounds
  - assets/master/lightdm-bg-master.png  -> LightDM GTK Greeter login backgrounds (1920x1080, 1366x768)
  - Minimalist Plymouth theme assets     -> Solid matte navy + crisp logo + hairline spinner & progress bar

Outputs directly into both assets/generated/ and the Debian 13 (trixie) live-build tree (config/).
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
MASTER_WALL = ROOT / "assets" / "master" / "wallpaper-master.png"
MASTER_LOGO = ROOT / "assets" / "master" / "logo-master.png"
MASTER_BOOT = ROOT / "assets" / "master" / "boot-bg-master.png"
MASTER_LDM = ROOT / "assets" / "master" / "lightdm-bg-master.png"
OUT_GEN = ROOT / "assets" / "generated"

# live-build destination paths
CHROOT = ROOT / "config" / "includes.chroot"
BOOT_ISO = ROOT / "config" / "bootloaders" / "isolinux"
BOOT_GRUB = ROOT / "config" / "bootloaders" / "grub-pc"
BOOT_SYSLINUX = ROOT / "config" / "bootloaders" / "syslinux_common"

# L-E-OS / KDE-Plasma Breeze Palette
PALETTE = {
    "deep_navy": (14, 23, 38),       # #0e1726
    "plymouth_bg": (12, 18, 28),     # #0c121c (matte clean dark)
    "slate_dark": (22, 35, 56),      # #162338
    "plasma_cyan": (61, 174, 233),   # #3daee9
    "plasma_blue": (29, 153, 243),   # #1d99f3
    "ice_white": (239, 240, 241),    # #eff0f1
    "muted_slate": (148, 169, 194),  # #94a9c2
    "track_slate": (34, 48, 68),     # #223044
}

FONT_PATHS = {
    "display": "/usr/share/fonts/opentype/urw-base35/URWGothic-Demi.otf",
    "bold": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "regular": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "mono": "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
}


def load_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_PATHS.get(kind, FONT_PATHS["regular"])
    if Path(path).exists():
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def extract_transparent_logo(src: Path) -> Image.Image:
    """Remove solid dark navy background cleanly while keeping crisp anti-aliased edges."""
    im = Image.open(src).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    rgb = arr[..., :3]

    corners = np.array([
        rgb[10, 10],
        rgb[10, -10],
        rgb[-10, 10],
        rgb[-10, -10],
    ])
    bg = corners.mean(axis=0)
    dist = np.linalg.norm(rgb - bg, axis=-1)

    lo, hi = 18.0, 58.0
    alpha = np.clip((dist - lo) / (hi - lo), 0.0, 1.0)

    out_rgb = rgb.copy()
    mask = (alpha > 0.02) & (alpha < 0.98)
    for c in range(3):
        out_rgb[..., c] = np.where(
            mask,
            np.clip((rgb[..., c] - (1.0 - alpha) * bg[c]) / np.maximum(alpha, 0.05), 0, 255),
            rgb[..., c],
        )

    out = np.dstack([out_rgb.astype(np.uint8), (alpha * 255.0).astype(np.uint8)])
    rgba = Image.fromarray(out, mode="RGBA")

    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)
    w, h = rgba.size
    side = int(max(w, h) * 1.12)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(rgba, ((side - w) // 2, (side - h) // 2), rgba)
    return canvas


def center_crop_resize(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    src_w, src_h = im.size
    src_ratio = src_w / src_h
    tgt_ratio = target_w / target_h
    if src_ratio > tgt_ratio:
        new_w = int(src_h * tgt_ratio)
        left = (src_w - new_w) // 2
        cropped = im.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / tgt_ratio)
        top = (src_h - new_h) // 2
        cropped = im.crop((0, top, src_w, top + new_h))
    return cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)


def apply_dark_overlay(im: Image.Image, opacity: float = 0.35) -> Image.Image:
    overlay = Image.new("RGBA", im.size, (*PALETTE["deep_navy"], int(opacity * 255)))
    return Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")


def build_wordmark(logo_rgba: Image.Image, width: int = 920, height: int = 240) -> Image.Image:
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    emblem_sz = 188
    emblem = logo_rgba.resize((emblem_sz, emblem_sz), Image.Resampling.LANCZOS)
    canvas.paste(emblem, (24, (height - emblem_sz) // 2), emblem)

    tx = 24 + emblem_sz + 32
    f_title = load_font("display", 104)
    f_sub = load_font("regular", 28)
    f_tag = load_font("mono", 19)

    draw.text((tx, 32), "L-E-OS", font=f_title, fill=PALETTE["ice_white"] + (255,))
    draw.rectangle([tx, 146, tx + 380, 150], fill=PALETTE["plasma_cyan"] + (255,))
    draw.text((tx, 162), "Low-End Operating System", font=f_sub, fill=PALETTE["plasma_cyan"] + (255,))
    draw.text((tx, 198), "DEBIAN 13 (TRIXIE)  |  LXQT  |  1GB RAM / 4GB ROM", font=f_tag, fill=PALETTE["muted_slate"] + (235,))
    return canvas


def build_boot_splash(
    boot_bg: Image.Image,
    logo: Image.Image,
    size: tuple[int, int],
    title_y: int,
    footer_lines: list[str],
    menu_bottom_ratio: float = 0.82,
) -> Image.Image:
    """Compose dedicated ISOLINUX/GRUB boot menu splash using boot-bg-master.png."""
    bg = center_crop_resize(boot_bg, size[0], size[1])
    draw = ImageDraw.Draw(bg, "RGBA")
    w, h = size

    # Subtle translucent inner menu frame that leaves generous room for boot entries
    px1, px2 = int(w * 0.13), int(w * 0.87)
    py1, py2 = int(h * 0.33), int(h * menu_bottom_ratio)
    draw.rounded_rectangle(
        [px1, py1, px2, py2],
        radius=10,
        fill=(7, 13, 24, 155),
        outline=(61, 174, 233, 95),
        width=2,
    )

    # Centered L-E-OS emblem + title header above the menu box
    emblem_sz = int(h * 0.165)
    emblem = logo.resize((emblem_sz, emblem_sz), Image.Resampling.LANCZOS)
    f_title = load_font("display", int(h * 0.088))
    f_sub = load_font("regular", int(h * 0.028))

    title_txt = "L-E-OS"
    sub_txt = "Low-End Operating System  •  Debian 13 (trixie)"
    t_bbox = draw.textbbox((0, 0), title_txt, font=f_title)
    s_bbox = draw.textbbox((0, 0), sub_txt, font=f_sub)
    tw = t_bbox[2] - t_bbox[0]
    sw = s_bbox[2] - s_bbox[0]

    total_w = emblem_sz + 18 + max(tw, sw)
    start_x = (w - total_w) // 2
    bg.paste(emblem, (start_x, title_y), emblem)

    tx = start_x + emblem_sz + 18
    draw.text((tx, title_y + 2), title_txt, font=f_title, fill=PALETTE["ice_white"])
    draw.text((tx, title_y + int(h * 0.098)), sub_txt, font=f_sub, fill=PALETTE["plasma_cyan"])

    # Clean, exact footer lines centered neatly between menu frame and bottom edge
    font_sz = max(12, int(h * 0.023))
    f_hint = load_font("mono", font_sz)
    line_h = int(font_sz * 1.45)
    n = len(footer_lines)
    zone_top = py2 + int(h * 0.022)
    zone_bot = h - int(h * 0.045)
    block_h = n * line_h
    start_y = zone_top + max(0, (zone_bot - zone_top - block_h) // 2)

    for idx, line in enumerate(footer_lines):
        lb = draw.textbbox((0, 0), line, font=f_hint)
        lw = lb[2] - lb[0]
        draw.text(((w - lw) // 2, start_y + idx * line_h), line, font=f_hint, fill=PALETTE["muted_slate"])

    return bg.convert("RGB")


def build_lightdm_bg(ldm_master: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Prepare crisp LightDM login backdrop from lightdm-bg-master.png."""
    bg = center_crop_resize(ldm_master, size[0], size[1])
    return apply_dark_overlay(bg, opacity=0.14)


def build_plymouth_assets(logo: Image.Image, out_dir: Path) -> None:
    """Generate minimal Plymouth assets: emblem, wordmark, and indeterminate loading bar."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Restrained crisp L-E-OS emblem (112x112)
    logo.resize((112, 112), Image.Resampling.LANCZOS).save(out_dir / "logo.png", optimize=True)

    # 2. Clean typography wordmark (crisp white 'L-E-OS' only)
    wm = Image.new("RGBA", (280, 44), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    f_wm = load_font("display", 30)
    txt = "L-E-OS"
    tb = wd.textbbox((0, 0), txt, font=f_wm)
    tw = tb[2] - tb[0]
    wd.text(((280 - tw) // 2, 4), txt, font=f_wm, fill=PALETTE["ice_white"] + (255,))
    wm.save(out_dir / "wordmark.png", optimize=True)

    # 3. Indeterminate loading bar track (240x3) & sweeping segment (72x3)
    track = Image.new("RGBA", (240, 3), PALETTE["track_slate"] + (255,))
    track.save(out_dir / "progress_bg.png", optimize=True)

    bar = Image.new("RGBA", (72, 3), PALETTE["plasma_cyan"] + (255,))
    bar.save(out_dir / "progress_bar.png", optimize=True)

    # Remove unused legacy/spinner files from earlier draft
    for old_name in ("background.png", "spinner_ring.png", "spinner_arc.png"):
        old_p = out_dir / old_name
        if old_p.exists():
            old_p.unlink()


def build_brand_sheet(
    wall: Image.Image,
    ldm_bg: Image.Image,
    logo: Image.Image,
    wordmark: Image.Image,
    iso_splash: Image.Image,
    grub_splash: Image.Image,
    out_path: Path,
) -> None:
    """Create a crisp 1600x1120 brand kit overview sheet reflecting final v1.0 assets."""
    W, H = 1600, 1120
    sheet = Image.new("RGB", (W, H), PALETTE["deep_navy"])
    draw = ImageDraw.Draw(sheet)

    draw.rectangle([0, 0, W, 6], fill=PALETTE["plasma_cyan"])
    f_h2 = load_font("bold", 16)
    f_body = load_font("regular", 14)
    f_mono = load_font("mono", 12)

    # Header (keep v1.0)
    wm_small = wordmark.resize((440, int(440 * wordmark.height / wordmark.width)), Image.Resampling.LANCZOS)
    sheet.paste(wm_small, (42, 22), wm_small)
    draw.text((W - 500, 40), "L-E-OS BRAND & ASSET SUITE  v1.0", font=f_h2, fill=PALETTE["plasma_cyan"])
    draw.text((W - 500, 66), "Debian 13 (trixie) amd64 • LXQt KDE-Plasma • Qogir-dark", font=f_body, fill=PALETTE["muted_slate"])
    draw.text((W - 500, 88), "Open-Source • GitHub Actions live-build • 1.31 MB assets", font=f_mono, fill=PALETTE["ice_white"])
    draw.line([42, 152, W - 42, 152], fill=(40, 64, 96), width=2)

    # Top-Left: Desktop Wallpaper
    draw.text((42, 170), "DESKTOP WALLPAPER (1920x1080 / 1366x768 / 1024x768)", font=f_h2, fill=PALETTE["ice_white"])
    wall_prev = center_crop_resize(wall, 720, 405)
    sheet.paste(wall_prev, (42, 198))
    draw.rectangle([42, 198, 762, 603], outline=PALETTE["plasma_cyan"], width=2)

    # Top-Right: Logo + Icon Scale + Color System
    rx = 800
    draw.text((rx, 170), "TRANSPARENT L-E-OS LOGO & HICOLOR ICON SCALE", font=f_h2, fill=PALETTE["ice_white"])
    draw.rounded_rectangle([rx, 198, W - 42, 434], radius=10, fill=(20, 32, 50), outline=(45, 72, 108), width=2)

    cx, cy, csz = rx + 24, 218, 196
    tile = 16
    for y in range(0, csz, tile):
        for x in range(0, csz, tile):
            col = (34, 48, 70) if ((x // tile + y // tile) % 2 == 0) else (24, 36, 54)
            draw.rectangle([cx + x, cy + y, cx + min(x + tile, csz), cy + min(y + tile, csz)], fill=col)
    em_big = logo.resize((csz, csz), Image.Resampling.LANCZOS)
    sheet.paste(em_big, (cx, cy), em_big)

    ix = rx + 246
    draw.text((ix, 224), "HICOLOR + PANEL + PIXMAP SIZES", font=f_body, fill=PALETTE["muted_slate"])
    for s in (96, 64, 48, 32, 24, 16):
        ic = logo.resize((s, s), Image.Resampling.LANCZOS)
        sheet.paste(ic, (ix, 302 - s // 2), ic)
        draw.text((ix + max(0, (s - 18) // 2), 358), f"{s}", font=f_mono, fill=PALETTE["muted_slate"])
        ix += s + 28
    draw.text((rx + 246, 396), "Replaces Debian swirl + .face / .face.icon defaults", font=f_mono, fill=PALETTE["plasma_cyan"])

    # Palette swatches
    draw.text((rx, 456), "COLOR SYSTEM (KDE-PLASMA / BREEZE)", font=f_h2, fill=PALETTE["ice_white"])
    swatches = [
        ("Deep Navy", "#0e1726", PALETTE["deep_navy"]),
        ("Plymouth BG", "#0c121c", PALETTE["plymouth_bg"]),
        ("Plasma Cyan", "#3daee9", PALETTE["plasma_cyan"]),
        ("Status OK", "#75d9a8", (117, 217, 168)),
        ("Ice White", "#eff0f1", PALETTE["ice_white"]),
    ]
    sw_w = 138
    for idx, (name, hx, rgb) in enumerate(swatches):
        sx = rx + idx * (sw_w + 17)
        draw.rounded_rectangle([sx, 484, sx + sw_w, 550], radius=8, fill=rgb, outline=(70, 95, 130), width=1)
        draw.text((sx + 4, 558), name, font=f_body, fill=PALETTE["ice_white"])
        draw.text((sx + 4, 578), hx, font=f_mono, fill=PALETTE["muted_slate"])

    # Row 2: GRUB2, ISOLINUX, LightDM, Plymouth
    r2y = 626
    card_h = 290

    # 1) GRUB2 UEFI Boot Screen (actual rendered footer)
    draw.text((42, r2y), "GRUB2 BOOT (1024x768 UEFI)", font=f_h2, fill=PALETTE["ice_white"])
    g_prev = grub_splash.resize((386, card_h), Image.Resampling.LANCZOS)
    sheet.paste(g_prev, (42, r2y + 28))
    draw.rectangle([42, r2y + 28, 42 + 386, r2y + 28 + card_h], outline=PALETTE["plasma_cyan"], width=2)

    # 2) ISOLINUX BIOS Boot Screen (actual rendered footer)
    ix2 = 448
    draw.text((ix2, r2y), "ISOLINUX BOOT (640x480 BIOS)", font=f_h2, fill=PALETTE["ice_white"])
    i_prev = iso_splash.resize((386, card_h), Image.Resampling.LANCZOS)
    sheet.paste(i_prev, (ix2, r2y + 28))
    draw.rectangle([ix2, r2y + 28, ix2 + 386, r2y + 28 + card_h], outline=PALETTE["plasma_cyan"], width=2)

    # 3) LightDM Login Screen — authentic default LightDM GTK Greeter (Adwaita light) over custom L-E-OS bg
    lx = 854
    lw = 350
    draw.text((lx, r2y), "LIGHTDM DEFAULT + CUSTOM BG", font=f_h2, fill=PALETTE["ice_white"])
    ldm_prev = center_crop_resize(ldm_bg, lw, card_h)
    sheet.paste(ldm_prev, (lx, r2y + 28))

    # Top panel bar (matches stock Debian lightdm-gtk-greeter)
    draw.rectangle([lx, r2y + 28, lx + lw, r2y + 46], fill=(32, 35, 39))
    draw.text((lx + 8, r2y + 30), "l-e-os", font=load_font("regular", 10), fill=(228, 232, 236))
    draw.text((lx + lw - 90, r2y + 30), "en_US   05:34", font=load_font("regular", 10), fill=(228, 232, 236))
    # Crisp vector power icon (no missing Unicode glyph)
    pw_x, pw_y = lx + lw - 16, r2y + 33
    draw.arc([pw_x, pw_y, pw_x + 8, pw_y + 8], start=300, end=240, fill=(228, 232, 236), width=1)
    draw.line([pw_x + 4, pw_y - 1, pw_x + 4, pw_y + 3], fill=(228, 232, 236), width=1)

    # Subtle drop shadow behind the white Adwaita login dialog
    dx1, dy1, dx2, dy2 = lx + 42, r2y + 108, lx + lw - 42, r2y + 236
    draw.rounded_rectangle([dx1 + 2, dy1 + 3, dx2 + 2, dy2 + 3], radius=5, fill=(8, 12, 20))
    # Main crisp Adwaita light card (#f6f5f4 with #cdc7c2 border)
    draw.rounded_rectangle([dx1, dy1, dx2, dy2], radius=4, fill=(246, 245, 244), outline=(205, 199, 194), width=1)

    # Left: generic user silhouette avatar inside soft blue circle (Adwaita/default style)
    av_cx, av_cy, av_r = dx1 + 42, dy1 + 48, 24
    draw.ellipse([av_cx - av_r, av_cy - av_r, av_cx + av_r, av_cy + av_r], fill=(53, 132, 228))
    draw.ellipse([av_cx - 8, av_cy - 12, av_cx + 8, av_cy + 4], fill=(255, 255, 255))
    draw.pieslice([av_cx - 16, av_cy + 3, av_cx + 16, av_cy + 31], start=180, end=360, fill=(255, 255, 255))

    # Right: Username dropdown + Password input (Adwaita blue focus ring)
    fx1, fx2 = dx1 + 80, dx2 - 16
    draw.rounded_rectangle([fx1, dy1 + 20, fx2, dy1 + 45], radius=3, fill=(235, 234, 232), outline=(194, 188, 183), width=1)
    draw.text((fx1 + 8, dy1 + 26), "leos", font=load_font("bold", 11), fill=(46, 52, 54))
    draw.polygon([(fx2 - 14, dy1 + 30), (fx2 - 6, dy1 + 30), (fx2 - 10, dy1 + 36)], fill=(46, 52, 54))

    draw.rounded_rectangle([fx1, dy1 + 54, fx2, dy1 + 79], radius=3, fill=(255, 255, 255), outline=(53, 132, 228), width=2)
    draw.text((fx1 + 8, dy1 + 61), "Enter your password", font=load_font("regular", 10), fill=(154, 153, 150))

    # Bottom separator + Cancel / Log In buttons (stock Debian lightdm-gtk-greeter layout)
    draw.line([dx1 + 1, dy2 - 36, dx2 - 1, dy2 - 36], fill=(224, 221, 218), width=1)
    draw.rounded_rectangle([dx1 + 16, dy2 - 28, dx1 + 78, dy2 - 8], radius=3, fill=(238, 236, 234), outline=(194, 188, 183), width=1)
    draw.text((dx1 + 29, dy2 - 24), "Cancel", font=load_font("regular", 11), fill=(46, 52, 54))
    draw.rounded_rectangle([dx2 - 78, dy2 - 28, dx2 - 16, dy2 - 8], radius=3, fill=(238, 236, 234), outline=(194, 188, 183), width=1)
    draw.text((dx2 - 63, dy2 - 24), "Log In", font=load_font("regular", 11), fill=(46, 52, 54))

    draw.rectangle([lx, r2y + 28, lx + lw, r2y + 28 + card_h], outline=PALETTE["plasma_cyan"], width=2)

    # 4) Plymouth Boot Animation Snapshot (real matte #0c121c + indeterminate bar + service status)
    px = 1224
    pw = W - 42 - px
    draw.text((px, r2y), "PLYMOUTH BOOT (12.3 KB)", font=f_h2, fill=PALETTE["ice_white"])
    ply_card = Image.new("RGB", (pw, card_h), PALETTE["plymouth_bg"])
    pd = ImageDraw.Draw(ply_card)
    em_p = logo.resize((72, 72), Image.Resampling.LANCZOS)
    ply_card.paste(em_p, ((pw - 72) // 2, 54), em_p)
    f_pw = load_font("display", 22)
    pt = "L-E-OS"
    ptw = pd.textbbox((0, 0), pt, font=f_pw)[2]
    pd.text(((pw - ptw) // 2, 138), pt, font=f_pw, fill=PALETTE["ice_white"])
    tx1, tx2, ty = (pw - 200) // 2, (pw + 200) // 2, 188
    pd.rectangle([tx1, ty, tx2, ty + 3], fill=PALETTE["track_slate"])
    pd.rectangle([tx1 + 58, ty, tx1 + 122, ty + 3], fill=PALETTE["plasma_cyan"])
    st = "Starting NetworkManager..."
    stw = pd.textbbox((0, 0), st, font=f_mono)[2]
    pd.text(((pw - stw) // 2, 206), st, font=f_mono, fill=PALETTE["muted_slate"])
    st2 = "zramswap Started."
    st2w = pd.textbbox((0, 0), st2, font=f_mono)[2]
    pd.text(((pw - st2w) // 2, 232), st2, font=f_mono, fill=(117, 217, 168))
    sheet.paste(ply_card, (px, r2y + 28))
    draw.rectangle([px, r2y + 28, px + pw, r2y + 28 + card_h], outline=PALETTE["plasma_cyan"], width=2)

    # Bottom status strip: Debranding + Hardware + Open-Source CI summary
    by = r2y + 28 + card_h + 22
    draw.rounded_rectangle([42, by, W - 42, H - 24], radius=10, fill=(18, 30, 48), outline=(45, 72, 108), width=2)
    cols = [
        ("BRANDING & PLYMOUTH", PALETTE["plasma_cyan"], [
            "• GRUB2 UEFI & ISOLINUX BIOS splashes",
            "• Dedicated LightDM login backdrop",
            "• Indeterminate Plymouth bar (no 1-100%)",
            "• Live Starting.../Started. status parser",
        ]),
        ("DEBRANDING & ICONS", (117, 217, 168), [
            "• Debian wallpapers & swirl logos removed",
            "• LightDM Debian bg & .face/.face.icon gone",
            "• Qogir-dark installed from upstream GitHub",
            "• Non-Qogir icons stripped (hicolor kept*)",
        ]),
        ("TARGET & OPEN-SOURCE CI", PALETTE["ice_white"], [
            "• Debian 13 (trixie) amd64 • 1GB RAM / 4GB ROM",
            "• Profiles: full (FF+Chromium) / lean (FF only)",
            "• zRAM zstd 125% + journald/dpkg/APT caps",
            "• GitHub Actions live-build • Open-Source MIT",
        ]),
    ]
    col_w = (W - 84 - 48) // 3
    for i, (heading, col, lines) in enumerate(cols):
        cx0 = 66 + i * (col_w + 24)
        draw.text((cx0, by + 16), heading, font=load_font("bold", 14), fill=col)
        for j, line in enumerate(lines):
            draw.text((cx0, by + 42 + j * 22), line, font=f_mono, fill=PALETTE["ice_white"] if i == 0 else PALETTE["muted_slate"])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, optimize=True)


def main() -> None:
    OUT_GEN.mkdir(parents=True, exist_ok=True)
    wall = Image.open(MASTER_WALL).convert("RGB")
    boot_bg = Image.open(MASTER_BOOT).convert("RGB")
    ldm_master = Image.open(MASTER_LDM).convert("RGB")
    logo = extract_transparent_logo(MASTER_LOGO)

    # 1. Master transparent logo + wordmark
    logo.save(OUT_GEN / "l-e-os-logo-master-transparent.png", optimize=True)
    wordmark = build_wordmark(logo)
    wordmark.save(OUT_GEN / "l-e-os-wordmark.png", optimize=True)

    # 2. Desktop wallpapers (progressive JPEG for minimal 4GB ROM footprint)
    wall_dir = CHROOT / "usr/share/backgrounds/l-e-os"
    wall_dir.mkdir(parents=True, exist_ok=True)
    for w, h, name in [
        (1920, 1080, "leos-plasma.jpg"),
        (1366, 768, "leos-plasma-1366x768.jpg"),
        (1024, 768, "leos-plasma-1024x768.jpg"),
    ]:
        out = center_crop_resize(wall, w, h)
        out.save(wall_dir / name, "JPEG", quality=86, optimize=True, progressive=True)
        out.save(OUT_GEN / name, "JPEG", quality=86, optimize=True, progressive=True)

    # 3. Dedicated LightDM login backgrounds
    ldm_1080 = build_lightdm_bg(ldm_master, (1920, 1080))
    ldm_768 = build_lightdm_bg(ldm_master, (1366, 768))
    ldm_1080.save(wall_dir / "lightdm-bg.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    ldm_768.save(wall_dir / "lightdm-bg-1366x768.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    ldm_1080.save(OUT_GEN / "lightdm-bg.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    ldm_768.save(OUT_GEN / "lightdm-bg-1366x768.jpg", "JPEG", quality=84, optimize=True, progressive=True)

    # 4. Freedesktop hicolor icon scale + pixmaps
    pix_dir = CHROOT / "usr/share/pixmaps"
    pix_dir.mkdir(parents=True, exist_ok=True)
    for sz in (512, 256, 128, 64, 48, 32, 24, 22, 16):
        ic = logo.resize((sz, sz), Image.Resampling.LANCZOS)
        hdir = CHROOT / f"usr/share/icons/hicolor/{sz}x{sz}/apps"
        hdir.mkdir(parents=True, exist_ok=True)
        ic.save(hdir / "l-e-os-logo.png", optimize=True)
        ic.save(hdir / "distributor-logo.png", optimize=True)
        if sz in (256, 128, 64, 48):
            ic.save(OUT_GEN / f"l-e-os-logo-{sz}.png", optimize=True)
    logo.resize((128, 128), Image.Resampling.LANCZOS).save(pix_dir / "l-e-os-logo.png", optimize=True)
    logo.resize((128, 128), Image.Resampling.LANCZOS).save(pix_dir / "l-e-os-avatar.png", optimize=True)
    logo.resize((64, 64), Image.Resampling.LANCZOS).save(pix_dir / "l-e-os-menu.png", optimize=True)
    wordmark.save(pix_dir / "l-e-os-wordmark.png", optimize=True)

    # 5. Dedicated ISOLINUX (BIOS 640x480) & GRUB2 (UEFI 1024x768) boot splashes
    BOOT_ISO.mkdir(parents=True, exist_ok=True)
    BOOT_GRUB.mkdir(parents=True, exist_ok=True)
    BOOT_SYSLINUX.mkdir(parents=True, exist_ok=True)

    iso_splash = build_boot_splash(
        boot_bg,
        logo,
        (640, 480),
        title_y=40,
        footer_lines=["Please use UEFI for Best Experience."],
        menu_bottom_ratio=0.82,
    )
    iso_splash.save(BOOT_ISO / "splash.png", optimize=True)
    iso_splash.save(BOOT_SYSLINUX / "splash.png", optimize=True)
    iso_splash.save(OUT_GEN / "isolinux-splash.png", optimize=True)

    grub_splash = build_boot_splash(
        boot_bg,
        logo,
        (1024, 768),
        title_y=64,
        footer_lines=[
            "Use ↑ or ↓ to select, Enter or → to boot",
            "'c' to enter GRUB commandline.",
        ],
        menu_bottom_ratio=0.80,
    )
    grub_splash.save(BOOT_GRUB / "splash.png", optimize=True)
    grub_splash.save(OUT_GEN / "grub-splash.png", optimize=True)

    grub_sys_dir = CHROOT / "usr/share/images/l-e-os"
    grub_sys_dir.mkdir(parents=True, exist_ok=True)
    grub_splash.save(grub_sys_dir / "grub-bg.png", optimize=True)

    # 6. Minimalist Plymouth boot animation assets
    ply_dir = CHROOT / "usr/share/plymouth/themes/l-e-os"
    build_plymouth_assets(logo, ply_dir)

    # 7. Brand & Asset overview sheet (v1.0)
    build_brand_sheet(wall, ldm_1080, logo, wordmark, iso_splash, grub_splash, ROOT / "assets" / "brand-sheet.png")

    # Size report
    ply_bytes = sum(p.stat().st_size for p in ply_dir.glob("*.png"))
    chroot_imgs = [p for p in CHROOT.rglob("*") if p.is_file() and p.suffix.lower() in (".png", ".jpg")]
    total_bytes = sum(p.stat().st_size for p in chroot_imgs)
    total_boot = sum(p.stat().st_size for p in (ROOT / "config/bootloaders").rglob("*.png"))
    print("L-E-OS assets generated successfully!")
    print(f"  Chroot image files        : {len(chroot_imgs)} files")
    print(f"  Plymouth PNG assets total : {ply_bytes / 1024:.1f} KB")
    print(f"  Chroot image assets total : {total_bytes / 1024:.1f} KB ({total_bytes / (1024*1024):.2f} MB)")
    print(f"  Bootloader splashes total : {total_boot / 1024:.1f} KB")
    print(f"  Brand overview sheet      : {ROOT / 'assets' / 'brand-sheet.png'}")


if __name__ == "__main__":
    main()
