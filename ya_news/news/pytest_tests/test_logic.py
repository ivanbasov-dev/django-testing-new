from http import HTTPStatus

import pytest

from news.models import Comment


def test_anonymous_user_cant_create_comment(
    client,
    login_url,
    detail_url,
    form_data,
):
    """Анонимный пользователь не может создать комментарий."""
    expected_url = f'{login_url}?next={detail_url}'
    comments_count = Comment.objects.count()

    response = client.post(detail_url, data=form_data)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url
    assert Comment.objects.count() == comments_count


def test_authorized_user_can_create_comment(
    author_client,
    detail_url,
    form_data,
    author,
    news,
):
    """Авторизованный пользователь создаёт один комментарий."""
    author_client.post(detail_url, data=form_data)

    assert Comment.objects.count() == 1
    new_comment = Comment.objects.get()
    assert new_comment.text == form_data['text']
    assert new_comment.author == author
    assert new_comment.news == news


def test_redirect_to_comments_after_create(
    author_client,
    detail_url,
    form_data,
):
    """После создания комментария редирект на новость с #comments."""
    expected_url = f'{detail_url}#comments'

    response = author_client.post(detail_url, data=form_data)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


def test_redirect_to_comments_after_edit(
    author_client,
    edit_url,
    detail_url,
    form_data,
):
    """После изменения комментария редирект на новость с #comments."""
    expected_url = f'{detail_url}#comments'

    response = author_client.post(edit_url, data=form_data)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


def test_redirect_to_comments_after_delete(
    author_client,
    delete_url,
    detail_url,
):
    """После удаления комментария редирект на новость с #comments."""
    expected_url = f'{detail_url}#comments'

    response = author_client.post(delete_url)

    assert response.status_code == HTTPStatus.FOUND
    assert response.url == expected_url


@pytest.mark.parametrize(
    'bad_word',
    (
        'редиска',
        'негодяй',
    ),
    ids=('bad_word_1', 'bad_word_2'),
)
def test_comment_with_bad_word_is_not_created(
    author_client,
    detail_url,
    bad_word,
):
    """Комментарий со стоп-словом не сохраняется, форма показывает ошибку."""
    bad_form_data = {'text': f'Текст со словом {bad_word} внутри'}
    comments_count = Comment.objects.count()

    response = author_client.post(detail_url, data=bad_form_data)

    assert response.context['form'].errors['text'] == ['Не ругайтесь!']
    assert Comment.objects.count() == comments_count


def test_author_can_edit_own_comment(
    author_client,
    edit_url,
    form_data,
    comment,
    author,
    news,
):
    """Автор меняет текст комментария, автор и новость не меняются."""
    author_client.post(edit_url, data=form_data)

    updated_comment = Comment.objects.get(pk=comment.pk)
    assert updated_comment.text == form_data['text']
    assert updated_comment.author == author
    assert updated_comment.news == news


def test_author_can_delete_own_comment(author_client, delete_url, comment):
    """Автор удаляет свой комментарий."""
    author_client.post(delete_url)

    assert not Comment.objects.filter(pk=comment.pk).exists()


def test_not_author_cant_edit_comment(
    not_author_client,
    edit_url,
    form_data,
    comment,
    author,
    news,
):
    """Другой пользователь не может изменить чужой комментарий."""
    original_text = comment.text

    response = not_author_client.post(edit_url, data=form_data)

    assert response.status_code == HTTPStatus.NOT_FOUND
    unchanged_comment = Comment.objects.get(pk=comment.pk)
    assert unchanged_comment.text == original_text
    assert unchanged_comment.author == author
    assert unchanged_comment.news == news


def test_not_author_cant_delete_comment(
    not_author_client,
    delete_url,
    comment,
):
    """Другой пользователь не может удалить чужой комментарий."""
    response = not_author_client.post(delete_url)

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.filter(pk=comment.pk).exists()
