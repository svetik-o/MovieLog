# movies_bp.py (читает и сохраняет фильмы в SQLite через SQLAlchemy)
from flask import Blueprint, abort, redirect, render_template, request, url_for,session
from models import Genre, Movie, db

movies_bp = Blueprint("movies", __name__, url_prefix="/movies")

# [СТАРОЕ - УСТАРЕЛО] Раньше возвращали 1 по умолчанию, даже если пользователь не вошёл:
# def get_current_user_id() -> int:
#     return session.get("user_id", 1)

# [НОВОЕ] Теперь возвращаем None, если сессия пуста или истекла (режим Гостя)
def get_current_user_id() -> int | None:
    """Возвращает ID пользователя из сессии или None, если он не авторизован."""
    return session.get("user_id")

# === НОВОЕ: вынесли поиск/создание жанра в отдельную функцию, чтобы не дублировать код при создании и редактировании ===
def get_or_create_genre(genre_name: str) -> Genre:
    """Находит жанр в БД или создаёт новый, если такого ещё нет."""
    genre_obj = Genre.query.filter_by(name=genre_name).first()
    if genre_obj is None:
        genre_obj = Genre(name=genre_name)
        db.session.add(genre_obj)
        db.session.flush()
    return genre_obj

# === НОВОЕ: вынесли проверку формы в общую функцию, так как она одинакова для /create и /edit ===
def validate_movie_form(form) -> tuple[dict[str, str], dict[str, str], dict]:
    """Проверяет поля формы создания/редактирования и возвращает (errors, form_data, clean_data)."""
    errors: dict[str, str] = {}
    title = form.get("title", "").strip()
    movie_type = form.get("type", "Фильм").strip()
    genre_name = form.get("genre", "").strip()
    year_raw = form.get("year", "").strip()
    rating_raw = form.get("rating", "").strip().replace(",", ".")
    description = form.get("description", "").strip()

    form_data = {
        "title": title,
        "type": movie_type,
        "genre": genre_name,
        "year": year_raw,
        "rating": rating_raw,
        "description": description,
    }

    if len(title) < 2:
        errors["title"] = "Название должно содержать минимум 2 символа."
    if len(genre_name) < 3:
        errors["genre"] = "Укажите жанр (минимум 3 символа)."

    year = 0
    if not year_raw.isdigit():
        errors["year"] = "Год выпуска должен быть целым числом."
    else:
        year = int(year_raw)
        if not (1895 <= year <= 2027):
            errors["year"] = "Укажите реальный год (от 1895 до 2027)."

    rating = 0.0
    try:
        rating = float(rating_raw)
        if not (0.0 <= rating <= 10.0):
            errors["rating"] = "Рейтинг должен быть от 0.0 до 10.0."
    except ValueError:
        errors["rating"] = "Введите рейтинг числом (например, 8.5)."

    if len(description) < 10:
        errors["description"] = "Напишите описание (минимум 10 символов)."

    clean_data = {
        "title": title,
        "type": movie_type if movie_type in {"Фильм", "Сериал"} else "Фильм",
        "genre_name": genre_name,
        "year": year,
        "rating": round(rating, 1),
        "description": description,
    }
    return errors, form_data, clean_data


# 1. READ (Список всех объектов — без изменений)
@movies_bp.route("/")
def movie_list():
    current_user_id = get_current_user_id()
    if current_user_id is None:
        movies = Movie.query.order_by(Movie.rating.desc()).all()
    else:
        movies = Movie.query.filter_by(owner_id=current_user_id).order_by(
        Movie.rating.desc()).all()
    return render_template("movies.html", movies=movies)

# 2. READ (Просмотр одного объекта)
@movies_bp.route("/<int:movie_id>")
def movie_detail(movie_id: int):
    movie = db.session.get(Movie, movie_id)
    if movie is None:
        abort(404)

    current_user_id = get_current_user_id()
    if current_user_id is not None and current_user_id != movie.owner_id:
        abort(403)

    is_owner = current_user_id is not None and  movie.owner_id == current_user_id

        # [СТАРОЕ - УСТАРЕЛО] Раньше не передавали is_owner в шаблон и не проверяли, вошёл ли пользователь:
        # return render_template("movie_detail.html", movie=movie)

        # === НОВОЕ: проверяем, является ли текущий пользователь владельцем фильма, и передаём в шаблон ===

    return render_template("movie_detail.html", movie=movie,is_owner=is_owner)

# 3. CREATE (Создание нового объекта — упрощено за счёт validate_movie_form и get_or_create_genre)
@movies_bp.route("/create", methods=["GET", "POST"])
def movie_create():
    current_user_id = get_current_user_id()
    if current_user_id is None:
        return redirect(url_for("main.login"))
    errors: dict[str, str] = {}
    form_data: dict[str, str] = {}

    if request.method == "POST":
        errors, form_data, clean = validate_movie_form(request.form)
        if not errors:
            genre_obj = get_or_create_genre(clean["genre_name"])
            new_movie = Movie(
                title=clean["title"],
                type=clean["type"],
                year=clean["year"],
                rating=clean["rating"],
                description=clean["description"],
                genre_id=genre_obj.id,
                # === НОВОЕ: записываем ID пользователя, который создал эту запись ===
                owner_id=get_current_user_id(),
            )
            db.session.add(new_movie)
            db.session.commit()
            return redirect(url_for("movies.movie_list"))

    return render_template("movie_create.html", errors=errors, form_data=form_data)

