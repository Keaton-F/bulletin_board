"""Тесты для приложения ads (объявления, отзывы, фильтрация, пагинация, права доступа)."""

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from ads.models import Ad, Comment
from users.models import User


@pytest.fixture
def api_client() -> APIClient:
    """Возвращает экземпляр тестового API-клиента DRF."""
    return APIClient()


@pytest.fixture
def author_user(db: None) -> User:
    """Создает пользователя-автора объявлений."""
    return User.objects.create_user(
        email="author@example.com",
        password="StrongPassword123!",
        first_name="Анна",
        last_name="Смирнова",
        phone="+79991234567",
    )


@pytest.fixture
def other_user(db: None) -> User:
    """Создает другого обычного пользователя."""
    return User.objects.create_user(
        email="other@example.com",
        password="StrongPassword123!",
        first_name="Олег",
        last_name="Сидоров",
    )


@pytest.fixture
def admin_user(db: None) -> User:
    """Создает пользователя с ролью администратора."""
    return User.objects.create_user(
        email="admin@example.com",
        password="StrongPassword123!",
        first_name="Админ",
        last_name="Системы",
        role=User.Role.ADMIN,
    )


@pytest.fixture
def sample_ad(author_user: User) -> Ad:
    """Создает тестовое объявление."""
    return Ad.objects.create(
        title="Игровой ноутбук",
        price=75000,
        description="Отличное состояние",
        author=author_user,
    )


@pytest.fixture
def sample_comment(sample_ad: Ad, author_user: User) -> Comment:
    """Создает тестовый отзыв к объявлению."""
    return Comment.objects.create(
        text="Отличный продавец!",
        author=author_user,
        ad=sample_ad,
    )


@pytest.mark.django_db
class TestAdEndpoints:
    """Набор тестов для эндпоинтов объявлений."""

    def test_list_ads_anonymous_and_pagination(self, api_client: APIClient, author_user: User) -> None:
        """Проверяет доступность списка объявлений анониму и пагинацию по 4 элемента."""
        for index in range(6):
            Ad.objects.create(title=f"Товар {index}", price=1000 + index, author=author_user)

        url = reverse("ads:ads-list")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 6
        assert len(response.data["results"]) == 4
        assert response.data["results"][0]["title"] == "Товар 5"

    def test_search_ads_by_title(self, api_client: APIClient, author_user: User) -> None:
        """Проверяет фильтрацию объявлений по названию (title)."""
        Ad.objects.create(title="Велосипед горный", price=25000, author=author_user)
        Ad.objects.create(title="Смартфон новый", price=40000, author=author_user)

        url = reverse("ads:ads-list")
        response = api_client.get(url, {"title": "велосипед"})

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 1
        assert response.data["results"][0]["title"] == "Велосипед горный"

    def test_create_ad_permissions(self, api_client: APIClient, author_user: User) -> None:
        """Проверяет запрет создания объявления анонимом и успешное создание авторизованным."""
        url = reverse("ads:ads-list")
        payload = {"title": "Монитор 27", "price": 18000, "description": "IPS матрица"}

        anon_response = api_client.post(url, payload, format="json")
        assert anon_response.status_code == status.HTTP_401_UNAUTHORIZED

        api_client.force_authenticate(user=author_user)
        auth_response = api_client.post(url, payload, format="json")
        assert auth_response.status_code == status.HTTP_201_CREATED
        assert auth_response.data["author"] == author_user.pk

    def test_retrieve_ad_and_my_ads(
        self, api_client: APIClient, author_user: User, other_user: User, sample_ad: Ad
    ) -> None:
        """Проверяет детальный просмотр объявления и эндпоинт /ads/me/."""
        Ad.objects.create(title="Чужой товар", price=500, author=other_user)
        api_client.force_authenticate(user=author_user)

        detail_url = reverse("ads:ads-detail", kwargs={"pk": sample_ad.pk})
        detail_response = api_client.get(detail_url)
        assert detail_response.status_code == status.HTTP_200_OK
        assert "comments" in detail_response.data

        me_url = reverse("ads:ads-me")
        me_response = api_client.get(me_url)
        assert me_response.status_code == status.HTTP_200_OK
        assert me_response.data["count"] == 1
        assert me_response.data["results"][0]["id"] == sample_ad.pk

    def test_update_and_delete_ad_permissions(
        self,
        api_client: APIClient,
        author_user: User,
        other_user: User,
        admin_user: User,
        sample_ad: Ad,
    ) -> None:
        """Проверяет права на редактирование и удаление объявления для чужого юзера, автора и админа."""
        url = reverse("ads:ads-detail", kwargs={"pk": sample_ad.pk})

        api_client.force_authenticate(user=other_user)
        forbidden_resp = api_client.patch(url, {"price": 100}, format="json")
        assert forbidden_resp.status_code == status.HTTP_403_FORBIDDEN

        api_client.force_authenticate(user=author_user)
        owner_resp = api_client.patch(url, {"price": 70000}, format="json")
        assert owner_resp.status_code == status.HTTP_200_OK

        api_client.force_authenticate(user=admin_user)
        admin_del_resp = api_client.delete(url)
        assert admin_del_resp.status_code == status.HTTP_204_NO_CONTENT


@pytest.mark.django_db
class TestCommentEndpoints:
    """Набор тестов для эндпоинтов отзывов к объявлениям."""

    def test_create_and_list_comments(self, api_client: APIClient, other_user: User, sample_ad: Ad) -> None:
        """Проверяет создание и получение списка отзывов к объявлению."""
        api_client.force_authenticate(user=other_user)
        url = reverse("ads:ad-comments-list", kwargs={"ad_pk": sample_ad.pk})

        post_resp = api_client.post(url, {"text": "Все супер!"}, format="json")
        assert post_resp.status_code == status.HTTP_201_CREATED
        assert post_resp.data["author"] == other_user.pk

        get_resp = api_client.get(url)
        assert get_resp.status_code == status.HTTP_200_OK
        assert len(get_resp.data) == 1

    def test_comment_owner_and_admin_permissions(
        self,
        api_client: APIClient,
        author_user: User,
        other_user: User,
        admin_user: User,
        sample_ad: Ad,
        sample_comment: Comment,
    ) -> None:
        """Проверяет запрет изменения чужого отзыва и разрешение для автора и администратора."""
        url = reverse("ads:ad-comments-detail", kwargs={"ad_pk": sample_ad.pk, "pk": sample_comment.pk})

        api_client.force_authenticate(user=other_user)
        forbidden_resp = api_client.patch(url, {"text": "Взлом"}, format="json")
        assert forbidden_resp.status_code == status.HTTP_403_FORBIDDEN

        api_client.force_authenticate(user=author_user)
        owner_resp = api_client.patch(url, {"text": "Обновленный отзыв"}, format="json")
        assert owner_resp.status_code == status.HTTP_200_OK

        api_client.force_authenticate(user=admin_user)
        admin_del_resp = api_client.delete(url)
        assert admin_del_resp.status_code == status.HTTP_204_NO_CONTENT
