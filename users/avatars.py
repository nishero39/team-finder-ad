import secrets
from io import BytesIO
from uuid import uuid4

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont


def generate_avatar(name):
    colors = ("#566D7E", "#526D60", "#756486", "#86645D", "#5F6E90")
    image = Image.new("RGB", (256, 256), secrets.choice(colors))
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(
        str(settings.BASE_DIR / "static/fonts/Neue_Haas_Grotesk_Display_Pro_75_Bold.otf"),
        size=128,
    )
    letter = name.strip()[:1].upper()
    left, top, right, bottom = draw.textbbox((0, 0), letter, font=font)
    position = ((256 - right - left) / 2, (256 - bottom - top) / 2)
    draw.text(position, letter, font=font, fill="white")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.png")
