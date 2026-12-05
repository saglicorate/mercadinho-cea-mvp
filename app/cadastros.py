"""Telas de produtos e clientes."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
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


def _formulario(template, validar, salvar, destino, mensagem, inicial=None, **contexto):
    erros = {}
    if request.method == "POST":
        dados, erros = validar(request.form)
        if not erros:
            salvar(dados)
            flash(mensagem, "sucesso")
            return redirect(url_for(destino))
    form = request.form if request.method == "POST" else (inicial or {})
    return render_template(template, erros=erros, form=form, **contexto), 400 if erros else 200


@bp.get("/produtos")
@login_required
def produtos():
    busca, pagina = _parametros_lista()
    categoria = request.args.get("categoria", "")[:40]
    itens, tem_proxima = repositorio.listar_produtos(busca, pagina, categoria)
    return render_template(
        "produtos.html", itens=itens, busca=busca, pagina=pagina, tem_proxima=tem_proxima,
        categoria=categoria, categorias=repositorio.listar_categorias(),
    )


@bp.route("/produtos/novo", methods=["GET", "POST"])
@login_required
def novo_produto():
    return _formulario(
        "produto_form.html", validar_produto, repositorio.inserir_produto,
        "cadastros.produtos", "Produto cadastrado.",
        titulo="Novo produto", categorias=repositorio.listar_categorias(),
    )


@bp.route("/produtos/<int:id_produto>/editar", methods=["GET", "POST"])
@login_required
def editar_produto(id_produto):
    produto = repositorio.buscar_produto(id_produto) if id_produto < 2**62 else None
    if produto is None:
        abort(404)
    preco = produto["preco_centavos"]
    inicial = {
        "nome": produto["nome"],
        "categoria": produto["categoria"] or "",
        "preco": f"{preco // 100},{preco % 100:02d}",
        "quantidade_estoque": str(produto["quantidade_estoque"]),
        "estoque_minimo": str(produto["estoque_minimo"]),
        "data_validade": produto["data_validade"] or "",
    }
    return _formulario(
        "produto_form.html", validar_produto,
        lambda dados: repositorio.atualizar_produto(id_produto, dados),
        "cadastros.produtos", "Produto atualizado.", inicial,
        titulo="Editar produto", categorias=repositorio.listar_categorias(),
    )


@bp.get("/produtos/mais-vendidos")
@login_required
def mais_vendidos():
    return render_template("mais_vendidos.html", itens=repositorio.mais_vendidos())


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
