import pytest

from app.validacao import validar_cliente, validar_produto

PRODUTO = {
    "nome": "Leite integral 1 L", "preco": "5,50", "quantidade_estoque": "10",
    "estoque_minimo": "4", "data_validade": "2026-12-20",
}


def test_produto_valido():
    dados, erros = validar_produto(PRODUTO)
    assert not erros
    assert dados["preco_centavos"] == 550


@pytest.mark.parametrize("campo,valor", [
    ("nome", "  "), ("nome", "<b>x</b>"),
    ("preco", "0"), ("preco", "-1"), ("preco", "abc"),
    ("quantidade_estoque", "-1"), ("quantidade_estoque", "1.5"),
    ("estoque_minimo", ""), ("data_validade", "31/12/2026"),
])
def test_produto_invalido_indica_o_campo(campo, valor):
    _, erros = validar_produto({**PRODUTO, campo: valor})
    assert list(erros) == [campo]


def test_perecivel_exige_validade():
    _, erros = validar_produto({**PRODUTO, "data_validade": "", "perecivel": "1"})
    assert "data_validade" in erros


def test_cliente_sem_telefone_e_valido():
    dados, erros = validar_cliente({"nome": "Cliente Exemplo A"})
    assert not erros and dados["telefone_contato"] is None
