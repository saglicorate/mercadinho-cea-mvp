"""Alertas de estoque e validade (RF05)."""
from datetime import date, datetime, timedelta, timezone

from flask import Blueprint, render_template, request
from flask_login import login_required

from .db import get_db
from .formatos import formatar_data

DIAS_VENCIMENTO_PROXIMO = 30
FUSO_FORTALEZA = timezone(timedelta(hours=-3))
TIPOS = {
    "vencido": ("✕", "Vencido"),
    "vence": ("◷", "Vence em breve"),
    "estoque": ("▼", "Estoque baixo"),
}

bp = Blueprint("alertas", __name__)


def hoje():
    return datetime.now(FUSO_FORTALEZA).date()


def avaliar(produto, referencia):
    """Retorna os alertas de um produto na data de referência."""
    alertas = []
    if produto["data_validade"]:
        validade = date.fromisoformat(produto["data_validade"])
        dias = (validade - referencia).days
        data = formatar_data(produto["data_validade"])
        if dias < 0:
            alertas.append(("vencido", f"A validade terminou em {data}.",
                            "Retire o produto da área de venda."))
        elif dias <= DIAS_VENCIMENTO_PROXIMO:
            prazo = "hoje" if dias == 0 else f"em {dias} dia(s)"
            alertas.append(("vence", f"Vence {prazo}, em {data}.",
                            "Priorize a saída deste produto."))
    if produto["quantidade_estoque"] <= produto["estoque_minimo"]:
        alertas.append((
            "estoque",
            f"Há {produto['quantidade_estoque']} unidade(s) e o mínimo é "
            f"{produto['estoque_minimo']}.",
            "Planeje a reposição.",
        ))
    return alertas


def listar_alertas(referencia=None):
    referencia = referencia or hoje()
    produtos = get_db().execute(
        "SELECT * FROM produto WHERE status = 'ativo' ORDER BY nome COLLATE NOCASE"
    ).fetchall()
    itens = [
        {"produto": p, "tipo": tipo, "motivo": motivo, "passo": passo}
        for p in produtos
        for tipo, motivo, passo in avaliar(p, referencia)
    ]
    ordem = list(TIPOS)
    return sorted(itens, key=lambda item: ordem.index(item["tipo"]))


def resumo():
    itens = listar_alertas()
    return {
        "produtos": len({item["produto"]["id_produto"] for item in itens}),
        "por_tipo": {t: sum(item["tipo"] == t for item in itens) for t in TIPOS},
    }


@bp.get("/alertas")
@login_required
def tela():
    filtro = request.args.get("filtro", "")
    if filtro not in TIPOS:
        filtro = ""
    itens = [i for i in listar_alertas() if not filtro or i["tipo"] == filtro]
    return render_template("alertas.html", itens=itens, filtro=filtro, tipos=TIPOS)
