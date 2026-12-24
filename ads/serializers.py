"""Сериализаторы приложения ads для объявлений и отзывов."""

from rest_framework import serializers

from ads.models import Ad, Comment


class CommentSerializer(serializers.ModelSerializer[Comment]):
    """Сериализатор для модели отзыва."""

    author_first_name = serializers.ReadOnlyField(source="author.first_name")
    author_last_name = serializers.ReadOnlyField(source="author.last_name")
    author_image = serializers.ImageField(source="author.image", read_only=True)

    class Meta:
        """Метаданные сериализатора отзыва."""

        model = Comment
        fields = (
            "id",
            "text",
            "author",
            "author_first_name",
            "author_last_name",
            "author_image",
            "ad",
            "created_at",
        )
        read_only_fields = ("id", "author", "ad", "created_at")


class AdSerializer(serializers.ModelSerializer[Ad]):
    """Сериализатор для списка и создания объявлений."""

    author_first_name = serializers.ReadOnlyField(source="author.first_name")
    author_last_name = serializers.ReadOnlyField(source="author.last_name")
    phone = serializers.ReadOnlyField(source="author.phone")

    class Meta:
        """Метаданные сериализатора объявления."""

        model = Ad
        fields = (
            "id",
            "title",
            "price",
            "description",
            "author",
            "author_first_name",
            "author_last_name",
            "phone",
            "created_at",
        )
        read_only_fields = ("id", "author", "created_at")


class AdDetailSerializer(AdSerializer):
    """Детальный сериализатор объявления со списком отзывов."""

    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        """Метаданные детального сериализатора объявления."""

        model = Ad
        fields = (
            "id",
            "title",
            "price",
            "description",
            "author",
            "author_first_name",
            "author_last_name",
            "phone",
            "created_at",
            "comments",
        )
        read_only_fields = ("id", "author", "created_at")
