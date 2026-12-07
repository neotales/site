#!/usr/bin/env python3
"""Post-process raw chroma-keyed HD-2D sprites, props, and diorama scenes.

Converts raw `#FF00FF` magenta chroma-keyed character sprites, props, and
widescreen HD-2D diorama scenes from `--src` into production-ready,
zero-cyan, fringe-free PNGs and WebPs under `public/brand/sprites/` and
`public/brand/rpg/`.
"""

from __future__ import annotations

import argparse
import colorsys
import math
import statistics
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

try:
    import numpy as np

    HAS_NUMPY = True
except ImportError:  # pragma: no cover - pure-Python fallback is primary
    np = None
    HAS_NUMPY = False

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC_DIR = Path("/home/dev/work/tmp/neotales-site/neon-gen")
DEFAULT_SPRITES_DIR = ROOT / "public" / "brand" / "sprites"
DEFAULT_RPG_DIR = ROOT / "public" / "brand" / "rpg"

SUPPORTED_EXTS = (".png", ".jpg", ".jpeg")

CHARACTER_STEMS: tuple[str, ...] = (
    "knight",
    "mage",
    "ranger",
    "paladin",
    "alchemist",
    "bard",
    "rogue",
    "artificer",
    "scribe",
    "golem",
    "dragon",
    "owl",
)

PROP_STEMS: tuple[str, ...] = (
    "prop-chest",
    "prop-scroll",
    "prop-campfire",
    "prop-anvil",
    "prop-signpost",
)


@dataclass(frozen=True)
class SceneSpec:
    """Output specification for a widescreen HD-2D scene or biome backdrop."""

    raw_stem: str
    out_stem: str
    width: int
    height: int
    centering: tuple[float, float]


SCENE_SPECS: tuple[SceneSpec, ...] = (
    SceneSpec("biome-overworld-raw", "bg-biome-overworld", 1600, 900, (0.5, 0.5)),
    SceneSpec("scene-village-raw", "scene-overworld-hero", 1440, 540, (0.5, 1.0)),
    SceneSpec("scene-camp-raw", "scene-camp-footer", 1440, 420, (0.5, 1.0)),
)

CHARACTER_CANVAS = (240, 288)
CHARACTER_BOTTOM_MARGIN = 4
PROP_CANVAS = (128, 128)
ALPHA_THRESHOLD = 140
OUTLINE_DARK = (24, 18, 34)  # #181222
OPAQUE_WARN_PCT = 72.0
AUDIT_EDGE_DIST_THRESHOLD = 110.0

NEIGHBORS_4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
NEIGHBORS_8 = (
    (1, 0),
    (-1, 0),
    (0, 1),
    (0, -1),
    (1, 1),
    (1, -1),
    (-1, 1),
    (-1, -1),
)


@dataclass(frozen=True)
class AssetAudit:
    """Audit metrics collected from a written production asset."""

    name: str
    kind: str
    dimensions: tuple[int, int]
    png_kb: float
    webp_kb: float | None
    opaque_pct: float
    edge_magenta_count: int
    cyan_count: int
    webp_cyan_count: int | None = None


