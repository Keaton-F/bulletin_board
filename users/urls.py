"""Маршруты приложения users."""

from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.apps import UsersConfig
from users.views import ResetPasswordConfirmView, ResetPasswordView, UserProfileView, UserRegisterView

app_name = UsersConfig.name

urlpatterns = [
    path("register/", UserRegisterView.as_view(), name="register"),
    path("me/", UserProfileView.as_view(), name="profile"),
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("reset_password/", ResetPasswordView.as_view(), name="reset_password"),
    path("reset_password_confirm", ResetPasswordConfirmView.as_view(), name="reset_password_confirm"),
    path("reset_password_confirm/", ResetPasswordConfirmView.as_view(), name="reset_password_confirm_slash"),
]
