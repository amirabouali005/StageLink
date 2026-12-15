"""Base de données : connexion SQLite + création des tables.

SQLite = un simple fichier (stagelink.db). Aucun serveur à installer.
"""
import sqlite3
from flask import g

DATABASE = "stagelink.db"

# 3 tables seulement :
#   users        -> tous les comptes (étudiant, entreprise, admin)
#   internships  -> les offres de stage (publiées par une entreprise)
#   applications -> les candidatures (un étudiant postule à une offre)
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('STUDENT', 'COMPANY', 'ADMIN')),
    name          TEXT NOT NULL,             -- nom de l'étudiant ou de l'entreprise
    is_active     INTEGER NOT NULL DEFAULT 1,
    created_at    TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS internships (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title           TEXT NOT NULL,
    description     TEXT NOT NULL,
    region          TEXT NOT NULL,
    type            TEXT NOT NULL,           -- PFA, PFE, SUMMER, OBSERVATION
    duration_months INTEGER NOT NULL CHECK (duration_months > 0),
    deadline        TEXT,                    -- date limite 'AAAA-MM-JJ' (peut être vide)
    is_published    INTEGER NOT NULL DEFAULT 1,
    created_at      TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS applications (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    internship_id INTEGER NOT NULL REFERENCES internships(id) ON DELETE CASCADE,
    cover_letter  TEXT,
    status        TEXT NOT NULL DEFAULT 'PENDING',   -- PENDING, IN_REVIEW, ACCEPTED, REJECTED
    created_at    TEXT NOT NULL DEFAULT (date('now')),
    UNIQUE (student_id, internship_id)               -- on ne postule qu'une fois par offre
);
"""


def get_db():
    """Ouvre la connexion (une seule par requête) et la réutilise."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row            # permet d'écrire row["title"]
        g.db.execute("PRAGMA foreign_keys = ON")  # active les suppressions en cascade
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(path=DATABASE):
    """Crée les tables si elles n'existent pas."""
    connection = sqlite3.connect(path)
    connection.executescript(SCHEMA)
    connection.commit()
    connection.close()
