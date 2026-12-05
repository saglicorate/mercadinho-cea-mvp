"""Regras da caderneta: venda a prazo (RF03) e pagamento (RF04).

Cada operação é atômica: saldo, estoque e histórico mudam juntos ou nada muda.
"""
from contextlib import contextmanager

from .db import get_db
from .formatos import formatar_reais


FORMAS_PAGAMENTO = {
    "dinheiro": "Dinheiro",
    "pix": "Pix",
    "debito": "Débito",
    "credito": "Crédito",
}


class OperacaoInvalida(ValueError):
    def __init__(self, campo, mensagem):
        super().__init__(mensagem)
        self.campo = campo


@contextmanager
def _transacao():
    db = get_db()
    with db:  # confirma no fim ou desfaz tudo se houver erro
        # Reserva a escrita antes de ler, para o saldo e o estoque não mudarem no meio.
        db.execute("BEGIN IMMEDIATE")
        yield db


def _buscar_cliente(db, id_cliente):
    cliente = db.execute(
        "SELECT * FROM cliente WHERE id_cliente = ? AND status = 'ativo'", (id_cliente,)
    ).fetchone()
    if cliente is None:
        raise OperacaoInvalida("cliente", "Selecione um cliente.")
    return cliente


def registrar_venda(id_cliente, id_produto, quantidade):
    with _transacao() as db:
        _buscar_cliente(db, id_cliente)
        produto = db.execute(
            "SELECT * FROM produto WHERE id_produto = ? AND status = 'ativo'", (id_produto,)
        ).fetchone()
        if produto is None:
            raise OperacaoInvalida("produto", "Selecione um produto.")
        if quantidade is None or quantidade <= 0:
            raise OperacaoInvalida("quantidade", "Informe uma quantidade inteira maior que zero.")
        if quantidade > produto["quantidade_estoque"]:
            raise OperacaoInvalida(
                "quantidade",
                "Quantidade acima do estoque. "
                f"Informe até {produto['quantidade_estoque']} unidades.",
            )
        total = quantidade * produto["preco_centavos"]
        db.execute(
            "UPDATE produto SET quantidade_estoque = quantidade_estoque - ? WHERE id_produto = ?",
            (quantidade, id_produto),
        )
        db.execute(
            "UPDATE cliente SET saldo_devedor_centavos = saldo_devedor_centavos + ? "
            "WHERE id_cliente = ?",
            (total, id_cliente),
        )
        db.execute(
            "INSERT INTO movimentacao_caderneta "
            "(id_cliente, id_produto, tipo_movimentacao, quantidade, valor_total_centavos) "
            "VALUES (?, ?, 'venda_prazo', ?, ?)",
            (id_cliente, id_produto, quantidade, total),
        )
    return total


def registrar_pagamento(id_cliente, valor_centavos, forma):
    """Registra como o cliente pagou; não há cobrança nem integração externa."""
    with _transacao() as db:
        saldo = _buscar_cliente(db, id_cliente)["saldo_devedor_centavos"]
        if valor_centavos is None:
            raise OperacaoInvalida("valor", "Informe um valor maior que zero, por exemplo 5,50.")
        if valor_centavos > saldo:
            raise OperacaoInvalida(
                "valor", f"Valor acima do saldo. Informe até {formatar_reais(saldo)}."
            )
        if forma not in FORMAS_PAGAMENTO:
            raise OperacaoInvalida("forma", "Escolha a forma de pagamento.")
        db.execute(
            "UPDATE cliente SET saldo_devedor_centavos = saldo_devedor_centavos - ? "
            "WHERE id_cliente = ?",
            (valor_centavos, id_cliente),
        )
        db.execute(
            "INSERT INTO movimentacao_caderneta "
            "(id_cliente, tipo_movimentacao, valor_total_centavos, forma_pagamento) "
            "VALUES (?, 'pagamento', ?, ?)",
            (id_cliente, valor_centavos, forma),
        )
