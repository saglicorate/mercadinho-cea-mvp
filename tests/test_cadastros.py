from app.db import get_db
from tests.test_validacao import PRODUTO


def contar(app, tabela):
    with app.app_context():
        return get_db().execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]


def test_cadastros_exigem_login(client):
    for rota in ("/produtos", "/produtos/novo", "/clientes", "/clientes/novo"):
        assert client.get(rota).status_code == 302
    assert client.post("/produtos/novo", data=PRODUTO).status_code == 302


def test_cadastra_e_lista_produto(client, entrar):
    entrar()
    assert client.post("/produtos/novo", data=PRODUTO).status_code == 302
    pagina = client.get("/produtos").get_data(as_text=True)
    assert "Leite integral 1 L" in pagina
    assert "R$ 5,50" in pagina and "20/12/2026" in pagina


def test_produto_invalido_nao_e_salvo_e_mantem_dados(app, client, entrar):
    entrar()
    resposta = client.post("/produtos/novo", data={**PRODUTO, "preco": "0"})
    assert resposta.status_code == 400
    assert "Leite integral 1 L" in resposta.get_data(as_text=True)
    assert contar(app, "produto") == 0


def test_cliente_comeca_sem_saldo_e_e_buscado_por_nome(client, entrar):
    entrar()
    client.post("/clientes/novo", data={"nome": "Cliente Exemplo A"})
    client.post("/clientes/novo", data={"nome": "Cliente Exemplo B"})
    pagina = client.get("/clientes?busca=Exemplo+A").get_data(as_text=True)
    assert "Exemplo A" in pagina and "Exemplo B" not in pagina
    assert "R$ 0,00" in pagina


def test_curinga_na_busca_e_tratado_como_texto(client, entrar):
    entrar()
    client.post("/clientes/novo", data={"nome": "Cliente Exemplo A"})
    assert "Nenhum cliente" in client.get("/clientes?busca=%25").get_data(as_text=True)
