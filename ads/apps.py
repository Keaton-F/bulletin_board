"""Конфигурация приложения ads."""

from django.apps import AppConfig


class AdsConfig(AppConfig):
    """Настройки приложения для управления объявлениями и отзывами."""

    name = "ads"
    verbose_name = "Объявления и отзывы"
