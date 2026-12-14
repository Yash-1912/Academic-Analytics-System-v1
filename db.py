from email.mime.text import MIMEText
import smtplib

import os
import mysql.connector
from mysql.connector import pooling
import pandas as pd
from dotenv import load_dotenv
load_dotenv()

# ── Config: reads .env / environment first, then Streamlit Cloud secrets ──
def _cfg(key, default=None):
    value = os.getenv(key)
    if value:
        return value
    try:
        import streamlit as st
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return default

def _db_config():
    """Connection settings. DB_PORT / DB_SSL_CA / DB_SSL are optional (needed by most cloud MySQL hosts)."""
    cfg = dict(
        host=_cfg("DB_HOST"),
        port=int(_cfg("DB_PORT", "3306")),
        user=_cfg("DB_USER"),
        password=_cfg("DB_PASSWORD"),
        database=_cfg("DB_NAME"),
        autocommit=True,
        connect_timeout=10,
        use_pure=True,
    )
    ssl_ca = _cfg("DB_SSL_CA")
    if ssl_ca:
        cfg["ssl_ca"] = ssl_ca
    elif str(_cfg("DB_SSL", "")).lower() in ("1", "true", "yes"):
        cfg["ssl_disabled"] = False
        cfg["ssl_verify_cert"] = False
    return cfg

# ── Time: servers (Streamlit Cloud etc.) run in UTC, the college runs in IST ──
import datetime as _dt_mod
def now_ist():
    """Current local time for the college (default Asia/Kolkata, override with APP_TIMEZONE)."""
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo(_cfg("APP_TIMEZONE", "Asia/Kolkata"))
        return _dt_mod.datetime.now(tz).replace(tzinfo=None)
    except Exception:
        return _dt_mod.datetime.now()

# ── Connection Pool for faster DB access ──
_pool = None

def get_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="academic_pool",
            pool_size=5,
            **_db_config()
        )
    return _pool

def get_connection():
    try:
        return get_pool().get_connection()
    except Exception:
        return mysql.connector.connect(**_db_config())

def table_has_data(table_name):
    """Return True if the table already has at least one row."""
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    cursor.close(); conn.close()
    return count > 0

def get_table_count(table_name):
    """Return how many rows are in a table."""
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    cursor.close(); conn.close()
    return count

def clear_table(table_name):
    """Delete all rows from a table (used before Replace upload)."""
    conn = get_connection(); cursor = conn.cursor()
    try:
        # attendance / marks / subjects reference these tables, so FK checks are paused for this delete
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute(f"DELETE FROM {table_name}")
        conn.commit()
    finally:
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        cursor.close(); conn.close()


# security fns
import hashlib
import re
_login_attempts = {}

def hash_password(password):
    """Hash a password using SHA-256. Used when storing new passwords."""
    return hashlib.sha256(str(password).encode()).hexdigest()

def _hash_if_plain(value):
    """Hash a password unless it is already a SHA-256 hex digest."""
    value = str(value)
    if len(value) == 64 and all(c in "0123456789abcdef" for c in value.lower()):
        return value
    return hash_password(value)

def verify_password(plain_password, stored_password):
    """Check a plain password against stored value.
    Supports both plain-text passwords (existing data) and SHA-256 hashed ones.
    """
    if stored_password is None:
        return False
    stored_password = str(stored_password)
    # If stored password looks like a SHA-256 hash (64 hex chars), compare hash
    if len(stored_password) == 64 and all(c in "0123456789abcdef" for c in stored_password.lower()):
        return hash_password(plain_password) == stored_password
    # Otherwise compare plain text (backward compatibility with existing data)
    return plain_password == stored_password

def sanitize_input(value):
    """Remove dangerous characters from user input to prevent SQL injection.
    Note: parameterized queries already protect against SQL injection,
    but this adds an extra layer of defence.
    """
    if not isinstance(value, str):
        return value
    # Remove SQL comment sequences and common injection patterns
    value = re.sub(r"(--|;|/\*|\*/|xp_|EXEC|DROP|ALTER|TRUNCATE)", "", value, flags=re.IGNORECASE)
    return value.strip()

def is_account_locked(role, username):
    """Return (is_locked, seconds_remaining) for a login identity.
    After 5 failed attempts, account is locked for 5 minutes.
    """
    import datetime
    key = f"{role}:{username.lower()}"
    if key not in _login_attempts:
        return False, 0
    record = _login_attempts[key]
    if "locked_until" in record:
        remaining = (record["locked_until"] - datetime.datetime.now()).total_seconds()
        if remaining > 0:
            return True, int(remaining)
        else:
            # Lock has expired — reset
            del _login_attempts[key]
    return False, 0

def record_failed_login(role, username):
    """Record a failed login attempt. Lock after 5 failures for 5 minutes."""
    import datetime
    key = f"{role}:{username.lower()}"
    if key not in _login_attempts:
        _login_attempts[key] = {"count": 0}
    _login_attempts[key]["count"] += 1

    if _login_attempts[key]["count"] >= 5:
        _login_attempts[key]["locked_until"] = (
            datetime.datetime.now() + datetime.timedelta(minutes=5)
        )
    # Also log the failed attempt
    try:
        insert_log(role, f"Failed login attempt for username: {username}")
    except Exception:
        pass

def reset_login_attempts(role, username):
    """Clear failed login counter after a successful login."""
    key = f"{role}:{username.lower()}"
    if key in _login_attempts:
        del _login_attempts[key]

# ---------------- ADMIN LOGIN ----------------
def check_admin_login(username, password):
    """Verify admin credentials. Returns True if valid."""
    username = sanitize_input(str(username))
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute("SELECT password FROM admin WHERE username=%s", (username,))
    result = cursor.fetchone()
    cursor.close(); conn.close()
    if result is None:
        return False
    return verify_password(password, result[0])

# ---------------- FACULTY LOGIN ----------------
def check_faculty_login(username, password):
    """Verify faculty credentials. Returns True if valid."""
    username = sanitize_input(str(username))
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM faculty WHERE username=%s", (username,))
    result = cursor.fetchone()
    cursor.close(); conn.close()
    if result is None:
        return False
    return verify_password(password, result[0])

# gets faculty with subjects that they only teaches
def get_all_faculty_subjects():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        f.faculty_id,
        f.faculty_name,
        f.department AS primary_department,
        s.subject_id,
        s.subject_name,
        s.department AS subject_department,
        s.semester,
        s.credits
    FROM faculty f
    JOIN subjects s ON f.faculty_id = s.faculty_id
    ORDER BY f.faculty_name, s.semester
    """

    cursor.execute(query)
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)

def is_super_faculty(username):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT is_super FROM faculty WHERE username=%s",
        (username,)
    )

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result is not None and result[0] == 1


#for superfaculty
def get_all_subjects():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT subject_id, subject_name, department, semester FROM subjects ORDER BY department, semester")

    data = cursor.fetchall()

    cursor.close()
    conn.close()

    return pd.DataFrame(data)

def get_all_attendance_summary():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        s.department,
        COUNT(DISTINCT a.student_id) AS total_students,
        ROUND(AVG(a.attendance_percentage), 2) AS avg_attendance,
        SUM(CASE WHEN a.attendance_percentage < 75 THEN 1 ELSE 0 END) AS defaulters
    FROM attendance a
    JOIN students s ON a.student_id = s.student_id
    GROUP BY s.department
    ORDER BY s.department
    """

    cursor.execute(query)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)

