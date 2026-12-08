"""Meme Generator - Flask + Pillow aplikacija, zapakirana v Docker."""

import base64
import io
import os
import socket

from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # največ 10 MB

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp", "bmp"}
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # v Docker kontejnerju
    "/System/Library/Fonts/Supplemental/Impact.ttf",  # macOS (lokalni razvoj)
]
MAX_WIDTH = 1000


def docker_info():
    """Podatki, ki dokazujejo, da aplikacija teče v Docker kontejnerju."""
    in_docker = os.path.exists("/.dockerenv") or os.environ.get("RUNNING_IN_DOCKER") == "1"
    return {"in_docker": in_docker, "container_id": socket.gethostname()}


def load_font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def wrap_text(draw, text, font, max_width):
    """Razbije tekst v vrstice, ki se prilegajo širini slike."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=font) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_caption(img, text, position):
    """Nariše bel tekst s črno obrobo na vrh ali dno slike."""
    if not text.strip():
        return
    draw = ImageDraw.Draw(img)
    width, height = img.size
    text = text.upper()
    margin = int(width * 0.04)

    # Zmanjšuj pisavo, dokler tekst ne zasede največ ~25 % višine slike.
    size = max(int(width / 9), 12)
    while True:
        font = load_font(size)
        lines = wrap_text(draw, text, font, width - 2 * margin)
        line_h = font.getbbox("Ay")[3] + int(size * 0.15)
        if line_h * len(lines) <= height * 0.25 or size <= 14:
            break
        size -= 2

    stroke = max(2, size // 15)
    total_h = line_h * len(lines)
    y = margin if position == "top" else height - total_h - margin
    for line in lines:
        line_w = draw.textlength(line, font=font)
        x = (width - line_w) / 2
        draw.text((x, y), line, font=font, fill="white",
                  stroke_width=stroke, stroke_fill="black")
        y += line_h


def make_meme(file_storage, top_text, bottom_text):
    """Prejem datoteke -> obdelava s Pillow -> PNG v pomnilniku."""
    img = Image.open(file_storage.stream)
    img = ImageOps.exif_transpose(img).convert("RGB")
    if img.width > MAX_WIDTH:
        ratio = MAX_WIDTH / img.width
        img = img.resize((MAX_WIDTH, int(img.height * ratio)), Image.LANCZOS)

    draw_caption(img, top_text, "top")
    draw_caption(img, bottom_text, "bottom")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@app.route("/", methods=["GET", "POST"])
def index():
    ctx = {"docker": docker_info(), "error": None, "meme": None,
           "top": "", "bottom": ""}
    if request.method == "POST":
        file = request.files.get("image")
        ctx["top"] = request.form.get("top_text", "")
        ctx["bottom"] = request.form.get("bottom_text", "")
        if not file or not file.filename:
            ctx["error"] = "Izberi sliko."
        elif file.filename.rsplit(".", 1)[-1].lower() not in ALLOWED_EXTENSIONS:
            ctx["error"] = "Nepodprt format slike."
        else:
            try:
                png = make_meme(file, ctx["top"], ctx["bottom"])
                ctx["meme"] = base64.b64encode(png).decode("ascii")
            except UnidentifiedImageError:
                ctx["error"] = "Datoteke ni bilo mogoče prebrati kot sliko."
    return render_template("index.html", **ctx)


@app.route("/health")
def health():
    return {"status": "ok", **docker_info()}


@app.errorhandler(413)
def too_large(_):
    return render_template("index.html", docker=docker_info(),
                           error="Slika je prevelika (največ 10 MB).",
                           meme=None, top="", bottom=""), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
