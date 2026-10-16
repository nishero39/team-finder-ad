from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from team_finder.constants import (
    PHONE_NATIONAL_LENGTH,
    USER_ABOUT_MAX_LENGTH,
    USER_NAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
)
from team_finder.validators import validate_github_url

from .avatars import generate_avatar
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("Email", unique=True)
    name = models.CharField("Имя", max_length=USER_NAME_MAX_LENGTH)
    surname = models.CharField("Фамилия", max_length=USER_NAME_MAX_LENGTH)
    avatar = models.ImageField("Аватар", upload_to="avatars/")
    phone = models.CharField(
        "Телефон",
        max_length=USER_PHONE_MAX_LENGTH,
        null=True,
        unique=True,
        validators=[
            RegexValidator(
                r"^(?:8[0-9]{10}|\+7[0-9]{10})$",
                "Введите телефон в формате 8XXXXXXXXXX или +7XXXXXXXXXX.",
            )
        ],
    )
    github_url = models.URLField("Ссылка на GitHub", blank=True, validators=[validate_github_url])
    about = models.TextField("О себе", max_length=USER_ABOUT_MAX_LENGTH, blank=True)
    is_active = models.BooleanField("Активен", default=True)
    is_staff = models.BooleanField("Доступ в админ-панель", default=False)
    date_joined = models.DateTimeField("Дата регистрации", default=timezone.now)
    favorites = models.ManyToManyField(
        "projects.Project", related_name="interested_users", blank=True, verbose_name="Избранное"
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    class Meta:
        ordering = ["-id"]
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        constraints = [models.UniqueConstraint(Lower("email"), name="users_email_case_unique")]

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"

    def get_full_name(self):
        return f"{self.name} {self.surname}"

    def get_short_name(self):
        return self.name

    def clean(self):
        super().clean()
        self.email = self.email.strip().lower()
        self.phone = self.normalize_phone(self.phone)

    @staticmethod
    def normalize_phone(value):
        if not value:
            return None
        value = value.strip()
        if value.startswith("8") and len(value) == PHONE_NATIONAL_LENGTH:
            return "+7" + value[1:]
        return value

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        self.phone = self.normalize_phone(self.phone)
        if not self.avatar:
            self.avatar = generate_avatar(self.name)
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = set(kwargs["update_fields"]) | {"avatar"}
        super().save(*args, **kwargs)
