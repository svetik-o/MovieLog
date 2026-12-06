from unittest import TestCase

import pytest
from app import app
from models import Movie, User, db


# Фикстура: перед каждым тестом создаёт чистую временную БД в памяти и тестовый клиент
@pytest.fixture
def client():
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    with app.app_context():
        db.engine.dispose()
        db.create_all()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


# Вспомогательная функция для быстрой регистрации и входа пользователя в тестах
def register_and_login(client, username: str, password: str = "secret123"):
    return client.post(
        "/register",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


# 1. ТЕСТ УСПЕШНОЙ ОПЕРАЦИИ (создание фильма авторизованным пользователем)
def test_create_movie_success(client):
    register_and_login(client, "alice")

    # Отправляем POST-запрос с правильными данными фильма
    response = client.post(
        "/movies/create",
        data={
            "title": "Матрица",
            "type": "Фильм",
            "genre": "Фантастика",
            "year": "1999",
            "rating": "8.7",
            "description": "Хакер Нео узнаёт правду о реальности и Матрице.",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert "Матрица" in response.get_data(as_text=True)
    assert Movie.query.count() == 1


# 2. ТЕСТ ОШИБОЧНОЙ ОТПРАВКИ ФОРМЫ (валидация не пропускает плохие данные)
def test_create_movie_validation_error(client):
    register_and_login(client, "alice")

    # Отправляем форму с ошибками: название из 1 буквы и рейтинг 50.0
    response = client.post(
        "/movies/create",
        data={
            "title": "А",
            "type": "Фильм",
            "genre": "Драма",
            "year": "2020",
            "rating": "50.0",
            "description": "Нормальное описание для проверки валидации.",
        },
    )

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Название должно содержать минимум 2 символа." in html
    assert Movie.query.count() == 0


# 3. ТЕСТ ДОСТУПОВ (гость перенаправляется на /login, чужой пользователь получает 403)
def test_access_control(client):
    # А) Проверяем гостя (никто не вошёл): попытка открыть /movies/create -> редирект 302 на /login
    guest_response = client.get("/movies/create")
    assert guest_response.status_code == 302
    assert "/login" in guest_response.headers["Location"]

    # Б) Первый пользователь ("alice") создаёт свой фильм
    register_and_login(client, "alice")
    client.post(
        "/movies/create",
        data={
            "title": "Секретный фильм Алисы",
            "type": "Фильм",
            "genre": "Триллер",
            "year": "2022",
            "rating": "8.0",
            "description": "Личная запись первого пользователя.",
        },
    )
    client.post("/logout")  # Алиса выходит

    # В) Второй пользователь ("bob") входит и пытается открыть редактирование чужого фильма (/movies/1/edit)
    register_and_login(client, "bob")
    bob_response = client.get("/movies/1/edit")
    assert bob_response.status_code == 403

