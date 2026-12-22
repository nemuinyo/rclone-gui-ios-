#!/usr/bin/env python3
"""Generate the fork-owned Tsubame Cloud app icon (light/dark/tinted).

This replaces the upstream Rclone GUI cloud icon with a distinct mark:
a white swallow (tsubame) silhouette over a twilight gradient with a
warm sun disc. Outputs the iOS 1024 AppIcon variants, the legacy macOS
sizes kept in the asset catalog, and docs/icon.png.

Fork owners can restyle the palette below without touching upstream files.
The script is idempotent and preserves the asset catalog Contents.json.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
APPICON = ROOT / "Rclone GUI" / "Assets.xcassets" / "AppIcon.appiconset"
DOCS_ICON = ROOT / "docs" / "icon.png"

SIZE = 1024
SS = 3  # supersampling factor for smooth edges


def cubic(p0, p1, p2, p3, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def mirrored(points):
    return [(SIZE - x, y) for x, y in points]


def shape_points(segments):
    pts = []
    for seg in segments:
        pts.extend(seg if isinstance(seg, list) else cubic(*seg))
    return pts


def gradient(top, mid, bottom, mid_pos=0.55):
    img = Image.new("RGB", (SIZE, SIZE))
    draw = ImageDraw.Draw(img)
    for y in range(SIZE):
        t = y / (SIZE - 1)
        if t <= mid_pos:
            u = t / mid_pos
            c0, c1 = top, mid
        else:
            u = (t - mid_pos) / (1 - mid_pos)
            c0, c1 = mid, bottom
        rgb = tuple(round(c0[i] * (1 - u) + c1[i] * u) for i in range(3))
        draw.line([(0, y), (SIZE, y)], fill=rgb)
    return img


def draw_variant(bg_top, bg_mid, bg_bottom, fg, sun, mid_pos=0.55):
    im = gradient(bg_top, bg_mid, bg_bottom, mid_pos).resize((SIZE * SS, SIZE * SS), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    s = SS

    def P(p):
        return (p[0] * s, p[1] * s)

    # Warm sun disc behind the swallow.
    cx, cy, r = 742, 336, 108
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=sun)

    # Left wing: shoulder near the body, swept tip up-left, concave trailing edge.
    left_wing = shape_points([
        cubic((500, 438), (392, 356), (250, 250), (118, 168)),
        cubic((118, 168), (188, 292), (300, 448), (462, 578)),
        [(500, 438)],
    ])
    # Right wing mirrors the left wing.
    d.polygon([P(p) for p in left_wing], fill=fg)
    d.polygon([P(p) for p in mirrored(left_wing)], fill=fg)

    # Forked tail streamers (drawn before the body so the body joins them).
    left_tail = shape_points([
        cubic((486, 596), (468, 678), (430, 770), (372, 852)),
        cubic((372, 852), (452, 788), (506, 716), (522, 644)),
        [(486, 596)],
    ])
    d.polygon([P(p) for p in left_tail], fill=fg)
    d.polygon([P(p) for p in mirrored(left_tail)], fill=fg)

    # Body: rounded head + tapered torso built from overlapping ellipses.
    def ellipse(x0, y0, x1, y1):
        d.ellipse([x0 * s, y0 * s, x1 * s, y1 * s], fill=fg)

    ellipse(455, 286, 569, 404)   # head
    ellipse(438, 384, 586, 660)   # torso (overlaps head to form the neck)
    ellipse(470, 552, 554, 690)   # lower taper

    # Small eye cutout (background is not needed; carve with the top bg color
    # would break the sun overlap, so leave the silhouette clean and bold).

    out = im.resize((SIZE, SIZE), Image.LANCZOS)
    return out


def main() -> None:
    APPICON.mkdir(parents=True, exist_ok=True)

    variants = {
        "AppIcon-1024.png": dict(
            bg_top=(20, 24, 72),
            bg_mid=(88, 38, 122),
            bg_bottom=(208, 72, 96),
            fg=(250, 248, 244),
            sun=(255, 214, 153),
        ),
        "AppIcon-1024-dark.png": dict(
            bg_top=(5, 6, 12),
            bg_mid=(22, 22, 44),
            bg_bottom=(48, 24, 62),
            fg=(244, 241, 232),
            sun=(120, 96, 92),
        ),
        "AppIcon-1024-tinted.png": dict(
            bg_top=(112, 112, 112),
            bg_mid=(82, 82, 82),
            bg_bottom=(44, 44, 44),
            fg=(255, 255, 255),
            sun=(170, 170, 170),
        ),
    }

    light_master = None
    for fname, colors in variants.items():
        im = draw_variant(**colors)
        im.save(APPICON / fname, "PNG", optimize=True)
        if fname == "AppIcon-1024.png":
            light_master = im
        print(f"  wrote {fname}")

    assert light_master is not None
    # Legacy macOS sizes in the same asset catalog (re-scaled from the fork icon).
    for px in (16, 32, 64, 128, 256, 512, 1024):
        resized = light_master.resize((px, px), Image.LANCZOS)
        resized.save(APPICON / f"mac_{px}.png", "PNG", optimize=True)
    print("  wrote mac_*.png sizes")

    DOCS_ICON.parent.mkdir(parents=True, exist_ok=True)
    light_master.save(DOCS_ICON, "PNG", optimize=True)
    print(f"  wrote {DOCS_ICON.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
