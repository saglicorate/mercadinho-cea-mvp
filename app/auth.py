"""Autenticação do proprietário (RNF01)."""
import sqlite3

import click
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import UserMixin, current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db
from .extensions import limiter, login_manager

bp = Blueprint("auth", __name__)

HASH_METHOD = "scrypt:32768:8:3"
TAMANHO_MINIMO_SENHA = 12
# Usado quando o usuário não existe, para o tempo de resposta ser semelhante.
HASH_FICTICIO = generate_password_hash("senha-inexistente", method=HASH_METHOD)


class Usuario(UserMixin):
    def __init__(self, row):
        self.id = row["id_usuario"]
        self.nome = row["nome_login"]
        self.versao = row["versao_sessao"]

    def get_id(self):
        return f"{self.id}:{self.versao}"


@login_manager.user_loader
def load_user(identificador):
    id_usuario, _, versao = identificador.partition(":")
    row = get_db().execute(
        "SELECT * FROM usuario WHERE id_usuario = ? AND versao_sessao = ?",
        (id_usuario, versao),
    ).fetchone()
    return Usuario(row) if row else None


def criar_usuario(nome, senha):
    nome = nome.strip()
    if not nome:
        raise ValueError("Informe o nome de usuário.")
    if len(senha) < TAMANHO_MINIMO_SENHA:
        raise ValueError(f"A senha deve ter ao menos {TAMANHO_MINIMO_SENHA} caracteres.")
    db = get_db()
    try:
        db.execute(
            "INSERT INTO usuario (nome_login, senha_hash) VALUES (?, ?)",
            (nome, generate_password_hash(senha, method=HASH_METHOD)),
        )
    except sqlite3.IntegrityError as erro:
        raise ValueError("Usuário já cadastrado.") from erro
    db.commit()


@click.command("create-user")
@click.option("--nome", prompt="Usuário")
@click.password_option("--senha", prompt="Senha", confirmation_prompt="Repita a senha")
def create_user_command(nome, senha):
    try:
        criar_usuario(nome, senha)
    except ValueError as erro:
        raise click.ClickException(str(erro)) from erro
    click.echo("Usuário criado.")


@bp.route("/login", methods=["GET", "POST"])
@limiter.limit(
    "5 per 15 minutes",
    methods=["POST"],
    deduct_when=lambda response: response.status_code == 401,
)
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        row = get_db().execute(
            "SELECT * FROM usuario WHERE nome_login = ?",
            (request.form.get("nome", "").strip(),),
        ).fetchone()
        senha_ok = check_password_hash(
            row["senha_hash"] if row else HASH_FICTICIO, request.form.get("senha", "")
        )
        if row and senha_ok:
            session.clear()
            session.permanent = True
            login_user(Usuario(row))
            return redirect(url_for("index"))
        flash("Usuário ou senha inválidos.")
        return render_template("login.html"), 401
    return render_template("login.html")


@bp.post("/logout")
@login_required
def logout():
    # Trocar a versão invalida também cópias antigas do cookie.
    db = get_db()
    db.execute(
        "UPDATE usuario SET versao_sessao = versao_sessao + 1 WHERE id_usuario = ?",
        (current_user.id,),
    )
    db.commit()
    logout_user()
    session.clear()
    return redirect(url_for("auth.login"))


@bp.app_errorhandler(429)
def muitas_tentativas(_erro):
    flash("Muitas tentativas. Aguarde 15 minutos e tente novamente.")
    return render_template("login.html"), 429
