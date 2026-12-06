from flask import Blueprint, render_template,request,session,redirect,url_for
from models import Movie, User, db

main_bp = Blueprint("main", __name__)
# @main_bp.route("/crash")
# def crash():
#     1/0

@main_bp.route("/")
def index():
    total_movies = Movie.query.count()
    return render_template("index.html", total=total_movies)

# === НОВОЕ: Вход пользователя и сохранение состояния в сессии ===

@main_bp.route("/login", methods=["GET", "POST"])
def login():
    error=None
    if request.method == "POST":
        # user_id_raw=request.form.get("user_id")
        # user_name_raw=request.form.get("username")
        username=request.form.get("username")
        password=request.form.get("password")
        user=User.query.filter_by(username=username).first()
        if user is not None and user.check_password(password):
            session.permanent = True# 1. Включаем учёт времени жизни сессии (PERMANENT_SESSION_LIFETIME из config.py)
            session["user_id"] = user.id # 2. Сохраняем данные пользователя в сессию
            session["username"] = user.username # 2. Сохраняем данные пользователя в сессию
            return redirect(url_for("movies.movie_list"))
        else:
            error="Invalid username or password"
    return render_template("login.html", error=error)
# === НОВОЕ: Выход пользователя и полная очистка сессии ===
@main_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()  # Полностью удаляем все данные пользователя из сессии
    return redirect(url_for("main.index"))

@main_bp.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username=request.form.get("username")
        password=request.form.get("password")
        if len(username)<3:
            error="Логин должен содержать минимум 3 символа."
        elif len(password)<4:
            error="Пароль должен содержать минимум 4 символа."
    # 2. Проверяем, не занят ли логин в базе данных
        elif User.query.filter_by(username=username).first() is not None:
            error="Такой пользователь в базе данных уже есть."
        else:
            new_user = User(username=username)
            new_user.set_password(password)  #Захешируйте пароль методом
            db.session.add(new_user)
            db.session.commit()# Добавьте new_user в db.session и сохраните через db.session.commit()
            session.permanent = True
            #  Включите session.permanent = True и запишите в session:
            session["user_id"] = new_user.id
            session["username"] = new_user.username
            return redirect(url_for("movies.movie_list"))

    return render_template("register.html", error=error)

# Маршрут для быстрого переключения активного пользователя (1 или 2) в сессии
# @main_bp.route("/switch-user/<int:user_id>")
# def switch_user(user_id: int):
#     session["user_id"] = user_id  # Сохраняем ID текущего пользователя в сессию браузера
#     # Возвращаем пользователя на ту же страницу, откуда он нажал кнопку
#     return redirect(request.referrer or "/")

# код до бд
# from flask import Blueprint, render_template
# from data import MOVIES
#
# # Создаём первый Blueprint с именем "main"
# main_bp = Blueprint("main", __name__)
#
#
# @main_bp.route("/")
# def index():
#     return render_template("index.html", total=len(MOVIES))
