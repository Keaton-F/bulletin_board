"""Контроллеры приложения users для регистрации, профиля и восстановления пароля."""

from typing import Any

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User
from users.serializers import (
    ResetPasswordConfirmSerializer,
    ResetPasswordSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)


class UserRegisterView(generics.CreateAPIView[User]):
    """Контроллер регистрации нового пользователя."""

    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]


class UserProfileView(generics.RetrieveUpdateAPIView[User]):
    """Контроллер просмотра и обновления профиля текущего пользователя."""

    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self) -> User:
        """Возвращает объект текущего аутентифицированного пользователя."""
        return self.request.user  # type: ignore[return-value]


class ResetPasswordView(APIView):
    """Контроллер отправки ссылки для сброса пароля на email пользователя."""

    permission_classes = [permissions.AllowAny]

    @extend_schema(request=ResetPasswordSerializer, responses={200: None})
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Генерирует uid и token и отправляет ссылку восстановления пароля на почту."""
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        user = User.objects.filter(email=email).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            base_url = settings.FRONTEND_RESET_PASSWORD_URL.rstrip("/")
            reset_link = f"{base_url}/{uid}/{token}"

            send_mail(
                subject="Восстановление пароля",
                message=f"Для сброса пароля перейдите по ссылке: {reset_link}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

        return Response(
            {"detail": "Если указанный email зарегистрирован, инструкция по сбросу пароля отправлена."},
            status=status.HTTP_200_OK,
        )


class ResetPasswordConfirmView(APIView):
    """Контроллер установки нового пароля по uid и token."""

    permission_classes = [permissions.AllowAny]

    @extend_schema(request=ResetPasswordConfirmSerializer, responses={200: None})
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Подтверждает токен восстановления и сохраняет новый пароль."""
        serializer = ResetPasswordConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Пароль успешно изменен."}, status=status.HTTP_200_OK)
