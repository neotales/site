#!/usr/bin/env python3
"""Prepare crisp, transparent, forest-green and forged-gold Neotales brand assets.

Reads canonical raster assets from public/brand/ (`logo.png` and
`wordmark-256.png`), seals small gaps in the crest silhouette via
morphological closing before flood-filling the exterior pure-black
background (zero blur, crisp 1px edge alpha), generates an alpha-cutout
of the original purple mark, and produces rich forest green +
forged gold variants across PNG and WebP sizes.
"""

from __future__ import annotations

import colorsys
import math
import subprocess
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BRAND_DIR = ROOT / "public" / "brand"
MAGICK = Path("/usr/bin/magick")


def clamp01(v: float) -> float:
    return max(0.0, min(1.0, v))


def remove_black_silhouette(img: Image.Image, *, close_size: int = 9) -> Image.Image:
    """Cut out exterior pure-black background while keeping dark crest interiors intact."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    px = rgb.load()

    # Build binary mask of visible artwork pixels
    fg_mask = Image.new("L", (w, h), 0)
    fpx = fg_mask.load()
    for y in range(h):
        for x in range(w):
            if max(px[x, y]) > 14:
                fpx[x, y] = 255

    # Close small gaps in the outer shield frame / cliff / filigree via dilate -> flood-fill -> erode
    dilated = fg_mask.filter(ImageFilter.MaxFilter(close_size))
    dpx = dilated.load()

    ext = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if dpx[x, y] == 0 and not ext[y][x]:
                ext[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if dpx[x, y] == 0 and not ext[y][x]:
                ext[y][x] = True
                q.append((x, y))

    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not ext[ny][nx] and dpx[nx, ny] == 0:
                ext[ny][nx] = True
                q.append((nx, ny))

    # Interior mask (1 inside closed silhouette, 0 outside)
    closed_img = Image.new("L", (w, h), 255)
    cpx = closed_img.load()
    for y in range(h):
        for x in range(w):
            if ext[y][x]:
                cpx[x, y] = 0

    # Erode slightly less than dilation so a crisp 1px dark rim frames the emblem cleanly
    eroded = closed_img.filter(ImageFilter.MinFilter(max(3, close_size - 2)))
    epx = eroded.load()

    # Final foreground mask is union of actual artwork pixels and eroded interior
    solid = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if fpx[x, y] > 0 or epx[x, y] > 0:
                solid[y][x] = True

    # Flood-fill exterior again on `solid` so any concave outer pockets between letters trim tightly
    bg = [[False] * w for _ in range(h)]
    q.clear()
    for x in range(w):
        for y in (0, h - 1):
            if not solid[y][x] and not bg[y][x]:
                bg[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not solid[y][x] and not bg[y][x]:
                bg[y][x] = True
                q.append((x, y))

    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny][nx] and not solid[ny][nx]:
                bg[ny][nx] = True
                q.append((nx, ny))

    out = Image.new("RGBA", (w, h))
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                opx[x, y] = (0, 0, 0, 0)
                continue

            r, g, b = px[x, y]
            touches_bg = False
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                    touches_bg = True
                    break

            m = max(r, g, b)
            if touches_bg and m < 34:
                alpha_f = clamp01((m - 4) / 30.0)
                if alpha_f <= 0.03:
                    opx[x, y] = (0, 0, 0, 0)
                else:
                    ur = min(255, int(round(r / alpha_f)))
                    ug = min(255, int(round(g / alpha_f)))
                    ub = min(255, int(round(b / alpha_f)))
                    opx[x, y] = (ur, ug, ub, int(round(alpha_f * 255)))
            else:
                opx[x, y] = (r, g, b, 255)

    return out


def remove_wordmark_black(img: Image.Image) -> Image.Image:
    """Remove pure-black background and enclosed letter counters from wordmark."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    px = rgb.load()

    bg = [[max(px[x, y]) <= 12 for x in range(w)] for y in range(h)]
    out = Image.new("RGBA", (w, h))
    opx = out.load()

    for y in range(h):
        for x in range(w):
            if bg[y][x]:
                opx[x, y] = (0, 0, 0, 0)
                continue
            r, g, b = px[x, y]
            touches_bg = False
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and bg[ny][nx]:
                    touches_bg = True
                    break
            m = max(r, g, b)
            if touches_bg and m < 34:
                alpha_f = clamp01((m - 4) / 30.0)
                if alpha_f <= 0.03:
                    opx[x, y] = (0, 0, 0, 0)
                else:
                    opx[x, y] = (
                        min(255, int(round(r / alpha_f))),
                        min(255, int(round(g / alpha_f))),
                        min(255, int(round(b / alpha_f))),
                        int(round(alpha_f * 255)),
                    )
            else:
                opx[x, y] = (r, g, b, 255)
    return out


