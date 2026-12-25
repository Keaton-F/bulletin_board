"""Модели объявлений и отзывов приложения ads."""

from django.conf import settings
from django.db import models


class Ad(models.Model):
    """Модель объявления на доске."""

    title = models.CharField(max_length=255, verbose_name="Название товара")
    price = models.PositiveIntegerField(verbose_name="Цена товара")
    description = models.TextField(blank=True, null=True, verbose_name="Описание товара")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ads",
        verbose_name="Автор объявления",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время создания")

    class Meta:
        """Метаданные модели объявления."""

        verbose_name = "Объявление"
        verbose_name_plural = "Объявления"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Возвращает строковое представление объявления."""
        return f"{self.title} ({self.price} руб.)"


class Comment(models.Model):
    """Модель отзыва к объявлению."""

    text = models.TextField(verbose_name="Текст отзыва")
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Автор отзыва",
    )
    ad = models.ForeignKey(
        Ad,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Объявление",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время создания")

    class Meta:
        """Метаданные модели отзыва."""

        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        """Возвращает строковое представление отзыва."""
        return f"Отзыв от {self.author} на «{self.ad.title}»"
