from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()
migrate = Migrate()


class Genre(db.Model):# Модель 1: Жанр (родительская таблица)
    __tablename__ = "genres"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)  # Ограничение: уникальное непустое имя
    movies = db.relationship("Movie", back_populates="genre_obj", lazy=True)# Связь "один ко многим": один жанр -> много фильмов

    def __repr__(self) -> str:
        return f"<Genre {self.name}>"


class Movie(db.Model):# Модель 2: Фильм/Сериал (дочерняя таблица)
    __tablename__ = "movies"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(20), nullable=False, default="Фильм")
    year = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.Float, nullable=False)
    description = db.Column(db.Text, nullable=False)
    # НОВОЕ ПОЛЕ: ID пользователя, который создал эту запись (по умолчанию 1)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id",name="fk_movies_owner_id"), nullable=False,
                         default=1, server_default="1")

    # Внешний ключ (связь с таблицей genres)
    genre_id = db.Column(db.Integer, db.ForeignKey("genres.id"),nullable=False)
    genre_obj = db.relationship("Genre", back_populates="movies")

    # Удобное свойство, чтобы в старых HTML-шаблонах продолжало работать {{ movie.genre }}!
    @property
    def genre(self) -> str:
        return self.genre_obj.name if self.genre_obj else "Без жанра"

    # Ограничения на уровне базы данных (CheckConstraint)
    __table_args__ = (
        CheckConstraint("year >= 1895 AND year <= 2027",
                        name="check_movie_year"),
        CheckConstraint("rating >= 0.0 AND rating <= 10.0",
                        name="check_movie_rating"),
        CheckConstraint("type IN ('Фильм', 'Сериал')",
                        name="check_movie_type"), )

    def __repr__(self) -> str:
        return f"<Movie {self.title} ({self.year})>"

class User(db.Model):
    __tablename__="users"
    id = db.Column(db.Integer,primary_key=True)
    username=db.Column(db.String(50),unique=True,nullable=False)
    password_hash=db.Column(db.String(250),nullable=False)#password_hash — хеш пароля Никогда не храним пароль в открытом виде!

    def set_password(self, password:str) -> None:
        self.password_hash = generate_password_hash(password)


    def check_password(self,password:str) -> bool:
            return check_password_hash(self.password_hash,password)
