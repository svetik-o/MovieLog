import os
from dotenv import load_dotenv
from datetime import timedelta
# Загружаем переменные из файла .env в окружение системы
load_dotenv()

class Config:
    # Читаем секретный ключ из окружения (в самом коде секрета нет)
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        raise ValueError("Не задан SECRET_KEY в файле .env!")

    # Преобразуем строковое значение DEBUG ("True"/"False") в логический тип bool
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL",
                                        "sqlite:///movielog.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

# === НОВОЕ: время жизни сессии (10 минут; для быстрой проверки истечения можно поставить seconds=15) ===
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=10)