def get_semester_wise_attendance():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        a.semester,
        COUNT(DISTINCT a.student_id) AS total_students,
        ROUND(AVG(a.attendance_percentage), 2) AS avg_attendance,
        SUM(CASE WHEN a.attendance_percentage < 75 THEN 1 ELSE 0 END) AS defaulters
    FROM attendance a
    GROUP BY a.semester
    ORDER BY a.semester
    """

    cursor.execute(query)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- GET SUBJECT WISE ATTENDANCE ----------------
def get_subject_wise_attendance():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        sub.subject_name,
        sub.department,
        sub.semester,
        COUNT(DISTINCT a.student_id) AS total_students,
        ROUND(AVG(a.attendance_percentage), 2) AS avg_attendance
    FROM attendance a
    JOIN subjects sub ON a.subject_id = sub.subject_id
    GROUP BY sub.subject_id, sub.subject_name, sub.department, sub.semester
    ORDER BY sub.department, sub.semester
    """

    cursor.execute(query)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- GET ALL DEFAULTERS DETAILED ----------------
def get_all_defaulters_detailed():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT DISTINCT
        s.enrollment_number,
        CONCAT(s.first_name,' ',s.last_name) AS student_name,
        s.department,
        s.semester,
        s.section,
        ROUND(AVG(a.attendance_percentage), 2) AS avg_attendance
    FROM attendance a
    JOIN students s ON a.student_id = s.student_id
    WHERE a.attendance_percentage < 75
    GROUP BY s.student_id, s.enrollment_number, s.first_name, s.last_name,
             s.department, s.semester, s.section
    ORDER BY avg_attendance ASC
    """

    cursor.execute(query)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- INSERT BULK ATTENDANCE (super faculty) ----------------
def insert_bulk_attendance_csv(df, username):

    # 🔒 SECURITY CHECK
    if not is_super_faculty(username):
        raise Exception("Unauthorized: Only Super Faculty can upload bulk attendance")

    conn = get_connection()
    cursor = conn.cursor()

    # Normalize column names
    df.columns = [str(c).strip().lower() for c in df.columns]

    for _, row in df.iterrows():
        try:
            attendance_id      = row['attendance_id']
            student_id         = str(row['student_id']).strip()
            subject_id         = str(row['subject_id']).strip()
            total_classes      = int(row['total_classes'])
            attended_classes   = int(row['attended_classes'])
            attendance_pct     = round(float(row['attendance_percentage']), 2)
            semester           = int(row['semester'])
            academic_year      = str(row['academic_year'])

            cursor.execute("""
                INSERT INTO attendance
                (attendance_id, student_id, subject_id, total_classes,
                 attended_classes, attendance_percentage, semester, academic_year)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    total_classes = VALUES(total_classes),
                    attended_classes = VALUES(attended_classes),
                    attendance_percentage = VALUES(attendance_percentage),
                    semester = VALUES(semester),
                    academic_year = VALUES(academic_year)
            """, (
                attendance_id, student_id, subject_id,
                total_classes, attended_classes,
                attendance_pct, semester, academic_year
            ))

        except Exception as e:
            print("Error inserting row:", e)

    conn.commit()
    cursor.close()
    conn.close()


# ---------------- GET FACULTY ID ----------------
def get_faculty_id(username):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT faculty_id
    FROM faculty
    WHERE username = %s
    """

    cursor.execute(query, (username,))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result:
        return result[0]

    return None


# ---------------- ADD FACULTY (MANUAL) ----------------
def add_faculty(name, email, phone, dept, designation, joining_date, username, password):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO faculty
    (faculty_name, email, phone_number, department,
     designation, username, password_hash, joining_date, status)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    cursor.execute(query, (
        name,
        email,
        phone,
        dept,
        designation,
        username,
        hash_password(password),
        joining_date.strftime("%Y-%m-%d"),
        "Active"
    ))

    conn.commit()
    cursor.close()
    conn.close()


# ---------------- ADD FACULTY (CSV) ----------------
import pandas as pd

def insert_faculty_data(df):

    conn = get_connection()
    cursor = conn.cursor()

    # Fix joining date format (CSV dates are DD-MM-YYYY)
    df['joining_date'] = pd.to_datetime(
        df['joining_date'],
        format='mixed',
        dayfirst=True,
        errors='coerce'
    ).dt.strftime('%Y-%m-%d')

    query = """
    INSERT INTO faculty
    (faculty_name, email, phone_number, department,
     designation, username, password_hash, joining_date, status)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    for _, row in df.iterrows():
        cursor.execute(query, (
            row['faculty_name'],
            row['email'],
            row['phone_number'],
            row['department'],
            row['designation'],
            row['username'],
            _hash_if_plain(row['password_hash']),
            row['joining_date'],
            row['status']
        ))

    # HOD accounts get Super Faculty access (the schema's one-off UPDATE only works on an already-filled table)
    cursor.execute("UPDATE faculty SET is_super = 1 WHERE UPPER(designation) = 'HOD'")

    conn.commit()
    cursor.close()
    conn.close()


# ---------------- ADD STUDENTS (CSV) ----------------
def insert_students_data(df):

    conn = get_connection()
    cursor = conn.cursor()

   
    df['date_of_birth'] = pd.to_datetime(
        df['date_of_birth'],
        format='mixed',
        dayfirst=True,
        errors='coerce'
    ).dt.strftime('%Y-%m-%d')
   
    # convert NaN to None
    df = df.where(pd.notnull(df), None)

    query = """
    INSERT INTO students (
        student_id, enrollment_number, first_name, last_name,
        gender, date_of_birth, phone_number, email,
        department, program, semester, section,
        admission_year, status, blood_group, birth_place,
        religion, caste, nationality, region,
        domicile_state, aadhaar_number, hostel_status,
        family_annual_income, father_name, father_phone,
        father_occupation, mother_name, mother_phone, mother_occupation
    )
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    for _, row in df.iterrows():
        cursor.execute(query, (
            row['student_id'],
            row['enrollment_number'],
            row['first_name'],
            row['last_name'],
            row['gender'],
            row['date_of_birth'],
            row['phone_number'],
            row['email'],
            row['department'],
            row['program'],
            int(row['semester']),
            row['section'],
            int(row['admission_year']),
            row['status'],
            row['blood_group'],
            row['birth_place'],
            row['religion'],
            row['caste'],
            row['nationality'],
            row['region'],
            row['domicile_state'],
            row['aadhaar_number'],
            row['hostel_status'],
            row['family_annual_income'],
            row['father_name'],
            row['father_phone'],
            row['father_occupation'],
            row['mother_name'],
            row['mother_phone'],
            row['mother_occupation']
        ))

    conn.commit()
    cursor.close()
    conn.close()


