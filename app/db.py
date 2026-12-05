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


def init_db():
    with current_app.open_resource("schema.sql") as arquivo:
        get_db().executescript(arquivo.read().decode("utf-8"))


@click.command("init-db")
def init_db_command():
    init_db()
    click.echo("Banco de dados criado.")


def register(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
