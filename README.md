# Academic Analytics System

A college management web app for admins, faculty and students, built with Python, Streamlit and MySQL. It keeps attendance, marks, timetables and student records in one place, and every role gets a dashboard that shows the important numbers as soon as they log in.

## The problem I wanted to fix

Updating data from the admin side is slow. Students, faculty, subjects, attendance and marks usually get entered a few records at a time, and every new semester it starts again. On top of that, the people who need the information (a faculty member checking who is short on attendance, a student checking their marks) have to dig through tables to find it.

This project goes after both problems:

- **Bulk upload instead of manual entry.** The admin uploads a CSV for faculty, students, subjects and timetables, and faculty upload attendance and marks the same way. What used to be a lot of typing is now a few uploads.
- **Dashboards instead of raw tables.** Admin, faculty and student each get a dashboard with charts, so they can see where things stand at a glance without opening any other page.

## Why it is easy to use

- **Students log in with their enrollment number and date of birth (DDMMYYYY).** There is no password to remember or reset.
- **Each role sees only what it needs.** A student sees their own attendance and marks, a faculty member sees their own subjects, and the HOD sees the whole department.
- **Charts that point at problems.** Every attendance chart has a dashed line at 75%, so a subject or student that is at risk is obvious.
- **Marksheets come with one click.** SGPA is calculated automatically and the student can download a PDF marksheet.
- **Attendance can only be marked during the class.** The timetable decides when a faculty member can mark a subject (the slot plus 15 minutes either side), so records match the real schedule.
- **Warning emails for low attendance.** The admin can email students below 75% from inside the app.
- **Faculty can reset their own password** with a one-time code sent to their email.
- **Dummy data is built in.** The login page has a demo student account and a download button for a full set of sample CSVs, so anyone can try the project without preparing data.

## What each role gets

**Admin**
- Bulk upload of faculty, students, subjects and timetables
- Student search and full profile view
- Dashboard: active vs inactive students, students per department, students per semester
- Low attendance emails and a log of every action in the system

**Faculty**
- Normal faculty: mark daily attendance, upload marks, see charts for their own subjects, view their timetable
- Super faculty (HOD): department-wide dashboard, defaulter lists, bulk attendance upload
- Dashboard: attendance per subject against the 75% line, good standing vs defaulters, average marks per subject

**Student**
- Dashboard: subject-wise and overall attendance, marks per subject, marks breakdown (assignments, viva, internals, final), pass/fail, grade distribution
- SGPA, marksheet PDF and weekly timetable

All charts are made with Plotly, so you can hover and zoom.

## Tech stack

- Streamlit for the interface
- Python 3 and pandas
- MySQL, accessed with mysql-connector-python (connection pool)
- Plotly for charts
- fpdf2 for the marksheet PDF
- smtplib for emails, python-dotenv for configuration

## Security

- Passwords are stored as SHA-256 hashes (old plain-text rows still work)
- 5 failed logins lock the account for 5 minutes, per role and username
- Sessions expire after 30 minutes of inactivity
- All queries are parameterised, and login inputs are sanitised as well
- OTPs are kept in memory, expire after 10 minutes, allow 5 attempts and work only once
- Every important action is written to the `system_logs` table
- Secrets come from `.env` locally or from Streamlit secrets when hosted, never from the source code

## Running it locally

1. Clone the repo and install the requirements:
   ```bash
   git clone https://github.com/Yash-1912/Academic-Analytics-System-v1.git
   cd Academic-Analytics-System-v1-v2
   pip install -r requirements.txt
   ```

2. Create the database:
   ```bash
   mysql -u root -p < Academic_Analytics_System.sql
   ```
   The script does not create any admin account, so there is no default login. Create your own (see "Creating the admin account" below) before you start the app.

