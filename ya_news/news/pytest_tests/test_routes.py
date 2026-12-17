from http import HTTPStatus

import pytest
from django.contrib.auth import SESSION_KEY
from django.urls import reverse

COMMENT_PAGES = pytest.mark.parametrize(
    'name',
    ('news:edit', 'news:delete'),
)


@pytest.mark.parametrize(
    'name',
    (
        'news:home',
        'users:login',
        'users:signup',
    ),
)
def test_anonymous_user_can_open_public_pages(db, client, name):
    """Аноним открывает главную, вход и регистрацию."""
    url = reverse(name)

    response = client.get(url)

    assert response.status_code == HTTPStatus.OK


def test_anonymous_user_can_open_news_detail(client, detail_url):
    """Аноним открывает страницу отдельной новости."""
    response = client.get(detail_url)

    assert response.status_code == HTTPStatus.OK


@COMMENT_PAGES
def test_author_can_open_edit_and_delete_pages(author_client, comment, name):
    """Автор открывает редактирование и удаление своего комментария."""
    url = reverse(name, args=(comment.pk,))

    response = author_client.get(url)

    assert response.status_code == HTTPStatus.OK


@COMMENT_PAGES
def test_not_author_gets_404_on_edit_and_delete_pages(
    not_author_client,
    comment,
    name,
):
    """Другой пользователь получает 404 на чужой комментарий."""
    url = reverse(name, args=(comment.pk,))

    response = not_author_client.get(url)

    assert response.status_code == HTTPStatus.NOT_FOUND


@COMMENT_PAGES
def test_anonymous_user_is_redirected_to_login_from_comment_pages(
    client,
    login_url,
    comment,
    name,
):
    """Аноним перенаправляется на вход с параметром next."""
    url = reverse(name, args=(comment.pk,))
    expected_url = f'{login_url}?next={url}'

    response = client.get(url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


def test_authorized_user_is_logged_out_by_post_request(
    author_client,
    logout_url,
):
    """Авторизованный пользователь выходит POST-запросом."""
    response = author_client.post(logout_url)

    assert response.status_code == HTTPStatus.OK
    assert SESSION_KEY not in author_client.session
