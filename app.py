import os
from datetime import datetime

import bcrypt
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_login import LoginManager, login_user, current_user, logout_user, login_required

from database import db
from models.user import User
from models.meal import Meal

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "troque-esta-chave")
app.json.ensure_ascii = False  # mostra acentos no JSON

# TAREFA 6 — Salvar as informações em banco de dados.
# Padrão: SQLite (arquivo instance/database.db). Dá para trocar pela variável DATABASE_URL.
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///database.db")

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# Cria as tabelas (user e meal) se ainda não existirem.
with app.app_context():
    db.create_all()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@login_manager.unauthorized_handler
def unauthorized():
    return jsonify({"message": "Faça login para continuar"}), 401


# ---------------------------------------------------------------------------
# Funções de apoio
# ---------------------------------------------------------------------------

def ler_data_hora(texto):
    """Converte '2026-12-01T12:30' (ou '2026-12-01 12:30') em datetime. Devolve None se inválido."""
    if not isinstance(texto, str):
        return None
    try:
        return datetime.fromisoformat(texto)
    except ValueError:
        return None


def validar_refeicao(data):
    """Confere os 4 campos da refeição. Devolve (dados_limpos, None) ou (None, mensagem_de_erro)."""
    if not isinstance(data, dict):
        return None, "Envie os dados em JSON"

    name = data.get("name")
    description = data.get("description")
    date_time = ler_data_hora(data.get("date_time"))
    in_diet = data.get("in_diet")

    if not isinstance(name, str) or not name.strip():
        return None, "Informe o nome da refeição (name)"
    if not isinstance(description, str):
        return None, "Informe a descrição da refeição (description)"
    if date_time is None:
        return None, "Informe a data e hora no formato AAAA-MM-DDTHH:MM (date_time)"
    if not isinstance(in_diet, bool):
        return None, "Informe se está dentro da dieta: true ou false (in_diet)"

    return {
        "name": name.strip(),
        "description": description.strip(),
        "date_time": date_time,
        "in_diet": in_diet,
    }, None


def buscar_refeicao_do_usuario(meal_id):
    """Só devolve a refeição se ela for do usuário logado (ninguém mexe na refeição dos outros)."""
    meal = db.session.get(Meal, meal_id)
    if meal is None or meal.user_id != current_user.id:
        return None
    return meal


# ---------------------------------------------------------------------------
# Usuários e login (para saber de quem é cada refeição)
# ---------------------------------------------------------------------------

@app.route("/user", methods=["POST"])
def create_user():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "Informe username e password"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"message": "Esse username já existe"}), 409

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    user = User(username=username, password=hashed.decode("utf-8"))
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": f"Usuário {username} cadastrado com sucesso!", "id": user.id}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if username and password:
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.checkpw(password.encode(), user.password.encode("utf-8")):
            login_user(user)
            return jsonify({"message": "Login realizado com sucesso!"})

    return jsonify({"message": "Credenciais inválidas"}), 400


@app.route("/logout", methods=["GET"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logout realizado com sucesso!"})


# ---------------------------------------------------------------------------
# Refeições
# ---------------------------------------------------------------------------

# TAREFA 1 — Registrar refeição (nome, descrição, data/hora e se está na dieta)
@app.route("/meals", methods=["POST"])
@login_required
def create_meal():
    dados, erro = validar_refeicao(request.get_json(silent=True))
    if erro:
        return jsonify({"message": erro}), 400

    meal = Meal(**dados, user_id=current_user.id)
    db.session.add(meal)
    db.session.commit()
    return jsonify({"message": "Refeição registrada com sucesso!", "meal": meal.to_dict()}), 201


# TAREFA 4 — Listar todas as refeições do usuário (mais recentes primeiro)
@app.route("/meals", methods=["GET"])
@login_required
def list_meals():
    meals = (
        Meal.query.filter_by(user_id=current_user.id)
        .order_by(Meal.date_time.desc())
        .all()
    )
    return jsonify({"meals": [m.to_dict() for m in meals], "total": len(meals)})


# TAREFA 5 — Ver uma única refeição
@app.route("/meals/<int:meal_id>", methods=["GET"])
@login_required
def read_meal(meal_id):
    meal = buscar_refeicao_do_usuario(meal_id)
    if meal is None:
        return jsonify({"message": "Refeição não encontrada"}), 404
    return jsonify(meal.to_dict())


# TAREFA 2 — Editar refeição alterando TODOS os dados (por isso o PUT exige os 4 campos)
@app.route("/meals/<int:meal_id>", methods=["PUT"])
@login_required
def update_meal(meal_id):
    meal = buscar_refeicao_do_usuario(meal_id)
    if meal is None:
        return jsonify({"message": "Refeição não encontrada"}), 404

    dados, erro = validar_refeicao(request.get_json(silent=True))
    if erro:
        return jsonify({"message": erro}), 400

    meal.name = dados["name"]
    meal.description = dados["description"]
    meal.date_time = dados["date_time"]
    meal.in_diet = dados["in_diet"]
    db.session.commit()
    return jsonify({"message": "Refeição atualizada com sucesso!", "meal": meal.to_dict()})


# TAREFA 3 — Apagar refeição
@app.route("/meals/<int:meal_id>", methods=["DELETE"])
@login_required
def delete_meal(meal_id):
    meal = buscar_refeicao_do_usuario(meal_id)
    if meal is None:
        return jsonify({"message": "Refeição não encontrada"}), 404

    db.session.delete(meal)
    db.session.commit()
    return jsonify({"message": "Refeição apagada com sucesso!"})


if __name__ == "__main__":
    app.run(debug=True)
