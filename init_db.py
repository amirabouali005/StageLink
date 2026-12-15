"""Crée la base et ajoute des données de démonstration.

Utilisation :  python init_db.py
"""
import os
import sqlite3
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

import database

if os.path.exists(database.DATABASE):
    os.remove(database.DATABASE)          # on repart d'une base propre
database.init_db()

db = sqlite3.connect(database.DATABASE)
db.execute("PRAGMA foreign_keys = ON")


def add_user(email, password, role, name):
    cur = db.execute(
        "INSERT INTO users (email, password_hash, role, name) VALUES (?, ?, ?, ?)",
        (email, generate_password_hash(password), role, name))
    return cur.lastrowid


def add_offer(company_id, title, description, region, type_, months, days_left):
    deadline = (date.today() + timedelta(days=days_left)).isoformat()
    cur = db.execute(
        "INSERT INTO internships (company_id, title, description, region, type, duration_months, deadline)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (company_id, title, description, region, type_, months, deadline))
    return cur.lastrowid


add_user("admin@stagelink.tn", "Admin2026!", "ADMIN", "Administrateur")

sfax = add_user("rh@sfaxdigital.tn", "Demo2026!", "COMPANY", "Sfax Digital")
medtech = add_user("rh@medtech.tn", "Demo2026!", "COMPANY", "MedTech Tunisie")

amine = add_user("amine@demo.tn", "Demo2026!", "STUDENT", "Amine Ben Salah")
sarra = add_user("sarra@demo.tn", "Demo2026!", "STUDENT", "Sarra Trabelsi")

o1 = add_offer(sfax, "Développeur web Flask",
               "Participez au développement d'une application web interne avec Flask et SQLite.",
               "Sfax", "PFA", 2, 30)
add_offer(sfax, "Stage d'été : support informatique",
          "Aidez l'équipe à installer et dépanner les postes de travail.",
          "Sfax", "SUMMER", 1, 45)
o3 = add_offer(medtech, "PFE : analyse de données médicales",
               "Nettoyage et visualisation de données avec Python (pandas).",
               "Tunis", "PFE", 6, 60)
add_offer(medtech, "Stage d'observation en réseaux",
          "Découvrez le métier d'administrateur réseau pendant deux semaines.",
          "Sousse", "OBSERVATION", 1, 3)

db.execute("INSERT INTO applications (student_id, internship_id, cover_letter, status) VALUES (?, ?, ?, ?)",
           (amine, o1, "Bonjour, je suis motivé par ce stage.", "IN_REVIEW"))
db.execute("INSERT INTO applications (student_id, internship_id, cover_letter) VALUES (?, ?, ?)",
           (sarra, o3, "Je souhaite faire mon PFE dans la data."))

db.commit()
db.close()
print("Base créée. Comptes de démo : voir README.md")
