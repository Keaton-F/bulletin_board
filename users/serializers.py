"""Сериализаторы приложения users для регистрации, профиля и сброса пароля."""

from typing import Any

from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers

from users.models import User


class UserRegistrationSerializer(serializers.ModelSerializer[User]):
    """Сериализатор регистрации нового пользователя."""

    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        """Метаданные сериализатора регистрации."""

        model = User
        fields = ("id", "email", "first_name", "last_name", "phone", "image", "password")

    def validate_password(self, value: str) -> str:
        """Проверяет пароль с помощью встроенных валидаторов Django."""
        validate_password(value)
        return value

    def create(self, validated_data: dict[str, Any]) -> User:
        """Создает нового пользователя с хешированием пароля."""
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class UserProfileSerializer(serializers.ModelSerializer[User]):
    """Сериализатор просмотра и редактирования профиля пользователя."""

    class Meta:
        """Метаданные сериализатора профиля."""

        model = User
        fields = ("id", "email", "first_name", "last_name", "phone", "role", "image")
        read_only_fields = ("id", "email", "role")


class ResetPasswordSerializer(serializers.Serializer[dict[str, Any]]):
    """Сериализатор запроса ссылки на сброс пароля по email."""

    email = serializers.EmailField()


class ResetPasswordConfirmSerializer(serializers.Serializer[dict[str, Any]]):
    """Сериализатор подтверждения сброса пароля по uid и token."""

    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        """Проверяет корректность uid, валидность токена и надежность нового пароля."""
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            raise serializers.ValidationError({"uid": "Некорректный идентификатор пользователя."})

        if not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError({"token": "Недействительный или просроченный токен."})

        validate_password(attrs["new_password"], user=user)
        attrs["user"] = user
        return attrs

    def save(self, **kwargs: Any) -> dict[str, Any]:
        """Устанавливает и сохраняет новый пароль пользователя."""
        user: User = self.validated_data["user"]
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password"])
        return {"user": user}
