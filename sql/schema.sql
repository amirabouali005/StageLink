-- StageLink : création de la base MySQL (MySQL 8 / MariaDB 10.5+)
-- Utilisation : mysql -u root -p < sql/schema.sql
CREATE DATABASE IF NOT EXISTS stagelink CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE stagelink;

DROP TABLE IF EXISTS notification;
DROP TABLE IF EXISTS application;
DROP TABLE IF EXISTS internship_skill;
DROP TABLE IF EXISTS student_skill;
DROP TABLE IF EXISTS internship;
DROP TABLE IF EXISTS skill;
DROP TABLE IF EXISTS student;
DROP TABLE IF EXISTS company;
DROP TABLE IF EXISTS users;

-- Compte commun à tous les rôles
CREATE TABLE users (
    id_user           INT AUTO_INCREMENT PRIMARY KEY,
    email             VARCHAR(120) NOT NULL UNIQUE,
    password_hash     VARCHAR(255) NOT NULL,
    role              VARCHAR(20)  NOT NULL,
    is_active_account BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at        DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_users_role CHECK (role IN ('etudiant', 'entreprise', 'admin'))
) ENGINE=InnoDB;

-- Profil étudiant (1 utilisateur = 1 profil)
CREATE TABLE student (
    id_student INT AUTO_INCREMENT PRIMARY KEY,
    id_user    INT NOT NULL UNIQUE,
    full_name  VARCHAR(100) NOT NULL,
    phone      VARCHAR(20),
    education  VARCHAR(150),
    bio        TEXT,
    cv_path    VARCHAR(255),
    FOREIGN KEY (id_user) REFERENCES users(id_user) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Profil entreprise
CREATE TABLE company (
    id_company   INT AUTO_INCREMENT PRIMARY KEY,
    id_user      INT NOT NULL UNIQUE,
    company_name VARCHAR(120) NOT NULL,
    sector       VARCHAR(100),
    address      VARCHAR(200),
    description  TEXT,
    website      VARCHAR(200),
    FOREIGN KEY (id_user) REFERENCES users(id_user) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE skill (
    id_skill INT AUTO_INCREMENT PRIMARY KEY,
    name     VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- Company 1,N Internship
CREATE TABLE internship (
    id_internship   INT AUTO_INCREMENT PRIMARY KEY,
    id_company      INT NOT NULL,
    title           VARCHAR(150) NOT NULL,
    description     TEXT NOT NULL,
    domain          VARCHAR(60)  NOT NULL,
    region          VARCHAR(60)  NOT NULL,
    internship_type VARCHAR(40)  NOT NULL,
    duration_months INT NOT NULL,
    is_published    BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_duration CHECK (duration_months BETWEEN 1 AND 12),
    FOREIGN KEY (id_company) REFERENCES company(id_company) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Student N,N Skill
CREATE TABLE student_skill (
    id_student INT NOT NULL,
    id_skill   INT NOT NULL,
    PRIMARY KEY (id_student, id_skill),
    FOREIGN KEY (id_student) REFERENCES student(id_student) ON DELETE CASCADE,
    FOREIGN KEY (id_skill)   REFERENCES skill(id_skill)     ON DELETE CASCADE
) ENGINE=InnoDB;

-- Internship N,N Skill
CREATE TABLE internship_skill (
    id_internship INT NOT NULL,
    id_skill      INT NOT NULL,
    PRIMARY KEY (id_internship, id_skill),
    FOREIGN KEY (id_internship) REFERENCES internship(id_internship) ON DELETE CASCADE,
    FOREIGN KEY (id_skill)      REFERENCES skill(id_skill)           ON DELETE CASCADE
) ENGINE=InnoDB;

-- Student 1,N Application et Internship 1,N Application ; une seule candidature par étudiant et par offre
CREATE TABLE application (
    id_application INT AUTO_INCREMENT PRIMARY KEY,
    id_student     INT NOT NULL,
    id_internship  INT NOT NULL,
    message        TEXT,
    status         VARCHAR(20) NOT NULL DEFAULT 'en_attente',
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_student_internship UNIQUE (id_student, id_internship),
    CONSTRAINT chk_status CHECK (status IN ('en_attente', 'en_examen', 'acceptee', 'refusee')),
    FOREIGN KEY (id_student)    REFERENCES student(id_student)       ON DELETE CASCADE,
    FOREIGN KEY (id_internship) REFERENCES internship(id_internship) ON DELETE CASCADE
) ENGINE=InnoDB;

-- Notifications de changement de statut (fonctionnalité complémentaire)
CREATE TABLE notification (
    id_notification INT AUTO_INCREMENT PRIMARY KEY,
    id_user    INT NOT NULL,
    message    VARCHAR(255) NOT NULL,
    is_read    BOOLEAN NOT NULL DEFAULT FALSE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_user) REFERENCES users(id_user) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE INDEX idx_internship_search ON internship (is_published, domain, region);
CREATE INDEX idx_application_status ON application (status);
