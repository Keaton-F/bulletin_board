"""Тесты для приложения users (регистрация, JWT, профиль, сброс пароля)."""

import pytest
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import status
from rest_framework.test import APIClient

from users.models import User


@pytest.fixture
def api_client() -> APIClient:
    """Возвращает экземпляр тестового API-клиента DRF."""
    return APIClient()


@pytest.fixture
def user(db: None) -> User:
    """Создает и возвращает обычного тестового пользователя."""
    return User.objects.create_user(
        email="user@example.com",
        password="StrongPassword123!",
        first_name="Иван",
        last_name="Иванов",
        phone="+79991112233",
    )


@pytest.mark.django_db
class TestUserEndpoints:
    """Набор тестов для эндпоинтов регистрации, профиля и восстановления пароля."""

    def test_register_user_success(self, api_client: APIClient) -> None:
        """Проверяет успешную регистрацию нового пользователя."""
        url = reverse("users:register")
        payload = {
            "email": "newuser@example.com",
            "first_name": "Петр",
            "last_name": "Петров",
            "phone": "+79990001122",
            "password": "StrongPassword123!",
        }
        response = api_client.post(url, payload, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["email"] == "newuser@example.com"
        assert "password" not in response.data
        assert User.objects.filter(email="newuser@example.com").exists()

    def test_obtain_jwt_token(self, api_client: APIClient, user: User) -> None:
        """Проверяет получение пары access и refresh токенов по email и паролю."""
        url = reverse("users:token_obtain_pair")
        response = api_client.post(
            url,
            {"email": user.email, "password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data

    def test_get_and_update_profile(self, api_client: APIClient, user: User) -> None:
        """Проверяет просмотр и частичное обновление профиля текущего пользователя."""
        api_client.force_authenticate(user=user)
        url = reverse("users:profile")

        get_response = api_client.get(url)
        assert get_response.status_code == status.HTTP_200_OK
        assert get_response.data["email"] == user.email

        patch_response = api_client.patch(url, {"first_name": "Алексей"}, format="json")
        assert patch_response.status_code == status.HTTP_200_OK
        user.refresh_from_db()
        assert user.first_name == "Алексей"

    def test_password_reset_flow(self, api_client: APIClient, user: User) -> None:
        """Проверяет отправку письма со ссылкой сброса пароля и установку нового пароля."""
        reset_url = reverse("users:reset_password")
        response = api_client.post(reset_url, {"email": user.email}, format="json")

        assert response.status_code == status.HTTP_200_OK
        assert len(mail.outbox) == 1
        assert user.email in mail.outbox[0].to

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        confirm_url = reverse("users:reset_password_confirm")

        confirm_response = api_client.post(
            confirm_url,
            {"uid": uid, "token": token, "new_password": "NewStrongPassword456!"},
            format="json",
        )
        assert confirm_response.status_code == status.HTTP_200_OK

        user.refresh_from_db()
        assert user.check_password("NewStrongPassword456!")

    def test_password_reset_confirm_invalid_token(self, api_client: APIClient, user: User) -> None:
        """Проверяет отказ при передаче некорректного токена восстановления пароля."""
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        confirm_url = reverse("users:reset_password_confirm")

        response = api_client.post(
            confirm_url,
            {"uid": uid, "token": "invalid-token", "new_password": "NewStrongPassword456!"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