def sample_corner_bg(
    img: Image.Image, corner_size: int = 10
) -> tuple[int, int, int]:
    """Sample the four corner squares of an image and return median RGB."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    if w == 0 or h == 0:
        return (255, 0, 255)

    cw = min(corner_size, w)
    ch = min(corner_size, h)
    buf = rgb.tobytes()

    rs: list[int] = []
    gs: list[int] = []
    bs: list[int] = []

    y_ranges = ((0, ch), (max(0, h - ch), h))
    x_ranges = ((0, cw), (max(0, w - cw), w))
    for y0, y1 in y_ranges:
        for x0, x1 in x_ranges:
            for y in range(y0, y1):
                row_off = y * w
                for x in range(x0, x1):
                    off = (row_off + x) * 3
                    rs.append(buf[off])
                    gs.append(buf[off + 1])
                    bs.append(buf[off + 2])

    return (
        int(round(statistics.median(rs))),
        int(round(statistics.median(gs))),
        int(round(statistics.median(bs))),
    )


def color_dist(r: int, g: int, b: int, bg: tuple[int, int, int]) -> float:
    """Return Euclidean RGB distance between pixel (r, g, b) and bg."""
    dr = r - bg[0]
    dg = g - bg[1]
    db = b - bg[2]
    return math.sqrt(dr * dr + dg * dg + db * db)


def is_strict_enclosed_bg(
    r: int, g: int, b: int, bg: tuple[int, int, int]
) -> bool:
    """Return True if RGB strictly matches the sampled chroma background."""
    return (
        color_dist(r, g, b, bg) < 42.0
        and g < bg[1] + 42
        and r > bg[0] - 45
    )


def is_audit_edge_magenta(
    r: int, g: int, b: int, bg: tuple[int, int, int] = (255, 0, 255)
) -> bool:
    """Return True if an output edge pixel is within dist < 110 of sampled bg."""
    return color_dist(r, g, b, bg) < AUDIT_EDGE_DIST_THRESHOLD


def is_cyan_pixel(r: int, g: int, b: int) -> bool:
    """Return True if an opaque pixel falls in the strict disallowed cyan HSV range."""
    mx = max(r, g, b)
    if mx <= 36:  # V < 0.145 fast skip (37/255 = 0.145098...)
        return False
    mn = min(r, g, b)
    if mn != r or (mx - mn) * 100 < mx * 19:  # Not cyan-ish or S < 0.19 fast skip
        return False
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    return 174.5 <= h_deg <= 205.5 and s >= 0.195 and v >= 0.145


def in_cyan_guard_band(r: int, g: int, b: int) -> bool:
    """Return True if RGB falls in the wider cyan-guard rotation band."""
    mx = max(r, g, b)
    if mx <= 33:  # V < 0.13 fast skip (34/255 = 0.1333...)
        return False
    mn = min(r, g, b)
    if mn != r or (mx - mn) * 100 < mx * 17:  # Not cyan-ish or S < 0.17 fast skip
        return False
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    return 172.0 <= h_deg <= 208.0 and s >= 0.18 and v >= 0.13


def rotate_cyan_pixel(r: int, g: int, b: int) -> tuple[int, int, int]:
    """Rotate a cyan-band RGB color to emerald (166 deg) or sapphire (216 deg)."""
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h * 360.0
    if not (172.0 <= h_deg <= 208.0 and s >= 0.18 and v >= 0.13):
        return r, g, b

    target_deg = 166.0 if h_deg < 190.0 else 216.0
    step = -4.0 if h_deg < 190.0 else 4.0

    # Try target boundary first; nudge outward if 8-bit quantization re-enters band.
    nr, ng, nb = r, g, b
    for _ in range(8):
        rf, gf, bf = colorsys.hsv_to_rgb(target_deg / 360.0, s, v)
        nr = max(0, min(255, int(round(rf * 255.0))))
        ng = max(0, min(255, int(round(gf * 255.0))))
        nb = max(0, min(255, int(round(bf * 255.0))))
        if not is_cyan_pixel(nr, ng, nb):
            return nr, ng, nb
        target_deg += step

    return nr, ng, nb


def _adjacent_to_transparent(
    buf: bytes | bytearray, w: int, h: int, x: int, y: int
) -> bool:
    """Return True if pixel (x, y) has an 8-connected transparent neighbor."""
    for dx, dy in NEIGHBORS_8:
        nx = x + dx
        ny = y + dy
        if 0 <= nx < w and 0 <= ny < h:
            if buf[(ny * w + nx) * 4 + 3] == 0:
                return True
    return False


def remove_magenta_chroma(img: Image.Image) -> Image.Image:
    """Remove exterior & enclosed chroma background and despill 1-2px fringes.

    Samples the four 10x10 corners to get per-image median (bg_r, bg_g, bg_b),
    then runs:
    - Stage 1: 4-connected exterior border flood-fill (seed dist < 75, fill < 78).
    - Stage 2: Strict connected enclosed-hole removal (dist < 42, g < bg_g + 42,
      r > bg_r - 45) plus 1-iteration interior-fringe cleanup (dist < 82) ONLY
      adjacent to cleared holes, keeping purple dragon wings completely intact.
    - Stage 3: Pass A strips 8-adjacent edge halo pixels (dist < 98); Pass B
      despills mild chroma-tinted edge pixels (dist < 145, r > g + 35,
      b > g + 20) gently toward `#181222`, preserving crimson capes and purple
      wing edges.
    """
    bg = sample_corner_bg(img)
    bg_r, bg_g, bg_b = bg
    rgba = img.convert("RGBA")
    w, h = rgba.size
    if w == 0 or h == 0:
        return rgba

    buf = bytearray(rgba.tobytes())
    total = w * h

    # Normalize pre-existing transparent pixels to (0, 0, 0, 0).
    for idx in range(total):
        off = idx * 4
        if buf[off + 3] == 0:
            buf[off] = 0
            buf[off + 1] = 0
            buf[off + 2] = 0

    # Stage 1: 4-connected exterior border flood-fill (seed dist < 75, fill < 78).
    visited = bytearray(total)
    queue: deque[int] = deque()

    def clear_and_enqueue(idx: int) -> None:
        off = idx * 4
        visited[idx] = 1
        buf[off] = 0
        buf[off + 1] = 0
        buf[off + 2] = 0
        buf[off + 3] = 0
        queue.append(idx)

    def try_seed_border(idx: int) -> None:
        if visited[idx]:
            return
        off = idx * 4
        if buf[off + 3] == 0 or color_dist(buf[off], buf[off + 1], buf[off + 2], bg) < 75.0:
            clear_and_enqueue(idx)

    def try_flood_neighbor(idx: int) -> None:
        if visited[idx]:
            return
        off = idx * 4
        if buf[off + 3] == 0 or color_dist(buf[off], buf[off + 1], buf[off + 2], bg) < 78.0:
            clear_and_enqueue(idx)

    for x in range(w):
        try_seed_border(x)
        try_seed_border((h - 1) * w + x)
    for y in range(h):
        try_seed_border(y * w)
        try_seed_border(y * w + (w - 1))

    while queue:
        idx = queue.popleft()
        x = idx % w
        y = idx // w
        if x + 1 < w:
            try_flood_neighbor(idx + 1)
        if x - 1 >= 0:
            try_flood_neighbor(idx - 1)
        if y + 1 < h:
            try_flood_neighbor(idx + w)
        if y - 1 >= 0:
            try_flood_neighbor(idx - w)

    # Stage 2: Strict enclosed chroma-hole removal + 1-iter hole-adjacent cleanup.
    hole_indices: list[int] = []
    comp_visited = bytearray(total)
    for start_idx in range(total):
        if comp_visited[start_idx]:
            continue
        off = start_idx * 4
        if buf[off + 3] == 0:
            continue
        if not is_strict_enclosed_bg(buf[off], buf[off + 1], buf[off + 2], bg):
            continue

        component: list[int] = []
        comp_queue: deque[int] = deque([start_idx])
        comp_visited[start_idx] = 1
        while comp_queue:
            idx = comp_queue.popleft()
            component.append(idx)
            x = idx % w
            y = idx // w
            for dx, dy in NEIGHBORS_4:
                nx = x + dx
                ny = y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    nidx = ny * w + nx
                    if comp_visited[nidx]:
                        continue
                    noff = nidx * 4
                    if buf[noff + 3] == 0:
                        continue
                    if is_strict_enclosed_bg(
                        buf[noff], buf[noff + 1], buf[noff + 2], bg
                    ):
                        comp_visited[nidx] = 1
                        comp_queue.append(nidx)

        for idx in component:
            off = idx * 4
            buf[off] = 0
            buf[off + 1] = 0
            buf[off + 2] = 0
            buf[off + 3] = 0
            hole_indices.append(idx)

    # 1-iteration interior-fringe cleanup ONLY adjacent to already-cleared holes.
    hole_fringe_offs: list[int] = []
    for idx in hole_indices:
        x = idx % w
        y = idx // w
        for dx, dy in NEIGHBORS_8:
            nx = x + dx
            ny = y + dy
            if 0 <= nx < w and 0 <= ny < h:
                noff = (ny * w + nx) * 4
                if buf[noff + 3] != 0 and (
                    color_dist(buf[noff], buf[noff + 1], buf[noff + 2], bg) < 82.0
                ):
                    hole_fringe_offs.append(noff)
    for off in hole_fringe_offs:
        buf[off] = 0
        buf[off + 1] = 0
        buf[off + 2] = 0
        buf[off + 3] = 0

    # Stage 3 Pass A: Strip 8-adjacent edge halo pixels with dist < 98.
    to_clear: list[int] = []
    for y in range(h):
        row_off = y * w
        for x in range(w):
            idx = row_off + x
            off = idx * 4
            if buf[off + 3] == 0:
                continue
            if _adjacent_to_transparent(buf, w, h, x, y):
                if color_dist(buf[off], buf[off + 1], buf[off + 2], bg) < 98.0:
                    to_clear.append(off)
    for off in to_clear:
        buf[off] = 0
        buf[off + 1] = 0
        buf[off + 2] = 0
        buf[off + 3] = 0

    # Stage 3 Pass B: Despill remaining edge pixels with mild chroma tint toward
    # dark neutral outline #181222, leaving crimson capes & purple wings intact.
    or_, og_, ob_ = OUTLINE_DARK
    for y in range(h):
        row_off = y * w
        for x in range(w):
            idx = row_off + x
            off = idx * 4
            if buf[off + 3] == 0:
                continue
            if not _adjacent_to_transparent(buf, w, h, x, y):
                continue
            r, g, b = buf[off], buf[off + 1], buf[off + 2]
            d = color_dist(r, g, b, bg)
            if not (d < 145.0 and r > g + 35 and b > g + 20):
                continue
            # Preserve crimson cape edges (b < g + 25) and purple/violet wing edges.
            if b < g + 25 or (r < 185 and b > r + 25 and g >= bg_g + 45):
                continue
            proximity = max(0.0, min(1.0, (145.0 - d) / 60.0))
            weight = 0.25 + 0.60 * proximity
            buf[off] = max(0, min(255, int(round(r * (1.0 - weight) + or_ * weight))))
            buf[off + 1] = max(0, min(255, int(round(g * (1.0 - weight) + og_ * weight))))
            buf[off + 2] = max(0, min(255, int(round(b * (1.0 - weight) + ob_ * weight))))

    return Image.frombytes("RGBA", (w, h), bytes(buf))


def apply_cyan_guard(img: Image.Image) -> Image.Image:
    """Rotate any cyan-guard pixel (172-208 deg, S>=0.18, V>=0.13) to emerald/sapphire."""
    mode = img.mode
    if mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA")
        mode = "RGBA"

    w, h = img.size
    buf = bytearray(img.tobytes())
    step = 4 if mode == "RGBA" else 3
    total = w * h

    for idx in range(total):
        off = idx * step
        if step == 4 and buf[off + 3] <= 128:
            continue
        r, g, b = buf[off], buf[off + 1], buf[off + 2]
        if in_cyan_guard_band(r, g, b):
            nr, ng, nb = rotate_cyan_pixel(r, g, b)
            buf[off] = nr
            buf[off + 1] = ng
            buf[off + 2] = nb

    return Image.frombytes(mode, (w, h), bytes(buf))


def snap_alpha_crisp(
    img: Image.Image, threshold: int = ALPHA_THRESHOLD
) -> Image.Image:
    """Snap semi-transparent Lanczos edges to binary alpha (0 or 255)."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    buf = bytearray(rgba.tobytes())
    for idx in range(w * h):
        off = idx * 4
        if buf[off + 3] >= threshold:
            buf[off + 3] = 255
        else:
            buf[off] = 0
            buf[off + 1] = 0
            buf[off + 2] = 0
            buf[off + 3] = 0
    return Image.frombytes("RGBA", (w, h), bytes(buf))


