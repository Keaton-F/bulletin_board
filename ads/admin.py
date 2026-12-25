"""Настройки административной панели для приложения ads."""

from django.contrib import admin

from ads.models import Ad, Comment


@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    """Конфигурация отображения объявлений в админке Django."""

    list_display = ("id", "title", "price", "author", "created_at")
    list_filter = ("created_at",)
    search_fields = ("title", "description", "author__email")
    ordering = ("-created_at",)


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Конфигурация отображения отзывов в админке Django."""

    list_display = ("id", "ad", "author", "created_at")
    list_filter = ("created_at",)
    search_fields = ("text", "author__email", "ad__title")
    ordering = ("-created_at",)
