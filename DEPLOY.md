# Deploying Academic Analytics System

Use Streamlit Community Cloud (app) + a hosted MySQL database. 

## 1. Database
1. Create a MySQL-compatible database (e.g. TiDB Cloud Starter, or any MySQL host). [Note host, port, user, password and database name.]
2. Run `Academic_Analytics_System.sql` on it (remove the first two lines if the host gives you a fixed database name, and use that name as `DB_NAME`).
3. Create your admin account (the script creates tables only, no default login). Run this once in the database's SQL console, never in a file you commit:
   ```sql
   INSERT INTO admin (admin_name, email, username, password, status)
   VALUES ('Your Name', 'you@example.com', 'choose-a-username', SHA2('choose-a-strong-password', 256), 'Active');
   ```
   Keep this username and password private.

## 2. GitHub
Push this folder to a GitHub repo. `.env`, `.streamlit/secrets.toml` and `extra files/` are git-ignored - never commit them.
Make sure `University-image.jpg`, `dummy_data.zip` and `.streamlit/config.toml` are committed.

## 3. Streamlit Community Cloud
1. New app -> pick the repo, main file `app.py`.
2. Advanced settings -> Secrets: paste the contents of `.streamlit/secrets.toml.example` with your real values
   (TLS hosts: keep `DB_SSL_CA = "/etc/ssl/certs/ca-certificates.crt"`, or use `DB_SSL = "true"` if the certificate check fails; plain local MySQL: omit both).
3. Deploy, then log in as admin and upload: Faculty -> Students -> Subjects -> Timetable (one file per class) -> Attendance (HOD login) -> Marks (per subject).
   The timetable semester must match your students'/subjects' semester.

## 4. Portfolio on Netlify
Upload only the portfolio HTML. Add a "Live Demo" link to your Streamlit URL.

## 5. Before you share the link
- Log in as a demo student and as a faculty member and open every page.
- Send one OTP or defaulter email to your own address to check the Gmail App Password.
- Keep the demo database separate from any real data.
- Never share the admin login.