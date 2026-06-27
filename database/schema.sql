CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS companies (
    company_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    role TEXT NOT NULL,
    package REAL,
    eligibility TEXT,
    deadline TEXT
);
CREATE TABLE IF NOT EXISTS applications (

    application_id INTEGER PRIMARY KEY AUTOINCREMENT,

    company_id INTEGER,

    status TEXT NOT NULL,

    applied_date TEXT,

    FOREIGN KEY(company_id)
    REFERENCES companies(company_id)

);
CREATE TABLE IF NOT EXISTS resumes (

    resume_id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER,

    file_name TEXT NOT NULL,

    is_active INTEGER DEFAULT 0,

    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id)
    REFERENCES users(user_id)

);
CREATE TABLE IF NOT EXISTS preparation (

    prep_id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER,

    dsa_progress INTEGER DEFAULT 0,

    aptitude_progress INTEGER DEFAULT 0,

    mock_interviews INTEGER DEFAULT 0,

    projects_completed INTEGER DEFAULT 0,

    FOREIGN KEY(user_id)
    REFERENCES users(user_id)

);
CREATE TABLE IF NOT EXISTS notes (

    note_id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER,

    title TEXT NOT NULL,

    content TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id)
    REFERENCES users(user_id)

);
CREATE TABLE IF NOT EXISTS interviews (
    interview_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    round_type TEXT NOT NULL,
    interview_date DATE NOT NULL,
    interview_time TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS offers (
    offer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT,
    package REAL,
    joining_date DATE,
    status TEXT
);
CREATE TABLE IF NOT EXISTS profile (
    profile_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    full_name TEXT,
    roll_number TEXT,
    department TEXT,
    year INTEGER,
    cgpa REAL,
    skills TEXT,
    phone TEXT,
    email TEXT,
    github TEXT,
    linkedin TEXT
);