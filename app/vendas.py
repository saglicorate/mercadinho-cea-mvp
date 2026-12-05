"""Telas de venda a prazo, pagamento e histórico."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required

from . import caderneta, repositorio
from .alertas import hoje
from .formatos import formatar_reais
from .validacao import inteiro, preco_em_centavos

bp = Blueprint("vendas", __name__)


def _tela(template, erros):
    clientes, produtos = repositorio.opcoes_de_movimentacao()
    form = request.form if request.method == "POST" else request.args
    return render_template(
        template, clientes=clientes, produtos=produtos, form=form, erros=erros,
        hoje=hoje().isoformat(), formas=caderneta.FORMAS_PAGAMENTO,
    ), 400 if erros else 200


@bp.route("/vendas/nova", methods=["GET", "POST"])
@login_required
def nova_venda():
    erros = {}
    if request.method == "POST":
        try:
            total = caderneta.registrar_venda(
                inteiro(request.form.get("cliente", "")),
                inteiro(request.form.get("produto", "")),
                inteiro(request.form.get("quantidade", "")),
            )
        except caderneta.OperacaoInvalida as erro:
            erros[erro.campo] = str(erro)
        else:
            flash(f"Venda registrada: {formatar_reais(total)}.", "sucesso")
            produto = repositorio.buscar_produto(inteiro(request.form["produto"]))
            if produto["data_validade"] and produto["data_validade"] < hoje().isoformat():
                flash(f"Atenção: {produto['nome']} está com a validade vencida.")
            return redirect(url_for("vendas.historico", id_cliente=request.form["cliente"]))
    return _tela("venda.html", erros)


@bp.route("/pagamentos/novo", methods=["GET", "POST"])
@login_required
def novo_pagamento():
    erros = {}
    if request.method == "POST":
        try:
            caderneta.registrar_pagamento(
                inteiro(request.form.get("cliente", "")),
                preco_em_centavos(request.form.get("valor", "")),
                request.form.get("forma", ""),
            )
        except caderneta.OperacaoInvalida as erro:
            erros[erro.campo] = str(erro)
        else:
            flash("Pagamento registrado.", "sucesso")
            return redirect(url_for("vendas.historico", id_cliente=request.form["cliente"]))
    return _tela("pagamento.html", erros)


@bp.get("/clientes/<int:id_cliente>")
@login_required
def historico(id_cliente):
    if id_cliente > 2**62:
        abort(404)
    cliente, movimentos = repositorio.historico_do_cliente(id_cliente)
    if cliente is None:
        abort(404)
    return render_template(
        "historico.html", cliente=cliente, movimentos=movimentos,
        formas=caderneta.FORMAS_PAGAMENTO,
    )
