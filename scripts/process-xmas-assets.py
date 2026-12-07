#!/usr/bin/env python3
"""Post-process raw chroma-keyed HD-2D Christmas sprites and winter night scene.

Reuses the exact chroma-key, corner-median sampling, enclosed-hole removal,
magenta despill, widened zero-cyan HSV guard (172..208 deg), crisp alpha snap,
lossless WebP (method=6), and audit logic from ``scripts/process-hd2d-assets.py``.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC_DIR = Path("/home/dev/work/tmp/neotales-site/xmas-gen")
DEFAULT_OUT_DIR = ROOT / "public" / "brand" / "xmas"


def _load_hd2d_module():
    """Load scripts/process-hd2d-assets.py as a module without altering it."""
    mod_path = Path(__file__).resolve().parent / "process-hd2d-assets.py"
    spec = importlib.util.spec_from_file_location("process_hd2d_assets", mod_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load {mod_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


HD2D = _load_hd2d_module()


@dataclass(frozen=True)
class XmasSpriteSpec:
    """Output specification for an HD-2D Christmas sprite."""

    raw_stem: str
    out_stem: str
    canvas_size: tuple[int, int]
    padding: int
    bottom_margin: int
    mirror: bool = False


SPRITE_SPECS: tuple[XmasSpriteSpec, ...] = (
    XmasSpriteSpec(
        raw_stem="reindeer-raw",
        out_stem="reindeer",
        canvas_size=(240, 240),
        padding=4,
        bottom_margin=4,
        mirror=False,
    ),
    XmasSpriteSpec(
        raw_stem="santa-raw",
        out_stem="santa",
        canvas_size=(192, 224),
        padding=20,
        bottom_margin=4,
        mirror=True,
    ),
)

SCENE_SPEC = HD2D.SceneSpec(
    raw_stem="scene-winter-night-raw",
    out_stem="scene-winter-night",
    width=1440,
    height=420,
    centering=(0.5, 1.0),
)


def process_xmas_sprite(img: Image.Image, spec: XmasSpriteSpec) -> Image.Image:
    """Run chroma removal, optional horizontal flip, cyan guard, and framing."""
    source = ImageOps.mirror(img) if spec.mirror else img
    cleaned = HD2D.remove_magenta_chroma(source)
    guarded = HD2D.apply_cyan_guard(cleaned)
    return HD2D.frame_sprite(
        guarded,
        spec.canvas_size,
        bottom_align=True,
        bottom_margin=spec.bottom_margin,
        padding=spec.padding,
    )


def process_xmas_all(
    src_dir: Path, out_dir: Path
) -> tuple[list[HD2D.AssetAudit], list[str]]:
    """Process all Christmas sprites and the winter night diorama scene."""
    out_dir.mkdir(parents=True, exist_ok=True)
    audits: list[HD2D.AssetAudit] = []
    errors: list[str] = []

    for spec in SPRITE_SPECS:
        src_path = HD2D.find_raw_asset(src_dir, spec.raw_stem)
        if src_path is None:
            errors.append(
                f"Missing raw sprite asset: {spec.raw_stem}.{{png,jpg,jpeg}}"
            )
            continue
        out_path = out_dir / f"{spec.out_stem}.png"
        try:
            with Image.open(src_path) as raw_img:
                bg_color = HD2D.sample_corner_bg(raw_img)
                processed = process_xmas_sprite(raw_img, spec)
            processed.save(out_path, format="PNG", optimize=True)
            audits.append(
                HD2D.audit_png(out_path, kind="character", bg_color=bg_color)
            )
        except Exception as exc:
            errors.append(f"Failed sprite {spec.raw_stem}: {exc}")

    scene_src = HD2D.find_raw_asset(src_dir, SCENE_SPEC.raw_stem)
    if scene_src is None:
        errors.append(
            f"Missing raw scene asset: {SCENE_SPEC.raw_stem}.{{png,jpg,jpeg}}"
        )
    else:
        out_png = out_dir / f"{SCENE_SPEC.out_stem}.png"
        out_webp = out_dir / f"{SCENE_SPEC.out_stem}.webp"
        try:
            with Image.open(scene_src) as raw_img:
                processed = HD2D.process_scene_image(raw_img, SCENE_SPEC)
            processed.save(out_png, format="PNG", optimize=True)
            processed.save(out_webp, format="WEBP", lossless=True, method=6)
            audits.append(
                HD2D.audit_png(out_png, kind="scene", webp_path=out_webp)
            )
        except Exception as exc:
            errors.append(f"Failed scene {SCENE_SPEC.raw_stem}: {exc}")

    return audits, errors


def print_xmas_audit_report(
    audits: list[HD2D.AssetAudit], errors: list[str]
) -> bool:
    """Print the Xmas asset audit table and return True if all invariants pass."""
    print(
        f"HD-2D Xmas Asset Audit (Pillow pure-Python; numpy={'yes' if HD2D.HAS_NUMPY else 'no'})"
    )
    print(
        f"{'Asset':<28} {'Kind':<10} {'Dims':<11} {'PNG KB':>8} "
        f"{'WebP KB':>8} {'Opaque%':>8} {'EdgeMag':>8} {'Cyan':>6} {'WebPCyan':>9}"
    )
    print("-" * 105)

    passed = len(errors) == 0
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
            or item.edge_magenta_count > 0
            or item.opaque_pct <= 0.0
        ):
            passed = False
        if item.kind == "character" and not (20.0 <= item.opaque_pct <= 65.0):
            passed = False
        if item.kind == "scene" and item.opaque_pct < 99.9:
            passed = False

    if errors:
        print("\nErrors:")
        for err in errors:
            print(f"  - {err}")

    expected_count = len(SPRITE_SPECS) + 1
    if len(audits) != expected_count:
        passed = False

    print(
        f"\nSummary: {len(audits)}/{expected_count} assets processed, "
        f"errors={len(errors)}, status={'PASS' if passed else 'FAIL'}"
    )
    return passed


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options for HD-2D Xmas asset processing."""
    parser = argparse.ArgumentParser(
        description="Process raw chroma-keyed HD-2D Christmas sprites and scene."
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=DEFAULT_SRC_DIR,
        help=f"Input directory containing *-raw.{{png,jpg,jpeg}} (default: {DEFAULT_SRC_DIR})",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Output directory for public/brand/xmas assets (default: {DEFAULT_OUT_DIR})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point for CLI execution."""
    args = parse_args(argv)
    audits, errors = process_xmas_all(args.src, args.out)
    ok = print_xmas_audit_report(audits, errors)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
