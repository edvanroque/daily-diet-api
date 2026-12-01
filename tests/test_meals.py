import os
import sys

# Banco só para os testes, em memória (não mexe no database.db de verdade).
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from app import app
from database import db

REFEICAO = {
    "name": "Almoço",
    "description": "Arroz, feijão, frango e salada",
    "date_time": "2026-12-01T12:30",
    "in_diet": True,
}


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as c:
        yield c


def entrar(client, username="ana", password="123"):
    client.post("/user", json={"username": username, "password": password})
    r = client.post("/login", json={"username": username, "password": password})
    assert r.status_code == 200


def test_precisa_de_login(client):
    assert client.get("/meals").status_code == 401


# Tarefa 1 + Tarefa 6: registra e fica salvo no banco
def test_registrar_refeicao(client):
    entrar(client)
    r = client.post("/meals", json=REFEICAO)
    assert r.status_code == 201
    meal = r.get_json()["meal"]
    assert meal["name"] == "Almoço"
    assert meal["date_time"] == "2026-12-01T12:30"
    assert meal["in_diet"] is True


def test_registrar_com_dados_errados(client):
    entrar(client)
    assert client.post("/meals", json={**REFEICAO, "name": ""}).status_code == 400
    assert client.post("/meals", json={**REFEICAO, "date_time": "ontem"}).status_code == 400
    assert client.post("/meals", json={**REFEICAO, "in_diet": "sim"}).status_code == 400


# Tarefa 2: editar todos os dados
def test_editar_refeicao(client):
    entrar(client)
    meal_id = client.post("/meals", json=REFEICAO).get_json()["meal"]["id"]
    novo = {"name": "Jantar", "description": "Pizza", "date_time": "2026-12-01T20:00", "in_diet": False}
    r = client.put(f"/meals/{meal_id}", json=novo)
    assert r.status_code == 200
    assert client.get(f"/meals/{meal_id}").get_json() == {"id": meal_id, **novo}


def test_editar_exige_todos_os_campos(client):
    entrar(client)
    meal_id = client.post("/meals", json=REFEICAO).get_json()["meal"]["id"]
    assert client.put(f"/meals/{meal_id}", json={"name": "Só o nome"}).status_code == 400


# Tarefa 3: apagar
def test_apagar_refeicao(client):
    entrar(client)
    meal_id = client.post("/meals", json=REFEICAO).get_json()["meal"]["id"]
    assert client.delete(f"/meals/{meal_id}").status_code == 200
    assert client.get(f"/meals/{meal_id}").status_code == 404


# Tarefa 4: listar só as do usuário
def test_listar_refeicoes_do_usuario(client):
    entrar(client, "ana")
    client.post("/meals", json=REFEICAO)
    client.post("/meals", json={**REFEICAO, "name": "Café", "date_time": "2026-12-01T08:00"})
    client.get("/logout")

    entrar(client, "bruno")
    client.post("/meals", json={**REFEICAO, "name": "Lanche do Bruno"})
    lista = client.get("/meals").get_json()
    assert lista["total"] == 1
    assert lista["meals"][0]["name"] == "Lanche do Bruno"


# Tarefa 5: ver uma única refeição (e não ver a dos outros)
def test_ver_uma_refeicao(client):
    entrar(client, "ana")
    meal_id = client.post("/meals", json=REFEICAO).get_json()["meal"]["id"]
    assert client.get(f"/meals/{meal_id}").get_json()["name"] == "Almoço"
    client.get("/logout")

    entrar(client, "bruno")
    assert client.get(f"/meals/{meal_id}").status_code == 404