def frame_sprite(
    cleaned: Image.Image,
    canvas_size: tuple[int, int],
    *,
    bottom_align: bool,
    bottom_margin: int = CHARACTER_BOTTOM_MARGIN,
    padding: int = 4,
) -> Image.Image:
    """Trim to opaque bounds, downscale cleanly with Lanczos, and frame on canvas."""
    bbox = cleaned.getchannel("A").getbbox()
    if bbox is None:
        raise ValueError("Sprite has no opaque pixels after chroma removal.")

    cropped = cleaned.crop(bbox)
    cw, ch = cropped.size
    canvas_w, canvas_h = canvas_size

    max_w = max(1, canvas_w - padding * 2)
    max_h = max(
        1,
        canvas_h - (padding + bottom_margin if bottom_align else padding * 2),
    )
    scale = min(max_w / cw, max_h / ch)
    new_w = max(1, int(round(cw * scale)))
    new_h = max(1, int(round(ch * scale)))

    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
    crisp = snap_alpha_crisp(resized)
    crisp = apply_cyan_guard(crisp)

    # Re-trim after alpha threshold so feet sit on the exact baseline row.
    final_bbox = crisp.getchannel("A").getbbox()
    if final_bbox is None:
        raise ValueError("Sprite lost all opaque pixels after alpha snapping.")
    trimmed = crisp.crop(final_bbox)
    tw, th = trimmed.size

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    paste_x = (canvas_w - tw) // 2
    if bottom_align:
        paste_y = max(0, canvas_h - th - bottom_margin)
    else:
        paste_y = (canvas_h - th) // 2
    canvas.paste(trimmed, (paste_x, paste_y), trimmed)
    return canvas


