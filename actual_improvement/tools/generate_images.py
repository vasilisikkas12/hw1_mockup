"""Δημιουργεί τις εικόνες του assets/ (λογότυπο, banner, συνταγές, δείγματα).

Δεν χρειάζεται για να τρέξει η εφαρμογή. Απαιτεί Pillow και γραμματοσειρά Noto Color Emoji:
    pip install pillow
    python tools/generate_images.py
"""
import colorsys
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from smartpantry.data import FOODS, IMAGES_DIR, RECIPE_IMAGES_DIR, RECIPES, SAMPLES_DIR  # noqa: E402

EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
TEXT_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TEXT_FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def emoji(char: str, size: int) -> Image.Image:
    font = ImageFont.truetype(EMOJI_FONT, 109)
    img = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((0, 0), char, font=font, embedded_color=True)
    return img.resize((int(136 * size / 128), size), Image.LANCZOS)


def gradient(w, h, c1, c2):
    img = Image.new("RGB", (w, h))
    px = img.load()
    for x in range(w):
        t = x / max(w - 1, 1)
        col = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        for y in range(h):
            px[x, y] = col
    return img


def paste(base, img, xy):
    base.paste(img, xy, img)


def pastel(i, n):
    r, g, b = colorsys.hsv_to_rgb(i / n, 0.28, 1.0)
    return int(r * 255), int(g * 255), int(b * 255)


def make_logo():
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse((0, 0, 255, 255), fill=(200, 230, 201, 255))
    e = emoji("🍏", 150)
    paste(img, e, ((256 - e.width) // 2, (256 - e.height) // 2))
    img.save(IMAGES_DIR / "logo.png")


def make_hero():
    img = gradient(1200, 260, (200, 230, 201), (255, 241, 200))
    img = img.convert("RGBA")
    for i, ch in enumerate(["🥛", "🍅", "🍎", "🥚", "🧀", "🍞"]):
        e = emoji(ch, 120)
        paste(img, e, (60 + i * 190, 70 + (i % 2) * 30))
    img.convert("RGB").save(IMAGES_DIR / "hero.png")


def make_recipe_images():
    n = len(RECIPES)
    for i, r in enumerate(RECIPES):
        c = pastel(i, n)
        img = gradient(800, 320, c, (255, 255, 255)).convert("RGBA")
        big = emoji(r.icon, 220)
        paste(img, big, (60, 50))
        for j, ing in enumerate(r.ingredients):
            small = emoji(FOODS[ing].icon, 90)
            paste(img, small, (400 + j * 120, 115))
        img.convert("RGB").save(RECIPE_IMAGES_DIR / f"{r.slug}.png")


def make_samples():
    # Απόδειξη
    img = Image.new("RGB", (420, 640), "white")
    d = ImageDraw.Draw(img)
    bold, reg = ImageFont.truetype(TEXT_FONT_BOLD, 24), ImageFont.truetype(TEXT_FONT, 20)
    d.text((110, 24), "SUPER MARKET", font=bold, fill="black")
    d.text((120, 56), "ΑΠΟΔΕΙΞΗ ΛΙΑΝΙΚΗΣ", font=reg, fill="gray")
    items = [("ΓΑΛΑ ΦΡΕΣΚΟ 1L", "1,50"), ("ΚΟΤΟΠΟΥΛΟ ΩΜΟ", "5,00"), ("ΝΤΟΜΑΤΕΣ 0,5KG", "1,80"),
             ("ΑΥΓΑ 6ΤΜΧ", "3,00"), ("ΤΥΡΙ ΦΕΤΑ", "3,50")]
    y = 120
    for name, price in items:
        d.text((24, y), name, font=reg, fill="black")
        d.text((340, y), price, font=reg, fill="black")
        y += 44
    d.line((24, y + 10, 396, y + 10), fill="black", width=2)
    d.text((24, y + 28), "ΣΥΝΟΛΟ", font=bold, fill="black")
    d.text((320, y + 28), "14,80", font=bold, fill="black")
    d.text((90, y + 110), "ΕΥΧΑΡΙΣΤΟΥΜΕ ΓΙΑ ΤΗΝ ΠΡΟΤΙΜΗΣΗ", font=ImageFont.truetype(TEXT_FONT, 13), fill="gray")
    img.save(SAMPLES_DIR / "sample_receipt.png")

    # Ψυγείο
    img = gradient(600, 640, (225, 245, 254), (179, 229, 252)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((20, 20, 580, 620), 30, outline=(120, 144, 156), width=8)
    shelves = [["🥛", "🥚", "🧀"], ["🫑", "🍎", "🍗"], ["🍅", "🍞", "🍯"]]
    for r, row in enumerate(shelves):
        y = 40 + r * 195
        for c, ch in enumerate(row):
            paste(img, emoji(ch, 110), (60 + c * 170, y + 30))
        d.line((30, y + 170, 570, y + 170), fill=(120, 144, 156), width=6)
    img.convert("RGB").save(SAMPLES_DIR / "sample_fridge.png")


if __name__ == "__main__":
    for folder in (IMAGES_DIR, RECIPE_IMAGES_DIR, SAMPLES_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    make_logo(); make_hero(); make_recipe_images(); make_samples()
    print("Οι εικόνες δημιουργήθηκαν.")
