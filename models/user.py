from database import db
from flask_login import UserMixin


class User(db.Model, UserMixin):
    # id (int), username (texto), password (texto com hash do bcrypt)
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True)
    password = db.Column(db.String(80), nullable=False)

    # Um usuário tem várias refeições. Se o usuário for apagado, as refeições também são.
    meals = db.relationship("Meal", backref="user", lazy=True, cascade="all, delete-orphan")