def process_sprite_image(
    img: Image.Image, *, is_prop: bool
) -> Image.Image:
    """Run full 4-stage chroma-key, cyan guard, and framing pipeline on a sprite."""
    cleaned = remove_magenta_chroma(img)
    guarded = apply_cyan_guard(cleaned)
    if is_prop:
        return frame_sprite(
            guarded, PROP_CANVAS, bottom_align=False, padding=4
        )
    return frame_sprite(
        guarded,
        CHARACTER_CANVAS,
        bottom_align=True,
        bottom_margin=CHARACTER_BOTTOM_MARGIN,
        padding=4,
    )


def process_scene_image(img: Image.Image, spec: SceneSpec) -> Image.Image:
    """Crop/resize a widescreen diorama scene and enforce the zero-cyan guard."""
    rgb = img.convert("RGB")
    fitted = ImageOps.fit(
        rgb,
        (spec.width, spec.height),
        method=Image.Resampling.LANCZOS,
        centering=spec.centering,
    )
    return apply_cyan_guard(fitted)


def find_raw_asset(src_dir: Path, stem: str) -> Path | None:
    """Locate a raw asset by stem across `.png`, `.jpg`, and `.jpeg`."""
    for ext in SUPPORTED_EXTS:
        for candidate_ext in (ext, ext.upper()):
            candidate = src_dir / f"{stem}{candidate_ext}"
            if candidate.is_file():
                return candidate
    return None


