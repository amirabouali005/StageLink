"""Espace étudiant (F02, F03) : profil, candidatures, historique, notifications."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from models import db, Application, Internship, Notification, STATUTS
from flask_login import current_user
from forms import validate_student_profile, validate_application_message
from utils import role_required, get_or_create_skills, save_cv, delete_cv

student_bp = Blueprint("student", __name__, url_prefix="/etudiant")


@student_bp.route("/")
@role_required("etudiant")
def dashboard():
    student = current_user.student
    applications = Application.query.filter_by(id_student=student.id_student).order_by(Application.created_at.desc())
    counts = {code: applications.filter_by(status=code).count() for code in STATUTS}
    missing = []
    if not student.phone: missing.append("téléphone")
    if not student.education: missing.append("formation")
    if not student.bio: missing.append("description")
    if not student.skills: missing.append("compétences")
    if not student.cv_path: missing.append("CV (PDF)")
    return render_template("student/dashboard.html", student=student, counts=counts,
                           latest=applications.limit(5).all(), total=applications.count(), missing=missing)


@student_bp.route("/profil", methods=["GET", "POST"])
@role_required("etudiant")
def profile():
    student = current_user.student
    if request.method == "POST":
        errors = validate_student_profile(request.form)
        new_cv = request.files.get("cv")
        new_cv_name = None
        if not errors and new_cv and new_cv.filename:
            try:
                new_cv_name = save_cv(new_cv)
            except ValueError as error:
                errors.append(str(error))
        if errors:
            for error in errors:
                flash(error, "danger")
            return render_template("student/profile.html", student=student, values=request.form)

        student.full_name = request.form["full_name"].strip()
        student.phone = request.form.get("phone", "").strip()
        student.education = request.form.get("education", "").strip()
        student.bio = request.form.get("bio", "").strip()
        student.skills = get_or_create_skills(request.form.get("skills", ""))
        if new_cv_name:
            delete_cv(student.cv_path)
            student.cv_path = new_cv_name
        elif request.form.get("remove_cv"):
            delete_cv(student.cv_path)
            student.cv_path = None
        db.session.commit()
        flash("Profil mis à jour.", "success")
        return redirect(url_for("student.profile"))

    values = {"full_name": student.full_name, "phone": student.phone or "", "education": student.education or "",
              "bio": student.bio or "", "skills": ", ".join(s.name for s in student.skills)}
    return render_template("student/profile.html", student=student, values=values)


@student_bp.route("/postuler/<int:id_internship>", methods=["POST"])
@role_required("etudiant")
def apply(id_internship):
    offer = db.get_or_404(Internship, id_internship)
    student = current_user.student
    if not offer.is_published:
        flash("Cette offre n'est plus disponible.", "danger")
        return redirect(url_for("public.offers"))
    if Application.query.filter_by(id_student=student.id_student, id_internship=id_internship).first():
        flash("Vous avez déjà postulé à cette offre.", "warning")
        return redirect(url_for("student.applications"))
    errors = validate_application_message(request.form)
    if errors:
        flash(errors[0], "danger")
        return redirect(url_for("public.offer_detail", id_internship=id_internship))
    db.session.add(Application(id_student=student.id_student, id_internship=id_internship,
                               message=request.form.get("message", "").strip()))
    db.session.commit()
    flash("Votre candidature a été envoyée.", "success")
    return redirect(url_for("student.applications"))


@student_bp.route("/candidatures")
@role_required("etudiant")
def applications():
    items = Application.query.filter_by(id_student=current_user.student.id_student) \
        .order_by(Application.created_at.desc()).all()
    return render_template("student/applications.html", applications=items)


@student_bp.route("/candidatures/<int:id_application>/retirer", methods=["POST"])
@role_required("etudiant")
def withdraw(id_application):
    application = db.get_or_404(Application, id_application)
    if application.id_student != current_user.student.id_student:
        abort(403)
    if application.status != "en_attente":
        flash("Seules les candidatures en attente peuvent être retirées.", "warning")
    else:
        db.session.delete(application)
        db.session.commit()
        flash("Candidature retirée.", "info")
    return redirect(url_for("student.applications"))


@student_bp.route("/notifications")
@role_required("etudiant")
def notifications():
    items = Notification.query.filter_by(id_user=current_user.id_user).order_by(Notification.created_at.desc()).all()
    unread = [n for n in items if not n.is_read]
    page = render_template("student/notifications.html", notifications=items)
    for n in unread:  # affichées une fois, puis marquées comme lues
        n.is_read = True
    db.session.commit()
    return page
