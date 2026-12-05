from datetime import date, timedelta

import pytest

from app.alertas import avaliar, hoje
from app.repositorio import inserir_produto

HOJE = date(2026, 12, 5)


def produto(dias=None, quantidade=10, minimo=4):
    validade = None if dias is None else (HOJE + timedelta(days=dias)).isoformat()
    return {"data_validade": validade, "quantidade_estoque": quantidade, "estoque_minimo": minimo}


@pytest.mark.parametrize("dias,esperado", [
    (-1, ["vencido"]), (0, ["vence"]), (30, ["vence"]), (31, []), (None, []),
])
def test_limites_de_validade(dias, esperado):
    assert [a[0] for a in avaliar(produto(dias), HOJE)] == esperado


@pytest.mark.parametrize("quantidade,tem_alerta", [(3, True), (4, True), (5, False)])
def test_limite_de_estoque(quantidade, tem_alerta):
    assert bool(avaliar(produto(quantidade=quantidade), HOJE)) is tem_alerta


def test_menu_e_tela_mostram_e_filtram(app, client, entrar):
    base = {"preco_centavos": 500, "estoque_minimo": 4}
    with app.app_context():
        inserir_produto({**base, "nome": "Produto vencido", "quantidade_estoque": 10,
                         "data_validade": (hoje() - timedelta(days=1)).isoformat()})
        inserir_produto({**base, "nome": "Produto em falta", "quantidade_estoque": 1,
                         "data_validade": None})
    entrar()
    assert "2 produto(s) precisam de atenção" in client.get("/").get_data(as_text=True)
    pagina = client.get("/alertas?filtro=vencido").get_data(as_text=True)
    assert "Produto vencido" in pagina and "Produto em falta" not in pagina


def test_alertas_exigem_login(client):
    assert client.get("/alertas").status_code == 302
