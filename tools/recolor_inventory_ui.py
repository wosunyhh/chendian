from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


PALETTES = [
    ("01_mint_teal", "薄荷青蓝", "#2de4de", "#1d96c2"),
    ("02_jade_green", "翡翠绿", "#20d663", "#2fc139"),
    ("03_lime_olive", "青柠橄榄", "#c4e522", "#a69522"),
    ("04_gold_orange", "金橙", "#e4ba2f", "#a35a1a"),
    ("05_honey_coral", "蜂蜜珊瑚", "#d67136", "#982f27"),
    ("06_coral_red", "珊瑚红", "#ce2b30", "#9d3054"),
    ("07_rose_magenta", "玫瑰洋红", "#d3188f", "#cb1c57"),
    ("08_violet", "紫罗兰", "#9138d5", "#a830ba"),
    ("09_royal_purple", "皇家蓝紫", "#553ad9", "#692ab1"),
    ("10_ocean_blue", "深海蓝", "#1971e3", "#1d81a5"),
    ("11_turquoise", "松石湖蓝", "#20afcc", "#1da08f"),
    ("12_peacock_green", "孔雀青绿", "#2bc4aa", "#2f9666"),
]


def hex_to_rgb01(value: str) -> tuple[float, float, float]:
    value = value.strip().lstrip("#")
    return tuple(int(value[i : i + 2], 16) / 255.0 for i in (0, 2, 4))


