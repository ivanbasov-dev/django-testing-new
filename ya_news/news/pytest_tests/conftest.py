from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from news.models import Comment, News

User = get_user_model()


@pytest.fixture
def author(db):
    """Пользователь — автор комментария."""
    return User.objects.create_user(username='author', password='password')


@pytest.fixture
def not_author(db):
    """Другой пользователь."""
    return User.objects.create_user(
        username='not_author',
        password='password',
    )


@pytest.fixture
def author_client(db, author):
    """Авторизованный клиент автора."""
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def not_author_client(db, not_author):
    """Авторизованный клиент другого пользователя."""
    client = Client()
    client.force_login(not_author)
    return client


@pytest.fixture
def news(db):
    """Одна новость."""
    return News.objects.create(
        title='Заголовок',
        text='Текст',
    )


@pytest.fixture
def comment(db, author, news):
    """Комментарий автора к новости."""
    return Comment.objects.create(
        news=news,
        author=author,
        text='Текст комментария',
    )


@pytest.fixture
def news_list(db):
    """Набор из 11 новостей с разными датами."""
    today = timezone.now().date()
    return News.objects.bulk_create(
        News(
            title=f'Новость {index}',
            text='Текст',
            date=today - timedelta(days=index),
        )
        for index in range(11)
    )


@pytest.fixture
def comments_list(db, author, news):
    """
    Несколько комментариев с разным временем создания.

    Время задаётся после создания, потому что auto_now_add его
    перезаписывает. Самый новый комментарий создаётся первым, чтобы
    порядок по времени отличался от порядка создания.
    """
    now = timezone.now()
    comments = []
    for index in range(3):
        comment_item = Comment.objects.create(
            news=news,
            author=author,
            text=f'Комментарий {index}',
        )
        comment_item.created = now - timedelta(hours=index)
        comment_item.save()
        comments.append(comment_item)
    return comments


@pytest.fixture
def form_data():
    """Данные формы комментария."""
    return {'text': 'Новый текст комментария'}


@pytest.fixture
def home_url():
    """Адрес главной страницы."""
    return reverse('news:home')


@pytest.fixture
def detail_url(news):
    """Адрес страницы новости."""
    return reverse('news:detail', args=(news.pk,))


@pytest.fixture
def edit_url(comment):
    """Адрес редактирования комментария."""
    return reverse('news:edit', args=(comment.pk,))


@pytest.fixture
def delete_url(comment):
    """Адрес удаления комментария."""
    return reverse('news:delete', args=(comment.pk,))


@pytest.fixture
def login_url():
    """Адрес страницы входа."""
    return reverse('users:login')


@pytest.fixture
def logout_url():
    """Адрес выхода."""
    return reverse('users:logout')