# ---------------- VIEW FACULTY ----------------
def get_all_faculty():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM faculty")

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- VIEW STUDENTS ----------------
def get_all_students():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- update STUDENTS ----------------
def update_student_data(df):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE students
    SET
        enrollment_number=%s,
        first_name=%s,
        last_name=%s,
        gender=%s,
        date_of_birth=%s,
        phone_number=%s,
        email=%s,
        department=%s,
        program=%s,
        semester=%s,
        section=%s,
        admission_year=%s,
        status=%s
    WHERE student_id=%s
    """

    for _, row in df.iterrows():

        cursor.execute(query, (
            row["enrollment_number"],
            row["first_name"],
            row["last_name"],
            row["gender"],
            row["date_of_birth"],
            row["phone_number"],
            row["email"],
            row["department"],
            row["program"],
            row["semester"],
            row["section"],
            row["admission_year"],
            row["status"],
            row["student_id"]
        ))

    conn.commit()
    cursor.close()
    conn.close()

# ---------------- INSERT SUBJECTS ----------------
def insert_subjects_data(df):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO subjects
    (subject_id, subject_code, subject_name,
     department, semester, credits, faculty_id)
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    """

    for _, row in df.iterrows():
        cursor.execute(query, (
            row['subject_id'],
            row['subject_code'],
            row['subject_name'],
            row['department'],
            int(row['semester']),
            int(row['credits']),
            int(row['faculty_id'])
        ))

    conn.commit()
    cursor.close()
    conn.close()