def _count_image_cyan(img_path: Path) -> tuple[int, int]:
    """Read an image from disk and return (opaque_count, cyan_count)."""
    with Image.open(img_path) as loaded:
        rgba = loaded.convert("RGBA")
        w, h = rgba.size
        buf = rgba.tobytes()

    opaque_count = 0
    cyan_count = 0
    for off in range(0, w * h * 4, 4):
        if buf[off + 3] <= 128:
            continue
        opaque_count += 1
        if is_cyan_pixel(buf[off], buf[off + 1], buf[off + 2]):
            cyan_count += 1
    return opaque_count, cyan_count


def audit_png(
    png_path: Path,
    *,
    kind: str,
    webp_path: Path | None = None,
    bg_color: tuple[int, int, int] = (255, 0, 255),
) -> AssetAudit:
    """Read saved PNG (and optional WebP) from disk and compute audit metrics."""
    with Image.open(png_path) as loaded:
        rgba = loaded.convert("RGBA")
        w, h = rgba.size
        buf = rgba.tobytes()

    total = w * h
    opaque_count = 0
    cyan_count = 0
    edge_magenta_count = 0
    check_fringe = kind in ("character", "prop")

    for y in range(h):
        row_off = y * w
        for x in range(w):
            idx = row_off + x
            off = idx * 4
            a = buf[off + 3]
            if a <= 128:
                continue
            opaque_count += 1
            r, g, b = buf[off], buf[off + 1], buf[off + 2]
            if is_cyan_pixel(r, g, b):
                cyan_count += 1
            if check_fringe and _adjacent_to_transparent(buf, w, h, x, y):
                if is_audit_edge_magenta(r, g, b, bg_color):
                    edge_magenta_count += 1

    webp_cyan_count: int | None = None
    if webp_path is not None:
        webp_opaque_count, webp_cyan_count = _count_image_cyan(webp_path)
        if webp_opaque_count == 0:
            raise ValueError(f"Scene WebP has no opaque pixels: {webp_path.name}")

    png_kb = png_path.stat().st_size / 1024.0
    webp_kb = webp_path.stat().st_size / 1024.0 if webp_path else None
    opaque_pct = (100.0 * opaque_count / total) if total else 0.0

    return AssetAudit(
        name=png_path.name,
        kind=kind,
        dimensions=(w, h),
        png_kb=png_kb,
        webp_kb=webp_kb,
        opaque_pct=opaque_pct,
        edge_magenta_count=edge_magenta_count,
        cyan_count=cyan_count,
        webp_cyan_count=webp_cyan_count,
    )


