"""Camada de persistência: conexão com o SQLite."""
import sqlite3

import click
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def _executar_script(nome):
    with current_app.open_resource(nome) as arquivo:
        get_db().executescript(arquivo.read().decode("utf-8"))


def init_db():
    """Cria o banco ou atualiza um banco existente, sem apagar dados."""
    _executar_script("schema.sql")
    colunas = [linha["name"] for linha in get_db().execute("PRAGMA table_info(produto)")]
    if "categoria" not in colunas:
        _executar_script("migracao_002.sql")


@click.command("init-db")
def init_db_command():
    init_db()
    click.echo("Banco de dados pronto.")


def register(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