# ---------------- INSERT ATTENDANCE ----------------
def insert_attendance_data(df):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO attendance (
        attendance_id,
        student_id,
        subject_id,
        total_classes,
        attended_classes,
        attendance_percentage,
        semester,
        academic_year
    )
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """

    for _, row in df.iterrows():

        total = int(row['total_classes'])
        attended = int(row['attended_classes'])

        percentage = round((attended / total) * 100, 2) if total != 0 else 0

        cursor.execute(query, (
            row['attendance_id'],
            row['student_id'],
            row['subject_id'],
            total,
            attended,
            percentage,
            int(row['semester']),
            row['academic_year']
        ))

    conn.commit()
    cursor.close()
    conn.close()

# ---------------- FACULTY VIEW STUDENT ATTENDANCE ----------------
def get_student_attendance_for_faculty(student_id, faculty_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        sub.subject_name,
        a.total_classes,
        a.attended_classes,
        a.attendance_percentage
    FROM attendance a
    JOIN subjects sub
        ON a.subject_id = sub.subject_id
    WHERE a.student_id = %s
    AND sub.faculty_id = %s
    ORDER BY sub.subject_name
    """

    cursor.execute(query, (student_id, faculty_id))

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- SECTION ATTENDANCE ----------------
def get_section_attendance(section):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        s.enrollment_number,
        CONCAT(s.first_name,' ',s.last_name) AS student_name,
        s.section,
        sub.subject_name,
        a.total_classes,
        a.attended_classes,
        a.attendance_percentage,
        a.semester,
        a.academic_year
    FROM attendance a
    JOIN students s ON a.student_id = s.student_id
    JOIN subjects sub ON a.subject_id = sub.subject_id
    WHERE s.section = %s
    ORDER BY s.enrollment_number
    """

    cursor.execute(query,(section,))

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)

# ---------------- GET FACULTY SEMESTERS ----------------
def get_faculty_semesters(faculty_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT DISTINCT semester
    FROM subjects
    WHERE faculty_id = %s
    ORDER BY semester
    """

    cursor.execute(query, (faculty_id,))

    semesters = [row[0] for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return semesters

# ---------------- GET SECTIONS FOR FACULTY ----------------
# Returns only the sections relevant to this faculty's department in this semester.
# Example: Faculty 1 teaches CSE Sem2 → returns only CSE sections (A, B)
#          not IT sections.
def get_sections_by_semester(semester):
    """Kept for backward compatibility — returns all sections."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT section FROM students WHERE semester=%s ORDER BY section",
        (semester,)
    )
    sections = [row[0] for row in cursor.fetchall()]
    cursor.close(); conn.close()
    return sections

def get_sections_for_faculty(faculty_id, semester):
    """Returns sections only from the department(s) this faculty teaches in this semester.
    This prevents showing IT students to a CSE faculty and vice versa.
    """
    conn = get_connection()
    cursor = conn.cursor()
    # Step 1: Find which department(s) this faculty teaches in this semester
    cursor.execute("""
        SELECT DISTINCT department FROM subjects
        WHERE faculty_id = %s AND semester = %s
    """, (faculty_id, semester))
    departments = [row[0] for row in cursor.fetchall()]

    if not departments:
        cursor.close(); conn.close()
        return []

    # Step 2: Get sections only from those departments
    placeholders = ','.join(['%s'] * len(departments))
    cursor.execute(f"""
        SELECT DISTINCT section FROM students
        WHERE semester = %s AND department IN ({placeholders})
        ORDER BY section
    """, [semester] + departments)
    sections = [row[0] for row in cursor.fetchall()]
    cursor.close(); conn.close()
    return sections

# ---------------- GET STUDENTS BY CLASS FULL ----------------
def get_students_by_class_full(semester, section, department=None):
    """Returns full student details for a given semester+section, optionally filtered by department."""
    conn = get_connection()
    cursor = conn.cursor()
    if department:
        cursor.execute("""SELECT student_id, enrollment_number, CONCAT(first_name,\x27 \x27,last_name) AS student_name, gender, department, program, phone_number, email, status FROM students WHERE semester = %s AND section = %s AND department = %s ORDER BY enrollment_number""", (semester, section, department))
    else:
        cursor.execute("""SELECT student_id, enrollment_number, CONCAT(first_name,\x27 \x27,last_name) AS student_name, gender, department, program, phone_number, email, status FROM students WHERE semester = %s AND section = %s ORDER BY enrollment_number""", (semester, section))
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    cursor.close(); conn.close()
    return pd.DataFrame(rows, columns=columns)

def get_department_for_faculty_subject(faculty_id, semester):
    """Returns list of departments this faculty teaches in for a semester."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT department FROM subjects
        WHERE faculty_id = %s AND semester = %s
    """, (faculty_id, semester))
    depts = [row[0] for row in cursor.fetchall()]
    cursor.close(); conn.close()
    return depts

# ---------------- GET STUDENTS BY CLASS ----------------
def get_students_by_class(semester, section, department=None):
    """Returns students for a semester + section.
    If department is given, only shows students from that department.
    This ensures Faculty 1 (CSE) doesn't see IT students in the same section.
    """
    conn = get_connection()
    cursor = conn.cursor()

    if department:
        cursor.execute("""
            SELECT student_id, enrollment_number,
                   CONCAT(first_name,' ',last_name) AS student_name
            FROM students
            WHERE semester = %s AND section = %s AND department = %s
            ORDER BY enrollment_number
        """, (semester, section, department))
    else:
        cursor.execute("""
            SELECT student_id, enrollment_number,
                   CONCAT(first_name,' ',last_name) AS student_name
            FROM students
            WHERE semester = %s AND section = %s
            ORDER BY enrollment_number
        """, (semester, section))

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    cursor.close(); conn.close()
    return pd.DataFrame(rows, columns=columns)

def get_sessions_per_day(subject_id, semester, section, date):
    """How many timetable slots this subject has for the class on the weekday of `date` (min 1)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM timetable
        WHERE subject_id = %s AND semester = %s AND section = %s AND day = %s
    """, (subject_id, semester, section, date.strftime("%A")))
    n = cursor.fetchone()[0]
    cursor.close()
    conn.close()
    return max(int(n), 1)


def insert_daily_attendance(student_id, subject_id, semester, section, date, status, max_per_day=1):
    """Save one student's attendance for a class.
    Returns True if saved, False if that class/date was already saved (prevents double counting
    when Save is clicked twice). max_per_day = number of timetable slots the subject has that day.
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT COUNT(*) FROM daily_attendance
            WHERE student_id = %s AND subject_id = %s AND date = %s
        """, (student_id, subject_id, date))
        if cursor.fetchone()[0] >= max_per_day:
            return False

        # Insert into daily table
        cursor.execute("""
            INSERT INTO daily_attendance
            (student_id, subject_id, semester, section, date, status)
            VALUES (%s,%s,%s,%s,%s,%s)
        """, (student_id, subject_id, semester, section, date, status))

        # Step 1: bump the counters
        if status == "Present":
            cursor.execute("""
                UPDATE attendance
                SET total_classes = total_classes + 1,
                    attended_classes = attended_classes + 1
                WHERE student_id=%s AND subject_id=%s
            """, (student_id, subject_id))
        else:
            cursor.execute("""
                UPDATE attendance
                SET total_classes = total_classes + 1
                WHERE student_id=%s AND subject_id=%s
            """, (student_id, subject_id))

        # Step 2: recompute the percentage from the updated counters
        # (kept separate: MySQL evaluates SET assignments left-to-right on already-updated values)
        cursor.execute("""
            UPDATE attendance
            SET attendance_percentage = ROUND(attended_classes * 100 / total_classes, 2)
            WHERE student_id=%s AND subject_id=%s AND total_classes > 0
        """, (student_id, subject_id))
        return True
    finally:
        cursor.close()
        conn.close()


# ---------------- DEFAULTER LIST ----------------

def get_defaulters():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT DISTINCT
        s.student_id,
        s.enrollment_number,
        CONCAT(s.first_name,' ',s.last_name) AS student_name
    FROM attendance a
    JOIN students s ON a.student_id = s.student_id
    WHERE a.attendance_percentage < 75
    """

    cursor.execute(query)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- NEW FEATURES ----------------



# Student profile
def get_student_profile(student_id):

    conn=get_connection()
    cursor=conn.cursor()

    query="""
    SELECT
    student_id,
    enrollment_number,
    CONCAT(first_name,' ',last_name) AS student_name,
    department,
    program,
    semester,
    section,
    phone_number,
    email,
    admission_year
    FROM students
    WHERE student_id=%s
    """

    cursor.execute(query,(student_id,))

    rows=cursor.fetchall()
    columns=[col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows,columns=columns)


# Create daily attendance table
def create_daily_attendance_table():

    conn=get_connection()
    cursor=conn.cursor()

    query="""
    CREATE TABLE IF NOT EXISTS daily_attendance(
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    semester INT,
    section VARCHAR(10),
    date DATE,
    status VARCHAR(10)
    )
    """

    cursor.execute(query)

    conn.commit()
    cursor.close()
    conn.close()


# ---------------- STUDENT ATTENDANCE SUMMARY ----------------
def get_student_attendance_summary(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        SUM(total_classes) AS total_classes,
        SUM(attended_classes) AS attended_classes
    FROM attendance
    WHERE student_id=%s
    """

    cursor.execute(query,(student_id,))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result and result[0] is not None:

        total = result[0]
        attended = result[1]

        percentage = round((attended/total)*100,2) if total else 0

        return total, attended, percentage

    return 0,0,0

# ---------------- UPDATE FACULTY DATA ----------------
def update_faculty_data(df):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE faculty
    SET
        faculty_name=%s,
        email=%s,
        phone_number=%s,
        department=%s,
        designation=%s,
        username=%s,
        password_hash=%s,
        joining_date=%s,
        status=%s
    WHERE faculty_id=%s
    """

    for _, row in df.iterrows():

        cursor.execute(query, (
            row["faculty_name"],
            row["email"],
            row["phone_number"],
            row["department"],
            row["designation"],
            row["username"],
            row["password_hash"],
            row["joining_date"],
            row["status"],
            row["faculty_id"]
        ))

    conn.commit()

    cursor.close()
    conn.close()

def check_student_login(enrollment, dob):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT student_id
    FROM students
    WHERE enrollment_number=%s
    AND DATE_FORMAT(date_of_birth,'%d%m%Y')=%s
    """

    cursor.execute(query, (enrollment, dob))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result

def get_student_details(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
        student_id,
        enrollment_number,
        CONCAT(first_name,' ',last_name) AS student_name,
        department,
        program,
        semester,
        section,    
        phone_number,
        email,
        status,blood_group,nationality,region,
        domicile_state,father_name,mother_name
    FROM students
    WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))
    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


# ---------------- STUDENT SUBJECT ATTENDANCE ----------------

def get_student_subject_attendance(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT
    sub.subject_name,
    a.total_classes,
    a.attended_classes,
    a.attendance_percentage
    FROM attendance a
    JOIN subjects sub
    ON a.subject_id = sub.subject_id
    WHERE a.student_id=%s
    """

    cursor.execute(query,(student_id,))

    rows = cursor.fetchall()
    columns=[col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows,columns=columns)

# ---------------- SEARCH STUDENTS ----------------
def search_students(name=None, enrollment=None, semester=None, section=None):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT student_id,
           enrollment_number,
           CONCAT(first_name,' ',last_name) AS student_name,
           department,
           semester,
           section
    FROM students
    WHERE 1=1
    """

    params = []

    if name:
        query += " AND CONCAT(first_name,' ',last_name) LIKE %s"
        params.append(f"%{name}%")

    if enrollment:
        query += " AND enrollment_number = %s"
        params.append(enrollment)

    if semester:
        query += " AND semester = %s"
        params.append(semester)

    if section:
        query += " AND section = %s"
        params.append(section)

    cursor.execute(query, tuple(params))

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)

def get_faculty_workload():

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT f.faculty_name, COUNT(s.subject_id) AS subjects
    FROM faculty f
    LEFT JOIN subjects s
    ON f.faculty_id = s.faculty_id
    GROUP BY f.faculty_name
    """

    cursor.execute(query)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


def get_system_logs():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM system_logs ORDER BY log_time DESC LIMIT 10")

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    cursor.close()
    conn.close()

    return pd.DataFrame(rows, columns=columns)


def update_faculty_status(faculty_id, status):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE faculty
    SET status = %s
    WHERE faculty_id = %s
    """

    cursor.execute(query, (status, faculty_id))

    conn.commit()

    cursor.close()
    conn.close()



def update_student_status(student_id, status):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE students
    SET status = %s
    WHERE student_id = %s
    """

    cursor.execute(query, (status, student_id))

    conn.commit()

    cursor.close()
    conn.close()


def update_student_contact(student_id, phone, email):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE students
    SET phone_number=%s, email=%s
    WHERE student_id=%s
    """

    cursor.execute(query,(phone,email,student_id))

    conn.commit()
    cursor.close()
    conn.close()

def get_student_marks(student_id, semester):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT 
        s.subject_name,
        m.assignments,
        m.viva,
        m.internal_1,
        m.internal_2,
        m.final_exam,
        m.total_marks,
        m.grade,
        m.result_status
    FROM marks m
    JOIN subjects s ON m.subject_id = s.subject_id
    WHERE m.student_id = %s
    AND m.semester = %s
    """

    cursor.execute(query, (str(student_id), int(semester)))
    data = cursor.fetchall()

    cursor.close()
    conn.close()

    import pandas as pd
    return pd.DataFrame(data)


def insert_log(user_role, action):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO system_logs (user_role, action) VALUES (%s, %s)",
            (user_role, action)
        )
        cursor.close()
        conn.close()
    except Exception:
        pass  # Non-critical — don't block main operation if logging fails


def get_recent_logs():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT user_role, action, log_time
    FROM system_logs
    ORDER BY log_time DESC
    LIMIT 5
    """

    cursor.execute(query)
    logs = cursor.fetchall()

    cursor.close()
    conn.close()

    return logs


def get_faculty_subjects(faculty_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT subject_id, subject_name
    FROM subjects
    WHERE faculty_id = %s
    """

    cursor.execute(query, (faculty_id,))
    data = cursor.fetchall()

    df = pd.DataFrame(data)

    cursor.close()
    conn.close()

    return df


def get_students_by_subject(subject_id, semester):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT student_id,
           enrollment_number,
           CONCAT(first_name,' ',last_name) AS student_name
    FROM students
    WHERE semester = %s
    """

    cursor.execute(query, (semester,))
    data = cursor.fetchall()

    df = pd.DataFrame(data)

    cursor.close()
    conn.close()

    return df

def get_subject_semester(subject_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT semester
    FROM subjects
    WHERE subject_id = %s
    """

    cursor.execute(query, (subject_id,))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result:
        return result[0]

    return None



def update_student_contact(student_id, phone, email):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE students
    SET phone_number=%s, email=%s
    WHERE student_id=%s
    """

    cursor.execute(query,(phone,email,student_id))

    conn.commit()
    cursor.close()
    conn.close()

def insert_student_marks_bulk(df, subject_id, semester):

    conn = get_connection()
    cursor = conn.cursor()

    for _, row in df.iterrows():

        student_id = row["student_id"]

        # convert marks safely (AB / blank cells count as 0)
        def _mark(v):
            s = str(v).strip().upper()
            if s in ("AB", "", "NAN", "NONE"):
                return 0
            return int(float(s))

        assignments = _mark(row["assignments"])
        viva = _mark(row["viva"])
        internal1 = _mark(row["internal_1"])
        internal2 = _mark(row["internal_2"])
        final_exam = _mark(row["final_exam"])

        total_marks = assignments + viva + internal1 + internal2 + final_exam

        max_marks = 210
        percentage = (total_marks / max_marks) * 100

        if percentage >= 90:
            grade = "O"
            grade_point = 10
        elif percentage >= 80:
            grade = "A"
            grade_point = 9
        elif percentage >= 70:
            grade = "B"
            grade_point = 8
        elif percentage >= 60:
            grade = "C"
            grade_point = 7
        elif percentage >= 50:
            grade = "D"
            grade_point = 6
        elif percentage >= 40:
            grade = "E"
            grade_point = 5
        else:
            grade = "F"
            grade_point = 0
        result_status = "Pass" if percentage >= 40 else "Fail"   # same 40% cut-off as grade F

        query = """
        INSERT INTO marks
        (student_id, subject_id, assignments, viva,
        internal_1, internal_2, final_exam,
        total_marks, grade, result_status, semester, grade_point)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)

        ON DUPLICATE KEY UPDATE
        assignments=VALUES(assignments),
        viva=VALUES(viva),
        internal_1=VALUES(internal_1),
        internal_2=VALUES(internal_2),
        final_exam=VALUES(final_exam),
        total_marks=VALUES(total_marks),
        grade=VALUES(grade),
        result_status=VALUES(result_status),
        semester=VALUES(semester),
        grade_point=VALUES(grade_point)
        """

        cursor.execute(query, (
            student_id,
            subject_id,
            assignments,
            viva,
            internal1,
            internal2,
            final_exam,
            total_marks,
            grade,
            result_status,
            semester,
            grade_point
        ))

    conn.commit()
    cursor.close()
    conn.close()


def get_student_sgpa(student_id, semester):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT 
    ROUND(SUM(m.grade_point * s.credits) / SUM(s.credits),2) AS sgpa
    FROM marks m
    JOIN subjects s ON m.subject_id = s.subject_id
    WHERE m.student_id = %s AND m.semester = %s;
        """

    cursor.execute(query, (student_id, semester))

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result and result[0] is not None:
        return result[0]

    return 0

