"""Маршруты приложения ads."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from ads.apps import AdsConfig
from ads.views import AdViewSet, CommentViewSet

app_name = AdsConfig.name

router = DefaultRouter()
router.register(r"ads", AdViewSet, basename="ads")

comment_list = CommentViewSet.as_view({"get": "list", "post": "create"})
comment_detail = CommentViewSet.as_view(
    {
        "get": "retrieve",
        "put": "update",
        "patch": "partial_update",
        "delete": "destroy",
    }
)

urlpatterns = [
    path("", include(router.urls)),
    path("ads/<int:ad_pk>/comments/", comment_list, name="ad-comments-list"),
    path("ads/<int:ad_pk>/comments/<int:pk>/", comment_detail, name="ad-comments-detail"),
]
