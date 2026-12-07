#!/usr/bin/env python3
"""Generate crisp, zero-blur, zero-cyan 16-bit SNES pixel-art RPG chrome, tiles, and biomes.

Outputs 9 PNG files into public/brand/rpg/:
  9-slice ornate RPG window borders (48x48 -> 96x96, transparent 32x32 center):
    - frame-gold-9slice.png
    - frame-bronze-9slice.png
    - frame-emerald-9slice.png
  Horizontal filigree divider (160x12 -> 320x24):
    - divider-filigree.png
  Seamless dark pixel-art background tiles:
    - bg-wood-header.png    (64x32 -> 128x64, max_rgb <= 54)
    - bg-panel-weave.png    (32x32 -> 64x64, max_rgb <= 46)
  16-bit pixel-art biome & scenic panoramas (nearest-neighbor 3x, zero blur, zero cyan):
    - bg-biome-overworld.png    (480x270 -> 1440x810)
    - scene-overworld-hero.png  (360x114 -> 1080x342)
    - scene-camp-footer.png     (360x64  -> 1080x192)
"""

from __future__ import annotations

import colorsys
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RPG_DIR = ROOT / "public" / "brand" / "rpg"

Color = tuple[int, int, int, int]

# 4x4 Bayer matrix for crisp ordered dithering (no blur or smooth gradients)
BAYER_4X4: tuple[tuple[int, int, int, int], ...] = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


def rgba(hex_str: str, alpha: int = 255) -> Color:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def bayer_thresh(x: int, y: int) -> float:
    return (BAYER_4X4[y & 3][x & 3] + 0.5) / 16.0


def bayer_pick(x: int, y: int, t: float, ramp: list[Color]) -> Color:
    if t <= 0.0:
        return ramp[0]
    if t >= 1.0:
        return ramp[-1]
    scaled = t * (len(ramp) - 1)
    idx = min(int(scaled), len(ramp) - 2)
    frac = scaled - idx
    return ramp[idx + 1] if frac > bayer_thresh(x, y) else ramp[idx]


def put(px: object, w: int, h: int, x: int, y: int, c: Color) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = c  # type: ignore[index]


def get_px(px: object, w: int, h: int, x: int, y: int) -> Color:
    if 0 <= x < w and 0 <= y < h:
        return px[x, y]  # type: ignore[index]
    return (0, 0, 0, 0)