def get_student_current_semester(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT semester
    FROM students
    WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result:
        return result[0]

    return None


from fpdf import FPDF

def get_student_enrollment(student_id):
    """Get enrollment number and extra details for marksheet."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT enrollment_number, department, program, section FROM students WHERE student_id = %s",
        (student_id,)
    )
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    if result:
        return result[0], result[1], result[2], result[3]
    return "N/A", "N/A", "N/A", "N/A"


def generate_marksheet(student_name, student_id, semester, marks, sgpa):
    import datetime

    # Fetch extra student info
    enrollment, department, program, section = get_student_enrollment(student_id)
    generated_date = datetime.datetime.now().strftime("%d %B %Y")
    academic_year  = datetime.datetime.now().strftime("%Y")

    pdf = FPDF()
    pdf.add_page()
    pdf.set_margins(15, 15, 15)
    page_w = pdf.w - 30

    # ── Top-right: system name ──
    pdf.set_font("Arial", "B", 9)
    pdf.set_text_color(26, 58, 143)
    pdf.cell(page_w, 6, "Academic Analytics System", ln=True, align="R")
    pdf.set_text_color(0, 0, 0)

    # Top rule
    pdf.set_draw_color(26, 58, 143)
    pdf.set_line_width(0.8)
    pdf.line(15, pdf.get_y(), pdf.w - 15, pdf.get_y())
    pdf.ln(4)

    # ── Main Title ──
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(26, 58, 143)
    pdf.cell(page_w, 10, "STUDENT MARKSHEET", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)

    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(page_w, 6, f"Academic Year: {academic_year}  |  Semester: {semester}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    # Second rule
    pdf.set_draw_color(200, 200, 200)
    pdf.set_line_width(0.3)
    pdf.line(15, pdf.get_y(), pdf.w - 15, pdf.get_y())
    pdf.ln(6)

    # ── Student Info Box ──
    pdf.set_fill_color(240, 244, 248)
    pdf.rect(15, pdf.get_y(), page_w, 38, "F")

    y_start = pdf.get_y() + 4
    col_w   = page_w / 2

    info_left  = [("Student Name", student_name), ("Enrollment No.", enrollment), ("Department", department)]
    info_right = [("Program", program), ("Section", section), ("Generated On", generated_date)]

    for i, ((lbl1, val1), (lbl2, val2)) in enumerate(zip(info_left, info_right)):
        y = y_start + i * 10
        pdf.set_xy(17, y)
        pdf.set_font("Arial", "B", 9)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(35, 6, lbl1 + ":", ln=False)
        pdf.set_font("Arial", "", 9)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(col_w - 37, 6, str(val1), ln=False)
        pdf.set_xy(17 + col_w, y)
        pdf.set_font("Arial", "B", 9)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(35, 6, lbl2 + ":", ln=False)
        pdf.set_font("Arial", "", 9)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(col_w - 37, 6, str(val2), ln=True)

    pdf.ln(14)

    # ── Marks Table ──
    cw = {"subject":48,"assign":18,"viva":15,"int1":18,"int2":18,"final":20,"total":18,"grade":15,"result":20}

    # Header
    pdf.set_fill_color(26, 58, 143)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 9)
    pdf.set_draw_color(26, 58, 143)

    headers = ["Subject","Assign","Viva","Int 1","Int 2","Final","Total","Grade","Result"]
    widths  = [cw["subject"],cw["assign"],cw["viva"],cw["int1"],cw["int2"],cw["final"],cw["total"],cw["grade"],cw["result"]]

    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, border=1, fill=True, align="C")
    pdf.ln()

    # Rows
    pdf.set_draw_color(200, 200, 200)
    for idx, (_, row) in enumerate(marks.iterrows()):
        if idx % 2 == 0:
            pdf.set_fill_color(248, 250, 252)
        else:
            pdf.set_fill_color(255, 255, 255)

        grade = str(row["grade"])
        result_val = str(row.get("result_status", "Pass"))

        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "", 9)
        pdf.cell(cw["subject"], 8, str(row["subject_name"]), border=1, fill=True)

        for val, w in [(row["assignments"],cw["assign"]),(row["viva"],cw["viva"]),
                       (row["internal_1"],cw["int1"]),(row["internal_2"],cw["int2"]),
                       (row["final_exam"],cw["final"]),(row["total_marks"],cw["total"])]:
            pdf.cell(w, 8, str(val), border=1, fill=True, align="C")

        # Grade color
        if grade in ["O","A"]:   pdf.set_text_color(21, 128, 61)
        elif grade in ["B","C"]: pdf.set_text_color(26, 58, 143)
        elif grade in ["D","E"]: pdf.set_text_color(180, 83, 9)
        else:                    pdf.set_text_color(220, 38, 38)
        pdf.set_font("Arial", "B", 9)
        pdf.cell(cw["grade"], 8, grade, border=1, fill=True, align="C")

        # Result color
        if result_val == "Pass": pdf.set_text_color(21, 128, 61)
        else:                    pdf.set_text_color(220, 38, 38)
        pdf.cell(cw["result"], 8, result_val, border=1, fill=True, align="C")

        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "", 9)
        pdf.ln()

    pdf.ln(8)

    # ── SGPA + Performance ──
    pdf.set_draw_color(200, 200, 200)
    pdf.set_line_width(0.3)
    pdf.line(15, pdf.get_y(), pdf.w - 15, pdf.get_y())
    pdf.ln(5)

    sgpa_f = float(sgpa) if sgpa else 0
    if sgpa_f >= 9:   perf, pc = "Outstanding",  (21, 128, 61)
    elif sgpa_f >= 8: perf, pc = "Excellent",     (26, 58, 143)
    elif sgpa_f >= 7: perf, pc = "Very Good",     (26, 58, 143)
    elif sgpa_f >= 6: perf, pc = "Good",          (180, 83, 9)
    elif sgpa_f >= 5: perf, pc = "Average",       (180, 83, 9)
    else:             perf, pc = "Below Average", (220, 38, 38)

    box_h  = 18
    half   = page_w / 2
    y_box  = pdf.get_y()

    # SGPA box (left half)
    pdf.set_fill_color(238, 242, 255)
    pdf.rect(15, y_box, half - 4, box_h, "F")
    pdf.set_xy(17, y_box + 3)
    pdf.set_font("Arial", "", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(28, 6, "SGPA:", ln=False)
    pdf.set_font("Arial", "B", 15)
    pdf.set_text_color(26, 58, 143)
    pdf.cell(40, 6, str(sgpa), ln=False)

    # Performance box (right half) — same y, same height
    pdf.set_xy(15 + half + 4, y_box)
    pdf.set_fill_color(*pc)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(half - 4, box_h, f"Performance:  {perf}", fill=True, align="C")

    pdf.set_text_color(0, 0, 0)
    pdf.set_y(y_box + box_h + 6)

    # ── Grading Legend — simple single line ──
    pdf.set_font("Arial", "", 8)
    pdf.set_text_color(160, 160, 160)
    legend_text = "O: 90-100%  |  A: 80-89%  |  B: 70-79%  |  C: 60-69%  |  D: 50-59%  |  E: 40-49%  |  F: < 40%"
    pdf.cell(page_w, 6, legend_text, ln=True, align="C")
    pdf.ln(6)
    pdf.set_text_color(0, 0, 0)

    # ── Footer ──
    pdf.set_draw_color(200, 200, 200)
    pdf.set_line_width(0.3)
    pdf.line(15, pdf.get_y(), pdf.w - 15, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Arial", "I", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(page_w, 5, "This is a computer generated marksheet. No signature is required.", ln=True, align="C")
    pdf.cell(page_w, 5, f"Generated by Academic Analytics System  |  {generated_date}  |  For official use only", ln=True, align="C")

    # Save with enrollment number as filename
    import tempfile
    file_name = os.path.join(tempfile.gettempdir(), f"marksheet_{enrollment}.pdf")
    pdf.output(file_name)
    return file_name

def get_student_name(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    SELECT 
        CONCAT(first_name, ' ', last_name)
    FROM students
    WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))
    result = cursor.fetchone()

    cursor.close()
    conn.close()

    if result and result[0]:
        return result[0]
    return "Student"



# TIMETABLE FUNCTIONS
def create_timetable_table():
    """Create timetable table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            timetable_id INT AUTO_INCREMENT PRIMARY KEY,
            semester     INT,
            department   VARCHAR(50),
            section      VARCHAR(10),
            day          VARCHAR(10),
            time_slot    VARCHAR(30),
            subject_id   VARCHAR(20),
            subject_name VARCHAR(100),
            type         VARCHAR(20)
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()


def get_faculty_timetable(faculty_id):
    """Full weekly timetable for a faculty — joins timetable → subjects → faculty."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT
            t.timetable_id,
            t.semester,
            t.department,
            t.section,
            t.day,
            t.time_slot,
            t.subject_id,
            t.subject_name,
            t.type
        FROM timetable t
        JOIN subjects s ON t.subject_id = s.subject_id
        WHERE s.faculty_id = %s
        ORDER BY
            FIELD(t.day,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'),
            t.time_slot
    """, (faculty_id,))
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return pd.DataFrame(data)


