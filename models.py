"""Modèles de données (tables MySQL) de StageLink.

Relations :
  User 1-1 Student ou Company (selon le rôle)
  Company 1-N Internship | Student 1-N Application | Internship 1-N Application
  Student N-N Skill (student_skill) | Internship N-N Skill (internship_skill)
"""
from datetime import datetime
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()

# ---- Listes de valeurs utilisées dans les formulaires et les filtres ----
ROLES = ("etudiant", "entreprise", "admin")
STATUTS = {
    "en_attente": "En attente",
    "en_examen": "En cours d'examen",
    "acceptee": "Acceptée",
    "refusee": "Refusée",
}
TYPES_STAGE = ["Stage d'initiation", "Stage d'été", "PFA", "PFE"]
DOMAINES = ["Informatique", "Télécommunications", "Électronique", "Gestion / Finance",
            "Marketing / Communication", "Industrie", "Autre"]
REGIONS = ["Tunis", "Ariana", "Ben Arous", "Manouba", "Nabeul", "Bizerte", "Sousse",
           "Monastir", "Mahdia", "Sfax", "Gabès", "Gafsa", "Kairouan", "Médenine", "Télétravail"]
DUREES = [1, 2, 3, 4, 5, 6]

# ---- Tables d'association (relations N,N) ----
student_skill = db.Table(
    "student_skill",
    db.Column("id_student", db.Integer, db.ForeignKey("student.id_student", ondelete="CASCADE"), primary_key=True),
    db.Column("id_skill", db.Integer, db.ForeignKey("skill.id_skill", ondelete="CASCADE"), primary_key=True),
)
internship_skill = db.Table(
    "internship_skill",
    db.Column("id_internship", db.Integer, db.ForeignKey("internship.id_internship", ondelete="CASCADE"), primary_key=True),
    db.Column("id_skill", db.Integer, db.ForeignKey("skill.id_skill", ondelete="CASCADE"), primary_key=True),
)


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id_user = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active_account = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    student = db.relationship("Student", back_populates="user", uselist=False, cascade="all, delete-orphan")
    company = db.relationship("Company", back_populates="user", uselist=False, cascade="all, delete-orphan")
    notifications = db.relationship("Notification", back_populates="user", cascade="all, delete-orphan")

    # Flask-Login utilise get_id() et is_active
    def get_id(self):
        return str(self.id_user)

    @property
    def is_active(self):
        return self.is_active_account

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def display_name(self):
        if self.student:
            return self.student.full_name
        if self.company:
            return self.company.company_name
        return "Administrateur"


class Student(db.Model):
    __tablename__ = "student"
    id_student = db.Column(db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey("users.id_user", ondelete="CASCADE"), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    education = db.Column(db.String(150))
    bio = db.Column(db.Text)
    cv_path = db.Column(db.String(255))

    user = db.relationship("User", back_populates="student")
    skills = db.relationship("Skill", secondary=student_skill, back_populates="students")
    applications = db.relationship("Application", back_populates="student", cascade="all, delete-orphan")


class Company(db.Model):
    __tablename__ = "company"
    id_company = db.Column(db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey("users.id_user", ondelete="CASCADE"), unique=True, nullable=False)
    company_name = db.Column(db.String(120), nullable=False)
    sector = db.Column(db.String(100))
    address = db.Column(db.String(200))
    description = db.Column(db.Text)
    website = db.Column(db.String(200))

    user = db.relationship("User", back_populates="company")
    internships = db.relationship("Internship", back_populates="company", cascade="all, delete-orphan")


class Internship(db.Model):
    __tablename__ = "internship"
    id_internship = db.Column(db.Integer, primary_key=True)
    id_company = db.Column(db.Integer, db.ForeignKey("company.id_company", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    domain = db.Column(db.String(60), nullable=False)
    region = db.Column(db.String(60), nullable=False)
    internship_type = db.Column(db.String(40), nullable=False)
    duration_months = db.Column(db.Integer, nullable=False)
    is_published = db.Column(db.Boolean, nullable=False, default=True)  # False = masquée par l'admin
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    company = db.relationship("Company", back_populates="internships")
    skills = db.relationship("Skill", secondary=internship_skill, back_populates="internships")
    applications = db.relationship("Application", back_populates="internship", cascade="all, delete-orphan")


class Application(db.Model):
    __tablename__ = "application"
    id_application = db.Column(db.Integer, primary_key=True)
    id_student = db.Column(db.Integer, db.ForeignKey("student.id_student", ondelete="CASCADE"), nullable=False)
    id_internship = db.Column(db.Integer, db.ForeignKey("internship.id_internship", ondelete="CASCADE"), nullable=False)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="en_attente")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Un étudiant ne peut postuler qu'une seule fois à la même offre
    __table_args__ = (db.UniqueConstraint("id_student", "id_internship", name="uq_student_internship"),)

    student = db.relationship("Student", back_populates="applications")
    internship = db.relationship("Internship", back_populates="applications")


class Skill(db.Model):
    __tablename__ = "skill"
    id_skill = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

    students = db.relationship("Student", secondary=student_skill, back_populates="skills")
    internships = db.relationship("Internship", secondary=internship_skill, back_populates="skills")


class Notification(db.Model):
    """Complément : notification envoyée à l'étudiant quand le statut change."""
    __tablename__ = "notification"
    id_notification = db.Column(db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey("users.id_user", ondelete="CASCADE"), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    user = db.relationship("User", back_populates="notifications")
