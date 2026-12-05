"""Telas de produtos e clientes."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from . import repositorio
from .validacao import validar_cliente, validar_produto

bp = Blueprint("cadastros", __name__)


def _parametros_lista():
    busca = request.args.get("busca", "").strip()[:100]
    pagina = min(max(request.args.get("pagina", 1, type=int), 1), 100_000)
    return busca, pagina


def _lista(template, listar):
    busca, pagina = _parametros_lista()
    itens, tem_proxima = listar(busca, pagina)
    return render_template(
        template, itens=itens, busca=busca, pagina=pagina, tem_proxima=tem_proxima
    )


def _formulario(template, validar, inserir, destino, mensagem):
    erros = {}
    if request.method == "POST":
        dados, erros = validar(request.form)
        if not erros:
            inserir(dados)
            flash(mensagem, "sucesso")
            return redirect(url_for(destino))
    return render_template(template, erros=erros, form=request.form), 400 if erros else 200


@bp.get("/produtos")
@login_required
def produtos():
    return _lista("produtos.html", repositorio.listar_produtos)


@bp.route("/produtos/novo", methods=["GET", "POST"])
@login_required
def novo_produto():
    return _formulario(
        "produto_form.html", validar_produto, repositorio.inserir_produto,
        "cadastros.produtos", "Produto cadastrado.",
    )


@bp.get("/clientes")
@login_required
def clientes():
    return _lista("clientes.html", repositorio.listar_clientes)


@bp.route("/clientes/novo", methods=["GET", "POST"])
@login_required
def novo_cliente():
    return _formulario(
        "cliente_form.html", validar_cliente, repositorio.inserir_cliente,
        "cadastros.clientes", "Cliente cadastrado.",
    )
