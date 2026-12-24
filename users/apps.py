"""Конфигурация приложения users."""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Настройки приложения для управления пользователями."""

    name = "users"
    verbose_name = "Пользователи"