def process_all(
    src_dir: Path,
    sprites_dir: Path,
    rpg_dir: Path,
) -> tuple[list[AssetAudit], list[str]]:
    """Process all expected characters, props, and scenes and return audit + errors."""
    sprites_dir.mkdir(parents=True, exist_ok=True)
    rpg_dir.mkdir(parents=True, exist_ok=True)

    audits: list[AssetAudit] = []
    errors: list[str] = []

    for stem in CHARACTER_STEMS:
        raw_stem = f"{stem}-raw"
        src_path = find_raw_asset(src_dir, raw_stem)
        if src_path is None:
            errors.append(f"Missing raw character asset: {raw_stem}.{{png,jpg,jpeg}}")
            continue
        out_path = sprites_dir / f"{stem}.png"
        try:
            with Image.open(src_path) as raw_img:
                bg_color = sample_corner_bg(raw_img)
                processed = process_sprite_image(raw_img, is_prop=False)
            processed.save(out_path, format="PNG", optimize=True)
            audits.append(audit_png(out_path, kind="character", bg_color=bg_color))
        except Exception as exc:
            errors.append(f"Failed character {raw_stem}: {exc}")

    for stem in PROP_STEMS:
        raw_stem = f"{stem}-raw"
        src_path = find_raw_asset(src_dir, raw_stem)
        if src_path is None:
            errors.append(f"Missing raw prop asset: {raw_stem}.{{png,jpg,jpeg}}")
            continue
        out_path = sprites_dir / f"{stem}.png"
        try:
            with Image.open(src_path) as raw_img:
                bg_color = sample_corner_bg(raw_img)
                processed = process_sprite_image(raw_img, is_prop=True)
            processed.save(out_path, format="PNG", optimize=True)
            audits.append(audit_png(out_path, kind="prop", bg_color=bg_color))
        except Exception as exc:
            errors.append(f"Failed prop {raw_stem}: {exc}")

    for spec in SCENE_SPECS:
        src_path = find_raw_asset(src_dir, spec.raw_stem)
        if src_path is None:
            errors.append(
                f"Missing raw scene asset: {spec.raw_stem}.{{png,jpg,jpeg}}"
            )
            continue
        out_png = rpg_dir / f"{spec.out_stem}.png"
        out_webp = rpg_dir / f"{spec.out_stem}.webp"
        try:
            with Image.open(src_path) as raw_img:
                processed = process_scene_image(raw_img, spec)
            processed.save(out_png, format="PNG", optimize=True)
            processed.save(out_webp, format="WEBP", lossless=True, method=6)
            audits.append(audit_png(out_png, kind="scene", webp_path=out_webp))
        except Exception as exc:
            errors.append(f"Failed scene {spec.raw_stem}: {exc}")

    return audits, errors


