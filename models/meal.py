from database import db


class Meal(db.Model):
    # id (int), name (texto), description (texto), date_time (data e hora),
    # in_diet (verdadeiro/falso) e user_id (dono da refeição)
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(500), nullable=False, default="")
    date_time = db.Column(db.DateTime, nullable=False)
    in_diet = db.Column(db.Boolean, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def to_dict(self):
        """Transforma a refeição num dicionário para virar JSON na resposta."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "date_time": self.date_time.isoformat(timespec="minutes"),
            "in_diet": self.in_diet,
        }
