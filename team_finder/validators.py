from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator


def validate_github_url(value):
    if not value:
        return
    URLValidator(schemes=["http", "https"])(value)
    url = urlsplit(value)
    if url.hostname not in {"github.com", "www.github.com"} or url.username or url.password:
        raise ValidationError("Укажите ссылку на github.com.")
