"""Camada de persistência das consultas e cadastros. Todas as consultas são parametrizadas."""
from .db import get_db

POR_PAGINA = 20


def inserir_produto(dados):
    db = get_db()
    with db:
        db.execute(
            "INSERT INTO produto (nome, preco_centavos, quantidade_estoque, estoque_minimo, "
            "data_validade, categoria) VALUES (:nome, :preco_centavos, :quantidade_estoque, "
            ":estoque_minimo, :data_validade, :categoria)",
            {"categoria": None, **dados},
        )


def inserir_cliente(dados):
    db = get_db()
    with db:
        db.execute(
            "INSERT INTO cliente (nome, telefone_contato) VALUES (:nome, :telefone_contato)",
            dados,
        )


def atualizar_produto(id_produto, dados):
    db = get_db()
    with db:
        db.execute(
            "UPDATE produto SET nome = :nome, preco_centavos = :preco_centavos, "
            "quantidade_estoque = :quantidade_estoque, estoque_minimo = :estoque_minimo, "
            "data_validade = :data_validade, categoria = :categoria WHERE id_produto = :id",
            {**dados, "id": id_produto},
        )


def buscar_produto(id_produto):
    return get_db().execute(
        "SELECT * FROM produto WHERE id_produto = ?", (id_produto,)
    ).fetchone()


def listar_categorias():
    linhas = get_db().execute(
        "SELECT DISTINCT categoria FROM produto WHERE categoria IS NOT NULL ORDER BY categoria"
    )
    return [linha["categoria"] for linha in linhas]


def listar_produtos(busca="", pagina=1, categoria=""):
    return _listar("SELECT * FROM produto", busca, pagina, categoria)


def mais_vendidos():
    """Produtos com mais unidades vendidas a prazo."""
    return get_db().execute(
        "SELECT p.nome, p.quantidade_estoque, SUM(m.quantidade) AS unidades, "
        "SUM(m.valor_total_centavos) AS total_centavos "
        "FROM movimentacao_caderneta m JOIN produto p USING (id_produto) "
        "WHERE m.tipo_movimentacao = 'venda_prazo' GROUP BY p.id_produto "
        "ORDER BY unidades DESC, p.nome COLLATE NOCASE LIMIT 10"
    ).fetchall()


def listar_clientes(busca="", pagina=1):
    return _listar("SELECT * FROM cliente", busca, pagina)


def _listar(consulta, busca, pagina, categoria=""):
    """Retorna os itens da página e se existe uma próxima."""
    termo = busca.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    consulta += " WHERE nome LIKE ? ESCAPE '\\'"
    parametros = [f"%{termo}%"]
    if categoria:
        consulta += " AND categoria = ?"
        parametros.append(categoria)
    linhas = get_db().execute(
        consulta + " ORDER BY nome COLLATE NOCASE, rowid LIMIT ? OFFSET ?",
        (*parametros, POR_PAGINA + 1, (pagina - 1) * POR_PAGINA),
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
