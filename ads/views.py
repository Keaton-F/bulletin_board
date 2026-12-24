"""Контроллеры приложения ads для управления объявлениями и отзывами."""

from django.db.models import QuerySet
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.request import Request
from rest_framework.response import Response

from ads.filters import AdFilter
from ads.models import Ad, Comment
from ads.paginators import AdPagination
from ads.permissions import IsOwnerOrAdmin
from ads.serializers import AdDetailSerializer, AdSerializer, CommentSerializer


class AdViewSet(viewsets.ModelViewSet[Ad]):
    """ViewSet для CRUD-операций с объявлениями, поиска и просмотра своих объявлений."""

    queryset = Ad.objects.select_related("author").prefetch_related("comments").all()
    pagination_class = AdPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = AdFilter

    def get_serializer_class(self) -> type[serializers.BaseSerializer[Ad]]:
        """Возвращает детальный сериализатор для одного объявления или базовый для списка."""
        if self.action == "retrieve":
            return AdDetailSerializer
        return AdSerializer

    def get_permissions(self) -> list[permissions.BasePermission]:
        """Определяет права доступа в зависимости от выполняемого действия."""
        if self.action == "list":
            return [permissions.AllowAny()]
        if self.action in ("retrieve", "create", "me"):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsOwnerOrAdmin()]

    def perform_create(self, serializer: serializers.BaseSerializer[Ad]) -> None:
        """Автоматически привязывает текущего пользователя как автора объявления."""
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request: Request) -> Response:
        """Возвращает пагинированный список объявлений текущего пользователя."""
        if not request.user.is_authenticated:
            return Response(status=401)
        queryset = self.filter_queryset(self.get_queryset().filter(author=request.user))
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet[Comment]):
    """ViewSet для CRUD-операций с отзывами к конкретному объявлению."""

    serializer_class = CommentSerializer

    def get_queryset(self) -> QuerySet[Comment]:
        """Возвращает список отзывов, относящихся к указанному объявлению."""
        ad_id: int = int(self.kwargs.get("ad_pk", 0))
        return Comment.objects.select_related("author", "ad").filter(ad_id=ad_id)

    def get_permissions(self) -> list[permissions.BasePermission]:
        """Определяет права доступа для работы с отзывами."""
        if self.action in ("list", "retrieve", "create"):
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsOwnerOrAdmin()]

    def perform_create(self, serializer: serializers.BaseSerializer[Comment]) -> None:
        """Привязывает отзыв к текущему пользователю и выбранному объявлению."""
        ad = get_object_or_404(Ad, pk=self.kwargs.get("ad_pk"))
        serializer.save(author=self.request.user, ad=ad)
