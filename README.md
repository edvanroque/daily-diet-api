# Daily Diet API

API em Flask para controle de dieta diária (desafio da Rocketseat).
Cada usuário registra as refeições dele com nome, descrição, data/hora e se está dentro da dieta.

## Tarefas do desafio

| # | Tarefa | Onde está |
|---|--------|-----------|
| 1 | Registrar refeição (nome, descrição, data/hora, dentro da dieta) | `POST /meals` |
| 2 | Editar refeição alterando todos os dados | `PUT /meals/<id>` |
| 3 | Apagar refeição | `DELETE /meals/<id>` |
| 4 | Listar todas as refeições de um usuário | `GET /meals` |
| 5 | Ver uma única refeição | `GET /meals/<id>` |
| 6 | Salvar em banco de dados | SQLite com Flask-SQLAlchemy (`instance/database.db`) |

## Estrutura

```
daily-diet-api/
├── app.py            # configuração do Flask, do banco, do login e todas as rotas
├── database.py       # objeto "db" do SQLAlchemy
├── models/
│   ├── user.py       # tabela user (id, username, password)
│   └── meal.py       # tabela meal (id, name, description, date_time, in_diet, user_id)
├── tests/
│   └── test_meals.py # testes automáticos (um por tarefa)
├── requisicoes.http  # requisições prontas para a extensão REST Client do VS Code
└── requirements.txt
```

## Como rodar

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

A API sobe em http://127.0.0.1:5000. Para testar as rotas, abra `requisicoes.http`
no VS Code (extensão **REST Client**) e clique em **Send Request** na ordem:
cadastrar usuário → login → refeições.

Testes automáticos:

```powershell
python -m pytest -v tests
```

## Formato de uma refeição

```json
{
  "name": "Almoço",
  "description": "Arroz, feijão, frango grelhado e salada",
  "date_time": "2026-12-01T12:30",
  "in_diet": true
}
```

- `date_time`: formato `AAAA-MM-DDTHH:MM`.
- `in_diet`: `true` ou `false`.
- No `PUT` os 4 campos são obrigatórios (a edição troca todos os dados).
- Todas as rotas de refeição exigem login, e cada usuário só vê e altera as próprias refeições
  (a refeição de outra pessoa responde 404).

## Respostas

| Situação | Código |
|----------|--------|
| Criado | 201 |
| OK | 200 |
| Dados inválidos | 400 |
| Sem login | 401 |
| Refeição não encontrada (ou de outro usuário) | 404 |
| Username já existe | 409 |