def rgb_to_hsv_np(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    maxc = np.max(rgb, axis=-1)
    minc = np.min(rgb, axis=-1)
    delta = maxc - minc

    h = np.zeros_like(maxc)
    nonzero = delta > 1e-6
    r_is_max = (maxc == r) & nonzero
    g_is_max = (maxc == g) & nonzero
    b_is_max = (maxc == b) & nonzero

    h[r_is_max] = ((g[r_is_max] - b[r_is_max]) / delta[r_is_max]) % 6.0
    h[g_is_max] = ((b[g_is_max] - r[g_is_max]) / delta[g_is_max]) + 2.0
    h[b_is_max] = ((r[b_is_max] - g[b_is_max]) / delta[b_is_max]) + 4.0
    h /= 6.0

    s = np.zeros_like(maxc)
    positive_value = maxc > 1e-6
    s[positive_value] = delta[positive_value] / maxc[positive_value]
    return h, s, maxc


def hsv_to_rgb_np(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    h = np.mod(h, 1.0)
    i = np.floor(h * 6.0).astype(np.int32)
    f = h * 6.0 - i
    p = v * (1.0 - s)
    q = v * (1.0 - f * s)
    t = v * (1.0 - (1.0 - f) * s)
    i = i % 6

    out = np.empty(h.shape + (3,), dtype=np.float32)
    choices = [
        (v, t, p),
        (q, v, p),
        (p, v, t),
        (p, q, v),
        (t, p, v),
        (v, p, q),
    ]
    for idx, channels in enumerate(choices):
        mask = i == idx
        for channel, values in enumerate(channels):
            out[..., channel][mask] = values[mask]
    return out


def hue_from_rgb01(rgb: tuple[float, float, float]) -> tuple[float, float, float]:
    arr = np.array(rgb, dtype=np.float32).reshape(1, 1, 3)
    h, s, v = rgb_to_hsv_np(arr)
    return float(h[0, 0]), float(s[0, 0]), float(v[0, 0])


def circular_lerp(a: float, b: float, t: np.ndarray) -> np.ndarray:
    diff = ((b - a + 0.5) % 1.0) - 0.5
    return (a + diff * t) % 1.0


def nearest_mask_pixel(mask: np.ndarray, x: int, y: int, radius: int = 56) -> tuple[int, int] | None:
    height, width = mask.shape
    x0 = max(0, x - radius)
    x1 = min(width, x + radius + 1)
    y0 = max(0, y - radius)
    y1 = min(height, y + radius + 1)
    sub = mask[y0:y1, x0:x1]
    hits = np.argwhere(sub)
    if hits.size == 0:
        return None
    dy = hits[:, 0] + y0 - y
    dx = hits[:, 1] + x0 - x
    idx = int(np.argmin(dx * dx + dy * dy))
    return int(hits[idx, 1] + x0), int(hits[idx, 0] + y0)


def keep_seeded_components(mask: np.ndarray, seed_fracs: list[tuple[float, float]]) -> np.ndarray:
    height, width = mask.shape
    seeds: list[tuple[int, int]] = []
    for fx, fy in seed_fracs:
        seed = nearest_mask_pixel(mask, int(width * fx), int(height * fy))
        if seed is not None:
            seeds.append(seed)

    visited = np.zeros(mask.shape, dtype=bool)
    stack = seeds[:]
    while stack:
        x, y = stack.pop()
        if x < 0 or x >= width or y < 0 or y >= height or visited[y, x] or not mask[y, x]:
            continue

        left = x
        while left > 0 and mask[y, left - 1] and not visited[y, left - 1]:
            left -= 1
        right = x
        while right + 1 < width and mask[y, right + 1] and not visited[y, right + 1]:
            right += 1

        visited[y, left : right + 1] = True

        for ny in (y - 1, y + 1):
            if ny < 0 or ny >= height:
                continue
            row = mask[ny, left : right + 1] & ~visited[ny, left : right + 1]
            hits = np.flatnonzero(row)
            if hits.size == 0:
                continue

            run_starts = hits[np.r_[True, np.diff(hits) > 1]]
            for offset in run_starts:
                stack.append((int(left + offset), ny))

    return visited


def make_target_mask(rgb: np.ndarray) -> np.ndarray:
    h, s, v = rgb_to_hsv_np(rgb)
    height, width = h.shape
    yy, xx = np.ogrid[:height, :width]

    r = rgb[..., 0]
    g = rgb[..., 1]
    b = rgb[..., 2]
    body_region = (
        (xx >= width * 0.06)
        & (xx <= width * 0.94)
        & (yy >= height * 0.19)
        & (yy <= height * 0.812)
    )
    header_region = (
        (xx >= width * 0.075)
        & (xx <= width * 0.925)
        & (yy >= height * 0.168)
        & (yy <= height * 0.275)
    )
    arch_region = (
        (((xx - width * 0.50) / (width * 0.34)) ** 2 + ((yy - height * 0.205) / (height * 0.080)) ** 2 <= 1.0)
        & (yy >= height * 0.145)
        & (yy <= height * 0.255)
    )
    foot_region = (
        (yy >= height * 0.785)
        & (yy <= height * 0.835)
        & (
            ((xx >= width * 0.085) & (xx <= width * 0.155))
            | ((xx >= width * 0.835) & (xx <= width * 0.910))
        )
    )
    cabinet_region = body_region | header_region | arch_region | foot_region

    blue_hue = (h >= 0.47) & (h <= 0.66)
    blue_dominant = (b > r + 0.08) & (g > r * 0.72) & (b > 0.16)
    saturated_panel = blue_hue & (s > 0.16) & (v > 0.16) & blue_dominant
    light_cyan_edges = blue_hue & (s > 0.06) & (v > 0.62) & (b > r + 0.04) & (g > r + 0.02)
    dark_cabinet = blue_hue & (s > 0.28) & (v > 0.08) & (b > r + 0.05)

    mask = cabinet_region & (saturated_panel | light_cyan_edges | dark_cabinet)
    mask = keep_seeded_components(
        mask,
        [
            (0.50, 0.19),
            (0.50, 0.24),
            (0.50, 0.32),
            (0.50, 0.43),
            (0.50, 0.54),
            (0.50, 0.66),
            (0.50, 0.76),
            (0.10, 0.46),
            (0.90, 0.46),
        ],
    )

    # Smooth the mask so antialiased glows and translucent shelf edges move with the cabinet color.
    mask_img = Image.fromarray((mask.astype(np.uint8) * 255), "L")
    mask_img = mask_img.filter(ImageFilter.GaussianBlur(radius=1.15))
    alpha = np.asarray(mask_img, dtype=np.float32) / 255.0
    alpha *= cabinet_region.astype(np.float32)

    color_confidence = np.clip((b - r - 0.03) / 0.24, 0.0, 1.0) * np.clip((s - 0.04) / 0.34, 0.0, 1.0)
    highlight_keep = 1.0 - np.clip((v - 0.86) / 0.16, 0.0, 1.0) * 0.34
    alpha = alpha * np.clip(0.30 + color_confidence * 0.82, 0.0, 1.0) * highlight_keep
    return np.clip(alpha, 0.0, 1.0)


def recolor(rgb: np.ndarray, mask_alpha: np.ndarray, main_hex: str, secondary_hex: str) -> np.ndarray:
    h, s, v = rgb_to_hsv_np(rgb)
    main_h, main_s, _ = hue_from_rgb01(hex_to_rgb01(main_hex))
    secondary_h, secondary_s, _ = hue_from_rgb01(hex_to_rgb01(secondary_hex))

    shade = np.clip((v - 0.16) / 0.84, 0.0, 1.0)
    shade = np.power(shade, 0.72)
    target_h = circular_lerp(secondary_h, main_h, shade)

    target_s = secondary_s * (1.0 - shade) + main_s * shade
    s_new = np.clip(s * 0.82 + target_s * 0.18, 0.08, 0.95)
    v_new = np.clip(v * 1.02 + np.clip(shade - 0.55, 0.0, 1.0) * 0.03, 0.0, 1.0)

    tinted = hsv_to_rgb_np(target_h, s_new, v_new)
    alpha = mask_alpha[..., None]
    return np.clip(rgb * (1.0 - alpha) + tinted * alpha, 0.0, 1.0)


def draw_label(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle((x0, y1 - 32, x1, y1), fill=(15, 26, 35, 220))
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    draw.text((x0 + 10, y1 - 26), label, fill=(255, 255, 255), font=font)


def make_contact_sheet(files: list[tuple[str, str, Path]], output_path: Path) -> None:
    thumbs = []
    thumb_w = 300
    thumb_h = 600
    for slug, _label, path in files:
        img = Image.open(path).convert("RGBA")
        img.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        tile = Image.new("RGBA", (thumb_w, thumb_h), (26, 33, 42, 255))
        tile.alpha_composite(img, ((thumb_w - img.width) // 2, 0))
        draw = ImageDraw.Draw(tile, "RGBA")
        draw_label(draw, (0, 0, thumb_w, thumb_h), slug.replace("_", " "))
        thumbs.append(tile.convert("RGB"))

    cols = 4
    rows = math.ceil(len(thumbs) / cols)
    gap = 16
    sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * gap, rows * thumb_h + (rows + 1) * gap), (240, 245, 248))
    for idx, tile in enumerate(thumbs):
        x = gap + (idx % cols) * (thumb_w + gap)
        y = gap + (idx // cols) * (thumb_h + gap)
        sheet.paste(tile, (x, y))
    sheet.save(output_path, quality=95)


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch recolor the blue inventory cabinet using 60/30 colorways.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--outdir", required=True, type=Path)
    args = parser.parse_args()

    args.outdir.mkdir(parents=True, exist_ok=True)
    source = Image.open(args.input).convert("RGB")
    rgb = np.asarray(source, dtype=np.float32) / 255.0
    mask_alpha = make_target_mask(rgb)

    mask_preview = np.dstack(
        [
            np.asarray(source, dtype=np.float32) * (1.0 - mask_alpha[..., None] * 0.65)
            + np.array([255.0, 60.0, 220.0]) * mask_alpha[..., None] * 0.65
        ]
    )
    Image.fromarray(np.clip(mask_preview, 0, 255).astype(np.uint8)).save(args.outdir / "_mask-preview.png")
    source.save(args.outdir / "_source.png")

    created: list[tuple[str, str, Path]] = []
    metadata = []
    for slug, label, main_hex, secondary_hex in PALETTES:
        out = recolor(rgb, mask_alpha, main_hex, secondary_hex)
        out_img = Image.fromarray((out * 255.0).round().astype(np.uint8), "RGB")
        out_path = args.outdir / f"{slug}_{main_hex[1:]}_{secondary_hex[1:]}.png"
        out_img.save(out_path)
        created.append((slug, label, out_path))
        metadata.append(
            {
                "version": slug[:2],
                "name": label,
                "rule": "60% main adjacent color + 30% secondary; original shading and highlights preserved",
                "main_hex": main_hex,
                "secondary_hex": secondary_hex,
                "file": str(out_path.resolve()),
            }
        )

    make_contact_sheet(created, args.outdir / "contact-sheet-12-colorways.png")
    (args.outdir / "palette-index.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Created {len(created)} variants in {args.outdir.resolve()}")
    print(args.outdir / "contact-sheet-12-colorways.png")


if __name__ == "__main__":
    main()