def get_faculty_today_slots(faculty_id):
    """Only today's timetable slots for a faculty — used in Dashboard banner."""
    today = now_ist().strftime("%A")
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT
            t.timetable_id,
            t.semester,
            t.department,
            t.section,
            t.day,
            t.time_slot,
            t.subject_id,
            t.subject_name,
            t.type
        FROM timetable t
        JOIN subjects s ON t.subject_id = s.subject_id
        WHERE s.faculty_id = %s AND t.day = %s
        ORDER BY t.time_slot
    """, (faculty_id, today))
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return pd.DataFrame(data)


def is_attendance_allowed(faculty_id, subject_id, semester, section):
    """
    Returns (allowed: bool, reason: str, slot_info: dict|None).
    Checks whether the current time falls within the timetable slot
    for this faculty + subject + semester + section + today's day.
    A 15-minute grace buffer is applied before and after each slot.
    """
    import datetime
    GRACE_MINUTES = 15
    now   = now_ist()
    today = now.strftime("%A")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT t.time_slot, t.type, t.day
        FROM timetable t
        JOIN subjects s ON t.subject_id = s.subject_id
        WHERE s.faculty_id = %s
          AND t.subject_id = %s
          AND t.semester   = %s
          AND t.section    = %s
          AND t.day        = %s
    """, (faculty_id, subject_id, semester, section, today))
    slots = cursor.fetchall()
    cursor.close()
    conn.close()

    if not slots:
        return False, f"No timetable slot found for this subject on {today}.", None

    for slot in slots:
        ts = slot["time_slot"].strip()
        try:
            parts     = [p.strip() for p in ts.split("-")]
            start_dt  = datetime.datetime.strptime(
                now.strftime("%Y-%m-%d") + " " + parts[0], "%Y-%m-%d %I:%M %p")
            end_dt    = datetime.datetime.strptime(
                now.strftime("%Y-%m-%d") + " " + parts[1], "%Y-%m-%d %I:%M %p")
            if (start_dt - datetime.timedelta(minutes=GRACE_MINUTES)
                    <= now <=
                    end_dt + datetime.timedelta(minutes=GRACE_MINUTES)):
                return True, "Within scheduled time slot.", slot
        except Exception:
            continue

    slot_times = ", ".join(s["time_slot"] for s in slots)
    return (
        False,
        f"Attendance can only be marked during the scheduled time slot.\n"
        f"Scheduled slot(s) today: {slot_times}\n"
        f"(±{GRACE_MINUTES} min buffer allowed)",
        None
    )


