"""Validation des formulaires côté serveur. Chaque fonction retourne une liste d'erreurs."""
import re
from models import DOMAINES, REGIONS, TYPES_STAGE, STATUTS

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\s]{8,15}$")


def _phone_error(phone):
    if phone and not PHONE_RE.match(phone):
        return ["Numéro de téléphone invalide (8 à 15 chiffres)."]
    return []


def validate_register(form):
    errors = []
    email = form.get("email", "").strip()
    password = form.get("password", "")
    if not EMAIL_RE.match(email) or len(email) > 120:
        errors.append("Adresse e-mail invalide.")
    if len(password) < 8 or not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        errors.append("Le mot de passe doit contenir au moins 8 caractères, avec une lettre et un chiffre.")
    if password != form.get("confirm_password", ""):
        errors.append("Les deux mots de passe ne sont pas identiques.")
    role = form.get("role")
    if role == "etudiant":
        if len(form.get("full_name", "").strip()) < 3:
            errors.append("Saisissez votre nom complet (3 caractères minimum).")
    elif role == "entreprise":
        if len(form.get("company_name", "").strip()) < 2:
            errors.append("Saisissez le nom de l'entreprise.")
    else:
        errors.append("Choisissez un type de compte.")
    return errors


def validate_student_profile(form):
    errors = []
    if len(form.get("full_name", "").strip()) < 3:
        errors.append("Le nom complet est obligatoire (3 caractères minimum).")
    errors += _phone_error(form.get("phone", "").strip())
    if len(form.get("education", "")) > 150:
        errors.append("La formation ne doit pas dépasser 150 caractères.")
    if len(form.get("bio", "")) > 2000:
        errors.append("La description ne doit pas dépasser 2000 caractères.")
    return errors


def validate_company_profile(form):
    errors = []
    if len(form.get("company_name", "").strip()) < 2:
        errors.append("Le nom de l'entreprise est obligatoire.")
    website = form.get("website", "").strip()
    if website and not website.startswith(("http://", "https://")):
        errors.append("Le site web doit commencer par http:// ou https://.")
    if len(form.get("description", "")) > 3000:
        errors.append("La description ne doit pas dépasser 3000 caractères.")
    return errors


def validate_internship(form):
    errors = []
    if len(form.get("title", "").strip()) < 5:
        errors.append("Le titre est obligatoire (5 caractères minimum).")
    if len(form.get("description", "").strip()) < 30:
        errors.append("La description doit contenir au moins 30 caractères.")
    if form.get("domain") not in DOMAINES:
        errors.append("Choisissez un domaine valide.")
    if form.get("region") not in REGIONS:
        errors.append("Choisissez une région valide.")
    if form.get("internship_type") not in TYPES_STAGE:
        errors.append("Choisissez un type de stage valide.")
    duration = form.get("duration_months", "")
    if not duration.isdigit() or not 1 <= int(duration) <= 12:
        errors.append("La durée doit être comprise entre 1 et 12 mois.")
    return errors


def validate_application_message(form):
    if len(form.get("message", "")) > 2000:
        return ["Le message ne doit pas dépasser 2000 caractères."]
    return []


def validate_status(value):
    return [] if value in STATUTS else ["Statut invalide."]
