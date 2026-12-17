import pytest

from news.forms import CommentForm


@pytest.mark.usefixtures('news_list')
def test_home_page_shows_exactly_10_news_of_11(client, home_url):
    """На главной странице не больше 10 новостей."""
    response = client.get(home_url)

    object_list = response.context['object_list']

    assert len(object_list) == 10


@pytest.mark.usefixtures('news_list')
def test_home_page_news_are_ordered_from_new_to_old(client, home_url):
    """Новости на главной расположены от самой новой к самой старой."""
    response = client.get(home_url)

    object_list = response.context['object_list']
    all_dates = [news.date for news in object_list]

    assert len(all_dates) == 10
    assert all_dates == sorted(all_dates, reverse=True)


def test_news_page_comments_are_ordered_from_old_to_new(
    client,
    comments_list,
    detail_url,
):
    """Комментарии на странице новости расположены от старых к новым."""
    response = client.get(detail_url)

    news = response.context['news']
    all_timestamps = [comment.created for comment in news.comment_set.all()]

    assert len(all_timestamps) == len(comments_list)
    assert all_timestamps == sorted(all_timestamps)


def test_anonymous_user_gets_no_comment_form(client, detail_url):
    """Анонимный пользователь не получает форму комментария."""
    response = client.get(detail_url)

    assert 'form' not in response.context


def test_authorized_user_gets_comment_form(author_client, detail_url):
    """Авторизованный пользователь получает форму CommentForm."""
    response = author_client.get(detail_url)

    assert isinstance(response.context['form'], CommentForm)
