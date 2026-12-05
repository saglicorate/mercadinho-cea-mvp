import os
from datetime import timedelta

from flask import Flask, render_template, request
from flask_login import login_required

from . import alertas, auth, cadastros, db, vendas
from .extensions import csrf, limiter, login_manager
from .formatos import formatar_data, formatar_reais


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        DATABASE=os.environ.get("DATABASE", os.path.join(app.instance_path, "mercadinho.db")),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "1") == "1",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        RATELIMIT_STORAGE_URI="memory://",
    )
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Defina a variável de ambiente SECRET_KEY.")

    os.makedirs(app.instance_path, exist_ok=True)
    db.register(app)
    csrf.init_app(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(cadastros.bp)
    app.register_blueprint(vendas.bp)
    app.register_blueprint(alertas.bp)
    app.add_template_filter(formatar_reais, "reais")
    app.add_template_filter(formatar_data, "data")
    app.cli.add_command(auth.create_user_command)

    @app.get("/")
    @login_required
    def index():
        return render_template("index.html", resumo=alertas.resumo(), tipos=alertas.TIPOS)

    @app.after_request
    def security_headers(response):
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.endpoint != "static":
            # Impede que telas com dados fiquem no cache do navegador após o logout.
            response.headers["Cache-Control"] = "no-store"
        return response

    return app