def insert_timetable_bulk(df, semester, department, section):

    conn = get_connection()
    cursor = conn.cursor()

    inserted = 0

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    for _, row in df.iterrows():

        time_slot = str(row.get("Time", "")).strip()

        # Skip break rows
        if "Break" in time_slot or not time_slot:
            continue

        for day in days:

            value = str(row.get(day, "")).strip()

            if not value or value.lower() in ["none", "nan", ""]:
                continue

            try:
                special = ["RECESS", "SELF STUDY", "BREAK", "LUNCH", "FREE"]
                is_special = any(value.upper().startswith(s) for s in special)

                if is_special:
                    subject_id   = value.upper().split()[0]
                    subject_name = value
                    type_        = "FREE"
                else:
                    parts        = value.split(" - ")
                    subject_id   = parts[0].strip()
                    subject_name = ""
                    type_        = "LEC"
                    if len(parts) > 1:
                        rest         = parts[1]
                        subject_name = rest.split(" LEC")[0].split(" LAB")[0].strip()
                        type_        = "LAB" if "LAB" in rest else "LEC"

                cursor.execute("""
                    INSERT INTO timetable
                    (semester, department, section, day, time_slot,
                     subject_id, subject_name, type)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                """, (
                    semester, department, section,
                    day, time_slot,
                    subject_id, subject_name, type_
                ))

                inserted += 1

            except Exception as e:
                print("Row error:", e)

    conn.commit()
    cursor.close()
    conn.close()

    return inserted


def get_all_timetable():
    """Return full timetable table — used by Admin to view all slots."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM timetable
        ORDER BY semester, department, section,
                 FIELD(day,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'),
                 time_slot
    """)
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return pd.DataFrame(data)

def get_student_timetable(student_id):
    """Return the full weekly timetable for a student based on their semester, department, and section."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT semester, department, section
        FROM students
        WHERE student_id = %s
    """, (student_id,))
    row = cursor.fetchone()
    if not row:
        cursor.close()
        conn.close()
        return pd.DataFrame()
    sem  = row["semester"]
    dept = row["department"]
    sec  = row["section"]
    cursor.execute("""
        SELECT
            t.timetable_id,
            t.semester,
            t.department,
            t.section,
            t.day,
            t.time_slot,
            t.subject_id,
            t.subject_name,
            t.type,
            f.faculty_name
        FROM timetable t
        LEFT JOIN subjects s ON t.subject_id = s.subject_id
        LEFT JOIN faculty  f ON s.faculty_id  = f.faculty_id
        WHERE t.semester   = %s
          AND t.department = %s
          AND t.section    = %s
        ORDER BY
            FIELD(t.day,'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'),
            t.time_slot
    """, (sem, dept, sec))
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return pd.DataFrame(data)

# ================================================================
# EMAIL ALERT FUNCTIONS
# ================================================================
 
