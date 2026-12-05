import pytest

from app import caderneta
from app.db import get_db
from app.repositorio import inserir_cliente, inserir_produto


@pytest.fixture
def dados(app):
    with app.app_context():
        inserir_cliente({"nome": "Cliente Exemplo A", "telefone_contato": None})
        inserir_produto({
            "nome": "Leite integral 1 L", "preco_centavos": 500, "quantidade_estoque": 10,
            "estoque_minimo": 4, "data_validade": "2026-12-20",
        })
        yield app


def estado():
    db = get_db()
    return (
        db.execute("SELECT quantidade_estoque FROM produto").fetchone()[0],
        db.execute("SELECT saldo_devedor_centavos FROM cliente").fetchone()[0],
        db.execute("SELECT COUNT(*) FROM movimentacao_caderneta").fetchone()[0],
    )


def test_venda_atualiza_estoque_saldo_e_historico(dados):
    assert caderneta.registrar_venda(1, 1, 2) == 1000
    assert estado() == (8, 1000, 1)


def test_pagamento_reduz_saldo_sem_mexer_no_estoque(dados):
    caderneta.registrar_venda(1, 1, 2)
    caderneta.registrar_pagamento(1, 1000, "pix")
    assert estado() == (8, 0, 2)


@pytest.mark.parametrize("quantidade", [None, 0, -1, 11])
def test_venda_invalida_nao_altera_nada(dados, quantidade):
    with pytest.raises(caderneta.OperacaoInvalida):
        caderneta.registrar_venda(1, 1, quantidade)
    assert estado() == (10, 0, 0)


@pytest.mark.parametrize("valor", [None, 1])
def test_pagamento_invalido_nao_altera_nada(dados, valor):
    with pytest.raises(caderneta.OperacaoInvalida):
        caderneta.registrar_pagamento(1, valor, "pix")
    assert estado() == (10, 0, 0)


def test_falha_no_historico_desfaz_estoque_e_saldo(dados):
    get_db().execute(
        "CREATE TRIGGER falha BEFORE INSERT ON movimentacao_caderneta "
        "BEGIN SELECT RAISE(ABORT, 'falha simulada'); END"
    )
    with pytest.raises(Exception, match="falha simulada"):
        caderneta.registrar_venda(1, 1, 2)
    assert estado() == (10, 0, 0)


def test_fluxo_pelas_telas(dados, client, entrar):
    entrar()
    venda = {"cliente": "1", "produto": "1", "quantidade": "2"}
    resposta = client.post("/vendas/nova", data=venda, follow_redirects=True)
    assert "R$ 10,00" in resposta.get_data(as_text=True)
    erro = client.post("/vendas/nova", data={**venda, "quantidade": "99"})
    assert erro.status_code == 400
    assert "Informe até 8 unidades" in erro.get_data(as_text=True)
    pago = client.post(
        "/pagamentos/novo", data={"cliente": "1", "valor": "10", "forma": "pix"}, follow_redirects=True
    )
    assert "Pagamento registrado" in pago.get_data(as_text=True)


def test_telas_exigem_login(client):
    for rota in ("/vendas/nova", "/pagamentos/novo", "/clientes/1"):
        assert client.get(rota).status_code == 302