def print_audit_report(audits: list[AssetAudit], errors: list[str]) -> bool:
    """Print the final audit table and return True if all invariants passed."""
    print(
        f"HD-2D Asset Audit (Pillow pure-Python; numpy={'yes' if HAS_NUMPY else 'no'})"
    )
    print(
        f"{'Asset':<28} {'Kind':<10} {'Dims':<11} {'PNG KB':>8} "
        f"{'WebP KB':>8} {'Opaque%':>8} {'EdgeMag':>8} {'Cyan':>6} {'WebPCyan':>9}"
    )
    print("-" * 105)

    passed = len(errors) == 0
    warnings: list[str] = []
    for item in audits:
        dims = f"{item.dimensions[0]}x{item.dimensions[1]}"
        webp_col = f"{item.webp_kb:8.1f}" if item.webp_kb is not None else f"{'-':>8}"
        webp_cyan_col = (
            f"{item.webp_cyan_count:9d}"
            if item.webp_cyan_count is not None
            else f"{'-':>9}"
        )
        print(
            f"{item.name:<28} {item.kind:<10} {dims:<11} {item.png_kb:8.1f} "
            f"{webp_col} {item.opaque_pct:7.1f}% {item.edge_magenta_count:8d} "
            f"{item.cyan_count:6d} {webp_cyan_col}"
        )
        if (
            item.cyan_count > 0
            or (item.webp_cyan_count is not None and item.webp_cyan_count > 0)
            or item.opaque_pct <= 0.0
        ):
            passed = False
        if item.kind in ("character", "prop") and item.opaque_pct > OPAQUE_WARN_PCT:
            warnings.append(
                f"{item.name}: Opaque% {item.opaque_pct:.1f}% > {OPAQUE_WARN_PCT:.0f}% "
                "(background may not be cut out)"
            )

    if warnings:
        print("\nWarnings:")
        for warn in warnings:
            print(f"  - {warn}")

    if errors:
        print("\nErrors:")
        for err in errors:
            print(f"  - {err}")

    expected_count = len(CHARACTER_STEMS) + len(PROP_STEMS) + len(SCENE_SPECS)
    if len(audits) != expected_count:
        passed = False

    print(
        f"\nSummary: {len(audits)}/{expected_count} assets processed, "
        f"warnings={len(warnings)}, errors={len(errors)}, "
        f"status={'PASS' if passed else 'FAIL'}"
    )
    return passed


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for HD-2D asset processing."""
    parser = argparse.ArgumentParser(
        description="Process raw chroma-keyed HD-2D sprites, props, and scenes."
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=DEFAULT_SRC_DIR,
        help=f"Input directory containing *-raw.{{png,jpg,jpeg}} (default: {DEFAULT_SRC_DIR})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point for CLI execution."""
    args = parse_args(argv)
    audits, errors = process_all(args.src, DEFAULT_SPRITES_DIR, DEFAULT_RPG_DIR)
    ok = print_audit_report(audits, errors)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
