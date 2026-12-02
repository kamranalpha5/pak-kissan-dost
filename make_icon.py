"""Pak Kissan Dost logo: golden wheat on deep green. Generates assets/icon.png (1024) and assets/splash.png (2732)."""
import os
from PIL import Image, ImageDraw

GREEN = (27, 94, 32, 255)
GREEN_LT = (46, 125, 50, 255)
GOLD = (242, 183, 5, 255)
LEAF = (139, 195, 74, 255)
S = 1024


def grain_layer(w, h, color):
    """An upright grain (ellipse) on its own transparent layer."""
    img = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([w // 2, h // 2, w * 3 // 2, h * 3 // 2], fill=color)
    return img


def paste_rotated(base, layer, cx, cy, angle):
    r = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))


def draw_wheat(d, img):
    d.line([(512, 300), (512, 790)], fill=GOLD, width=26)
    for y, dx in [(345, 82), (435, 88), (525, 92), (615, 92), (700, 86)]:
        paste_rotated(img, grain_layer(84, 150, GOLD), 512 - dx, y, -32)
        paste_rotated(img, grain_layer(84, 150, GOLD), 512 + dx, y, 32)
    paste_rotated(img, grain_layer(88, 165, GOLD), 512, 255, 0)
    paste_rotated(img, grain_layer(95, 230, LEAF), 395, 800, -48)
    paste_rotated(img, grain_layer(95, 230, LEAF), 629, 800, 48)


def make_icon():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, S, S], radius=210, fill=GREEN)
    d.ellipse([512 - 350, 512 - 350, 512 + 350, 512 + 350], fill=GREEN_LT)
    d.rounded_rectangle([46, 46, S - 46, S - 46], radius=180, outline=GOLD, width=9)
    draw_wheat(d, img)
    return img


os.makedirs("assets", exist_ok=True)
icon = make_icon()
icon.save("assets/icon.png")
splash = Image.new("RGBA", (2732, 2732), GREEN)
splash.alpha_composite(icon, ((2732 - S) // 2, (2732 - S) // 2))
splash.convert("RGB").save("assets/splash.png")
print("icon.png", icon.size, "splash.png", splash.size)
