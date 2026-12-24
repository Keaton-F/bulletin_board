"""Классы прав доступа для объявлений и отзывов приложения ads."""

from typing import Any

from rest_framework import permissions
from rest_framework.request import Request
from rest_framework.views import APIView

from users.models import User


class IsOwnerOrAdmin(permissions.BasePermission):
    """Разрешает изменение и удаление объекта только его автору или администратору."""

    def has_object_permission(self, request: Request, view: APIView, obj: Any) -> bool:
        """Проверяет право доступа к конкретному объекту объявления или отзыва."""
        if request.method in permissions.SAFE_METHODS:
            return True

        user = request.user
        if not user or not user.is_authenticated:
            return False

        is_admin = getattr(user, "role", None) == User.Role.ADMIN or user.is_staff
        return bool(obj.author == user or is_admin)
