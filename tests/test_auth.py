import sqlite3

import pytest

from app.auth import criar_usuario
from app.db import get_db
from tests.conftest import SENHA


def test_senha_e_armazenada_como_hash(app):
    with app.app_context():
        senha_hash = get_db().execute("SELECT senha_hash FROM usuario").fetchone()[0]
    assert senha_hash.startswith("scrypt:32768:8:3$")
    assert SENHA not in senha_hash


def test_senha_curta_e_recusada(app):
    with app.app_context(), pytest.raises(ValueError):
        criar_usuario("outro", "curta")


def test_pagina_protegida_exige_login(client):
    resposta = client.get("/")
    assert resposta.status_code == 302
    assert "/login" in resposta.headers["Location"]


def test_login_valido_libera_acesso(client, entrar):
    assert entrar().status_code == 302
    assert client.get("/").status_code == 200


def test_login_invalido_e_recusado(client, entrar):
    assert entrar("senha-errada").status_code == 401
    assert client.get("/").status_code == 302


def test_sexta_tentativa_e_bloqueada(entrar):
    for _ in range(5):
        assert entrar("senha-errada").status_code == 401
    assert entrar("senha-errada").status_code == 429


def test_logout_invalida_cookie_antigo(client, entrar):
    entrar()
    antigo = client.get_cookie("session").value
    client.post("/logout")
    client.set_cookie("session", antigo)
    assert client.get("/").status_code == 302


def test_post_sem_token_csrf_e_recusado(app):
    app.config["WTF_CSRF_ENABLED"] = True
    resposta = app.test_client().post("/login", data={"nome": "proprietario", "senha": SENHA})
    assert resposta.status_code == 400


def test_pagamento_com_produto_viola_o_banco(app):
    with app.app_context(), pytest.raises(sqlite3.IntegrityError):
        db = get_db()
        db.execute("INSERT INTO cliente (nome) VALUES ('Cliente Exemplo')")
        db.execute(
            "INSERT INTO movimentacao_caderneta "
            "(id_cliente, tipo_movimentacao, quantidade, valor_total_centavos) "
            "VALUES (1, 'pagamento', 1, 100)"
        )


def test_telas_nao_ficam_em_cache(client, entrar):
    entrar()
    assert client.get("/").headers["Cache-Control"] == "no-store"
    assert client.get("/static/app.css").headers["Cache-Control"] != "no-store"
