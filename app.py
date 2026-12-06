# app.py (подключаем db и migrate)


from config import Config
from main_bp import main_bp
from models import db, migrate
from movies_bp import movies_bp
from flask import Flask, render_template, request

app = Flask(__name__)
app.config.from_object(Config)

# Инициализируем базу данных и систему миграций
db.init_app(app)
migrate.init_app(app, db)

app.register_blueprint(main_bp)
app.register_blueprint(movies_bp)

@app.errorhandler(404)
def page_not_found(error):
    app.logger.warning("404: %s %s", request.method, request.path)
    return render_template("404.html"), 404


# Обработчик ошибки 500 (Внутренняя ошибка сервера)
@app.errorhandler(500)
def internal_server_error(error):
    db.session.rollback()
    app.logger.error("500: %s %s: %s", request.method, request.path, error)
    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])


# старый код с блюпринтом:
# from flask import Flask
# from config import Config
# from main_bp import main_bp
# from movies_bp import movies_bp
#
# app = Flask(__name__)
#
# # Подключаем конфигурацию из класса Config (который берёт секреты из .env)
# app.config.from_object(Config)
#
# # Регистрируем оба Blueprint в приложении
# app.register_blueprint(main_bp)
# app.register_blueprint(movies_bp)
#
# if __name__ == "__main__":
#     app.run(debug=app.config["DEBUG"])
#




# старый код до блюпринта

# from flask import Flask, render_template,abort,redirect, request, url_for
#
# app=Flask(__name__)
#
# # Тестовая база фильмов и сериалов
# MOVIES = [
#     {
#         "id": 1,
#         "title": "Интерстеллар",
#         "type": "Фильм",
#         "genre": "Фантастика",
#         "year": 2014,
#         "rating": 8.6,
#         "description": "Группа исследователей отправляется через червоточину в космосе, чтобы найти новый дом для человечества.",
#     },
#     {
#         "id": 2,
#         "title": "Очень странные дела",
#         "type": "Сериал",
#         "genre": "Мистика",
#         "year": 2016,
#         "rating": 8.4,
#         "description": "В тихом провинциальном городке загадочным образом исчезает мальчик, а его друзья сталкиваются с тайной лабораторией.",
#     },
#     {
#         "id": 3,
#         "title": "Начало",
#         "type": "Фильм",
#         "genre": "Триллер",
#         "year": 2010,
#         "rating": 8.7,
#         "description": "Специалист по проникновению в чужие сны получает необычное задание — не украсть идею, а внедрить её.",
#     },
# ]
#
#
# # 1. Главная страница
# @app.route("/")
# def index():
#     return render_template("index.html", total=len(MOVIES))
#
#
# # 2. Список всех объектов
# @app.route("/movies")
# def movie_list():
#     return render_template("movies.html", movies=MOVIES)
#
#
# # 3. Просмотр одного объекта по ID
# @app.route("/movies/<int:movie_id>")
# def movie_detail(movie_id: int):
#     movie = next((m for m in MOVIES if m["id"] == movie_id), None)
#     if movie is None:
#         abort(404)
#     return render_template("movie_detail.html", movie=movie)
#
# @app.route("/movies/create", methods=["GET", "POST"])
# def movie_create():
#     errors = {}# Словарь для текстов ошибок (например: {"title": "Слишком короткое название"})
#     form_data = {}# Словарь для сохранения того, что пользователь уже успел ввести в поля
# # Если пользователь нажал кнопку "Сохранить" (отправил форму методом POST)
#     if request.method == "POST":
#         title = request.form.get("title", "").strip()# 1. Забираем текст из каждого поля формы по его атрибуту name="..."
#         movie_type = request.form.get("type", "Фильм").strip()# .strip() убирает случайные пробелы по краям
#         genre = request.form.get("genre", "").strip()
#         year_raw = request.form.get("year", "").strip()
#         rating_raw = request.form.get("rating", "").strip().replace(",", ".")
#         description = request.form.get("description", "").strip()
#         form_data = {
#             "title": title,
#             "type": movie_type,
#             "genre": genre,
#             "year": year_raw,
#             "rating": rating_raw,
#             "description": description,
#         }
#
# # 3. Проверяем каждое поле и записываем ошибки в словарь errors
#         if len(title) < 2:
#                 errors["title"] = "Название должно содержать минимум 2 символа."
#
#         if len(genre) < 3:
#             errors["genre"] = "Укажите жанр (минимум 3 символа)."
#
#         year = 0
#         if not year_raw.isdigit():  # Проверяем, что введены только цифры
#             errors["year"] = "Год выпуска должен быть целым числом."
#         else:
#             year = int(year_raw)
#             if not (1895 <= year <= 2027):
#                 errors["year"] = "Укажите реальный год (от 1895 до 2027)."
#
#         rating = 0.0
#         try:
#             rating = float(rating_raw)  # Пробуем превратить строку в дробное число
#             if not (0.0 <= rating <= 10.0):
#                 errors["rating"] = "Рейтинг должен быть от 0.0 до 10.0."
#         except ValueError:  # Если ввели буквы вместо числа
#             errors["rating"] = "Введите рейтинг числом (например, 8.5)."
#
#         if len(description) < 10:
#             errors["description"] = "Напишите описание (минимум 10 символов)."
#
#         # 4. Если словарь errors остался пустым — значит ошибок НЕТ!
#         if not errors:
#             # Вычисляем новый уникальный ID (берём максимальный существующий и прибавляем 1)
#             next_id = max((m["id"] for m in MOVIES), default=0) + 1
#
#             # Добавляем новый фильм в общий список
#             MOVIES.append({
#                 "id": next_id,
#                 "title": title,
#                 "type": movie_type,
#                 "genre": genre,
#                 "year": year,
#                 "rating": round(rating, 1),
#                 "description": description,
#             })
#             # Перенаправляем пользователя на страницу со списком всех фильмов
#             return redirect(url_for("movie_list"))
#
#     # Если это первый заход (GET) ИЛИ были ошибки — показываем страницу с формой,
#     # передавая в неё список ошибок (errors) и старые значения полей (form_data)
#     return render_template("movie_create.html", errors=errors, form_data=form_data)
#
# if __name__ == "__main__":
#     app.run(debug=True)
