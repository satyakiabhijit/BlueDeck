"""Generates the BlueDeck application icons (res/app.ico, res/app_light.ico, and msix/Assets/*.png).
Requires Python 3 and Pillow (PIL).
"""
import io
import os
import struct
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SIZES = [16, 20, 24, 32, 40, 48, 64, 256]
SUPER = 4


def lerp(a, b, t):
    return int(a + (b - a) * t + 0.5)


def render_bluedeck_icon(size, light_variant=False):
    big = size * SUPER
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))

    # 1. Rounded squircle gradient background
    bg = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    px = bg.load()
    c0 = (56, 189, 248) if not light_variant else (14, 165, 233)
    c1 = (10, 132, 255) if not light_variant else (0, 102, 230)
    c2 = (0, 64, 184) if not light_variant else (0, 52, 155)
    for y in range(big):
        for x in range(big):
            t = (x + y) / (2.0 * max(1, big - 1))
            if t < 0.45:
                u = t / 0.45
                r, g, b = lerp(c0[0], c1[0], u), lerp(c0[1], c1[1], u), lerp(c0[2], c1[2], u)
            else:
                u = (t - 0.45) / 0.55
                r, g, b = lerp(c1[0], c2[0], u), lerp(c1[1], c2[1], u), lerp(c1[2], c2[2], u)
            # Subtle top glass sheen
            if y < big * 0.48:
                s = (1.0 - y / (big * 0.48)) * 0.24
                r, g, b = lerp(r, 255, s), lerp(g, 255, s), lerp(b, 255, s)
            px[x, y] = (r, g, b, 255)

    pad = big * (12.0 / 256.0)
    rad = big * (54.0 / 256.0)
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).rounded_rectangle([pad, pad, big - pad, big - pad], radius=rad, fill=255)
    bg.putalpha(mask)
    img = Image.alpha_composite(img, bg)

    # 2. Subtle frosted glass rim
    rim = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    rim_w = max(2, int(round(big * (4.0 / 256.0))))
    ImageDraw.Draw(rim).rounded_rectangle(
        [pad + rim_w * 0.5, pad + rim_w * 0.5, big - pad - rim_w * 0.5, big - pad - rim_w * 0.5],
        radius=max(2, rad - rim_w * 0.5),
        outline=(255, 255, 255, 95),
        width=rim_w,
    )
    img = Image.alpha_composite(img, rim)

    # 3. Back deck card (frosted translucent white)
    s = big / 256.0
    back = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(back).rounded_rectangle([64 * s, 56 * s, 192 * s, 98 * s], radius=14 * s, fill=(255, 255, 255, 105))
    img = Image.alpha_composite(img, back)

    # 4. Main front deck / battery card
    front = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    ImageDraw.Draw(front).rounded_rectangle([48 * s, 82 * s, 208 * s, 196 * s], radius=28 * s, fill=(255, 255, 255, 248))
    img = Image.alpha_composite(img, front)

    # 5. Blue energy bolt inside front card
    bolt = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    pts = [(135 * s, 102 * s), (103 * s, 144 * s), (128 * s, 144 * s), (121 * s, 176 * s), (153 * s, 134 * s), (128 * s, 134 * s)]
    ImageDraw.Draw(bolt).polygon(pts, fill=(10, 132, 255, 255))
    img = Image.alpha_composite(img, bolt)

    return img.resize((size, size), Image.LANCZOS)


def save_ico(path, images):
    entries = []
    data = bytearray()
    offset = 6 + 16 * len(images)
    for img in images:
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        png = buf.getvalue()
        w = 0 if img.width == 256 else img.width
        h = 0 if img.height == 256 else img.height
        entries.append(struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(png), offset))
        data.extend(png)
        offset += len(png)
    header = struct.pack("<HHH", 0, 1, len(images))
    with open(path, "wb") as f:
        f.write(header)
        for e in entries:
            f.write(e)
        f.write(data)


def main():
    dark_imgs = [render_bluedeck_icon(sz, light_variant=False) for sz in SIZES]
    light_imgs = [render_bluedeck_icon(sz, light_variant=True) for sz in SIZES]
    save_ico(os.path.join(HERE, "app.ico"), dark_imgs)
    save_ico(os.path.join(HERE, "app_light.ico"), light_imgs)

    msix_dir = os.path.join(ROOT, "msix", "Assets")
    if os.path.isdir(msix_dir):
        render_bluedeck_icon(50).save(os.path.join(msix_dir, "StoreLogo.png"))
        render_bluedeck_icon(44).save(os.path.join(msix_dir, "Square44x44Logo.png"))
        render_bluedeck_icon(150).save(os.path.join(msix_dir, "Square150x150Logo.png"))
        wide = Image.new("RGBA", (310, 150), (0, 0, 0, 0))
        emblem = render_bluedeck_icon(110)
        wide.paste(emblem, ((310 - 110) // 2, (150 - 110) // 2), emblem)
        wide.save(os.path.join(msix_dir, "Wide310x150Logo.png"))
    print("Generated BlueDeck icons and MSIX assets.")


if __name__ == "__main__":
    main()
