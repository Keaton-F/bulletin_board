"""Фильтры для поиска объявлений приложения ads."""

import django_filters

from ads.models import Ad


class AdFilter(django_filters.FilterSet):
    """Набор фильтров для поиска объявлений по названию."""

    title = django_filters.CharFilter(field_name="title", lookup_expr="icontains")

    class Meta:
        """Метаданные фильтра объявлений."""

        model = Ad
        fields = ("title",)
