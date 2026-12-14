from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Пользователь CRM.

    Наследуется от AbstractUser: username, email, password,
    is_staff, is_active, is_superuser, группы и права — из коробки.
    """

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.username
