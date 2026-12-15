"""Point d'entrée de StageLink : crée l'application Flask et branche les routes.

Fichiers liés : config.py (paramètres), models.py (tables), routes/*.py (pages),
templates/ (HTML), static/ (CSS/JS).
Lancement : python app.py     |  Tables : flask --app app init-db  |  Démo : flask --app app seed
"""
import os
import secrets
import click
from flask import Flask, abort, render_template, request, session
from flask_login import LoginManager, current_user

from config import Config
from models import (db, User, Notification, STATUTS, TYPES_STAGE, DOMAINES, REGIONS, DUREES)

login_manager = LoginManager()


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Veuillez vous connecter pour accéder à cette page."
    login_manager.login_message_category = "warning"

    from routes.public import public_bp
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.company import company_bp
    from routes.admin import admin_bp
    for bp in (public_bp, auth_bp, student_bp, company_bp, admin_bp):
        app.register_blueprint(bp)

    # ---- Protection CSRF simple : un jeton secret par session, vérifié sur chaque POST ----
    def csrf_token():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return session["csrf_token"]

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            token = session.get("csrf_token")
            if not token or token != request.form.get("csrf_token"):
                abort(400)

    # Variables disponibles dans tous les templates
    app.jinja_env.globals.update(csrf_token=csrf_token, STATUTS=STATUTS, TYPES_STAGE=TYPES_STAGE,
                                 DOMAINES=DOMAINES, REGIONS=REGIONS, DUREES=DUREES)

    @app.context_processor
    def inject_notifications():
        count = 0
        if current_user.is_authenticated and current_user.role == "etudiant":
            count = Notification.query.filter_by(id_user=current_user.id_user, is_read=False).count()
        return {"nb_notifications": count}

    # ---- Pages d'erreur ----
    messages = {400: ("Requête invalide", "La requête est incorrecte ou la session a expiré. Rechargez la page."),
                403: ("Accès refusé", "Vous n'avez pas les droits nécessaires pour accéder à cette page."),
                404: ("Page introuvable", "La page demandée n'existe pas ou n'est plus disponible."),
                413: ("Fichier trop volumineux", "Le fichier dépasse la taille maximale de 2 Mo."),
                500: ("Erreur du serveur", "Une erreur inattendue s'est produite. Réessayez plus tard.")}

    def make_handler(code):
        def handler(error):
            if code == 500:
                db.session.rollback()
            title, text = messages[code]
            return render_template("errors/error.html", code=code, title=title, text=text), code
        return handler

    for code in messages:
        app.register_error_handler(code, make_handler(code))

    # ---- Commandes en ligne de commande ----
    @app.cli.command("init-db")
    def init_db():
        """Crée les tables (alternative au script sql/schema.sql)."""
        db.create_all()
        click.echo("Tables créées.")

    @app.cli.command("seed")
    def seed():
        """Insère des comptes et offres de démonstration."""
        from seed import seed_demo
        seed_demo()
        click.echo("Données de démonstration insérées.")

    return app


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


if __name__ == "__main__":
    create_app().run(debug=True)