# === НОВОЕ: 4. UPDATE (Редактирование объекта + запрет 403 Forbidden для чужих записей) ===
@movies_bp.route("/<int:movie_id>/edit", methods=["GET", "POST"])
def movie_edit(movie_id: int):
    movie = db.session.get(Movie, movie_id)
    if movie is None:
        abort(404)

    # Запрещаем редактировать чужой объект (ошибка 403 Forbidden)
    if movie.owner_id != get_current_user_id():
        abort(403)

    errors: dict[str, str] = {}
    # При открытии страницы (GET) подставляем текущие данные фильма из базы
    form_data = {
        "title": movie.title,
        "type": movie.type,
        "genre": movie.genre,
        "year": str(movie.year),
        "rating": str(movie.rating),
        "description": movie.description,
    }

    if request.method == "POST":
        errors, form_data, clean = validate_movie_form(request.form)
        if not errors:
            genre_obj = get_or_create_genre(clean["genre_name"])
            movie.title = clean["title"]
            movie.type = clean["type"]
            movie.year = clean["year"]
            movie.rating = clean["rating"]
            movie.description = clean["description"]
            movie.genre_id = genre_obj.id
            db.session.commit()
            return redirect(url_for("movies.movie_detail", movie_id=movie.id))

    return render_template("movie_edit.html", movie=movie, errors=errors, form_data=form_data)


# === НОВОЕ: 5. DELETE (Удаление объекта методом POST + запрет 403 Forbidden для чужих записей) ===
@movies_bp.route("/<int:movie_id>/delete", methods=["POST"])
def movie_delete(movie_id: int):
    movie = db.session.get(Movie, movie_id)
    if movie is None:
        abort(404)

    # Запрещаем удалять чужой объект (ошибка 403 Forbidden)
    if movie.owner_id != get_current_user_id():
        abort(403)

    db.session.delete(movie)
    db.session.commit()
    return redirect(url_for("movies.movie_list"))




# старый код без бд:
# from flask import Blueprint, abort, redirect, render_template, request, url_for
# from data import MOVIES
#
# # Создаём второй Blueprint с префиксом /movies
# movies_bp = Blueprint("movies", __name__, url_prefix="/movies")
#
#
# # Итоговый адрес: /movies/
# @movies_bp.route("/")
# def movie_list():
#     return render_template("movies.html", movies=MOVIES)
#
#
# # Итоговый адрес: /movies/<int:movie_id>
# @movies_bp.route("/<int:movie_id>")
# def movie_detail(movie_id: int):
#     movie = next((m for m in MOVIES if m["id"] == movie_id), None)
#     if movie is None:
#         abort(404)
#     return render_template("movie_detail.html", movie=movie)
#
#
# # Итоговый адрес: /movies/create
# @movies_bp.route("/create", methods=["GET", "POST"])
# def movie_create():
#     errors = {}
#     form_data = {}
#
#     if request.method == "POST":
#         title = request.form.get("title", "").strip()
#         movie_type = request.form.get("type", "Фильм").strip()
#         genre = request.form.get("genre", "").strip()
#         year_raw = request.form.get("year", "").strip()
#         rating_raw = request.form.get("rating", "").strip().replace(",", ".")
#         description = request.form.get("description", "").strip()
#
#         form_data = {
#             "title": title,
#             "type": movie_type,
#             "genre": genre,
#             "year": year_raw,
#             "rating": rating_raw,
#             "description": description,
#         }
#
#         if len(title) < 2:
#             errors["title"] = "Название должно содержать минимум 2 символа."
#         if len(genre) < 3:
#             errors["genre"] = "Укажите жанр (минимум 3 символа)."
#
#         year = 0
#         if not year_raw.isdigit():
#             errors["year"] = "Год выпуска должен быть целым числом."
#         else:
#             year = int(year_raw)
#             if not (1895 <= year <= 2027):
#                 errors["year"] = "Укажите реальный год (от 1895 до 2027)."
#
#         rating = 0.0
#         try:
#             rating = float(rating_raw)
#             if not (0.0 <= rating <= 10.0):
#                 errors["rating"] = "Рейтинг должен быть от 0.0 до 10.0."
#         except ValueError:
#             errors["rating"] = "Введите рейтинг числом (например, 8.5)."
#
#         if len(description) < 10:
#             errors["description"] = "Напишите описание (минимум 10 символов)."
#
#         if not errors:
#             next_id = max((m["id"] for m in MOVIES), default=0) + 1
#             MOVIES.append({
#                 "id": next_id,
#                 "title": title,
#                 "type": movie_type,
#                 "genre": genre,
#                 "year": year,
#                 "rating": round(rating, 1),
#                 "description": description,
#             })
#             # В Blueprint имя маршрута указывается с префиксом: "movies.movie_list"
#             return redirect(url_for("movies.movie_list"))
#
#     return render_template("movie_create.html", errors=errors, form_data=form_data)
