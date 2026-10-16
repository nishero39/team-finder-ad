import secrets
from io import BytesIO
from uuid import uuid4

from django.conf import settings
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from team_finder.constants import (
    AVATAR_BACKGROUND_COLORS,
    AVATAR_FONT_PATH,
    AVATAR_FONT_SIZE_RATIO,
    AVATAR_IMAGE_FORMAT,
    AVATAR_IMAGE_MODE,
    AVATAR_SIZE,
    AVATAR_TEXT_ANCHOR,
    AVATAR_TEXT_COLOR,
    AVATAR_TEXT_ORIGIN,
    AVATAR_TEXT_PADDING_RATIO,
)


def generate_avatar(name):
    image = Image.new(AVATAR_IMAGE_MODE, AVATAR_SIZE, secrets.choice(AVATAR_BACKGROUND_COLORS))
    draw = ImageDraw.Draw(image)
    width, height = AVATAR_SIZE
    font_size = max(1, int(min(AVATAR_SIZE) * AVATAR_FONT_SIZE_RATIO))
    text_width_limit = width * (1 - 2 * AVATAR_TEXT_PADDING_RATIO)
    text_height_limit = height * (1 - 2 * AVATAR_TEXT_PADDING_RATIO)
    letter = name.strip()[:1].upper()
    while True:
        font = ImageFont.truetype(str(settings.BASE_DIR / AVATAR_FONT_PATH), size=font_size)
        left, top, right, bottom = draw.textbbox(AVATAR_TEXT_ORIGIN, letter, font=font)
        text_width, text_height = right - left, bottom - top
        if (text_width <= text_width_limit and text_height <= text_height_limit) or font_size == 1:
            break
        scale = min(text_width_limit / max(text_width, 1), text_height_limit / max(text_height, 1))
        font_size = max(1, min(font_size - 1, int(font_size * scale)))
    position = (
        width * AVATAR_TEXT_ANCHOR[0] - (left + right) / 2,
        height * AVATAR_TEXT_ANCHOR[1] - (top + bottom) / 2,
    )
    draw.text(position, letter, font=font, fill=AVATAR_TEXT_COLOR)
    buffer = BytesIO()
    image.save(buffer, format=AVATAR_IMAGE_FORMAT)
    return ContentFile(buffer.getvalue(), name=f"{uuid4().hex}.{AVATAR_IMAGE_FORMAT.lower()}")
