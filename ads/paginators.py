"""Пагинаторы приложения ads."""

from rest_framework.pagination import PageNumberPagination


class AdPagination(PageNumberPagination):
    """Пагинатор списка объявлений (по 4 объявления на страницу)."""

    page_size = 4
    page_size_query_param = "page_size"
    max_page_size = 20