def fill_rect(px: object, w: int, h: int, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
    for yy in range(max(0, y0), min(h, y1 + 1)):
        for xx in range(max(0, x0), min(w, x1 + 1)):
            px[xx, yy] = c  # type: ignore[index]


def assert_zero_cyan(img: Image.Image, label: str) -> None:
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a <= 128:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            h_deg = h * 360.0
            if 175.0 <= h_deg <= 205.0 and s > 0.20 and v > 0.15:
                raise AssertionError(
                    f"{label} pixel ({x},{y})={(r,g,b,a)} is bright cyan "
                    f"(H={h_deg:.1f}, S={s:.2f}, V={v:.2f})"
                )


def assert_dark_tile(img: Image.Image, label: str, max_rgb: int) -> None:
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, _ = px[x, y]
            if r > max_rgb or g > max_rgb or b > max_rgb:
                raise AssertionError(
                    f"{label} pixel ({x},{y})={(r,g,b)} exceeds brightness cap {max_rgb}"
                )


def save_nearest(img: Image.Image, path: Path, scale: int) -> None:
    assert_zero_cyan(img, path.name)
    out = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    out.save(path, format="PNG", optimize=True)
    print(f"wrote {path.relative_to(ROOT)} ({out.width}x{out.height})")


# ---------------------------------------------------------------------------
# 1. Refined Sleek FF6 / World-of-Codecraft 9-Slice Window Frames (48x48 -> 96x96)
# ---------------------------------------------------------------------------

def render_9slice_from_quadrant(
    palette: dict[str, Color],
    quad_rows: list[str],
    edge_col_fn: object,
) -> Image.Image:
    """Build a symmetrical 48x48 9-slice frame from a 16x16 corner boss and straight edge."""
    assert len(quad_rows) == 16
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    px = img.load()

    for pos in range(16, 32):
        for d in range(16):
            ch = edge_col_fn(d, pos)  # type: ignore[operator]
            c = palette[ch]
            if c[3] == 0:
                continue
            px[pos, d] = c
            px[pos, 47 - d] = c
            px[d, pos] = c
            px[47 - d, pos] = c

    for y in range(16):
        row = quad_rows[y]
        assert len(row) == 16, f"row {y} length {len(row)} != 16"
        for x in range(16):
            c = palette[row[x]]
            if c[3] == 0:
                continue
            px[x, y] = c
            px[47 - x, y] = c
            px[x, 47 - y] = c
            px[47 - x, 47 - y] = c

    # Enforce 100% transparent 16x16 center (32x32 at 2x scale)
    for y in range(16, 32):
        for x in range(16, 32):
            px[x, y] = (0, 0, 0, 0)

    return img


def make_frame_gold() -> Image.Image:
    """Luminous forged-gold filigree frame with carved ivory-gold corners & ruby jewels."""
    pal: dict[str, Color] = {
        ".": (0, 0, 0, 0),
        "K": rgba("#0D0814"),   # crisp plum-ink outline
        "D": rgba("#6E4916"),   # deep gold shadow bevel
        "M": rgba("#BA872C"),   # forged gold mid
        "H": rgba("#E6BA56"),   # bright gold highlight rim
        "I": rgba("#FFF4D2"),   # carved ivory-gold specular
        "R": rgba("#181124"),   # recessed dark channel
        # Faceted crimson-ruby corner jewel
        "0": rgba("#66101C"),
        "1": rgba("#B5222C"),
        "2": rgba("#E84848"),
        "3": rgba("#FFE8E0"),
    }
    # Straight border d=0..7: K, D, H, M, D, R, M, K (row 15 / col 15 match edge_col(d, 16))
    corner = [
        "..KKKKKKKKKKKKKK",
        ".KIHDDDDDDDDDDDD",
        "KIHMHHHHHHHHHHHH",
        "KHMKKIIIIKMMMMMM",
        "KDHKI3210KDDDDDD",
        "KDHKI2100KRRRRRR",
        "KDHKI1000KMMMMMM",
        "KDHMK0000KKKKKKK",
        "KDHMDKKKKKIK....",
        "KDHMDRMMKIK.....",
        "KDHMDRMK.K......",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
    ]
    # Note col 15: K(0), D(1), H(2), M(3), D(4), R(5), M(6), K(7), .(8..15)
    # Wait: let's check col 15 of corner above:
    # row 0: K, row 1: D, row 2: H, row 3: M, row 4: D, row 5: R, row 6: M, row 7: K -> exact!
    # Check row 15: K(0) D(1) H(2) M(3) D(4) R(5) M(6) K(7) .(8..15) -> exact!

    def edge_col(d: int, pos: int) -> str:
        if d == 0:
            return "K"
        if d == 1:
            return "D"
        if d == 2:
            return "I" if (pos % 8 == 0) else "H"
        if d == 3:
            return "H" if (pos % 8 == 4) else "M"
        if d == 4:
            return "D"
        if d == 5:
            return "R"
        if d == 6:
            return "M" if (pos % 4 == 0) else "D"
        if d == 7:
            return "K"
        return "."

    return render_9slice_from_quadrant(pal, corner, edge_col)


def make_frame_emerald() -> Image.Image:
    """Sleek luminous gold filigree with emerald-jade corner jewels & vine/scale inlays."""
    pal: dict[str, Color] = {
        ".": (0, 0, 0, 0),
        "K": rgba("#0D0814"),   # crisp plum-ink outline
        "D": rgba("#6E4916"),   # deep gold shadow bevel
        "M": rgba("#BA872C"),   # forged gold mid
        "H": rgba("#E6BA56"),   # bright gold highlight rim
        "I": rgba("#FFF4D2"),   # carved ivory-gold specular
        "R": rgba("#181124"),   # recessed dark channel
        # Faceted emerald-jade corner jewel & vine inlays (zero cyan)
        "0": rgba("#11472E"),
        "1": rgba("#238054"),
        "2": rgba("#4CC38A"),
        "3": rgba("#E6FFF0"),
    }
    corner = [
        "..KKKKKKKKKKKKKK",
        ".KIHDDDDDDDDDDDD",
        "KIHMHHHHHHHHHHHH",
        "KHMKKIIIIKMMMMMM",
        "KDHKI3210KDDDDDD",
        "KDHKI2100KRRRRRR",
        "KDHKI1000KMMMMMM",
        "KDHMK0000KKKKKKK",
        "KDHMDKKKKK2K....",
        "KDHMDRMMK1K.....",
        "KDHMDRMK.K......",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
        "KDHMDRMK........",
    ]

    def edge_col(d: int, pos: int) -> str:
        if d == 0:
            return "K"
        if d == 1:
            return "D"
        if d == 2:
            if pos % 6 == 0:
                return "2"
            return "I" if (pos % 6 == 3) else "H"
        if d == 3:
            return "1" if (pos % 6 == 0) else "M"
        if d == 4:
            return "0" if (pos % 6 == 0) else "D"
        if d == 5:
            return "R"
        if d == 6:
            return "M" if (pos % 6 == 3) else "D"
        if d == 7:
            return "K"
        return "."

    return render_9slice_from_quadrant(pal, corner, edge_col)


def make_frame_bronze() -> Image.Image:
    """Clean antique bronze & warm iron slim corner-rivet frame for nested boxes/tiles."""
    pal: dict[str, Color] = {
        ".": (0, 0, 0, 0),
        "K": rgba("#0D0814"),   # plum-ink outline
        "I": rgba("#2E242B"),   # warm dark iron outer rim
        "b": rgba("#5E4229"),   # recessed bronze shadow
        "B": rgba("#966E44"),   # antique bronze body
        "L": rgba("#C4965A"),   # bronze ridge highlight
        "S": rgba("#E6BA56"),   # warm brass rivet stud
        "H": rgba("#FFF4D2"),   # brass rivet glint
    }
    # Straight edge 6px: d=0..5 -> K, I, B, L, b, K
    corner = [
        "..KKKKKKKKKKKKKK",
        ".KLLIIIIIIIIIIII",
        "KLBBBBBBBBBBBBBB",
        "KBIKHSLKLLLLLLLL",
        "KBIKSSBKbbbbbbbb",
        "KBIbBBbKKKKKKKKK",
        "KBIbKKK.........",
        "KIBLK...........",
        "KIBLK...........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
        "KIBLbK..........",
    ]

    def edge_col(d: int, pos: int) -> str:
        if d == 0:
            return "K"
        if d == 1:
            return "I"
        if d == 2:
            return "S" if (pos % 8 == 0) else "B"
        if d == 3:
            return "b" if (pos % 8 == 0) else "L"
        if d == 4:
            return "b"
        if d == 5:
            return "K"
        return "."

    return render_9slice_from_quadrant(pal, corner, edge_col)


# ---------------------------------------------------------------------------
# 2. Horizontal filigree divider (160x12 native -> 320x24)
# ---------------------------------------------------------------------------

def make_divider_filigree() -> Image.Image:
    w, h = 160, 12
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    K = rgba("#0D0814")
    D = rgba("#6E4916")
    M = rgba("#BA872C")
    H = rgba("#E6BA56")
    I = rgba("#FFF4D2")
    e0 = rgba("#11472E")
    e1 = rgba("#238054")
    e2 = rgba("#4CC38A")
    e3 = rgba("#E6FFF0")

    def plot_sym(x: int, y: int, c: Color) -> None:
        for sx in (x, w - 1 - x):
            for sy in (y, h - 1 - y):
                put(px, w, h, sx, sy, c)

    # Ornate gold scroll rule
    for x in range(13, 70):
        plot_sym(x, 4, K)
        plot_sym(x, 5, H if (x % 6 in (0, 1)) else M)

    # Scrollwork curls along the bar
    for x in (22, 38, 54):
        plot_sym(x, 2, K)
        plot_sym(x + 1, 2, K)
        plot_sym(x - 1, 3, K)
        plot_sym(x, 3, I)
        plot_sym(x + 1, 3, H)
        plot_sym(x + 2, 3, K)
        plot_sym(x, 4, H)
        plot_sym(x + 1, 4, M)
        plot_sym(x, 5, M)
        plot_sym(x + 1, 5, D)

    # Tapered spear-finial ends
    finial = [
        "...........KK",
        "..........KHK",
        ".........KMHK",
        "...KKKKKKKMIK",
        "..KMMMMMMHHIK",
        ".KIHHHHHHMMMK",
    ]
    cmap = {"K": K, "M": M, "H": H, "I": I}
    for ry, row in enumerate(finial):
        for rx, ch in enumerate(row):
            if ch != ".":
                plot_sym(rx, ry, cmap[ch])

    # Central stepped emerald-and-gold filigree crest
    crest = [
        (79, 0, K), (78, 0, K),
        (79, 1, I), (78, 1, H), (77, 1, K),
        (79, 2, e3), (78, 2, e2), (77, 2, H), (76, 2, K), (75, 2, K), (74, 2, K),
        (79, 3, e2), (78, 3, e1), (77, 3, e0), (76, 3, H), (75, 3, M), (74, 3, D), (73, 3, K), (72, 3, K),
        (79, 4, e1), (78, 4, e1), (77, 4, e0), (76, 4, M), (75, 4, D), (74, 4, H), (73, 4, M), (72, 4, D), (71, 4, K), (70, 4, K),
        (79, 5, e1), (78, 5, e0), (77, 5, e0), (76, 5, H), (75, 5, I), (74, 5, H), (73, 5, M), (72, 5, M), (71, 5, H), (70, 5, M),
    ]
    for cx, cy, col in crest:
        plot_sym(cx, cy, col)

    # Directional top-left emerald facet sheen
    px[78, 2] = e3
    px[79, 2] = e2
    px[78, 3] = e2
    px[79, 3] = e1
    px[80, 3] = e1
    px[81, 3] = e0

    return img


# ---------------------------------------------------------------------------
# 3. Seamless dark tiles (bg-wood-header <= 54, bg-panel-weave <= 46)
# ---------------------------------------------------------------------------

def make_bg_wood_header() -> Image.Image:
    """Rich warm mahogany-walnut carved paneling with subtle grain & gold inlay trim (max_rgb <= 54)."""
    w, h = 64, 32
    img = Image.new("RGBA", (w, h), (22, 11, 8, 255))
    px = img.load()

    groove = rgba("#120A08")      # (18, 10, 8)
    mahog_0 = rgba("#1D0F0B")     # (29, 15, 11)
    mahog_1 = rgba("#26140F")     # (38, 20, 15)
    mahog_2 = rgba("#2F1912")     # (47, 25, 18)
    mahog_3 = rgba("#361E15")     # (54, 30, 21)
    inlay_d = rgba("#291E0D")     # (41, 30, 13)
    inlay_g = rgba("#362A13")     # (54, 42, 19) <= 54

    # 2 tall carved mahogany wainscot courses (16px high each) with gold inlay border
    seams = [(0, 32), (16, 48)]
    for course in range(2):
        y0 = course * 16
        s1, s2 = seams[course]
        for dy in range(16):
            yy = y0 + dy
            for xx in range(w):
                if dy == 0 or xx == s1 or xx == s2:
                    px[xx, yy] = groove
                elif dy == 1 or xx == (s1 + 1) % w or xx == (s2 + 1) % w:
                    px[xx, yy] = mahog_3
                elif dy == 15 or xx == (s1 - 1) % w or xx == (s2 - 1) % w:
                    px[xx, yy] = mahog_0
                elif dy in (3, 12):
                    # Subtle gold inlay hairline inside panel
                    px[xx, yy] = inlay_g if (xx % 4 != 0) else inlay_d
                else:
                    wave = int(round(math.sin((xx + course * 17) * 2 * math.pi / 32.0) * 1.25))
                    band = (dy + wave + (hash2(xx // 3, course, 19) % 2)) % 5
                    if band == 0:
                        px[xx, yy] = mahog_0
                    elif band in (1, 2):
                        px[xx, yy] = mahog_1
                    elif band == 3:
                        px[xx, yy] = mahog_2
                    else:
                        px[xx, yy] = mahog_3

        # Gold corner inlay studs flanking seams
        for seam in (s1, s2):
            for ny in (y0 + 5, y0 + 10):
                for off in (-3, 3):
                    nx = (seam + off) % w
                    px[nx, ny] = inlay_g
                    px[(nx + 1) % w, ny] = inlay_d

    assert_dark_tile(img, "bg-wood-header", max_rgb=54)
    return img


def make_bg_panel_weave() -> Image.Image:
    """Sleek FF6-inspired deep midnight-indigo/twilight-plum velvet weave (max_rgb <= 46)."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (23, 19, 38, 255))
    px = img.load()

    c0 = rgba("#141021")  # (20, 16, 33) - deep recess
    c1 = rgba("#171326")  # (23, 19, 38) - velvet base
    c2 = rgba("#1B162C")  # (27, 22, 44) - twill sheen
    c3 = rgba("#201A30")  # (32, 26, 48) -> wait: 48 <= 48, let's keep <= 46: #1E182E (30,24,46)
    c3 = rgba("#1E182E")  # (30, 24, 46)

    # Subtle 8x8 diamond-damask silk twill weave
    for y in range(h):
        for x in range(w):
            dx = abs((x % 8) - 4)
            dy = abs((y % 8) - 4)
            manh = dx + dy
            if manh == 0:
                px[x, y] = c3
            elif manh == 2:
                px[x, y] = c2
            elif manh == 4:
                px[x, y] = c0 if ((x + y) & 1) else c1
            elif (x + y) % 4 == 0:
                px[x, y] = c2
            else:
                px[x, y] = c1

    assert_dark_tile(img, "bg-panel-weave", max_rgb=46)
    return img


# ---------------------------------------------------------------------------
# 4. Lush 16-bit SNES Art Primitives (Zero Blur, Zero Anti-Aliasing, Zero Cyan)
# ---------------------------------------------------------------------------

FOLIAGE_EMERALD: tuple[Color, Color, Color, Color, Color] = (
    rgba("#0B2219"),  # 0: deepest shadow crevice
    rgba("#123826"),  # 1: rich shaded canopy
    rgba("#1E6338"),  # 2: deep forest
    rgba("#34964E"),  # 3: vibrant emerald
    rgba("#68C962"),  # 4: sunlit golden-green
)

FOLIAGE_AUTUMN: tuple[Color, Color, Color, Color, Color] = (
    rgba("#2B110D"),  # 0: deepest shadow
    rgba("#5E2417"),  # 1: shaded umber
    rgba("#A84E24"),  # 2: warm autumn-amber
    rgba("#D67E36"),  # 3: bright amber-gold
    rgba("#F0B254"),  # 4: sunlit golden-amber
)

BARK_COLORS: tuple[Color, Color, Color] = (
    rgba("#331F16"),  # shadow
    rgba("#4A2E20"),  # dark bark
    rgba("#6E4730"),  # warm bark highlight
)


def draw_star(px: object, w: int, h: int, x: int, y: int, kind: int) -> None:
    bright = rgba("#FFF2C4")
    warm = rgba("#D8C89E")
    dim = rgba("#8B80B5")
    if kind == 0:
        put(px, w, h, x, y, bright)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            put(px, w, h, x + dx, y + dy, warm)
    elif kind == 1:
        put(px, w, h, x, y, warm)
    else:
        put(px, w, h, x, y, dim)


def draw_ringed_moon(px: object, w: int, h: int, mx: int, my: int, r: int = 8) -> None:
    """Glowing golden ringed crescent moon with Bayer-dithered warm halo."""
    moon_shadow = rgba("#8F6822")
    moon_gold = rgba("#D8A842")
    moon_hi = rgba("#F3CF72")
    moon_core = rgba("#FFF4C8")
    halo_col = rgba("#543A5E")

    # Subtle Bayer-dithered outer atmospheric halo (never smooth alpha)
    halo_r = r + 6
    for dy in range(-halo_r, halo_r + 1):
        for dx in range(-halo_r, halo_r + 1):
            d = math.hypot(dx, dy)
            if r < d <= halo_r:
                falloff = 1.0 - (d - r) / 6.0
                if falloff * 0.45 > bayer_thresh(mx + dx, my + dy):
                    cur = get_px(px, w, h, mx + dx, my + dy)
                    if cur[3] > 0:
                        # Blend discretely toward warm plum halo by picking halo_col on dark sky
                        if cur[0] < halo_col[0] + 18 and cur[2] < 100:
                            put(px, w, h, mx + dx, my + dy, halo_col)

    r2 = r * r
    cut_dx = max(2, int(round(r * 0.38)))
    cut_dy = max(1, int(round(r * 0.14)))
    cut_r2 = int(round((r * 0.78) ** 2))
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r2:
                c_d2 = (dx - cut_dx) * (dx - cut_dx) + (dy - cut_dy) * (dy - cut_dy)
                if c_d2 > cut_r2:
                    if d2 <= int(r2 * 0.55) and dx < 0:
                        c = moon_core
                    elif dx < int(r * 0.25):
                        c = moon_hi
                    else:
                        c = moon_gold
                    put(px, w, h, mx + dx, my + dy, c)
                elif d2 <= int(r2 * 0.88):
                    put(px, w, h, mx + dx, my + dy, rgba("#281F45"))

    # Tilted planetary ring (behind sphere on upper-back, in front on lower-front)
    ring_span = int(round(r * 1.55))
    for rx in range(-ring_span, ring_span + 1):
        ry = int(round(rx * 0.28))
        in_disk = (rx * rx + (ry + 1) * (ry + 1)) <= r2
        if not in_disk or ry >= 0:
            c = moon_hi if rx < 0 else moon_shadow
            put(px, w, h, mx + rx, my + ry + 1, c)
            if not in_disk and abs(rx) > int(r * 0.85):
                put(px, w, h, mx + rx, my + ry, moon_gold if rx < 0 else moon_shadow)


def draw_snes_cloud(
    px: object,
    w: int,
    h: int,
    cx: int,
    cy: int,
    lobes: list[tuple[int, int, int]],
    style: str = "sunset",
) -> None:
    """SMB3 / Chrono Trigger puffy layered pixel cloud with warm apricot-gold tops & dusky violet undersides."""
    if style == "sunset":
        hi = rgba("#E6B87A")
        mid_top = rgba("#C98C5E")
        body = rgba("#7D577A")
        under = rgba("#4E3D73")
        deep = rgba("#382B59")
    else:
        hi = rgba("#9E7B9C")
        mid_top = rgba("#785C8A")
        body = rgba("#4E3D73")
        under = rgba("#382B59")
        deep = rgba("#261D42")

    # Collect covered pixels with lobe-relative vertical position
    mask: dict[tuple[int, int], float] = {}
    min_x, max_x = w, -1
    min_y, max_y = h, -1
    for ldx, ldy, lr in lobes:
        lx, ly = cx + ldx, cy + ldy
        for dy in range(-lr, lr + 1):
            for dx in range(-lr, lr + 1):
                # Slightly flattened bottom for classic SNES cloud bank
                eff_dy = dy * 1.15 if dy > 0 else dy
                if dx * dx + eff_dy * eff_dy <= lr * lr + 1:
                    px_x, px_y = lx + dx, ly + dy
                    if 0 <= px_x < w and 0 <= px_y < h:
                        # Normalized vertical score within this lobe (-1 top .. +1 bottom)
                        rel = dy / max(1, lr)
                        prev = mask.get((px_x, px_y))
                        if prev is None or rel < prev:
                            mask[(px_x, px_y)] = rel
                        if px_x < min_x:
                            min_x = px_x
                        if px_x > max_x:
                            max_x = px_x
                        if px_y < min_y:
                            min_y = px_y
                        if px_y > max_y:
                            max_y = px_y

    if not mask:
        return

    span_y = max(1, max_y - min_y)
    for (x, y), lobe_rel in mask.items():
        # Check if pixel sits on outer top/bottom rim
        above = (x, y - 1) in mask
        below = (x, y + 1) in mask
        left = (x - 1, y) in mask
        global_rel = (y - min_y) / span_y

        if not below:
            c = deep
        elif not above or (not left and global_rel < 0.45):
            c = hi
        elif global_rel < 0.28 or lobe_rel < -0.45:
            c = hi if (lobe_rel < -0.58) else mid_top
        elif global_rel < 0.52:
            c = mid_top if bayer_thresh(x, y) < 0.35 else body
        elif global_rel < 0.78:
            c = body if lobe_rel < 0.25 else under
        else:
            c = under if bayer_thresh(x, y) < 0.65 else deep
        put(px, w, h, x, y, c)


def draw_leaf_puff(
    px: object,
    w: int,
    h: int,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: tuple[Color, Color, Color, Color, Color],
    seed: int = 0,
    light_bias: float = 0.0,
) -> None:
    """Draw a scalloped SNES leaf cluster puff (no smooth ovals or jagged triangles)."""
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            nx = dx / max(1.0, rx)
            ny = dy / max(1.0, ry)
            # Scalloped leafy silhouette perturbation
            ang = math.atan2(ny, nx)
            scallop = 0.14 * math.sin(ang * 5.0 + (seed % 7)) + 0.08 * math.cos(ang * 9.0 - seed)
            dist = math.hypot(nx, ny) - scallop
            if dist <= 1.0:
                x, y = cx + dx, cy + dy
                # Light vector from top-left (-0.55, -0.75)
                lit = (-0.55 * nx - 0.75 * ny) + light_bias
                # Micro leaf cluster mottling
                n = hash2(x // 2, y // 2, seed) % 7
                if dist > 0.86 and ny > 0.15:
                    c = ramp[0]
                elif dist > 0.88 and lit < 0.1:
                    c = ramp[1]
                elif lit > 0.42 or (lit > 0.24 and n in (0, 1)):
                    c = ramp[4]
                elif lit > 0.05 or (lit > -0.10 and n in (0, 2)):
                    c = ramp[3]
                elif lit > -0.35:
                    c = ramp[2]
                else:
                    c = ramp[1]
                put(px, w, h, x, y, c)


def draw_organic_tree(
    px: object,
    w: int,
    h: int,
    cx: int,
    base_y: int,
    scale: float = 1.0,
    autumn: bool = False,
    seed: int = 0,
) -> None:
    """Lush organic multi-puff RPG oak/broadleaf tree with gnarled bark trunk."""
    ramp = FOLIAGE_AUTUMN if autumn else FOLIAGE_EMERALD
    bark_d, bark_m, bark_l = BARK_COLORS

    trunk_h = max(4, int(round(11 * scale)))
    trunk_hw = max(1, int(round(2.2 * scale)))

    # Trunk with flared roots
    for dy in range(trunk_h):
        y = base_y - dy
        flare = 1 if dy <= 1 else 0
        for dx in range(-trunk_hw - flare, trunk_hw + flare + 1):
            if dx == -trunk_hw - flare:
                c = bark_l
            elif dx >= trunk_hw:
                c = bark_d
            else:
                c = bark_m if (hash2(cx + dx, y, seed) % 3) else bark_l
            put(px, w, h, cx + dx, y, c)

    # Crown center above trunk
    crown_y = base_y - trunk_h - int(round(5 * scale))
    r_main = max(4, int(round(7.5 * scale)))
    r_side = max(3, int(round(6.0 * scale)))
    r_top = max(3, int(round(5.8 * scale)))

    # Overlapping scalloped leaf-cluster puffs (back/bottom -> front/top)
    puffs = [
        (0, int(round(3 * scale)), r_main + 1, int(round(r_main * 0.72)), -0.30),
        (-int(round(6 * scale)), int(round(1 * scale)), r_side, int(round(r_side * 0.82)), 0.05),
        (int(round(6 * scale)), int(round(1 * scale)), r_side, int(round(r_side * 0.82)), -0.15),
        (-int(round(3 * scale)), -int(round(3 * scale)), r_top, int(round(r_top * 0.84)), 0.20),
        (int(round(3 * scale)), -int(round(2 * scale)), r_top, int(round(r_top * 0.82)), 0.05),
        (0, -int(round(5 * scale)), r_top, int(round(r_top * 0.80)), 0.25),
    ]
    for idx, (ox, oy, rx, ry, bias) in enumerate(puffs):
        draw_leaf_puff(
            px, w, h,
            cx + ox, crown_y + oy,
            rx, ry,
            ramp,
            seed=seed + idx * 17,
            light_bias=bias,
        )


def draw_lush_pine(
    px: object,
    w: int,
    h: int,
    cx: int,
    base_y: int,
    height: int,
    half_w: int,
    seed: int = 0,
) -> None:
    """Scalloped multi-bough Chrono-Trigger style evergreen pine (no jagged triangles)."""
    ramp = FOLIAGE_EMERALD
    bark_d, bark_m, bark_l = BARK_COLORS

    for y in range(base_y - 3, base_y + 1):
        put(px, w, h, cx - 1, y, bark_l)
        put(px, w, h, cx, y, bark_m)
        put(px, w, h, cx + 1, y, bark_d)

    tiers = max(3, min(5, height // 7))
    top_y = base_y - height
    foliage_h = max(8, height - 3)
    for t_idx in range(tiers):
        frac = (t_idx + 1) / tiers
        ty = top_y + int(round((t_idx / tiers) * foliage_h)) + 2
        tier_hw = max(3, int(round(half_w * (0.38 + 0.62 * frac))))
        tier_ry = max(2, int(round(foliage_h / (tiers * 1.35))))
        # Three overlapping drooping bough lobes per tier (left, right, center)
        draw_leaf_puff(px, w, h, cx - tier_hw // 2, ty + 1, max(2, tier_hw // 2 + 1), tier_ry, ramp, seed + t_idx * 11, light_bias=0.10)
        draw_leaf_puff(px, w, h, cx + tier_hw // 2, ty + 1, max(2, tier_hw // 2 + 1), tier_ry, ramp, seed + t_idx * 13, light_bias=-0.18)
        draw_leaf_puff(px, w, h, cx, ty, max(2, int(tier_hw * 0.58)), tier_ry, ramp, seed + t_idx * 19, light_bias=0.15)


def draw_bush(
    px: object,
    w: int,
    h: int,
    cx: int,
    base_y: int,
    rx: int,
    ry: int,
    seed: int = 0,
    flowers: bool = False,
) -> None:
    draw_leaf_puff(px, w, h, cx - rx // 2, base_y - ry + 1, max(2, rx // 2 + 1), ry, FOLIAGE_EMERALD, seed + 1, light_bias=0.1)
    draw_leaf_puff(px, w, h, cx + rx // 2, base_y - ry + 1, max(2, rx // 2 + 1), ry, FOLIAGE_EMERALD, seed + 2, light_bias=-0.15)
    draw_leaf_puff(px, w, h, cx, base_y - ry, max(2, int(rx * 0.65)), ry, FOLIAGE_EMERALD, seed + 3, light_bias=0.15)
    if flowers:
        for i in range(3):
            fx = cx - rx // 2 + (hash2(cx, i, seed) % max(2, rx))
            fy = base_y - ry - (hash2(i, cx, seed) % max(1, ry))
            put(px, w, h, fx, fy, rgba("#F3CF72") if i % 2 == 0 else rgba("#E8745B"))


def draw_campfire(px: object, w: int, h: int, cx: int, ground_y: int, embers: bool = True) -> None:
    stone_d = rgba("#2D2838")
    stone_m = rgba("#4E475C")
    stone_l = rgba("#726982")
    log_d = rgba("#331E14")
    log_l = rgba("#593624")
    f_red = rgba("#D95338")
    f_org = rgba("#EB8934")
    f_gold = rgba("#F3CF72")
    f_core = rgba("#FFF5CC")

    glow_a = rgba("#54311B")
    glow_b = rgba("#734422")
    for dx in range(-9, 10):
        for dy in range(-1, 3):
            if dx * dx + dy * dy * 4 <= 80:
                put(px, w, h, cx + dx, ground_y + dy, glow_b if abs(dx) < 5 else glow_a)

    for dx in range(-4, 5):
        put(px, w, h, cx + dx, ground_y, log_d if dx % 2 == 0 else log_l)
    for dx, c in ((-5, stone_d), (-4, stone_m), (-2, stone_l), (0, stone_m), (2, stone_l), (4, stone_m), (5, stone_d)):
        put(px, w, h, cx + dx, ground_y + 1, c)

    flame = [
        (0, -8, f_gold),
        (-2, -7, f_org), (2, -6, f_gold),
        (-1, -5, f_org), (0, -5, f_gold), (1, -5, f_org),
        (-2, -4, f_red), (-1, -4, f_org), (0, -4, f_core), (1, -4, f_gold), (2, -4, f_red),
        (-2, -3, f_red), (-1, -3, f_gold), (0, -3, f_core), (1, -3, f_core), (2, -3, f_org),
        (-3, -2, f_red), (-2, -2, f_org), (-1, -2, f_core), (0, -2, f_core), (1, -2, f_gold), (2, -2, f_org), (3, -2, f_red),
        (-2, -1, f_red), (-1, -1, f_gold), (0, -1, f_core), (1, -1, f_gold), (2, -1, f_red),
    ]
    for dx, dy, c in flame:
        put(px, w, h, cx + dx, ground_y + dy, c)

    if embers:
        for ex, ey, ec in ((-3, -11, f_org), (2, -12, f_gold), (-1, -14, f_gold), (4, -10, f_red)):
            put(px, w, h, cx + ex, ground_y + ey, ec)


def draw_cliffside_castle(px: object, w: int, h: int, cx: int, base_y: int, scale: float = 1.0) -> None:
    """Dramatic silhouetted cliffside citadel with twin turrets, central spire & glowing slits."""
    cas_d = rgba("#151126")
    cas_m = rgba("#201A38")
    cas_l = rgba("#302854")
    win_g = rgba("#D8A842")
    win_b = rgba("#F3CF72")

    s = scale
    crag_h = int(round(26 * s))
    half_keep = int(round(11 * s))

    # Rocky bluff pedestal
    for dy in range(crag_h):
        y = base_y - crag_h + dy
        crag_l = cx - int(round(20 * s)) - dy // 4 - (hash2(y, 1, 13) % 2)
        crag_r = cx + int(round(20 * s)) + dy // 4 + (hash2(y, 2, 17) % 2)
        for x in range(crag_l, crag_r + 1):
            n = hash2(x, y, 31)
            if x < crag_l + 4 or (n % 11 == 0 and x < cx):
                put(px, w, h, x, y, cas_l)
            elif x > crag_r - 5 or (n % 9 == 0 and x > cx):
                put(px, w, h, x, y, cas_d)
            else:
                put(px, w, h, x, y, cas_m)

    keep_top = base_y - crag_h - int(round(24 * s))
    keep_bot = base_y - crag_h
    fill_rect(px, w, h, cx - half_keep, keep_top, cx + half_keep, keep_bot, cas_m)
    fill_rect(px, w, h, cx - half_keep, keep_top, cx - half_keep + 3, keep_bot, cas_l)
    fill_rect(px, w, h, cx + half_keep - 3, keep_top, cx + half_keep, keep_bot, cas_d)

    # Central spire (tapers UP to sharp point at top)
    spire_h = int(round(13 * s))
    for dy in range(spire_h):
        span = dy // 2
        y = keep_top - spire_h + dy
        fill_rect(px, w, h, cx - span, y, cx + span, y, cas_m if span > 1 else cas_l)
    put(px, w, h, cx, keep_top - spire_h - 1, win_g)

    # Flanking turrets + battlements
    tur_top = keep_top + int(round(5 * s))
    fill_rect(px, w, h, cx - half_keep - int(round(8 * s)), tur_top, cx - half_keep - 1, keep_bot, cas_m)
    fill_rect(px, w, h, cx + half_keep + 1, tur_top - 1, cx + half_keep + int(round(8 * s)), keep_bot, cas_d)
    for bx in range(cx - half_keep - int(round(8 * s)), cx + half_keep + int(round(9 * s)), 3):
        by = keep_top - 2 if (cx - half_keep <= bx <= cx + half_keep) else tur_top - 2
        fill_rect(px, w, h, bx, by, bx + 1, by + 1, cas_l)

    # Warm glowing castle window slits
    for ox, oy in ((-15, 9), (-4, 5), (0, 4), (4, 5), (0, 12), (15, 9)):
        wx = cx + int(round(ox * s))
        wy = keep_top + int(round(oy * s))
        put(px, w, h, wx, wy, win_b)
        put(px, w, h, wx, wy + 1, win_g)


def draw_mountain_range(
    px: object,
    w: int,
    h: int,
    peaks: list[tuple[int, int]],
    y_bottom: int,
    col_lit: Color,
    col_mid: Color,
    col_dark: Color,
    seed: int = 77,
) -> None:
    ridge_y = [peaks[0][1]] * w
    for i in range(len(peaks) - 1):
        x0, y0 = peaks[i]
        x1, y1 = peaks[i + 1]
        for x in range(max(0, x0), min(w, x1)):
            t = (x - x0) / max(1, x1 - x0)
            ridge_y[x] = int(round(y0 + (y1 - y0) * t + ((hash2(x, i, seed) % 3) - 1)))

    for x in range(w):
        ry = ridge_y[x]
        slope = ridge_y[min(w - 1, x + 2)] - ridge_y[max(0, x - 2)]
        for y in range(ry, min(h, y_bottom)):
            if y == ry:
                put(px, w, h, x, y, col_lit if slope >= 0 else col_mid)
            elif slope > 0 and (y - ry) < 12:
                put(px, w, h, x, y, bayer_pick(x, y, (y - ry) / 12.0, [col_lit, col_mid]))
            else:
                put(px, w, h, x, y, bayer_pick(x, y, min(1.0, (y - ry) / 22.0), [col_mid, col_dark]))


def draw_village_inn(
    px: object,
    w: int,
    h: int,
    x0: int,
    base_y: int,
    scale: float = 1.0,
) -> None:
    """Storybook half-timbered RPG inn with gabled terracotta roof, flower boxes & tavern sign."""
    plaster_l = rgba("#CFB992")
    plaster_d = rgba("#A38C66")
    timber = rgba("#3D281D")
    timber_l = rgba("#5E3E2C")
    roof_0 = rgba("#6E231C")
    roof_1 = rgba("#9E3325")
    roof_2 = rgba("#C44B33")
    roof_3 = rgba("#DE744E")
    win_g = rgba("#F3CF72")
    win_c = rgba("#FFF2B8")
    stone_d = rgba("#332D3D")
    stone_l = rgba("#4E455C")

    bw = int(round(52 * scale))
    bh = int(round(25 * scale))
    x1 = x0 + bw
    top_wall = base_y - bh

    # Chimney + drifting pixel smoke
    ch_x = x1 - int(round(12 * scale))
    fill_rect(px, w, h, ch_x, top_wall - int(round(22 * scale)), ch_x + 5, top_wall - 2, rgba("#3D374A"))
    fill_rect(px, w, h, ch_x - 1, top_wall - int(round(23 * scale)), ch_x + 6, top_wall - int(round(22 * scale)), rgba("#5B526B"))
    for k, (sx, sy, sc) in enumerate((
        (ch_x + 2, top_wall - int(round(26 * scale)), rgba("#635778")),
        (ch_x + 4, top_wall - int(round(29 * scale)), rgba("#564B6B")),
        (ch_x + 6, top_wall - int(round(32 * scale)), rgba("#483F5C")),
        (ch_x + 9, top_wall - int(round(35 * scale)), rgba("#3B334D")),
    )):
        fill_rect(px, w, h, sx, sy, sx + 2, sy + 1, sc)

    # Plaster wall & stone foundation
    fill_rect(px, w, h, x0, top_wall, x1, base_y, plaster_l)
    fill_rect(px, w, h, x0, top_wall, x1, top_wall + 2, plaster_d)
    for x in range(x0, x1 + 1):
        for y in range(base_y - 4, base_y + 1):
            put(px, w, h, x, y, stone_l if (x + y) % 3 else stone_d)

    # Oak timber framing
    for frac in (0.0, 0.34, 0.66, 0.98):
        bx = x0 + int(round(bw * frac))
        fill_rect(px, w, h, bx, top_wall, bx + 1, base_y - 4, timber)
    fill_rect(px, w, h, x0, top_wall + bh // 2 - 2, x1, top_wall + bh // 2 - 1, timber)
    fill_rect(px, w, h, x0, base_y - 5, x1, base_y - 4, timber)

    # Pitched terracotta shingle roof
    roof_h = int(round(17 * scale))
    roof_top = top_wall - roof_h + 1
    gable_cx = x0 + int(round(11 * scale))
    for dy in range(roof_h):
        y = roof_top + dy
        lx = max(x0 - 5, gable_cx - dy)
        rx = min(x1 + 5, x1 - int(round(12 * scale)) + dy)
        for x in range(lx, rx + 1):
            shingle = (x + (dy // 2) * 3) % 4
            if dy in (0, 1):
                c = roof_3
            elif dy == roof_h - 1:
                c = roof_0
            else:
                c = roof_2 if shingle == 0 else (roof_1 if shingle in (1, 2) else roof_0)
            put(px, w, h, x, y, c)

    # Front gable triangle
    gable_h = roof_h - 2
    for dy in range(gable_h):
        y = roof_top + 2 + dy
        fill_rect(px, w, h, gable_cx - dy, y, gable_cx + dy, y, plaster_l if dy > 2 else roof_3)
        put(px, w, h, gable_cx - dy, y, timber_l)
        put(px, w, h, gable_cx + dy, y, timber_l)

    # Glowing mullioned windows + flower boxes
    win_xs = (x0 + int(round(6 * scale)), x1 - int(round(13 * scale)))
    for wx in win_xs:
        wy = top_wall + 4
        fill_rect(px, w, h, wx, wy, wx + 6, wy + 5, timber)
        fill_rect(px, w, h, wx + 1, wy + 1, wx + 5, wy + 4, win_g)
        fill_rect(px, w, h, wx + 2, wy + 2, wx + 4, wy + 3, win_c)
        fill_rect(px, w, h, wx + 3, wy + 1, wx + 3, wy + 4, timber)
        fill_rect(px, w, h, wx + 1, wy + 2, wx + 5, wy + 2, timber)
        # Flower box
        fill_rect(px, w, h, wx, wy + 6, wx + 6, wy + 7, timber_l)
        put(px, w, h, wx + 1, wy + 5, rgba("#34964E"))
        put(px, w, h, wx + 2, wy + 5, rgba("#E8745B"))
        put(px, w, h, wx + 4, wy + 5, rgba("#F3CF72"))
        put(px, w, h, wx + 5, wy + 5, rgba("#34964E"))

    # Arched oak door + porch lantern + hanging tavern sign
    dx = x0 + bw // 2 - 3
    fill_rect(px, w, h, dx, base_y - 12, dx + 6, base_y, timber)
    fill_rect(px, w, h, dx + 1, base_y - 11, dx + 5, base_y, timber_l)
    put(px, w, h, dx + 4, base_y - 6, win_g)
    # Porch lantern
    fill_rect(px, w, h, dx - 3, base_y - 11, dx - 2, base_y - 9, win_c)
    # Hanging tavern sign on right post
    sx = dx + 10
    fill_rect(px, w, h, sx, top_wall + 3, sx + 4, top_wall + 3, rgba("#2E242B"))
    fill_rect(px, w, h, sx + 1, top_wall + 4, sx + 4, top_wall + 7, rgba("#BA872C"))
    fill_rect(px, w, h, sx + 2, top_wall + 5, sx + 3, top_wall + 6, win_c)


def draw_streetlamp(px: object, w: int, h: int, x: int, base_y: int, height: int = 16) -> None:
    iron_d = rgba("#1A1524")
    iron_l = rgba("#423A52")
    top_y = base_y - height
    fill_rect(px, w, h, x - 1, base_y - 2, x + 1, base_y, iron_d)
    for y in range(top_y + 3, base_y - 1):
        put(px, w, h, x, y, iron_l if y % 2 == 0 else iron_d)
    # Lantern hood & warm core
    fill_rect(px, w, h, x - 2, top_y, x + 2, top_y, iron_d)
    fill_rect(px, w, h, x - 1, top_y + 1, x + 1, top_y + 3, rgba("#F3CF72"))
    put(px, w, h, x, top_y + 2, rgba("#FFF5CC"))
    fill_rect(px, w, h, x - 1, top_y + 4, x + 1, top_y + 4, iron_d)
    # Subtle pixel sparkle aura
    for dx, dy in ((-3, 1), (3, 1), (-2, -1), (2, -1), (-2, 4), (2, 4)):
        if hash2(x + dx, top_y + dy, 91) % 2 == 0:
            put(px, w, h, x + dx, top_y + 2 + dy, rgba("#8F6822"))


# ---------------------------------------------------------------------------
# 4b. HD-2D Diorama Lighting, Lantern Pools, Fireflies & Foreground Framing
# ---------------------------------------------------------------------------

def _shift_pixel_warm(
    px: object,
    w: int,
    h: int,
    x: int,
    y: int,
    dr: int,
    dg: int,
    db: int,
    max_r: int = 248,
    max_g: int = 232,
    max_b: int = 210,
) -> None:
    if not (0 <= x < w and 0 <= y < h):
        return
    r, g, b, a = px[x, y]  # type: ignore[index]
    if a <= 128:
        return
    px[x, y] = (  # type: ignore[index]
        max(0, min(max_r, r + dr)),
        max(0, min(max_g, g + dg)),
        max(0, min(max_b, b + db)),
        a,
    )


def apply_hd2d_light_shafts(
    px: object,
    w: int,
    h: int,
    rays: list[tuple[float, float, float, float]],
    y_max: int,
) -> None:
    """Apply crisp Bayer-dithered diagonal golden/moonlit pixel light shafts (zero blur)."""
    for y in range(max(0, min(h, y_max))):
        # Gentle vertical fade so upper stars and very bottom edge stay crisp
        v_top = min(1.0, (y + 4) / 22.0)
        v_bot = 1.0 - 0.30 * (y / float(max(1, y_max)))
        v_env = v_top * v_bot
        for x in range(w):
            r, g, b, a = px[x, y]  # type: ignore[index]
            if a <= 128:
                continue
            # Leave bright moon, stars, and fire cores unshifted
            if r > 232 and g > 215:
                continue
            best = 0.0
            for x_top, slope, half_w, strength in rays:
                cx = x_top + slope * y
                dist = abs(x - cx) / max(1.0, half_w)
                if dist < 1.0:
                    band = (1.0 - dist * dist) * strength * v_env
                    if band > best:
                        best = band
            if best <= 0.02:
                continue
            thresh = bayer_thresh(x, y)
            if best > 0.48 and best * 0.94 > thresh:
                _shift_pixel_warm(px, w, h, x, y, 16, 13, 5)
            elif best > thresh:
                _shift_pixel_warm(px, w, h, x, y, 10, 8, 3)


def apply_warm_lantern_pool(
    px: object,
    w: int,
    h: int,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    intensity: float = 1.0,
) -> None:
    """Paint crisp concentric stepped Bayer-dithered warm golden lantern ground pools."""
    rip_gold = rgba("#D8A842")
    rip_hi = rgba("#F3CF72")
    for y in range(max(0, cy - ry), min(h, cy + ry + 1)):
        for x in range(max(0, cx - rx), min(w, cx + rx + 1)):
            d = math.hypot((x - cx) / max(1.0, rx), (y - cy) / max(1.0, ry))
            if d >= 1.0:
                continue
            r, g, b, a = px[x, y]  # type: ignore[index]
            if a <= 128:
                continue
            # Sapphire water inside pool gets warm golden ripple highlights (zero cyan)
            if b > r + 18 and b > g + 10:
                if d < 0.80 and (y % 2 == 0) and (hash2(x // 2, y, cx * 7 + cy) % 5 == 0):
                    px[x, y] = rip_hi if d < 0.42 else rip_gold  # type: ignore[index]
                elif d < 0.72 and ((1.0 - d) * 0.75 > bayer_thresh(x, y)):
                    _shift_pixel_warm(px, w, h, x, y, 10, 7, -3)
                continue

            # Preserve crisp mortar joints and dark outlines with subtler warming
            is_mortar = (r + g + b) < 120 and abs(r - b) < 18
            scale = 0.35 * intensity if is_mortar else intensity
            thresh = bayer_thresh(x, y)

            if d < 0.36:
                _shift_pixel_warm(
                    px, w, h, x, y,
                    int(round(50 * scale)), int(round(36 * scale)), int(round(4 * scale)),
                )
            elif d < 0.70:
                t = 1.0 - (d - 0.36) / 0.34
                if t > thresh:
                    _shift_pixel_warm(
                        px, w, h, x, y,
                        int(round(38 * scale)), int(round(27 * scale)), int(round(3 * scale)),
                    )
                else:
                    _shift_pixel_warm(
                        px, w, h, x, y,
                        int(round(22 * scale)), int(round(15 * scale)), int(round(2 * scale)),
                    )
            else:
                t = (1.0 - d) / 0.30
                if t * 0.88 > thresh:
                    _shift_pixel_warm(
                        px, w, h, x, y,
                        int(round(18 * scale)), int(round(12 * scale)), int(round(1 * scale)),
                    )


def scatter_fireflies(
    px: object,
    w: int,
    h: int,
    points: list[tuple[int, int, bool]],
) -> None:
    """Place crisp 1px-2px golden firefly & light-mote sparkles (no blur)."""
    core = rgba("#FFF4C8")
    gold = rgba("#F3CF72")
    amber = rgba("#D8A842")
    for x, y, hero in points:
        put(px, w, h, x, y, core)
        if hero:
            put(px, w, h, x + 1, y, gold)
            put(px, w, h, x, y + 1, amber)
        else:
            put(px, w, h, x + 1, y, amber)


def draw_foreground_diorama_foliage(
    px: object,
    w: int,
    h: int,
    span_w: int,
    max_h: int,
    seed: int = 101,
) -> None:
    """Frame bottom-left and bottom-right corners with dark silhouette leaves & swaying blades."""
    c_deep = rgba("#091410")
    c_mid = rgba("#0F2119")
    c_edge = rgba("#163022")

    def draw_dark_puff(cx: int, cy: int, rx: int, ry: int, pseed: int, inward_dir: int) -> None:
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                nx = dx / max(1.0, rx)
                ny = dy / max(1.0, ry)
                ang = math.atan2(ny, nx)
                scallop = 0.15 * math.sin(ang * 5.0 + (pseed % 7)) + 0.08 * math.cos(ang * 8.0 - pseed)
                dist = math.hypot(nx, ny) - scallop
                if dist <= 1.0:
                    x, y = cx + dx, cy + dy
                    # Rim-highlight only along inward/upper leaf tips catching light
                    facing = (dx * inward_dir >= 0 and dy <= 0)
                    if dist > 0.80 and facing:
                        col = c_edge
                    elif dist > 0.62 and (dy < 0 or (hash2(x, y, pseed) % 3 == 0)):
                        col = c_mid
                    else:
                        col = c_deep
                    put(px, w, h, x, y, col)

    def draw_blade(bx: int, by: int, height: int, curve: float, col_base: Color, col_tip: Color) -> None:
        for dy in range(height):
            t = dy / float(max(1, height - 1))
            ox = int(round(curve * (t ** 1.6)))
            yy = by - dy
            xx = bx + ox
            put(px, w, h, xx, yy, col_tip if t > 0.62 else col_base)
            if t < 0.45:
                put(px, w, h, xx + (1 if curve >= 0 else -1), yy, c_deep)

    # Left and right corner silhouettes
    for side in ("left", "right"):
        is_left = side == "left"
        inward = 1 if is_left else -1
        # Clustered overlapping dark foliage puffs tapering away from the corner
        cluster_specs = [
            (0.08, 0.14, 0.38, 0.36),
            (0.30, 0.10, 0.32, 0.28),
            (0.06, 0.48, 0.28, 0.30),
            (0.56, 0.06, 0.25, 0.20),
            (0.24, 0.32, 0.25, 0.24),
            (0.78, 0.03, 0.18, 0.15),
        ]
        for idx, (fx, fy, frx, fry) in enumerate(cluster_specs):
            cx = int(round(fx * span_w)) if is_left else (w - 1 - int(round(fx * span_w)))
            cy = h - 1 - int(round(fy * max_h))
            rx = max(4, int(round(frx * span_w)))
            ry = max(3, int(round(fry * max_h)))
            draw_dark_puff(cx, cy, rx, ry, seed + idx * 13 + (0 if is_left else 97), inward)

        # Swaying silhouette grass & fern blades rising out of the dark corner clusters
        blade_count = max(8, span_w // 5)
        for i in range(blade_count):
            frac = i / float(max(1, blade_count - 1))
            bx = int(round(frac * span_w * 1.05)) if is_left else (w - 1 - int(round(frac * span_w * 1.05)))
            base_y = h - 1 - int(round((1.0 - frac) * max_h * 0.28))
            bh = max(4, int(round(max_h * (0.28 + 0.52 * (1.0 - frac * 0.72)) * (0.8 + 0.3 * ((hash2(i, 3, seed) % 3) / 2.0)))))
            curve = inward * (1.8 + (hash2(i, 7, seed) % 4) * 0.7)
            draw_blade(bx, base_y, bh, curve, c_mid, c_edge if (i % 2 == 0) else c_mid)


# ---------------------------------------------------------------------------
# 5. Asset 1: bg-biome-overworld.png (480x270 -> 1440x810)
# ---------------------------------------------------------------------------

def make_bg_biome_overworld() -> Image.Image:
    w, h = 480, 270
    img = Image.new("RGBA", (w, h), rgba("#16122B"))
    px = img.load()

    # 1. Sky (rows 0..115): Bayer-dithered twilight-to-dusk enchanted gradient
    sky_ramp = [
        rgba("#16122B"),  # deep royal night indigo
        rgba("#20183B"),
        rgba("#271E4A"),  # violet dusk
        rgba("#362554"),
        rgba("#442D5C"),  # warm heather-plum
        rgba("#5E3A58"),
        rgba("#7A4A52"),  # golden-peach horizon
        rgba("#965E52"),
        rgba("#B07454"),
    ]
    for y in range(122):
        t = (y / 121.0) ** 1.12
        for x in range(w):
            px[x, y] = bayer_pick(x, y, t, sky_ramp)

    # Twinkling stars in upper sky (rows 3..58, avoiding moon area)
    for i in range(120):
        sx = (hash2(i, 7, 101) % (w - 6)) + 3
        sy = (hash2(i, 19, 202) % 54) + 3
        if 56 <= sx <= 104 and 14 <= sy <= 56:
            continue
        draw_star(px, w, h, sx, sy, i % 6)

    # Glowing golden ringed crescent moon upper-left
    draw_ringed_moon(px, w, h, 80, 34, r=13)

    # Stylized SMB3 / Chrono Trigger puffy layered pixel clouds
    cloud_specs = [
        (168, 42, [(-22, 3, 9), (-9, -1, 12), (6, -3, 13), (21, 1, 10), (33, 4, 7)], "sunset"),
        (286, 56, [(-16, 2, 8), (-4, -1, 10), (10, 0, 9), (22, 3, 7)], "sunset"),
        (398, 36, [(-26, 4, 10), (-11, 0, 13), (5, -2, 14), (22, 1, 11), (35, 4, 8)], "sunset"),
        (36, 74, [(-18, 2, 8), (-5, -1, 11), (10, 1, 9), (22, 3, 7)], "dusk"),
        (338, 80, [(-20, 3, 8), (-6, 0, 10), (9, 1, 9), (20, 3, 7)], "dusk"),
    ]
    for cx, cy, lobes, style in cloud_specs:
        draw_snes_cloud(px, w, h, cx, cy, lobes, style=style)

    # 2. Distant Mountains & Cliffside Castle (rows 75..155)
    # Far slate-indigo peaks
    far_peaks = [
        (0, 104), (36, 84), (72, 98), (112, 78), (154, 96), (196, 83),
        (242, 75), (288, 94), (332, 78), (376, 92), (420, 80), (456, 94), (480, 100),
    ]
    draw_mountain_range(
        px, w, h, far_peaks, 155,
        col_lit=rgba("#4A4173"),
        col_mid=rgba("#2E264F"),
        col_dark=rgba("#241E40"),
        seed=77,
    )

    # Cliffside citadel perched on central-left/center bluff (nodding to Neotales crest)
    draw_cliffside_castle(px, w, h, cx=242, base_y=124, scale=1.05)

    # Closer wooded indigo-slate mountain ridge (pure indigo-pine, zero cyan!)
    near_peaks = [
        (0, 122), (44, 102), (96, 118), (144, 104), (192, 122), (256, 108),
        (308, 120), (358, 99), (412, 116), (454, 104), (480, 114),
    ]
    draw_mountain_range(
        px, w, h, near_peaks, 165,
        col_lit=rgba("#2C3B4D"),   # slate-indigo highlight (H=213, safe!)
        col_mid=rgba("#1D2A3B"),   # deep indigo-slate (H=214, safe!)
        col_dark=rgba("#151F2E"),  # shadow (H=216, safe!)
        seed=131,
    )

    # Subtle distant horizon pine silhouette along near ridge foothills
    for tx in range(8, w, 12):
        if 86 <= tx <= 152 or 340 <= tx <= 400:
            continue
        draw_lush_pine(px, w, h, tx, 142 + (hash2(tx, 3, 19) % 7), 14 + (tx % 5), 5, seed=tx)

    # 3. Midground Rolling Woodland Valley (rows 135..210)
    # Three sweeping layered green hills
    hill_layers: list[tuple[object, tuple[Color, Color, Color]]] = [
        (lambda x: 146 + int(round(11 * math.sin(x * 0.014 + 0.6) + 5 * math.cos(x * 0.029))),
         (rgba("#163D28"), rgba("#1C4B30"), rgba("#245E3B"))),
        (lambda x: 164 + int(round(12 * math.sin(x * 0.017 + 2.4) + 6 * math.cos(x * 0.033))),
         (rgba("#1C4B30"), rgba("#286B3E"), rgba("#34824A"))),
        (lambda x: 184 + int(round(10 * math.sin(x * 0.015 + 4.1) + 4 * math.sin(x * 0.038))),
         (rgba("#245E3B"), rgba("#2E7845"), rgba("#388C4D"))),
    ]

    for layer_idx, (curve_fn, (h_dark, h_mid, h_lit)) in enumerate(hill_layers):
        for x in range(w):
            hy = curve_fn(x)
            for y in range(hy, 218):
                dy = y - hy
                if dy == 0:
                    put(px, w, h, x, y, h_lit)
                elif dy < 6:
                    put(px, w, h, x, y, h_lit if bayer_thresh(x, y) < (1.0 - dy / 6.0) else h_mid)
                elif dy < 16:
                    put(px, w, h, x, y, h_mid if bayer_thresh(x, y) < 0.72 else h_dark)
                else:
                    put(px, w, h, x, y, h_dark)

        # Dotted woodland groves along each rolling hill crest
        if layer_idx == 0:
            for tx in range(18, w - 16, 26):
                if 84 <= tx <= 152 or 342 <= tx <= 402:
                    continue
                hy = curve_fn(tx) + 4
                if hash2(tx, 9, 41) % 4 == 0:
                    draw_organic_tree(px, w, h, tx, hy, scale=0.72, autumn=(hash2(tx, 2, 11) % 3 == 0), seed=tx)
                else:
                    draw_lush_pine(px, w, h, tx, hy, 18, 6, seed=tx)
        elif layer_idx == 1:
            # Cozy village inn nestled on left hill
            draw_village_inn(px, w, h, x0=94, base_y=168, scale=0.92)
            # Stone watchtower & wooden windmill on right ridge
            # Watchtower (x=350..369, y=123..166) with masonry & slate cap
            st_d, st_m, st_l, st_hi = rgba("#262133"), rgba("#3B334D"), rgba("#524869"), rgba("#6B6085")
            fill_rect(px, w, h, 350, 134, 369, 166, st_m)
            fill_rect(px, w, h, 350, 134, 353, 166, st_l)
            fill_rect(px, w, h, 366, 134, 369, 166, st_d)
            for ty in range(136, 165, 4):
                for tx_off in range(351, 368, 5):
                    put(px, w, h, tx_off + ((ty // 4) % 2) * 2, ty, st_d)
                    put(px, w, h, tx_off + ((ty // 4) % 2) * 2 + 1, ty - 1, st_hi)
            # Crenellated stone overhang + conical slate roof
            fill_rect(px, w, h, 348, 131, 371, 134, st_l)
            for bx in range(348, 372, 4):
                fill_rect(px, w, h, bx, 129, bx + 2, 130, st_l)
            for dy in range(7):
                fill_rect(px, w, h, 359 - dy * 2, 123 + dy, 359 + dy * 2, 123 + dy, rgba("#254380") if dy % 2 else rgba("#1B3161"))
            put(px, w, h, 359, 122, rgba("#F3CF72"))
            fill_rect(px, w, h, 358, 141, 361, 146, rgba("#F3CF72"))
            put(px, w, h, 359, 142, rgba("#FFF4C8"))
            fill_rect(px, w, h, 357, 157, 362, 166, rgba("#4A2E20"))
            # Wooden Windmill (x=378..396, y=134..168)
            mill_d, mill_l = rgba("#4A2E20"), rgba("#6E4730")
            for dy in range(28):
                hw = 5 + dy // 7
                fill_rect(px, w, h, 386 - hw, 140 + dy, 386 + hw, 140 + dy, mill_l if dy % 4 else mill_d)
            # Conical roof
            for dy in range(8):
                fill_rect(px, w, h, 386 - dy, 133 + dy, 386 + dy, 133 + dy, rgba("#9E3325") if dy % 2 else rgba("#C44B33"))
            # Windmill cross sails
            for k in range(-13, 14):
                put(px, w, h, 386 + k, 144 + k // 2, rgba("#E6D4B0"))
                put(px, w, h, 386 + k, 144 + k // 2 + 1, rgba("#8C7758"))
                put(px, w, h, 386 - k // 2, 144 + k, rgba("#E6D4B0"))
                put(px, w, h, 386 - k // 2 + 1, 144 + k, rgba("#8C7758"))
            fill_rect(px, w, h, 384, 158, 388, 163, rgba("#F3CF72"))

            # Organic tree groves on mid-hill
            for tx, autumn in ((48, False), (68, True), (166, False), (192, False), (222, True), (308, False), (332, False), (422, False), (446, True)):
                hy = curve_fn(tx) + 6
                draw_organic_tree(px, w, h, tx, hy, scale=0.95, autumn=autumn, seed=tx * 5)

    # Gentle golden lantern points along hillside trail
    for lx, ly in ((150, 174), (186, 182), (228, 188), (304, 184), (340, 176)):
        put(px, w, h, lx, ly + 1, rgba("#3D281D"))
        put(px, w, h, lx, ly + 2, rgba("#3D281D"))
        put(px, w, h, lx, ly, rgba("#F3CF72"))
        put(px, w, h, lx, ly - 1, rgba("#FFF4C8"))

    # 4. Foreground Enchanted Glade & Brook (curved horizon rows ~194..270)
    fg_dark = rgba("#123826")
    fg_mid = rgba("#1E6338")
    fg_lit = rgba("#34964E")
    fg_sun = rgba("#54AD5B")

    def fg_top_y(x: int) -> int:
        return 198 + int(round(4 * math.sin(x * 0.014 + 0.9) + 2 * math.cos(x * 0.033)))

    for x in range(w):
        top_y = fg_top_y(x)
        for y in range(top_y, h):
            t = (y - top_y) / float(h - top_y)
            n = hash2(x, y, 404)
            if y < top_y + 4:
                c = fg_sun if (n % 5 == 0) else (fg_lit if n % 3 else fg_mid)
            elif t < 0.55:
                c = fg_lit if bayer_thresh(x, y) < (0.58 - t * 0.38) else fg_mid
            else:
                c = fg_mid if bayer_thresh(x, y) < 0.45 else fg_dark
            if n % 29 == 0 and y > top_y + 6:
                c = fg_lit
            px[x, y] = c

    # Curving warm dirt-and-flagstone footpath (winding from inn hillside down & across glade)
    path_d = rgba("#4A3426")
    path_m = rgba("#6B4E38")
    path_l = rgba("#8A684B")
    stone_p = rgba("#5D556B")
    stone_pl = rgba("#786F8A")

    def path_center(y: int) -> float:
        t = max(0.0, (y - 196) / 74.0)
        return 126 + 98 * t + 24 * math.sin(t * math.pi * 1.25)

    for y in range(195, h):
        if y < fg_top_y(int(round(path_center(y)))):
            continue
        pc = path_center(y)
        phw = 7 + int(round(max(0.0, (y - 196) / 74.0) * 13))
        for x in range(int(pc) - phw, int(pc) + phw + 1):
            if 0 <= x < w and y >= fg_top_y(x):
                dist = abs(x - pc) / max(1.0, phw)
                n = hash2(x, y, 512)
                if dist > 0.85:
                    px[x, y] = path_d
                elif (x // 4 + y // 3) % 5 == 0 and dist < 0.65 and n % 2 == 0:
                    px[x, y] = stone_pl if (x % 4 == 1) else stone_p
                else:
                    px[x, y] = path_l if (dist < 0.4 and n % 3 == 0) else path_m

    # Meandering deep royal-sapphire woodland stream (ZERO cyan!)
    wat_deep = rgba("#16244A")
    wat_mid = rgba("#254380")
    wat_hi = rgba("#3258A6")
    moon_refl = rgba("#EBD8A8")
    gold_refl = rgba("#D8A842")
    bank_d = rgba("#2E283B")
    bank_l = rgba("#544A69")

    def stream_center(y: int) -> float:
        t = max(0.0, (y - 196) / 74.0)
        return 350 - 82 * t + 20 * math.sin(t * math.pi * 1.55)

    for y in range(195, h):
        sc = stream_center(y)
        shw = 7 + int(round(max(0.0, (y - 196) / 74.0) * 18))
        for x in range(int(sc) - shw - 3, int(sc) + shw + 4):
            if not (0 <= x < w) or y < fg_top_y(x):
                continue
            dx = abs(x - sc)
            if dx > shw:
                if hash2(x, y, 601) % 3 != 0:
                    px[x, y] = bank_l if (dx < shw + 1.5) else bank_d
            else:
                n = hash2(x, y, 616)
                if dx < shw * 0.55 and (y % 4 == 0) and (n % 9 == 0):
                    px[x, y] = moon_refl if n % 18 == 0 else gold_refl
                elif dx < shw * 0.45 and bayer_thresh(x, y) < 0.35:
                    px[x, y] = wat_hi
                elif (x + y) % 5 == 0:
                    px[x, y] = wat_mid
                else:
                    px[x, y] = wat_deep

    # Branching stepping-stone footpath spur leading over the wooden footbridge!
    br_y = 240
    br_cx = int(round(stream_center(br_y)))
    br_hw = 21
    br_x0, br_x1 = br_cx - br_hw, br_cx + br_hw
    # Connect main path to bridge left approach
    for sx in range(int(round(path_center(br_y))), br_x0 + 2):
        sy_c = br_y + int(round(2 * math.sin((sx - 200) * 0.1)))
        for dy in range(-3, 4):
            if hash2(sx, sy_c + dy, 777) % 4 != 0:
                put(px, w, h, sx, sy_c + dy, stone_pl if (sx + dy) % 3 == 0 else path_m)

    # Arched wooden footbridge centered right across the stream
    for x in range(br_x0, br_x1 + 1):
        arch = int(round(4.0 * (1.0 - ((x - br_cx) / float(br_hw)) ** 2)))
        fill_rect(px, w, h, x, br_y - arch, x, br_y - arch + 4, rgba("#5E3E2C") if x % 3 else rgba("#4A2E20"))
        put(px, w, h, x, br_y - arch - 2, rgba("#6E4730"))
        if x in (br_x0, br_cx - 9, br_cx + 9, br_x1):
            fill_rect(px, w, h, x, br_y - arch - 4, x + 1, br_y - arch + 4, rgba("#3D281D"))

    # Mossy boulders & wildflowers scattered in meadow
    boulders = [(82, 232, 6), (112, 250, 5), (368, 226, 7), (410, 248, 6)]
    for bx, by, br in boulders:
        for dy in range(-br // 2, br // 2 + 1):
            for dx in range(-br, br + 1):
                if (dx * dx) / (br * br) + (dy * dy) / ((br / 2.0) ** 2 + 1) <= 1.0:
                    c = rgba("#6B6180") if dy < 0 and dx < 0 else (rgba("#4D445E") if dy <= 0 else rgba("#332D40"))
                    if dy == -br // 2 and abs(dx) < br // 2:
                        c = rgba("#286B3E")  # mossy cap
                    put(px, w, h, bx + dx, by + dy, c)

    for i in range(75):
        fx = hash2(i, 17, 707) % w
        fy = 202 + (hash2(i, 23, 808) % 64)
        cur = get_px(px, w, h, fx, fy)
        # Only place wildflowers on green grass pixels
        if cur[1] > cur[0] and cur[1] > cur[2]:
            put(px, w, h, fx, fy, rgba("#F3CF72") if i % 3 != 0 else rgba("#E8745B"))

    # Mid-foreground lush bushes & framing giant oak canopies along far left & right edges
    for tx, by, sc, aut in (
        (16, 256, 1.45, False), (42, 242, 1.20, False), (22, 212, 1.05, True),
        (464, 256, 1.45, False), (438, 242, 1.22, True), (456, 214, 1.08, False),
    ):
        draw_organic_tree(px, w, h, tx, by, scale=sc, autumn=aut, seed=tx * 11)

    for bx, by, rx, ry in ((66, 266, 14, 7), (414, 266, 15, 7), (156, 224, 9, 5), (392, 216, 10, 5)):
        draw_bush(px, w, h, bx, by, rx, ry, seed=bx, flowers=True)

    # HD-2D Diagonal golden/moonlit pixel light shafts from upper-left moon/sky
    apply_hd2d_light_shafts(
        px, w, h,
        rays=[
            (32.0, 0.88, 18.0, 0.85),
            (92.0, 0.94, 26.0, 0.96),
            (168.0, 1.00, 22.0, 0.88),
            (256.0, 1.05, 18.0, 0.72),
        ],
        y_max=258,
    )

    # Warm amber lantern pools beneath inn windows, porch lantern, hillside lamps, watchtower & windmill
    for lcx, lcy, lrx, lry, lint in (
        (103, 170, 10, 4, 0.92),   # Inn left window
        (115, 171, 13, 5, 1.05),   # Inn porch lantern
        (133, 170, 10, 4, 0.92),   # Inn right window
        (150, 177, 10, 4, 0.95),   # Trail lamp 1
        (186, 185, 10, 4, 0.95),   # Trail lamp 2
        (228, 191, 11, 4, 0.98),   # Trail lamp 3
        (304, 187, 10, 4, 0.95),   # Trail lamp 4
        (340, 179, 10, 4, 0.95),   # Trail lamp 5
        (359, 168, 11, 4, 0.90),   # Watchtower doorway
        (386, 169, 11, 4, 0.92),   # Windmill glowing window
        (308, 244, 16, 6, 0.88),   # Stream reflections near wooden footbridge
    ):
        apply_warm_lantern_pool(px, w, h, lcx, lcy, lrx, lry, intensity=lint)

    # Golden fireflies & light-mote sparkles across glade, tree edges, and brook
    scatter_fireflies(
        px, w, h,
        [
            (68, 222, True), (94, 238, False), (128, 206, False), (144, 214, True),
            (176, 244, False), (206, 212, True), (218, 230, False), (248, 250, True),
            (264, 218, False), (298, 236, True), (322, 252, False), (356, 234, True),
            (378, 208, False), (402, 224, True), (426, 246, False), (118, 162, False),
            (164, 174, False), (332, 168, False),
        ],
    )

    # Foreground silhouette foliage diorama framing (3D HD-2D foreground plane)
    draw_foreground_diorama_foliage(px, w, h, span_w=64, max_h=48, seed=211)

    return img


# ---------------------------------------------------------------------------
# 6. Asset 2: scene-overworld-hero.png (360x114 -> 1080x342)
# ---------------------------------------------------------------------------

def make_scene_overworld_hero() -> Image.Image:
    w, h = 360, 114
    img = Image.new("RGBA", (w, h), rgba("#16122B"))
    px = img.load()

    # 1. Twilight sky (rows 0..68)
    sky_ramp = [
        rgba("#16122B"),
        rgba("#221A40"),
        rgba("#302352"),
        rgba("#442D5C"),
        rgba("#633F59"),
        rgba("#875354"),
    ]
    for y in range(70):
        t = (y / 69.0) ** 1.15
        for x in range(w):
            px[x, y] = bayer_pick(x, y, t, sky_ramp)

    for i in range(62):
        sx = (hash2(i, 7, 101) % (w - 4)) + 2
        sy = (hash2(i, 19, 202) % 32) + 2
        if 100 <= sx <= 140 and 4 <= sy <= 30:
            continue
        draw_star(px, w, h, sx, sy, i % 5)

    # Ringed crescent moon upper-left
    draw_ringed_moon(px, w, h, 118, 17, r=8)

    # Stylized puffy sunset-lilac clouds
    draw_snes_cloud(px, w, h, 52, 24, [(-14, 2, 6), (-3, -1, 8), (8, 0, 7), (17, 2, 5)], "sunset")
    draw_snes_cloud(px, w, h, 224, 22, [(-15, 2, 6), (-3, -1, 8), (9, 0, 7), (19, 2, 5)], "sunset")
    draw_snes_cloud(px, w, h, 326, 26, [(-12, 2, 5), (0, 0, 7), (11, 2, 5)], "dusk")

    # 2. Distant mountain peaks & cliffside citadel silhouette
    peaks = [
        (0, 50), (28, 38), (58, 48), (90, 34), (124, 46), (152, 39),
        (178, 28), (208, 44), (242, 36), (276, 46), (312, 33), (340, 42), (360, 46),
    ]
    draw_mountain_range(
        px, w, h, peaks, 76,
        col_lit=rgba("#423969"),
        col_mid=rgba("#262042"),
        col_dark=rgba("#18132B"),
        seed=77,
    )
    draw_cliffside_castle(px, w, h, cx=178, base_y=68, scale=0.82)

    # 3. Rolling woodland meadow hills & lush organic trees
    for y in range(68, 88):
        for x in range(w):
            hill_off = int(round(3 * math.sin(x * 0.03)))
            dy = y - (68 + hill_off)
            if dy < 5:
                c = rgba("#286B3E")
            elif dy < 12:
                c = rgba("#1E6338")
            else:
                c = rgba("#143B26")
            px[x, y] = c

    # Distant treeline (pines & organic oaks + autumn maple accents)
    for tx in range(8, w, 16):
        if 38 <= tx <= 104 or 236 <= tx <= 302:
            continue
        if hash2(tx, 3, 55) % 3 == 0:
            draw_lush_pine(px, w, h, tx, 82, 22 + (tx % 6), 7, seed=tx)
        else:
            draw_organic_tree(px, w, h, tx, 83, scale=0.82, autumn=(hash2(tx, 9, 13) % 4 == 0), seed=tx)

    # Dense framing foliage groves on left, mid-left, right
    for cx, by, sc, aut in (
        (14, 85, 1.12, False), (32, 86, 0.95, True),
        (118, 84, 0.88, False), (222, 84, 0.92, True),
        (316, 85, 1.05, False), (336, 86, 1.15, False), (350, 85, 0.96, True),
    ):
        draw_organic_tree(px, w, h, cx, by, scale=sc, autumn=aut, seed=cx * 7)

    # 4. Left Storybook Half-Timbered RPG Inn
    draw_village_inn(px, w, h, x0=44, base_y=85, scale=1.0)

    # 5. Center Square: Stone Fountain/Well, Fence & Crackling Campfire
    timber = rgba("#3D281D")
    timber_l = rgba("#5E3E2C")
    # Wooden fence
    for fx in range(106, 232, 7):
        if 134 <= fx <= 162 or 182 <= fx <= 212:
            continue
        fill_rect(px, w, h, fx, 79, fx + 1, 85, timber_l)
        fill_rect(px, w, h, fx, 81, min(w - 1, fx + 6), 81, timber)

    # Stone fountain / well (x=138..158)
    fill_rect(px, w, h, 140, 77, 156, 85, rgba("#473F52"))
    fill_rect(px, w, h, 139, 76, 157, 78, rgba("#6A607A"))
    fill_rect(px, w, h, 141, 75, 155, 76, rgba("#254380"))  # sapphire water rim
    put(px, w, h, 145, 75, rgba("#EBD8A8"))
    put(px, w, h, 151, 75, rgba("#EBD8A8"))
    fill_rect(px, w, h, 141, 68, 142, 76, timber)
    fill_rect(px, w, h, 154, 68, 155, 76, timber)
    for dy in range(5):
        fill_rect(px, w, h, 138 + dy, 67 - dy, 158 - dy, 67 - dy, rgba("#C44B33") if dy % 2 == 0 else rgba("#9E3325"))

    draw_campfire(px, w, h, 196, 84, embers=True)

    # 6. Right Graceful Stone Library Tower (deep royal-blue spire, climbing ivy, warm lancet)
    st_d, st_m, st_l, st_hi = rgba("#262133"), rgba("#39314A"), rgba("#4E4563"), rgba("#6B6085")
    rb_0, rb_1, rb_2, rb_3 = rgba("#182952"), rgba("#223B73"), rgba("#2E4F96"), rgba("#446CC2")

    # Wing annex (x=236..260)
    fill_rect(px, w, h, 236, 59, 260, 85, st_m)
    for dy in range(10):
        fill_rect(px, w, h, 234 + dy // 2, 58 - dy, 260, 58 - dy, rb_2 if dy % 2 == 0 else rb_1)
    for wx in (242, 252):
        fill_rect(px, w, h, wx, 65, wx + 4, 72, rgba("#14101A"))
        fill_rect(px, w, h, wx + 1, 66, wx + 3, 71, rgba("#F3CF72"))
        fill_rect(px, w, h, wx + 2, 67, wx + 2, 70, rgba("#FFF4C8"))

    # Main library tower (x=261..294, y=38..85)
    fill_rect(px, w, h, 261, 38, 294, 85, st_m)
    fill_rect(px, w, h, 261, 38, 265, 85, st_l)
    fill_rect(px, w, h, 290, 38, 294, 85, st_d)
    for y in range(41, 85, 4):
        for x in range(262, 293):
            if (x + (y // 4) * 3) % 7 == 0:
                put(px, w, h, x, y, st_d)
                put(px, w, h, x + 1, y - 1, st_hi)

    # Steep royal-blue spire + gilded finial
    for dy in range(27):
        y = 12 + dy
        hw = int(round((dy / 26.0) * 19))
        for dx in range(-hw, hw + 1):
            c = rb_3 if dx < -hw // 3 else (rb_2 if dx <= hw // 3 else (rb_1 if dx < hw - 1 else rb_0))
            if dy % 4 == 0 and dx > -hw:
                c = rb_1
            put(px, w, h, 277 + dx, y, c)
    for fy in range(5, 13):
        put(px, w, h, 277, fy, rgba("#F3CF72"))
    fill_rect(px, w, h, 274, 7, 280, 7, rgba("#D8A842"))
    put(px, w, h, 277, 4, rgba("#FFF4C8"))

    # Glowing rose/clock window
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 <= 25:
                put(px, w, h, 277 + dx, 47 + dy, rgba("#D8A842") if d2 >= 18 else rgba("#FFF2B8"))
    for k in (0, -1, -2):
        put(px, w, h, 277, 47 + k, rgba("#1D1626"))
    for k in (1, 2):
        put(px, w, h, 277 + k, 47, rgba("#1D1626"))

    # Arched lancet window & oak library door
    fill_rect(px, w, h, 274, 57, 280, 65, rgba("#14101A"))
    fill_rect(px, w, h, 275, 58, 279, 64, rgba("#F3CF72"))
    fill_rect(px, w, h, 276, 59, 278, 63, rgba("#FFF4C8"))
    fill_rect(px, w, h, 272, 72, 282, 85, timber)
    fill_rect(px, w, h, 273, 73, 281, 85, timber_l)
    put(px, w, h, 279, 79, rgba("#D8A842"))

    # Climbing emerald ivy
    for ix, iy in ((262, 79), (263, 76), (262, 74), (264, 71), (263, 68), (265, 65), (264, 62)):
        fill_rect(px, w, h, ix, iy, ix + 1, iy + 1, rgba("#34964E"))

    # 7. Clean Inviting Cobblestone & Flagstone Town Road (rows 86..113)
    g_dark = rgba("#123826")
    g_mid = rgba("#1E6338")
    g_hi = rgba("#34964E")
    g_sun = rgba("#68C962")
    mortar = rgba("#221C29")
    cob_tones = [rgba("#42394A"), rgba("#544A5E"), rgba("#6A5E75"), rgba("#5C4D46")]

    # Grassy verge y=86..89 with wildflowers
    for y in range(86, 90):
        for x in range(w):
            n = hash2(x, y, 404)
            if y == 86:
                px[x, y] = g_sun if n % 9 == 0 else (g_hi if n % 3 else g_mid)
            elif y == 87:
                px[x, y] = g_hi if n % 4 == 0 else g_mid
            else:
                px[x, y] = g_mid if n % 3 == 0 else g_dark
            if y == 87 and n % 37 == 0:
                px[x, y] = rgba("#F3CF72") if n % 2 else rgba("#E8745B")

    # Cobblestone & flagstone town road y=90..110
    for y in range(90, 111):
        row_idx = (y - 90) // 3
        in_row = (y - 90) % 3
        for x in range(w):
            stone_w = 6 if row_idx % 2 == 0 else 7
            off = (row_idx * 3) % stone_w
            sx = (x + off) % stone_w
            stone_id = (x + off) // stone_w
            if in_row == 0 or sx == 0:
                px[x, y] = mortar
            else:
                base = cob_tones[hash2(stone_id, row_idx, 99) % len(cob_tones)]
                if in_row == 1 and sx == 1:
                    px[x, y] = (min(255, base[0] + 15), min(255, base[1] + 13), min(255, base[2] + 15), 255)
                else:
                    px[x, y] = base

    # Mossy foreground edges & bushes framing the stage
    for x in range(w):
        for y in range(88, 111):
            edge_l = 16 + ((y - 88) % 5) + (hash2(y, 1, 77) % 5)
            edge_r = w - 16 - ((y - 88) % 5) - (hash2(y, 2, 88) % 5)
            if x < edge_l or x > edge_r:
                if hash2(x, y, 505) % 5 != 0:
                    px[x, y] = g_dark if y > 99 else g_mid
            elif (x < edge_l + 4 or x > edge_r - 4) and hash2(x, y, 606) % 3 == 0:
                px[x, y] = g_dark
        px[x, 111] = rgba("#1E1826")
        px[x, 112] = rgba("#14101A")
        px[x, 113] = rgba("#100C14")

    # Warm wrought-iron streetlamps & mossy flower bushes along the road edge
    draw_streetlamp(px, w, h, 30, 91, height=16)
    draw_streetlamp(px, w, h, 126, 91, height=16)
    draw_streetlamp(px, w, h, 326, 91, height=16)
    draw_bush(px, w, h, 14, 108, 11, 6, seed=11, flowers=True)
    draw_bush(px, w, h, 346, 108, 11, 6, seed=22, flowers=True)

    # HD-2D Diagonal golden/moonlit pixel light shafts slanting from upper-left moon/sky
    apply_hd2d_light_shafts(
        px, w, h,
        rays=[
            (38.0, 0.86, 14.0, 0.80),
            (108.0, 0.94, 22.0, 0.96),
            (172.0, 1.02, 18.0, 0.86),
            (238.0, 1.08, 15.0, 0.72),
        ],
        y_max=110,
    )

    # Warm amber lantern pools on cobblestones & grass beneath lamps, windows, campfire & tower
    for lcx, lcy, lrx, lry, lint in (
        (30, 95, 16, 7, 1.05),    # Left streetlamp
        (53, 91, 11, 4, 0.88),    # Inn left window
        (67, 92, 13, 5, 1.00),    # Inn porch lantern
        (86, 91, 11, 4, 0.88),    # Inn right window
        (126, 96, 18, 7, 1.12),   # Center-left streetlamp
        (196, 90, 21, 8, 1.15),   # Campfire hearth spill onto cobbles
        (249, 91, 12, 4, 0.88),   # Library annex windows
        (277, 92, 14, 5, 0.96),   # Library tower doorway & lancet glow
        (326, 96, 17, 7, 1.08),   # Right streetlamp
    ):
        apply_warm_lantern_pool(px, w, h, lcx, lcy, lrx, lry, intensity=lint)

    # Delicate crisp golden firefly / light-mote sparkles along tree edges & square
    scatter_fireflies(
        px, w, h,
        [
            (24, 72, False), (38, 68, True), (108, 74, True), (132, 66, False),
            (164, 70, True), (186, 62, False), (214, 68, True), (232, 74, False),
            (304, 68, True), (336, 72, False), (150, 96, False), (218, 94, False),
        ],
    )

    # Foreground silhouette foliage diorama framing in bottom corners (keeping center clear)
    draw_foreground_diorama_foliage(px, w, h, span_w=38, max_h=30, seed=313)

    # Keep grounded 3px bottom border crisp
    for x in range(w):
        if x > 32 and x < w - 33:
            px[x, 111] = rgba("#1E1826")
        px[x, 112] = rgba("#14101A")
        px[x, 113] = rgba("#100C14")

    return img


# ---------------------------------------------------------------------------
# 7. Asset 3: scene-camp-footer.png (360x64 -> 1080x192)
# ---------------------------------------------------------------------------

def make_scene_camp_footer() -> Image.Image:
    w, h = 360, 64
    img = Image.new("RGBA", (w, h), rgba("#100C14"))
    px = img.load()

    # 1. Deep night sky matching #100C14 at top edge so it blends seamlessly into footer
    sky_ramp = [
        rgba("#100C14"),
        rgba("#161224"),
        rgba("#201936"),
        rgba("#2D224A"),
        rgba("#3D2B54"),
    ]
    for y in range(42):
        t = (y / 41.0) ** 1.2
        for x in range(w):
            px[x, y] = bayer_pick(x, y, t, sky_ramp)

    for i in range(54):
        sx = (hash2(i, 11, 303) % (w - 4)) + 2
        sy = (hash2(i, 29, 404) % 24) + 2
        draw_star(px, w, h, sx, sy, i % 5)

    # Drifting twilight clouds (continuous overlapping lobes)
    draw_snes_cloud(px, w, h, 112, 16, [(-10, 1, 5), (-3, -1, 6), (5, -1, 6), (11, 1, 5)], "dusk")
    draw_snes_cloud(px, w, h, 272, 15, [(-11, 1, 5), (-4, -1, 6), (4, -1, 6), (12, 1, 5)], "dusk")

    # 2. Distant rolling dark-emerald forest ridge & organic rounded flanking canopies
    for x in range(w):
        hy = 37 + int(round(3 * math.sin(x * 0.035)))
        for y in range(hy, 49):
            px[x, y] = rgba("#123826") if y > hy + 2 else rgba("#1E6338")

    for tx in range(6, w, 14):
        if 76 <= tx <= 142 or 190 <= tx <= 254:
            continue
        draw_lush_pine(px, w, h, tx, 47, 15 + (tx % 6), 5, seed=tx + 17)

    # Framing organic broadleaf & pine canopies on left & right sides
    for cx, by, sc, aut in (
        (16, 50, 1.05, False), (38, 49, 0.92, False), (58, 48, 0.80, True),
        (312, 48, 0.85, True), (332, 50, 1.02, False), (350, 49, 0.90, False),
    ):
        draw_organic_tree(px, w, h, cx, by, scale=sc, autumn=aut, seed=cx * 3)

    # 3. Deep sapphire moonlit brook (x=68..148, y=42..63, zero cyan)
    wat_d = rgba("#16244A")
    wat_m = rgba("#254380")
    wat_l = rgba("#3258A6")
    rip_a = rgba("#D8A842")
    rip_b = rgba("#EBD8A8")
    for y in range(43, 62):
        cx = 108 - (y - 43) // 2
        hw = 22 + (y - 43)
        for x in range(cx - hw, cx + hw + 1):
            if 0 <= x < w:
                n = hash2(x, y, 616)
                if y >= 46 and (y % 3 == 0) and (abs(x - cx) < hw - 5) and (n % 7 == 0):
                    px[x, y] = rip_b if n % 14 == 0 else rip_a
                elif (x + y) % 5 == 0:
                    px[x, y] = wat_m
                elif (x + y) % 11 == 0:
                    px[x, y] = wat_l
                else:
                    px[x, y] = wat_d

    # Arched stone brook bridge (x=76..140, y=31..49)
    br_d = rgba("#2E283D")
    br_m = rgba("#4A415C")
    br_l = rgba("#6A5F80")
    for x in range(76, 141):
        dx = x - 108
        arch_top = 34 + int(round((dx * dx) / 145.0))
        arch_bot = 48 - int(max(0.0, 10.0 - (dx * dx) / 55.0))
        for y in range(arch_top, 50):
            if y >= arch_bot and abs(dx) < 23:
                continue
            if y == arch_top:
                px[x, y] = br_l if (x % 4 != 0) else br_d
            elif y == arch_top + 1:
                px[x, y] = br_m
            else:
                px[x, y] = br_d if (x + y) % 5 == 0 else br_m
        if abs(dx) in (0, 15, 29):
            fill_rect(px, w, h, x - 1, arch_top - 3, x + 1, arch_top, br_l)
    # Warm bridge lantern on center post
    put(px, w, h, 108, 29, rgba("#F3CF72"))
    put(px, w, h, 108, 28, rgba("#FFF4C8"))

    # 4. Flower-tufted mossy foreground & cobblestone camp path (y=47..62)
    g_d, g_m, g_l = rgba("#123826"), rgba("#1E6338"), rgba("#34964E")
    cob_d, cob_m, cob_l = rgba("#221C29"), rgba("#3B3342"), rgba("#52485C")
    for y in range(47, 62):
        cx = 108 - (y - 43) // 2
        hw = 22 + (y - 43)
        for x in range(w):
            if cx - hw + 2 <= x <= cx + hw - 2:
                if abs(x - cx) >= hw - 4:
                    px[x, y] = cob_l if (x + y) % 2 else cob_m
                continue
            n = hash2(x, y, 717)
            if y == 47:
                px[x, y] = g_l if n % 4 == 0 else g_m
            elif 158 <= x <= 318 and 49 <= y <= 59 and n % 3 != 0:
                px[x, y] = cob_d if (x % 5 == 0 or y % 3 == 0) else (cob_l if n % 4 == 0 else cob_m)
            else:
                px[x, y] = g_m if n % 4 == 0 else g_d
            if y in (48, 50) and n % 43 == 0:
                px[x, y] = rgba("#F3CF72") if n % 2 else rgba("#E8745B")

    # 5. Hanging lantern signpost (x=162..178)
    timber, timber_l = rgba("#3D281D"), rgba("#5E3E2C")
    fill_rect(px, w, h, 169, 30, 170, 49, timber)
    fill_rect(px, w, h, 163, 34, 173, 36, timber_l)
    fill_rect(px, w, h, 169, 30, 176, 31, timber_l)
    fill_rect(px, w, h, 174, 33, 176, 36, rgba("#F3CF72"))
    put(px, w, h, 175, 34, rgba("#FFF4C8"))

    # 6. Warm glowing adventurer pavilion tent (x=194..248, y=22..48)
    tent_d, tent_m, tent_l = rgba("#735C44"), rgba("#A38862"), rgba("#CFB284")
    roof_trim = rgba("#9E3325")
    for dy in range(24):
        y = 24 + dy
        x0 = 221 - dy - 2
        x1 = 221 + dy + 2
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px[x, y] = tent_d
            elif dy == 4:
                px[x, y] = roof_trim
            elif x < 214:
                px[x, y] = tent_d if (x - x0) % 6 == 0 and dy > 6 else tent_l
            elif x < 228:
                if dy >= 10 and abs(x - 221) <= (dy - 9) // 2 + 1:
                    px[x, y] = rgba("#D8A842") if dy < 17 else rgba("#F3CF72")
                else:
                    px[x, y] = tent_m
            else:
                px[x, y] = tent_d
    # Warm tent doorway glow spill on grass
    for gx in range(214, 229):
        for gy in range(48, 51):
            if abs(gx - 221) + (gy - 48) * 2 <= 7:
                put(px, w, h, gx, gy, rgba("#734422") if abs(gx - 221) <= 3 else rgba("#4A2E1B"))
    # Finial & pennant
    fill_rect(px, w, h, 220, 20, 222, 24, timber_l)
    fill_rect(px, w, h, 222, 20, 226, 21, rgba("#C44B33"))
    for k in range(5):
        put(px, w, h, 195 - k, 43 + k, rgba("#7D6E52"))
        put(px, w, h, 247 + k, 43 + k, rgba("#7D6E52"))

    # 7. Campfire with embers & carved log bench (x=270..308)
    draw_campfire(px, w, h, 272, 48, embers=True)
    fill_rect(px, w, h, 288, 45, 306, 47, timber_l)
    fill_rect(px, w, h, 288, 47, 306, 48, timber)
    fill_rect(px, w, h, 290, 48, 292, 50, timber)
    fill_rect(px, w, h, 302, 48, 304, 50, timber)

    # Framing foreground bushes
    draw_bush(px, w, h, 22, 59, 10, 5, seed=91, flowers=True)
    draw_bush(px, w, h, 342, 59, 10, 5, seed=92, flowers=True)

    # HD-2D Diagonal moonlit/amber pixel light shafts slanting across camp valley
    apply_hd2d_light_shafts(
        px, w, h,
        rays=[
            (54.0, 0.90, 14.0, 0.82),
            (132.0, 0.96, 18.0, 0.90),
            (226.0, 1.02, 16.0, 0.78),
        ],
        y_max=61,
    )

    # Warm amber lantern pools on bridge, brook ripples, signpost, tent doorway & campfire
    for lcx, lcy, lrx, lry, lint in (
        (108, 35, 11, 3, 0.92),   # Stone bridge lantern pool
        (102, 52, 18, 8, 0.95),   # Golden water ripples in brook under bridge
        (175, 51, 15, 6, 1.08),   # Hanging lantern signpost ground pool
        (221, 51, 16, 6, 1.05),   # Pavilion tent doorway glow pool
        (272, 51, 22, 7, 1.18),   # Campfire hearth pool onto cobblestones & bench
    ):
        apply_warm_lantern_pool(px, w, h, lcx, lcy, lrx, lry, intensity=lint)

    # Warm rim highlights on left edge of carved log bench facing campfire
    for by in (45, 46, 47):
        _shift_pixel_warm(px, w, h, 288, by, 26, 18, 2)
        _shift_pixel_warm(px, w, h, 289, by, 16, 11, 1)

    # Golden firefly / light-mote sparkles across trees, brook & clearing
    scatter_fireflies(
        px, w, h,
        [
            (46, 36, True), (68, 42, False), (146, 36, True), (160, 44, False),
            (188, 34, True), (254, 32, False), (294, 36, True), (322, 40, False),
        ],
    )

    # Foreground silhouette foliage diorama framing in bottom corners
    draw_foreground_diorama_foliage(px, w, h, span_w=34, max_h=24, seed=419)

    # Grounded bottom rim matching #100C14
    for x in range(w):
        px[x, 62] = rgba("#14101A")
        px[x, 63] = rgba("#100C14")

    return img


def main() -> None:
    RPG_DIR.mkdir(parents=True, exist_ok=True)
    # Remove legacy dungeon stone tile cleanly
    (RPG_DIR / "bg-dungeon-stone.png").unlink(missing_ok=True)

    save_nearest(make_frame_gold(), RPG_DIR / "frame-gold-9slice.png", scale=2)
    save_nearest(make_frame_bronze(), RPG_DIR / "frame-bronze-9slice.png", scale=2)
    save_nearest(make_frame_emerald(), RPG_DIR / "frame-emerald-9slice.png", scale=2)
    save_nearest(make_divider_filigree(), RPG_DIR / "divider-filigree.png", scale=2)
    save_nearest(make_bg_wood_header(), RPG_DIR / "bg-wood-header.png", scale=2)
    save_nearest(make_bg_panel_weave(), RPG_DIR / "bg-panel-weave.png", scale=2)
    save_nearest(make_bg_biome_overworld(), RPG_DIR / "bg-biome-overworld.png", scale=3)
    save_nearest(make_scene_overworld_hero(), RPG_DIR / "scene-overworld-hero.png", scale=3)
    save_nearest(make_scene_camp_footer(), RPG_DIR / "scene-camp-footer.png", scale=3)


if __name__ == "__main__":
    main()
