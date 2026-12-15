"""Fonctions utilitaires partagées par les routes."""
import os
import uuid
from functools import wraps
from flask import abort, current_app, url_for
from flask_login import current_user
from models import db, Skill, Notification


def role_required(*roles):
    """Protège une route : il faut être connecté ET avoir l'un des rôles donnés."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return current_app.login_manager.unauthorized()
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


def dashboard_url(user):
    pages = {"etudiant": "student.dashboard", "entreprise": "company.dashboard", "admin": "admin.dashboard"}
    return url_for(pages[user.role])


def parse_skills(text):
    """'Python, SQL , flask' -> ['python', 'sql', 'flask'] (sans doublon, 10 max)."""
    names = []
    for part in (text or "").split(","):
        name = part.strip().lower()[:50]
        if name and name not in names:
            names.append(name)
    return names[:10]


def get_or_create_skills(text):
    skills = []
    for name in parse_skills(text):
        skill = Skill.query.filter_by(name=name).first()
        if skill is None:
            skill = Skill(name=name)
            db.session.add(skill)
        skills.append(skill)
    return skills


def compute_match(student, internship):
    """Indicateur INFORMATIF : % des compétences de l'offre que l'étudiant possède.
    Retourne None si l'offre ne demande aucune compétence. Aucune décision automatique."""
    required = {s.id_skill for s in internship.skills}
    if not required:
        return None
    owned = {s.id_skill for s in student.skills}
    return round(100 * len(required & owned) / len(required))


def save_cv(file_storage):
    """Enregistre un CV PDF et retourne le nom de fichier. Lève ValueError si invalide."""
    if not file_storage.filename.lower().endswith(".pdf"):
        raise ValueError("Le CV doit être un fichier PDF.")
    if file_storage.read(5) != b"%PDF-":
        raise ValueError("Le fichier envoyé n'est pas un PDF valide.")
    file_storage.seek(0)
    filename = uuid.uuid4().hex + ".pdf"
    file_storage.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))
    return filename


def delete_cv(filename):
    if filename:
        path = os.path.join(current_app.config["UPLOAD_FOLDER"], filename)
        if os.path.exists(path):
            os.remove(path)


def notify(id_user, message):
    db.session.add(Notification(id_user=id_user, message=message))
