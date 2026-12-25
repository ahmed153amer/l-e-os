#!/usr/bin/env python3
"""
Renders an accurate animated GIF preview + 4-stage contact strip directly from
the real Plymouth PNG assets inside config/includes.chroot/usr/share/plymouth/themes/l-e-os/.
Faithfully simulates l-e-os.script:
  - Indeterminate sweeping loading bar (NO 1-100% percentage)
  - Real service lifecycle messages: "Starting <service>..." -> "<service> Started."
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PLY_DIR = ROOT / "config/includes.chroot/usr/share/plymouth/themes/l-e-os"
OUT_GIF = ROOT / "assets/plymouth-preview.gif"
OUT_STRIP = ROOT / "assets/plymouth-preview-strip.png"

BG = (12, 18, 28)  # #0c121c exact match to Window.SetBackgroundTopColor
COLOR_STARTING = (148, 169, 194)  # #94a9c2
COLOR_STARTED = (117, 217, 168)   # #75d9a8 (matches 0.46, 0.85, 0.66)

W, H = 800, 480
CX, CY = W // 2, H // 2

FONT_MONO = "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf"


def paste_opacity(base: Image.Image, overlay: Image.Image, x: int, y: int, opacity: float) -> None:
    if opacity <= 0.0:
        return
    if opacity < 0.999:
        ov = overlay.copy()
        alpha = ov.getchannel("A").point(lambda a: int(a * opacity))
        ov.putalpha(alpha)
        base.paste(ov, (int(x), int(y)), ov)
    else:
        base.paste(overlay, (int(x), int(y)), overlay)


def main() -> None:
    logo = Image.open(PLY_DIR / "logo.png").convert("RGBA")
    wm = Image.open(PLY_DIR / "wordmark.png").convert("RGBA")
    track = Image.open(PLY_DIR / "progress_bg.png").convert("RGBA")
    bar = Image.open(PLY_DIR / "progress_bar.png").convert("RGBA")

    f_msg = ImageFont.truetype(FONT_MONO, 13)
    f_lbl = ImageFont.truetype(FONT_MONO, 12)

    logo_y = CY - logo.height - 10
    wm_y = CY + 8
    track_w, track_h = track.size
    track_x = CX - track_w // 2
    track_y = wm_y + wm.height + 34
    bar_seg_w = bar.width  # 72px sweeping segment

    # Faithful simulation of real Plymouth/systemd service lifecycle events
    events = [
        (0,  10, "Starting systemd-udevd...",   COLOR_STARTING),
        (10, 18, "systemd-udevd Started.",      COLOR_STARTED),
        (18, 30, "Starting zramswap...",        COLOR_STARTING),
        (30, 38, "zramswap Started.",           COLOR_STARTED),
        (38, 52, "Starting NetworkManager...",  COLOR_STARTING),
        (52, 60, "NetworkManager Started.",     COLOR_STARTED),
        (60, 72, "Starting lightdm...",         COLOR_STARTING),
        (72, 84, "lightdm Started.",            COLOR_STARTED),
    ]

    def event_at(frame_i: int):
        for s, e, txt, col in events:
            if s <= frame_i < e:
                return txt, col
        return "", COLOR_STARTING

    total_frames = 84  # ~4.2s smooth loop at 20 fps
    frames: list[Image.Image] = []
    strip_picks: list[tuple[str, Image.Image]] = []
    phase = 0.0

    for i in range(total_frames):
        fade = min(1.0, i / 8.0)

        # Indeterminate clipped sweep (matches refresh_callback in l-e-os.script)
        phase += 0.028
        if phase >= 1.0:
            phase -= 1.0
        eased = phase * phase * (3.0 - 2.0 * phase)
        seg_left = -bar_seg_w + eased * (track_w + bar_seg_w)
        seg_right = seg_left + bar_seg_w
        vis_left = max(0.0, min(float(track_w), seg_left))
        vis_right = max(0.0, min(float(track_w), seg_right))
        vis_w = int(vis_right - vis_left)

        canvas = Image.new("RGBA", (W, H), BG + (255,))
        paste_opacity(canvas, logo, CX - logo.width // 2, logo_y, fade)
        paste_opacity(canvas, wm, CX - wm.width // 2, wm_y, fade)
        paste_opacity(canvas, track, track_x, track_y, fade)

        if vis_w >= 1:
            seg = bar.resize((vis_w, track_h), Image.Resampling.NEAREST)
            paste_opacity(canvas, seg, track_x + int(vis_left), track_y, fade)

        msg, col = event_at(i)
        if msg:
            d = ImageDraw.Draw(canvas)
            mb = d.textbbox((0, 0), msg, font=f_msg)
            mw = mb[2] - mb[0]
            d.text((CX - mw // 2, track_y + 22), msg, font=f_msg, fill=col + (int(fade * 255),))

        rgb = canvas.convert("RGB")
        frames.append(rgb)

        if i in (22, 33, 44, 55):
            strip_picks.append((msg, rgb.copy()))

    frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=50,
        loop=0,
        optimize=True,
    )

    cw, ch = 560, 336
    pad = 20
    strip = Image.new("RGB", (cw * 2 + pad * 3, ch * 2 + pad * 3 + 44), (8, 12, 19))
    sd = ImageDraw.Draw(strip)
    sd.text(
        (pad, 14),
        "L-E-OS Plymouth Boot — Live Service Status + Indeterminate Bar (exact shipped PNGs)",
        font=f_lbl,
        fill=(61, 174, 233),
    )
    for idx, (lbl, im) in enumerate(strip_picks):
        col = idx % 2
        row = idx // 2
        x = pad + col * (cw + pad)
        y = 44 + pad + row * (ch + pad)
        thumb = im.resize((cw, ch), Image.Resampling.LANCZOS)
        strip.paste(thumb, (x, y))
        sd.rectangle([x, y, x + cw, y + ch], outline=(34, 48, 68), width=1)
        sd.text((x + 10, y + 10), f"Event: {lbl}", font=f_lbl, fill=(148, 169, 194))
    strip.save(OUT_STRIP, optimize=True)

    print(f"Plymouth GIF preview : {OUT_GIF} ({OUT_GIF.stat().st_size / 1024:.1f} KB, {len(frames)} frames)")
    print(f"Plymouth frame strip : {OUT_STRIP} ({OUT_STRIP.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
