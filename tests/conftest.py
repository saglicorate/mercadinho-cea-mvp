import pytest

from app import create_app
from app.auth import criar_usuario
from app.db import init_db
from app.extensions import limiter

SENHA = "senha-de-teste-123"


@pytest.fixture
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "chave-apenas-para-testes",
        "DATABASE": str(tmp_path / "teste.db"),
        "WTF_CSRF_ENABLED": False,
        "SESSION_COOKIE_SECURE": False,
    })
    with app.app_context():
        init_db()
        criar_usuario("proprietario", SENHA)
        limiter.reset()
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def entrar(client):
    def _entrar(senha=SENHA):
        return client.post("/login", data={"nome": "proprietario", "senha": senha})
    return _entrar
