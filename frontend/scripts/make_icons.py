"""Draw the app icons (ink square, lime leaf) into public/icons and src/app/apple-icon.png.
Run from frontend/: uv run --directory ../backend python ../frontend/scripts/make_icons.py"""

import math
from pathlib import Path

from PIL import Image, ImageDraw

INK, LIME, WHITE = (28, 28, 30, 255), (228, 243, 92, 255), (255, 255, 255, 255)
ROOT = Path(__file__).resolve().parent.parent


def leaf(size: int, scale: float, color: tuple[int, int, int, int], rib: tuple[int, int, int, int] | None) -> Image.Image:
    """A lens-shaped leaf on a 45 degree tilt, `scale` of the canvas wide, drawn 4x and scaled down for smooth edges."""
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a, h = s * scale / 2, s * scale * 0.24  # half length, half width
    pts = [(a * math.cos(t), h * math.sin(t) * (1 - 0.15 * math.cos(t))) for t in [i / 120 * 2 * math.pi for i in range(120)]]
    rot = math.radians(-45)
    cx = cy = s / 2

    def turn(x: float, y: float) -> tuple[float, float]:
        return cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)

    d.polygon([turn(x, y) for x, y in pts], fill=color)
    if rib:
        d.line([turn(-a * 0.92, 0), turn(a * 0.8, 0)], fill=rib, width=max(4, s // 60))
        d.line([turn(-a * 0.92, 0), turn(-a * 1.12, 0)], fill=color, width=max(4, s // 60))  # stem
    return img.resize((size, size), Image.LANCZOS)


def tile(size: int, scale: float, rounded: bool) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((0, 0, size - 1, size - 1), radius=size * 0.22 if rounded else 0, fill=INK)
    img.alpha_composite(leaf(size, scale, LIME, INK))
    return img


def main() -> None:
    out = ROOT / "public" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    tile(192, 0.62, True).save(out / "icon-192.png")
    tile(512, 0.62, True).save(out / "icon-512.png")
    tile(512, 0.48, False).save(out / "icon-maskable-512.png")  # full bleed, leaf inside the 80% safe zone
    leaf(96, 0.8, WHITE, None).save(out / "badge-96.png")  # Android status bar: white on transparent
    tile(180, 0.6, False).convert("RGB").save(ROOT / "src" / "app" / "apple-icon.png")  # iOS rounds it itself


if __name__ == "__main__":
    main()