def re_tone_crest(
    img: Image.Image,
    *,
    hue_start: float,
    hue_span: float,
    sat_cap: float = 0.80,
    sat_scale: float = 0.88,
    val_boost: float = 0.06,
    gold_hue: float = 41.5,
    has_crest_accents: bool,
) -> Image.Image:
    """Shift purple/violet hues to a target primary hue ramp plus forged gold accents."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    out = Image.new("RGBA", (w, h))
    opx = out.load()

    cos_t = math.cos(math.radians(-14.0))
    sin_t = math.sin(math.radians(-14.0))

    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                opx[x, y] = (0, 0, 0, 0)
                continue

            hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            deg = hh * 360.0

            # Leave neutral metallic silver / charcoal untouched
            if ss < 0.13:
                opx[x, y] = (r, g, b, a)
                continue

            if 205.0 <= deg <= 320.0:
                if deg < 220.0:
                    w_hue = (deg - 205.0) / 15.0
                elif deg > 305.0:
                    w_hue = (320.0 - deg) / 15.0
                else:
                    w_hue = 1.0

                gold_blend = 0.0
                if has_crest_accents:
                    # 1. Bottom keystone diamond
                    if 120 <= x <= 136 and 167 <= y <= 185:
                        gold_blend = 1.0
                    else:
                        # 2. Circular ringed moon & central spire beacon (smooth radial falloff)
                        dx = x - 128.0
                        dy = y - 78.0
                        dist_moon = math.hypot(dx, dy)
                        moon_w = clamp01((26.0 - dist_moon) / 9.0) * clamp01((vv - 0.30) / 0.36)

                        # Rotated elliptical ring arc
                        rx = dx * cos_t - dy * sin_t
                        ry = dx * sin_t + dy * cos_t
                        ring_r = math.hypot(rx / 35.0, ry / 10.5)
                        ring_w = clamp01(1.0 - abs(ring_r - 0.92) / 0.25) * clamp01((vv - 0.45) / 0.30)

                        # Spire beacon window
                        spire_w = 0.0
                        if 122 <= x <= 134 and 74 <= y <= 116 and vv >= 0.42:
                            spire_w = clamp01((vv - 0.42) / 0.35) * 0.92

                        gold_blend = max(moon_w, ring_w, spire_w)

                norm = clamp01((deg - 230.0) / 60.0)
                target_h = (hue_start + norm * hue_span) / 360.0
                target_s = clamp01(min(sat_cap, ss * sat_scale))
                target_v = clamp01(vv * 0.96 + (val_boost if 0.15 <= vv <= 0.65 else 0.0))
                fr, fg, fb = colorsys.hsv_to_rgb(target_h, target_s, target_v)

                if gold_blend > 0.02:
                    gh = gold_hue / 360.0
                    gs = clamp01(min(0.76, ss * 0.84))
                    gv = clamp01(vv * 0.98 + 0.06)
                    gr, gg, gb = colorsys.hsv_to_rgb(gh, gs, gv)
                    tr = fr * (1.0 - gold_blend) + gr * gold_blend
                    tg = fg * (1.0 - gold_blend) + gg * gold_blend
                    tb = fb * (1.0 - gold_blend) + gb * gold_blend
                else:
                    tr, tg, tb = fr, fg, fb

                nr = int(round(r * (1.0 - w_hue) + tr * 255.0 * w_hue))
                ng = int(round(g * (1.0 - w_hue) + tg * 255.0 * w_hue))
                nb = int(round(b * (1.0 - w_hue) + tb * 255.0 * w_hue))
                opx[x, y] = (nr, ng, nb, a)
            else:
                opx[x, y] = (r, g, b, a)

    return out


def square_pad_from_alpha(img: Image.Image, target_size: int, margin_ratio: float = 0.04) -> Image.Image:
    bbox = img.getbbox()
    if bbox is None:
        return img.resize((target_size, target_size), Image.Resampling.LANCZOS)

    cropped = img.crop(bbox)
    cw, ch = cropped.size
    side = max(cw, ch)
    pad = max(1, int(round(side * margin_ratio)))
    canvas_side = side + pad * 2
    canvas = Image.new("RGBA", (canvas_side, canvas_side), (0, 0, 0, 0))
    canvas.paste(cropped, ((canvas_side - cw) // 2, (canvas_side - ch) // 2), cropped)

    if canvas_side == target_size:
        return canvas
    return canvas.resize((target_size, target_size), Image.Resampling.LANCZOS)


def trim_with_padding(img: Image.Image, pad_x: int = 8, pad_y: int = 6) -> Image.Image:
    bbox = img.getbbox()
    if bbox is None:
        return img
    cropped = img.crop(bbox)
    cw, ch = cropped.size
    canvas = Image.new("RGBA", (cw + pad_x * 2, ch + pad_y * 2), (0, 0, 0, 0))
    canvas.paste(cropped, (pad_x, pad_y), cropped)
    return canvas


def save_webp_via_magick(src_png: Path, dst_webp: Path, *, lossless: bool = False) -> None:
    if MAGICK.exists():
        cmd = [str(MAGICK), str(src_png)]
        if lossless:
            cmd += ["-define", "webp:lossless=true", "-quality", "100"]
        else:
            cmd += ["-quality", "92", "-define", "webp:lossless=false"]
        cmd.append(str(dst_webp))
        subprocess.run(cmd, check=True)
    else:
        with Image.open(src_png) as im:
            if lossless:
                im.save(dst_webp, format="WEBP", lossless=True, quality=100, method=6)
            else:
                im.save(dst_webp, format="WEBP", quality=92, method=6)


def main() -> None:
    # Remove any legacy earthy exports so no stale assets remain
    for stale in BRAND_DIR.glob("neotales-*-earthy-*"):
        stale.unlink()

    logo_src = Image.open(BRAND_DIR / "logo.png")
    wordmark_src = Image.open(BRAND_DIR / "wordmark-256.png")

    # 1. Alpha cutout of original purple logo (unchanged palette)
    logo_orig_alpha = remove_black_silhouette(logo_src, close_size=11)
    orig_framed = square_pad_from_alpha(logo_orig_alpha, 256, margin_ratio=0.04)
    orig_framed.save(BRAND_DIR / "neotales-mark-original-transparent.png", format="PNG", optimize=True)

    # 2. Rich forest green + forged gold mark
    logo_forest = re_tone_crest(
        logo_orig_alpha,
        hue_start=138.0,
        hue_span=4.0,
        sat_cap=0.80,
        sat_scale=0.88,
        val_boost=0.06,
        has_crest_accents=True,
    )
    for size in (512, 256, 128, 64, 32, 16):
        sized = square_pad_from_alpha(logo_forest, size, margin_ratio=0.04)
        out_png = BRAND_DIR / f"neotales-mark-forest-{size}.png"
        sized.save(out_png, format="PNG", optimize=True)
        if size == 256:
            save_webp_via_magick(out_png, BRAND_DIR / "neotales-mark-forest-256.webp", lossless=True)

    # 2b. Ember copper-orange (#B84B10 / #F28D49) + forged gold mark
    logo_ember = re_tone_crest(
        logo_orig_alpha,
        hue_start=19.0,
        hue_span=5.0,
        sat_cap=0.85,
        sat_scale=0.90,
        val_boost=0.07,
        gold_hue=43.0,
        has_crest_accents=True,
    )
    ember_256 = square_pad_from_alpha(logo_ember, 256, margin_ratio=0.04)
    ember_png = BRAND_DIR / "neotales-mark-ember-256.png"
    ember_256.save(ember_png, format="PNG", optimize=True)
    save_webp_via_magick(ember_png, BRAND_DIR / "neotales-mark-ember-256.webp", lossless=True)

    # 2c. Royal cobalt (#2454B5 / #7BA7FA) + forged gold mark (strictly zero cyan)
    logo_cobalt = re_tone_crest(
        logo_orig_alpha,
        hue_start=218.5,
        hue_span=3.0,
        sat_cap=0.78,
        sat_scale=0.86,
        val_boost=0.09,
        gold_hue=41.5,
        has_crest_accents=True,
    )
    cobalt_256 = square_pad_from_alpha(logo_cobalt, 256, margin_ratio=0.04)
    cobalt_png = BRAND_DIR / "neotales-mark-cobalt-256.png"
    cobalt_256.save(cobalt_png, format="PNG", optimize=True)
    save_webp_via_magick(cobalt_png, BRAND_DIR / "neotales-mark-cobalt-256.webp", lossless=True)

    # 3. Rich forest green wordmark (256px wide, tight vertical trim)
    wm_alpha = remove_wordmark_black(wordmark_src)
    wm_forest = re_tone_crest(
        wm_alpha,
        hue_start=138.0,
        hue_span=4.0,
        sat_cap=0.80,
        sat_scale=0.88,
        val_boost=0.06,
        has_crest_accents=False,
    )
    wm_trimmed = trim_with_padding(wm_forest, pad_x=10, pad_y=8)
    tw, th = wm_trimmed.size
    new_h = max(1, int(round(th * (256.0 / tw))))
    wm_final = wm_trimmed.resize((256, new_h), Image.Resampling.LANCZOS)
    wm_png = BRAND_DIR / "neotales-wordmark-forest-256.png"
    wm_final.save(wm_png, format="PNG", optimize=True)
    save_webp_via_magick(wm_png, BRAND_DIR / "neotales-wordmark-forest-256.webp")

    for path in sorted(BRAND_DIR.glob("neotales-*")):
        with Image.open(path) as im:
            print(f"{path.name}: {im.size[0]}x{im.size[1]} ({im.mode}) {path.stat().st_size} bytes")


if __name__ == "__main__":
    main()
