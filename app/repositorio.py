"""Camada de persistência das consultas e cadastros. Todas as consultas são parametrizadas."""
from .db import get_db

POR_PAGINA = 20


def inserir_produto(dados):
    db = get_db()
    with db:
        db.execute(
            "INSERT INTO produto (nome, preco_centavos, quantidade_estoque, estoque_minimo, "
            "data_validade) VALUES (:nome, :preco_centavos, :quantidade_estoque, "
            ":estoque_minimo, :data_validade)",
            dados,
        )


def inserir_cliente(dados):
    db = get_db()
    with db:
        db.execute(
            "INSERT INTO cliente (nome, telefone_contato) VALUES (:nome, :telefone_contato)",
            dados,
        )


def listar_produtos(busca="", pagina=1):
    return _listar("SELECT * FROM produto", busca, pagina)


def listar_clientes(busca="", pagina=1):
    return _listar("SELECT * FROM cliente", busca, pagina)


def _listar(consulta, busca, pagina):
    """Retorna os itens da página e se existe uma próxima."""
    termo = busca.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    linhas = get_db().execute(
        consulta + " WHERE nome LIKE ? ESCAPE '\\' ORDER BY nome COLLATE NOCASE, rowid "
        "LIMIT ? OFFSET ?",
        (f"%{termo}%", POR_PAGINA + 1, (pagina - 1) * POR_PAGINA),
    ).fetchall()
    return linhas[:POR_PAGINA], len(linhas) > POR_PAGINA


def opcoes_de_movimentacao():
    db = get_db()
    clientes = db.execute(
        "SELECT * FROM cliente WHERE status = 'ativo' ORDER BY nome COLLATE NOCASE"
    ).fetchall()
    produtos = db.execute(
        "SELECT * FROM produto WHERE status = 'ativo' ORDER BY nome COLLATE NOCASE"
    ).fetchall()
    return clientes, produtos


def historico_do_cliente(id_cliente):
    db = get_db()
    cliente = db.execute("SELECT * FROM cliente WHERE id_cliente = ?", (id_cliente,)).fetchone()
    movimentos = db.execute(
        "SELECT m.*, p.nome AS produto, datetime(m.data_movimentacao, '-3 hours') AS data_local "
        "FROM movimentacao_caderneta m LEFT JOIN produto p USING (id_produto) "
        "WHERE m.id_cliente = ? ORDER BY m.id_movimentacao DESC LIMIT 50",
        (id_cliente,),
    ).fetchall()
    return cliente, movimentos
