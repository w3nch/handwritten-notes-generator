from PIL import Image, ImageDraw, ImageFont
import random
import os
import numpy as np

# -------- CONFIG --------
FONT_FILE = "static/Caveat-Medium.ttf"   # .ttf or .otf
FONT_SIZE = 36

PAGE_WIDTH = 2480    # A4 @ 300 DPI
PAGE_HEIGHT = 3508

LEFT_MARGIN = 120
RIGHT_MARGIN = 120
TOP_MARGIN = 120
BOTTOM_MARGIN = 140

LINE_SPACING = 58
PARAGRAPH_SPACING = 30

INK_COLOR = (20, 20, 20)        # realistic pen black
DRAW_RULED_LINES = True

BASELINE_OFFSET = -6            # text sits on the ruled line
OUTPUT_PREFIX = "handwritten_page"

# ------------------------

def add_paper_noise(img):
    arr = np.array(img, dtype="int16")
    noise = np.random.randint(-4, 4, arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype("uint8")
    return Image.fromarray(arr)


def create_page():
    img = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
    draw = ImageDraw.Draw(img)

    if DRAW_RULED_LINES:
        y = TOP_MARGIN + FONT_SIZE + 8
        while y < PAGE_HEIGHT - BOTTOM_MARGIN:
            draw.line(
                [(LEFT_MARGIN - 30, y),
                 (PAGE_WIDTH - RIGHT_MARGIN + 30, y)],
                fill=(220, 220, 220),
                width=2
            )
            y += LINE_SPACING

    return img, draw


def load_font():
    if not os.path.exists(FONT_FILE):
        raise FileNotFoundError(f"Font file not found: {FONT_FILE}")
    return ImageFont.truetype(FONT_FILE, FONT_SIZE)


def wrap_text_by_pixels(text, font, max_width, draw):
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + (" " if current_line else "") + word
        if draw.textlength(test_line, font=font) <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines


def render_text(input_file):
    font = load_font()

    with open(input_file, "r", encoding="utf-8") as f:
        text = f.read()

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    page_num = 1
    img, draw = create_page()
    y = TOP_MARGIN + FONT_SIZE

    max_text_width = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN

    for para in paragraphs:
        lines = wrap_text_by_pixels(para, font, max_text_width, draw)

        for line in lines:
            jitter_x = random.randint(-2, 2)

            draw.text(
                (LEFT_MARGIN + jitter_x, y + BASELINE_OFFSET),
                line,
                fill=INK_COLOR,
                font=font
            )

            y += LINE_SPACING + random.choice([-1, 0, 1])

            if y > PAGE_HEIGHT - BOTTOM_MARGIN:
                img = add_paper_noise(img)
                img.save(f"{OUTPUT_PREFIX}_{page_num}.png")
                page_num += 1
                img, draw = create_page()
                y = TOP_MARGIN + FONT_SIZE

        y += PARAGRAPH_SPACING

    img = add_paper_noise(img)
    img.save(f"{OUTPUT_PREFIX}_{page_num}.png")

    print(f"[+] Generated {page_num} handwritten page(s)")


if __name__ == "__main__":
    render_text("input.txt")
