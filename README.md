# MovieLog — личный каталог фильмов и сериалов

Веб-приложение на **Flask** с регистрацией пользователей, хранением данных в **SQLite (SQLAlchemy + Flask-Migrate)**, разграничением прав доступа и адаптивным интерфейсом на **Bootstrap 5**.

## Ссылка на развёрнутое приложение
https://github.com/svetik-o/MovieLog.git

## Стек технологий
* Python 3.11+, Flask (Blueprints)
* Flask-SQLAlchemy, Flask-Migrate (Alembic), SQLite
* Werkzeug Security (хеширование паролей), Flask Session
* Bootstrap 5, Pytest

## Локальный запуск проекта

1. **Клонируйте репозиторий и перейдите в папку проекта:**
   ```bash
   git clone https://github.com/svetik-o/MovieLog.git
   cd MovieLog
   ```

2. **Создайте и активируйте виртуальное окружение:**
   ```bash
   python -m venv .venv
   # Для Windows:
   .venv\Scripts\activate
   # Для Linux / macOS:
   source .venv/bin/activate
   ```

3. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Настройте переменные окружения:**
   Скопируйте `.env.example` в `.env` и укажите свой `SECRET_KEY`:
   ```bash
   copy .env.example .env
   ```

5. **Примените миграции базы данных:**
   ```bash
   flask db upgrade
   ```

6. **Запустите сервер:**
   ```bash
   python app.py
   ```
   Приложение будет доступно по адресу: `http://127.0.0.1:5000`

## Запуск автотестов
```bash
pytest -

```

## Запуск в Docker-контейнере
```bash
docker build -t movielog .
docker run --rm -p 5000:5000 --env-file .env movielog
```
git add Dockerfile .dockerignore README.md
