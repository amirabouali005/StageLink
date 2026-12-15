"""Pages accessibles à tous (F01) : accueil, liste/recherche des offres, détail, accès aux CV."""
from flask import Blueprint, abort, current_app, render_template, request, send_from_directory
from flask_login import current_user

from models import db, Internship, Company, Student, Application, Skill
from utils import compute_match

public_bp = Blueprint("public", __name__)


def search_offers(args):
    """Construit la requête des offres publiées selon les mots-clés et filtres."""
    query = Internship.query.filter_by(is_published=True)
    q = args.get("q", "").strip()
    if q:
        motif = f"%{q}%"
        query = query.filter(db.or_(
            Internship.title.ilike(motif),
            Internship.description.ilike(motif),
            Internship.company.has(Company.company_name.ilike(motif)),
            Internship.skills.any(Skill.name.ilike(motif)),
        ))
    if args.get("domain"):
        query = query.filter_by(domain=args["domain"])
    if args.get("region"):
        query = query.filter_by(region=args["region"])
    if args.get("type"):
        query = query.filter_by(internship_type=args["type"])
    if args.get("duration", "").isdigit():
        query = query.filter_by(duration_months=int(args["duration"]))
    return query.order_by(Internship.created_at.desc())


@public_bp.route("/")
def index():
    recent = Internship.query.filter_by(is_published=True).order_by(Internship.created_at.desc()).limit(6).all()
    stats = {
        "offres": Internship.query.filter_by(is_published=True).count(),
        "entreprises": Company.query.count(),
        "etudiants": Student.query.count(),
    }
    return render_template("index.html", recent=recent, stats=stats)


@public_bp.route("/offres")
def offers():
    page = request.args.get("page", 1, type=int)
    pagination = search_offers(request.args).paginate(
        page=page, per_page=current_app.config["OFFRES_PAR_PAGE"], error_out=False)
    # Filtres à conserver dans les liens de pagination (tout sauf "page")
    filters = {key: value for key, value in request.args.items() if key != "page" and value}
    return render_template("offers.html", pagination=pagination, args=request.args, filters=filters)


@public_bp.route("/offres/<int:id_internship>")
def offer_detail(id_internship):
    offer = db.get_or_404(Internship, id_internship)
    is_owner = (current_user.is_authenticated and current_user.role == "entreprise"
                and offer.id_company == current_user.company.id_company)
    is_admin = current_user.is_authenticated and current_user.role == "admin"
    if not offer.is_published and not (is_owner or is_admin):
        abort(404)

    match, already_applied = None, False
    if current_user.is_authenticated and current_user.role == "etudiant":
        student = current_user.student
        match = compute_match(student, offer)
        already_applied = Application.query.filter_by(
            id_student=student.id_student, id_internship=offer.id_internship).first() is not None
    return render_template("offer_detail.html", offer=offer, match=match, already_applied=already_applied)


@public_bp.route("/cv/<int:id_student>")
def download_cv(id_student):
    """Télécharge un CV : réservé à son propriétaire, à l'admin et aux entreprises
    auprès desquelles l'étudiant a candidaté."""
    if not current_user.is_authenticated:
        abort(403)
    student = db.get_or_404(Student, id_student)
    if not student.cv_path:
        abort(404)
    allowed = False
    if current_user.role == "admin":
        allowed = True
    elif current_user.role == "etudiant":
        allowed = current_user.student.id_student == student.id_student
    elif current_user.role == "entreprise":
        allowed = Application.query.join(Internship).filter(
            Application.id_student == student.id_student,
            Internship.id_company == current_user.company.id_company).first() is not None
    if not allowed:
        abort(403)
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], student.cv_path, mimetype="application/pdf")