def send_defaulter_email(to_email, student_name, attendance_pct):
    """Send a warning email to a student below 75% attendance."""
    sender   = _cfg("EMAIL_SENDER")
    password = _cfg("EMAIL_PASSWORD")
 
    if not sender or not password:
        print("Email not configured in .env")
        return False
 
    subject = "⚠️ Low Attendance Warning — Academic Analytics System"
    body = f"""Dear {student_name},
 
This is an automated alert from your college Academic Analytics System.
 
Your current attendance is {attendance_pct}%, which is below the required 75%.
 
Please attend your classes regularly to avoid issues during exams.
 
Regards,
Academic Analytics System
"""
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"]    = sender
        msg["To"]      = to_email
 
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender, password)
            server.sendmail(sender, to_email, msg.as_string())
        print(f"Email sent to {to_email}")
        return True
 
    except Exception as e:
        print(f"EMAIL ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False
 
 
def get_defaulters_with_email():
    """Get all students below 75% attendance with their email addresses."""
    conn   = get_connection()
    cursor = conn.cursor()
 
    query = """
    SELECT DISTINCT
        s.student_id,
        CONCAT(s.first_name, ' ', s.last_name) AS student_name,
        s.email,
        s.enrollment_number,
        ROUND(AVG(a.attendance_percentage), 2) AS avg_attendance
    FROM attendance a
    JOIN students s ON a.student_id = s.student_id
    WHERE a.attendance_percentage < 75
    GROUP BY s.student_id, s.first_name, s.last_name, s.email, s.enrollment_number
    ORDER BY avg_attendance ASC
    """
 
    cursor.execute(query)
    rows    = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    cursor.close()
    conn.close()
 
    return pd.DataFrame(rows, columns=columns)

# ================================================================
# NORMALIZE COLUMNS — fixes CSV column casing issues
# ================================================================
def normalize_columns(df):
    df.columns = [str(col).strip().lower() for col in df.columns]
    return df


# ================================================================
# DASHBOARD FUNCTIONS — for Plotly charts
# ================================================================

def get_faculty_attendance_summary(faculty_id):
    """Avg attendance per subject taught by this faculty + defaulter count."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            s.subject_name,
            ROUND(AVG(a.attendance_percentage), 1)  AS avg_attendance,
            COUNT(DISTINCT a.student_id)             AS total_students,
            SUM(CASE WHEN a.attendance_percentage < 75 THEN 1 ELSE 0 END) AS defaulter_count
        FROM attendance a
        JOIN subjects s ON a.subject_id = s.subject_id
        WHERE s.faculty_id = %s
        GROUP BY s.subject_name
    """, (faculty_id,))
    rows = cursor.fetchall()
    cols = [c[0] for c in cursor.description]
    cursor.close(); conn.close()
    return pd.DataFrame(rows, columns=cols)


def get_faculty_marks_summary(faculty_id):
    """Avg total marks per subject taught by this faculty."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            s.subject_name,
            ROUND(AVG(m.total_marks), 1) AS avg_total_marks
        FROM marks m
        JOIN subjects s ON m.subject_id = s.subject_id
        WHERE s.faculty_id = %s
        GROUP BY s.subject_name
    """, (faculty_id,))
    rows = cursor.fetchall()
    cols = [c[0] for c in cursor.description]
    cursor.close(); conn.close()
    return pd.DataFrame(rows, columns=cols)


def get_dept_marks_summary():
    """Avg marks per department."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT st.department,
               ROUND(AVG(m.total_marks), 1) AS avg_marks
        FROM marks m
        JOIN students st ON m.student_id = st.student_id
        GROUP BY st.department
        ORDER BY avg_marks DESC
    """)
    rows = cursor.fetchall()
    cols = [c[0] for c in cursor.description]
    cursor.close(); conn.close()
    return pd.DataFrame(rows, columns=cols)


def get_overall_result_summary():
    """Pass/Fail counts across all students."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT result_status, COUNT(*) AS count
        FROM marks
        WHERE result_status IS NOT NULL AND result_status != ''
        GROUP BY result_status
    """)
    rows = cursor.fetchall()
    cols = [c[0] for c in cursor.description]
    cursor.close(); conn.close()
    return pd.DataFrame(rows, columns=cols)


# OTP PASSWORD RESET  (Faculty only)
import secrets
import datetime as _dt_otp

# In-memory OTP store: { "faculty_username": {"otp": "123456", "expires": datetime} }
_otp_store = {}


def get_faculty_email(username):
    """Fetch the registered email for a faculty by username."""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM faculty WHERE username = %s", (username,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result[0] if result else None


def generate_and_send_otp(role, username):
    """
    Generate a 6-digit OTP, store it in memory with a 10-minute expiry,
    and email it to the faculty's registered address.
    Returns (success: bool, message: str, masked_email: str)
    """
    email = get_faculty_email(username)
    if not email:
        return False, "No faculty account found with that username.", ""

    otp = str(secrets.randbelow(900000) + 100000)
    _otp_store[username.lower()] = {
        "otp":      otp,
        "expires":  _dt_otp.datetime.now() + _dt_otp.timedelta(minutes=10),
        "attempts": 0
    }

    sender      = _cfg("EMAIL_SENDER")
    email_pass  = _cfg("EMAIL_PASSWORD")

    if not sender or not email_pass:
        return False, "Email not configured in .env — add EMAIL_SENDER and EMAIL_PASSWORD.", ""

    subject = "Password Reset OTP — Academic Analytics System"
    body = f"""Hello,

You requested a password reset for your Academic Analytics System account.

Your One-Time Password (OTP) is:

        {otp}

This OTP is valid for 10 minutes. Do not share it with anyone.

If you did not request this, please ignore this email — your password will remain unchanged.

— Academic Analytics System
"""
    try:
        msg             = MIMEText(body)
        msg["Subject"]  = subject
        msg["From"]     = sender
        msg["To"]       = email

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender, email_pass)
            server.sendmail(sender, email, msg.as_string())

        # Mask email for display: ya***@gmail.com
        parts  = email.split("@")
        masked = parts[0][:2] + "***@" + parts[1]
        return True, "OTP sent successfully.", masked

    except Exception as e:
        return False, f"Failed to send email: {e}", ""


def verify_otp(role, username, otp_entered):
    """
    Validate the OTP entered by the user.
    Returns (valid: bool, message: str).
    Deletes OTP from store after successful verification — one-time use only.
    """
    key    = username.lower()
    record = _otp_store.get(key)

    if not record:
        return False, "No OTP found. Please request a new one."

    if _dt_otp.datetime.now() > record["expires"]:
        del _otp_store[key]
        return False, "OTP has expired. Please request a new one."

    if otp_entered.strip() != record["otp"]:
        record["attempts"] = record.get("attempts", 0) + 1
        if record["attempts"] >= 5:
            del _otp_store[key]
            return False, "Too many incorrect attempts. Please request a new OTP."
        return False, "Incorrect OTP. Please try again."

    del _otp_store[key]   # one-time use — removed after success
    return True, "OTP verified."


def reset_password(role, username, new_password):
    """
    Save the new hashed password to the faculty table.
    Called only after OTP is verified successfully.
    """
    hashed = hash_password(new_password)
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE faculty SET password_hash = %s WHERE username = %s",
        (hashed, username)
    )
    conn.commit()
    cursor.close()
    conn.close()
    insert_log("Faculty", f"Password reset via OTP for username: {username}")