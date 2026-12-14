-- Safe to run on a fresh database. On a hosted database that already gives you a
-- database name, delete the first two lines and keep DB_NAME in sync with that name.

CREATE DATABASE IF NOT EXISTS academic_analytics;
USE academic_analytics;

CREATE TABLE IF NOT EXISTS admin (
    admin_id INT PRIMARY KEY AUTO_INCREMENT,
    admin_name VARCHAR(100),
    email VARCHAR(100),
    username VARCHAR(50) UNIQUE,
    password VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS faculty (
    faculty_id INT PRIMARY KEY AUTO_INCREMENT,
    faculty_name VARCHAR(100),
    email VARCHAR(100),
    phone_number VARCHAR(15),
    department VARCHAR(100),
    designation VARCHAR(100),
    username VARCHAR(50) UNIQUE,
    password_hash VARCHAR(255),
    joining_date DATE,
    status VARCHAR(20),
    is_super TINYINT(1) DEFAULT 0          -- 1 = Super Faculty (HOD). Faculty CSV rows with designation HOD get this automatically.
);

CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(20) PRIMARY KEY,
    enrollment_number VARCHAR(20) UNIQUE,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    gender VARCHAR(10),
    date_of_birth DATE,
    phone_number VARCHAR(15),
    email VARCHAR(100),
    department VARCHAR(100),
    program VARCHAR(100),
    semester INT,
    section VARCHAR(10),
    admission_year INT,
    status VARCHAR(20),
    blood_group VARCHAR(5),
    birth_place VARCHAR(100),
    religion VARCHAR(50),
    caste VARCHAR(50),
    nationality VARCHAR(50),
    region VARCHAR(50),
    domicile_state VARCHAR(50),
    aadhaar_number VARCHAR(20),
    hostel_status VARCHAR(20),
    family_annual_income DECIMAL(12,2),
    father_name VARCHAR(100),
    father_phone VARCHAR(15),
    father_occupation VARCHAR(100),
    mother_name VARCHAR(100),
    mother_phone VARCHAR(15),
    mother_occupation VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS subjects (
    subject_id VARCHAR(20) PRIMARY KEY,
    subject_code VARCHAR(20),
    subject_name VARCHAR(100),
    department VARCHAR(100),
    semester INT,
    credits INT,
    faculty_id INT,
    FOREIGN KEY (faculty_id) REFERENCES faculty(faculty_id)
);

CREATE TABLE IF NOT EXISTS attendance (
    attendance_id VARCHAR(20) PRIMARY KEY,
    student_id VARCHAR(20),
    subject_id VARCHAR(20),
    total_classes INT,
    attended_classes INT,
    attendance_percentage FLOAT,
    semester INT,
    academic_year VARCHAR(20),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
);

CREATE TABLE IF NOT EXISTS marks (
    marks_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50) NOT NULL,
    subject_id VARCHAR(50) NOT NULL,
    assignments INT,
    viva INT,
    internal_1 INT,
    internal_2 INT,
    final_exam INT,
    total_marks INT,
    grade VARCHAR(5),
    result_status VARCHAR(10),
    semester INT,
    grade_point INT,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id),
    UNIQUE(student_id, subject_id)
);

CREATE TABLE IF NOT EXISTS daily_attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20),                -- was INT; students.student_id is VARCHAR(20)
    subject_id VARCHAR(20),
    semester INT,
    section VARCHAR(10),
    date DATE,
    status VARCHAR(10),
    INDEX idx_daily_lookup (student_id, subject_id, date)
);

CREATE TABLE IF NOT EXISTS timetable (
    timetable_id INT AUTO_INCREMENT PRIMARY KEY,
    semester INT,
    department VARCHAR(50),
    section VARCHAR(10),
    day VARCHAR(10),
    time_slot VARCHAR(30),
    subject_id VARCHAR(20),
    subject_name VARCHAR(100),
    type VARCHAR(20)  -- LEC / LAB / FREE
);

CREATE TABLE IF NOT EXISTS system_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    user_role VARCHAR(50),
    action VARCHAR(200),
    log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- No admin account is created by this script, so no default login exists.
-- Create your own admin after the tables are ready (command is in README.md).