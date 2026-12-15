"""Inscription, connexion et déconnexion."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_user, logout_user, current_user, login_required

from models import db, User, Student, Company
from forms import validate_register
from utils import dashboard_url

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/inscription", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(dashboard_url(current_user))
    if request.method == "POST":
        errors = validate_register(request.form)
        email = request.form.get("email", "").strip().lower()
        if not errors and User.query.filter_by(email=email).first():
            errors.append("Un compte existe déjà avec cette adresse e-mail.")
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("auth/register.html", form=request.form)

        user = User(email=email, role=request.form["role"])
        user.set_password(request.form["password"])
        if user.role == "etudiant":
            user.student = Student(full_name=request.form["full_name"].strip())
        else:
            user.company = Company(company_name=request.form["company_name"].strip())
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash("Bienvenue sur StageLink ! Complétez maintenant votre profil.", "success")
        return redirect(dashboard_url(user))
    return render_template("auth/register.html", form={"role": request.args.get("role", "etudiant")})


@auth_bp.route("/connexion", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(dashboard_url(current_user))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user is None or not user.check_password(request.form.get("password", "")):
            flash("E-mail ou mot de passe incorrect.", "danger")
        elif not user.is_active_account:
            flash("Ce compte a été désactivé par l'administrateur.", "danger")
        else:
            login_user(user, remember=bool(request.form.get("remember")))
            next_url = request.args.get("next", "")
            # On n'accepte que les adresses internes (évite les redirections vers un autre site)
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(dashboard_url(user))
    return render_template("auth/login.html")


@auth_bp.route("/deconnexion", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("public.index"))
