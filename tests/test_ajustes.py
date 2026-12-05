"""Ajustes pedidos na primeira rodada de validação."""
import pytest

from app import caderneta, repositorio
from app.db import get_db, init_db
from tests.test_caderneta import dados, estado  # noqa: F401
from tests.test_validacao import PRODUTO


def test_forma_de_pagamento_invalida_nao_altera_nada(dados):
    caderneta.registrar_venda(1, 1, 2)
    with pytest.raises(caderneta.OperacaoInvalida):
        caderneta.registrar_pagamento(1, 500, "")
    assert estado() == (8, 1000, 1)


def test_forma_de_pagamento_aparece_no_historico(dados, client, entrar):
    caderneta.registrar_venda(1, 1, 2)
    caderneta.registrar_pagamento(1, 500, "debito")
    entrar()
    assert "Forma: Débito" in client.get("/clientes/1").get_data(as_text=True)


def test_produto_vencido_gera_aviso_sem_bloquear(dados, client, entrar):
    get_db().execute("UPDATE produto SET data_validade = '2000-01-01'")
    get_db().commit()
    entrar()
    assert "[VENCIDO]" in client.get("/vendas/nova").get_data(as_text=True)
    resposta = client.post(
        "/vendas/nova", data={"cliente": "1", "produto": "1", "quantidade": "1"},
        follow_redirects=True,
    )
    assert "validade vencida" in resposta.get_data(as_text=True)
    assert estado() == (9, 500, 1)


def test_edita_produto_e_filtra_por_categoria(client, entrar):
    entrar()
    client.post("/produtos/novo", data={**PRODUTO, "categoria": "laticínios"})
    client.post("/produtos/novo", data={**PRODUTO, "nome": "Arroz", "categoria": "grãos"})
    pagina = client.get("/produtos?categoria=Grãos").get_data(as_text=True)
    assert "Arroz" in pagina and "Leite integral" not in pagina
    assert 'value="5,50"' in client.get("/produtos/1/editar").get_data(as_text=True)
    client.post("/produtos/1/editar", data={**PRODUTO, "preco": "6"})
    assert "R$ 6,00" in client.get("/produtos").get_data(as_text=True)


def test_mais_vendidos_soma_unidades(dados):
    caderneta.registrar_venda(1, 1, 2)
    caderneta.registrar_venda(1, 1, 3)
    assert repositorio.mais_vendidos()[0]["unidades"] == 5


def test_atualiza_banco_antigo_sem_perder_dados(app):
    with app.app_context():
        db = get_db()
        db.execute("ALTER TABLE produto DROP COLUMN categoria")
        db.execute("ALTER TABLE movimentacao_caderneta DROP COLUMN forma_pagamento")
        db.execute("INSERT INTO cliente (nome) VALUES ('Cliente Exemplo')")
        db.commit()
        init_db()
        init_db()
        assert db.execute("SELECT COUNT(*) FROM cliente").fetchone()[0] == 1
        db.execute("SELECT categoria FROM produto")