3. Copy `.env.example` to `.env` and fill it in:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=academic_analytics

   EMAIL_SENDER=your_email@gmail.com
   EMAIL_PASSWORD=your_gmail_app_password
   ```
   For Gmail you need an App Password, not your normal password (Google Account > Security > 2-Step Verification > App passwords). If your hosted MySQL needs TLS, also set `DB_SSL_CA` or `DB_SSL=true`. `APP_TIMEZONE` defaults to `Asia/Kolkata`.

4. Start the app:
   ```bash
   streamlit run app.py
   ```
   It opens at http://localhost:8501.

## Admin access

The admin account is not shared publicly, because admin can upload, replace and delete data for the whole system. If you are a recruiter or reviewer and would like to see the admin side, ask me and I will arrange a temporary demo login. Screenshots of the admin dashboard and uploads are on my portfolio.

### Creating the admin account

The database script creates tables only, so nobody gets a default admin login. After running it, create your own admin once, with a username and a strong password that only you know:

```sql
INSERT INTO admin (admin_name, email, username, password, status)
VALUES ('Your Name', 'you@example.com', 'choose-a-username', SHA2('choose-a-strong-password', 256), 'Active');
```

Use a long, unique password and keep it out of the code, the README and any public file.

## Demo and dummy data

The login page shows a demo student account and a button to download `dummy_data.zip`. The zip is a complete set of made-up records that all match each other: 17 faculty, 325 students in 9 divisions of 30 to 40, 30 subjects, 1,625 attendance records, marks for every subject and 9 timetables. Names, phone numbers and Aadhaar numbers are random, and the emails use `example.com`, so nothing real is involved. Faculty usernames and passwords are in `1_faculty.csv` inside the zip.

To load it into your own copy, log in as admin and upload in this order: faculty, students, subjects, timetable (one file per class), then attendance as a super faculty, then marks for each subject.

Visitors to the live demo can use the student account on the login page and the faculty accounts from `1_faculty.csv` without needing admin. Use a separate database for any public demo, and don't put real student data in it.

## Hosting

The app itself goes on Streamlit Community Cloud with a hosted MySQL database. `DEPLOY.md` walks through it.

## CSV formats

Only `.csv` files are accepted. The easiest way to get the format right is to copy the files in `dummy_data.zip`.

- **Faculty:** `faculty_id, faculty_name, email, phone_number, department, designation, username, password_hash, joining_date, status`. Dates are DD-MM-YYYY. A plain password is hashed on upload, and a designation of `HOD` gives super faculty access.
- **Students:** `student_id, enrollment_number, first_name, last_name, gender, date_of_birth, blood_group, birth_place, religion, caste, nationality, region, domicile_state, phone_number, email, aadhaar_number, hostel_status, family_annual_income, father_name, father_phone, father_occupation, mother_name, mother_phone, mother_occupation, department, program, semester, section, admission_year, status`. Dates are DD-MM-YYYY.
- **Subjects:** `subject_id, subject_code, subject_name, department, semester, credits, faculty_id`
- **Timetable** (one file per class): `Time, Monday ... Saturday`. Each cell looks like `SUB401 - Operating Systems LEC (Dr. Name)`, or `FREE` / `RECESS`.
- **Attendance:** `attendance_id, student_id, subject_id, total_classes, attended_classes, attendance_percentage, semester, academic_year`
- **Marks** (one file per subject): `student_id, subject_id, assignments, viva, internal_1, internal_2, final_exam, semester`. Maximums are 25, 25, 30, 30 and 100, and `AB` counts as 0.

## Project structure

```
app.py                         login, OTP reset, session handling
admin.py                       admin dashboard, uploads, email alerts
faculty.py                     faculty dashboards (normal and super)
student.py                     student portal
db.py                          database functions, security, OTP, email, PDF
ui.py                          shared page config and CSS
Academic_Analytics_System.sql  database schema (safe to re-run)
dummy_data.zip                 sample CSVs for testing
DEPLOY.md                      hosting guide
requirements.txt
.env.example                   copy to .env
.streamlit/                    theme config and a secrets template
University-image.jpg           login page background
```

## Database tables

`admin`, `faculty`, `students`, `subjects`, `attendance` (totals per student per subject), `daily_attendance` (one row per class per student), `marks`, `timetable` and `system_logs`.

## Future enhancements

- **Parents portal.** A separate login where parents can see their child's attendance, marks and timetable.
- **Online fee payment.** Students or parents can pay college fees from inside the app.
- **Paid fees page.** A page that lists payments already made, with receipts, and shows what is still pending.
- **WhatsApp or SMS alerts** for defaulters, and SMS OTPs.
- **PDF export** for attendance and analytics reports.
- **Prediction models.** Flag students likely to become defaulters from their first few weeks of attendance, and estimate final exam marks from internal scores. The database already stores daily attendance and component-wise marks, which is the data these would need.

## License

MIT. Use it, fork it, build on it.