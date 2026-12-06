FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

# Применяем миграции и запускаем приложение на 0.0.0.0
CMD ["sh", "-c", "flask db upgrade && flask run --host=0.0.0.0 --port=5000"]
