import streamlit as st
import base64
import db
import admin
import faculty
import student

@st.cache_data   #img will not reload everytime, will store it as cache
def load_campus_image():
    try:
        with open("University-image.jpg", "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode()
        return f"data:image/jpeg;base64,{img_b64}"
    except Exception:
        return ""


@st.cache_data
def load_dummy_data_zip():
    """Bytes of dummy_data.zip (sample CSVs for testing). Returns None if the file is missing."""
    try:
        with open("dummy_data.zip", "rb") as f:
            return f.read()
    except Exception:
        return None

st.set_page_config(layout="wide", page_title="Academic Analytics System", page_icon="🎓", initial_sidebar_state="expanded")

#SESSION STATE SETUP
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = None
if "faculty_username" not in st.session_state:
    st.session_state.faculty_username = None
if "student_id" not in st.session_state:
    st.session_state.student_id = None
if "last_activity" not in st.session_state:
    st.session_state.last_activity = None

# ── OTP Reset flow state ──
if "otp_flow" not in st.session_state:
    st.session_state.otp_flow = None        # None | "request" | "verify" | "reset"
if "otp_username" not in st.session_state:
    st.session_state.otp_username = None

# ─── SESSION TIMEOUT (30 minutes of inactivity = auto logout) ──
import datetime as _dt
SESSION_TIMEOUT_MINUTES = 30

if st.session_state.logged_in:
    now = _dt.datetime.now()
    if st.session_state.last_activity is not None:
        idle_minutes = (now - st.session_state.last_activity).total_seconds() / 60
        if idle_minutes > SESSION_TIMEOUT_MINUTES:
            st.session_state.logged_in         = False
            st.session_state.role              = None
            st.session_state.faculty_username  = None
            st.session_state.student_id        = None
            st.session_state.last_activity     = None
            st.warning("⏱️ Your session expired after 30 minutes of inactivity. Please log in again.")
            st.rerun()
    st.session_state.last_activity = now



#=================== LOGIN PAGE
if not st.session_state.logged_in:
    # ── Load campus image (cached — only runs once) ──
    img_data = load_campus_image()

    st.markdown("""
    <style>

    /* ── HIDE STREAMLIT CHROME ── */
    header, footer, #MainMenu,
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] {
        display: none !important;
        visibility: hidden !important;
    }

    html, body {
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        background: white !important;
    }

    .block-container {
        padding: 0 !important;
        margin: 0 !important;
        max-width: 100vw !important;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    section.main {
        padding: 0 !important;
        background: white !important;
    }

    /* ── COLUMNS ── */
    [data-testid="stHorizontalBlock"] {
        gap: 0 !important;
        padding: 0 !important;
        margin: 0 !important;
        align-items: stretch !important;
    }

    [data-testid="stHorizontalBlock"] > div {
        padding: 0 !important;
    }

    /* ── RIGHT COLUMN: white panel ── */
        [data-testid="stHorizontalBlock"] > div:last-child {
        background: #ffffff !important;
        box-shadow: -6px 0 40px rgba(0,0,0,0.13) !important;
        padding: 40px 44px !important;
        padding-top: 60px !important;
        overflow-y: auto !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        min-height: 100vh !important;
    }

    /* ── TITLE ── */
    .login-title {
        font-size: 45px;
        font-weight: 800;
        color: #1a3a8f;
        text-align: center;
        margin-bottom: 8px;
        white-space: nowrap;
    }

    /* ── SUBTITLE — highlighted ── */
    .login-subtitle {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.13em;
        text-transform: uppercase;
        color: #ffffff;
        text-align: center;
        margin-bottom: 28px;
        background: #1a3a8f;
        display: inline-block;
        padding: 5px 18px;
        border-radius: 20px;
        width: fit-content;
        margin-left: auto;
        margin-right: auto;
    }

    .subtitle-wrap {
        display: flex;
        justify-content: center;
        margin-bottom: 24px;
    }

    .login-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, #dde3ee, transparent);
        margin-bottom: 24px;
    }

    /* ── STYLE STREAMLIT RADIO AS ROLE CARDS ── */
    div[data-testid="stRadio"] > label {
        display: none !important;
    }

    div[data-testid="stRadio"] > div {
        display: flex !important;
        flex-direction: row !important;
        gap: 10px !important;
        width: 100% !important;
        margin-bottom: 20px !important;
    }

    div[data-testid="stRadio"] > div > label {
        flex: 1 !important;
        background: #f7f9fc !important;
        border: 2px solid #dde3ee !important;
        border-radius: 10px !important;
        padding: 0 8px !important;
        cursor: pointer !important;
        text-align: center !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        color: #333 !important;
        transition: all 0.18s ease !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        height: 52px !important;
        min-height: 52px !important;
        max-height: 52px !important;
        box-sizing: border-box !important;
        overflow: hidden !important;
        white-space: nowrap !important;
    }

    div[data-testid="stRadio"] > div > label:hover {
        border-color: #1a3a8f !important;
        background: #eef2fb !important;
        color: #1a3a8f !important;
    }

    div[data-testid="stRadio"] > div > label:has(input:checked) {
        border-color: #1a3a8f !important;
        background: #1a3a8f !important;
        color: #ffffff !important;
    }

    div[data-testid="stRadio"] > div > label > div:first-child {
        display: none !important;
    }

    div[data-testid="stRadio"] > div > label > div:last-child {
        color: inherit !important;
        font-size: 14px !important;
        font-weight: 600 !important;
    }

    /* ── ROLE SECTION LABEL ── */
    .role-label {
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        color: #555;
        margin-bottom: 8px;
    }

    /* ── INPUTS ── */
    div[data-testid="stTextInput"] label {
        font-size: 12px !important;
        font-weight: 700 !important;
        color: #444 !important;
        letter-spacing: 0.07em !important;
        text-transform: uppercase !important;
    }

    div[data-testid="stTextInput"] input {
        background: #f7f9fc !important;
        border: 1.5px solid #dde3ee !important;
        border-radius: 8px !important;
        font-size: 14px !important;
        color: #1a1a2e !important;
        padding: 11px 14px !important;
    }

    div[data-testid="stTextInput"] input:focus {
        border-color: #1a3a8f !important;
        box-shadow: 0 0 0 3px rgba(26,58,143,0.09) !important;
        background: #fff !important;
    }

    /* ── LOGIN BUTTON ── */
    div[data-testid="stButton"] button {
        background: #1a3a8f !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        padding: 13px !important;
        width: 100% !important;
        letter-spacing: 0.04em !important;
        margin-top: 4px !important;
        transition: all 0.2s !important;
    }

    div[data-testid="stButton"] button:hover {
        background: #0f2460 !important;
        box-shadow: 0 6px 20px rgba(26,58,143,0.28) !important;
        transform: translateY(-1px) !important;
    }

    /* ── FORGOT PASSWORD LINK STYLE ── */
    .forgot-link {
        text-align: right;
        margin-top: -4px;
        margin-bottom: 10px;
    }

    .forgot-link a {
        font-size: 12px;
        color: #1a3a8f;
        text-decoration: none;
        font-weight: 600;
        cursor: pointer;
    }

    .forgot-link a:hover {
        text-decoration: underline;
    }

    .dob-hint {
        font-size: 11px;
        color: #aaa;
        margin-top: -8px;
        margin-bottom: 6px;
    }

    .login-footer {
        text-align: center;
        font-size: 11px;
        color: #ccc;
        margin-top: 18px;
    }

    ::-webkit-scrollbar { display: none; }

    </style>
    """, unsafe_allow_html=True)

    #TWO COLUMNS 
    col_left, col_right = st.columns([1.4, 1], gap="small")

    # LEFT side: campus image 
    with col_left:
        if img_data:
            st.markdown(
                f'<img src="{img_data}" style="width:100%;height:100vh;min-height:600px;object-fit:cover;object-position:center;display:block;"/>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                '<div style="width:100%;height:100vh;background:linear-gradient(135deg,#1a3a8f,#0f2460);"></div>',
                unsafe_allow_html=True
            )

    # RIGHT: login panel
    with col_right:

        # OTP RESET FLOW — shown instead of login form
        if st.session_state.otp_flow == "request":

            st.markdown("""
                <div class="login-title" style="font-size:28px;">Reset Password</div>
                <div class="login-divider" style="margin-top:12px;"></div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
                <p style="font-size:13px;color:#555;margin-bottom:18px;">
                    We'll send a 6-digit OTP to the email registered with
                    <b>{st.session_state.otp_username}</b>'s account.
                </p>
            """, unsafe_allow_html=True)

            if st.button("Send OTP to my registered email", use_container_width=True):
                ok, msg, masked = db.generate_and_send_otp("Faculty", st.session_state.otp_username)
                if ok:
                    st.success(f"OTP sent to {masked} — check your inbox.")
                    st.session_state.otp_flow = "verify"
                    st.rerun()
                else:
                    st.error(f"{msg}")

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

            if st.button("← Back to Login", use_container_width=True):
                st.session_state.otp_flow    = None
                st.session_state.otp_username = None
                st.rerun()

            st.stop()

        # 
        elif st.session_state.otp_flow == "verify":

            st.markdown("""
                <div class="login-title" style="font-size:28px;"> Enter OTP</div>
                <div class="login-divider" style="margin-top:12px;"></div>
                <p style="font-size:13px;color:#555;margin-bottom:18px;">
                    Enter the 6-digit OTP sent to your registered email. It expires in <b>10 minutes</b>.
                </p>
            """, unsafe_allow_html=True)

            otp_input = st.text_input("* OTP", max_chars=6, placeholder="e.g. 482910")

            if st.button("Verify OTP", use_container_width=True):
                if not otp_input:
                    st.error(" Please enter the OTP.")
                else:
                    valid, vmsg = db.verify_otp("Faculty", st.session_state.otp_username, otp_input)
                    if valid:
                        st.success("OTP verified! Set your new password below.")
                        st.session_state.otp_flow = "reset"
                        st.rerun()
                    else:
                        st.error(f" {vmsg}")

            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("Resend OTP", use_container_width=True):
                    ok, msg, masked = db.generate_and_send_otp("Faculty", st.session_state.otp_username)
                    if ok:
                        st.success(f"New OTP sent to {masked}.")
                    else:
                        st.error(f"{msg}")
            with col_b:
                if st.button("← Back to Login", use_container_width=True):
                    st.session_state.otp_flow    = None
                    st.session_state.otp_username = None
                    st.rerun()

            st.stop()

        #
        elif st.session_state.otp_flow == "reset":

            st.markdown("""
                <div class="login-title" style="font-size:28px;">New Password</div>
                <div class="login-divider" style="margin-top:12px;"></div>
                <p style="font-size:13px;color:#555;margin-bottom:18px;">
                    Choose a strong new password. Minimum 6 characters.
                </p>
            """, unsafe_allow_html=True)

            new_pw  = st.text_input("* New Password",     type="password", placeholder="Enter new password")
            conf_pw = st.text_input("* Confirm Password", type="password", placeholder="Re-enter new password")

            if st.button("Set New Password", use_container_width=True):
                if not new_pw or len(new_pw) < 6:
                    st.error("Password must be at least 6 characters.")
                elif new_pw != conf_pw:
                    st.error("Passwords do not match.")
                else:
                    db.reset_password("Faculty", st.session_state.otp_username, new_pw)
                    st.success("Password reset successfully! You can now log in.")
                    st.session_state.otp_flow    = None
                    st.session_state.otp_username = None
                    st.rerun()

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

            if st.button("← Back to Login", use_container_width=True):
                st.session_state.otp_flow    = None
                st.session_state.otp_username = None
                st.rerun()

            st.stop()

        # NORMAL LOGIN FORM
        st.markdown("""
            <div class="login-title"> Academic Analytics System</div>
            <div class="subtitle-wrap">
                <div class="login-subtitle">We Make Your Education Better</div>
            </div>
            <div class="login-divider"></div>
            <div class="role-label">* Select Role</div>
        """, unsafe_allow_html=True)

        role = st.radio(
            "Role",
            ["Admin", "Faculty", "Student"],
            horizontal=True
        )

        if "Admin" in role:
            clean_role = "Admin"
        elif "Faculty" in role:
            clean_role = "Faculty"
        else:
            clean_role = "Student"

        if clean_role == "Student":
            username = st.text_input("* Enrollment Number", placeholder="e.g. 23C11116")
        else:
            username = st.text_input("* Username", placeholder="Enter your username")

        if clean_role == "Student":
            password = st.text_input("* Password", type="password", placeholder="DDMMYYYY")
            st.markdown('<div class="dob-hint">ℹ️ Enter your date of birth as DDMMYYYY</div>',
                        unsafe_allow_html=True)
        else:
            password = st.text_input("* Password", type="password", placeholder="Enter your password")

            # ── Forgot Password — Faculty only ──
            if clean_role == "Faculty":
                st.markdown(
                    '<div class="forgot-link" style="text-align:right;margin-bottom:6px;"></div>',
                    unsafe_allow_html=True
                )
                if st.button("Forgot Password?", key="forgot_btn"):
                    if not username:
                        st.error("Enter your username first, then click Forgot Password.")
                    else:
                        st.session_state.otp_flow    = "request"
                        st.session_state.otp_username = username
                        st.rerun()

        if st.button("Login", use_container_width=True):

            if not username or not password:
                st.error("Please fill in all fields.")

            else:
                # Check if account is locked due to too many failed attempts
                is_locked, seconds_left = db.is_account_locked(clean_role, username)

                if is_locked:
                    mins = seconds_left // 60
                    secs = seconds_left % 60
                    st.error(f"Account temporarily locked. Too many failed attempts. "
                             f"Try again in {mins}m {secs}s.")

                elif clean_role == "Admin":
                    if len(username) > 50 or len(password) > 100:
                        st.error("Invalid input length.")
                    elif db.check_admin_login(username, password):
                        db.reset_login_attempts("Admin", username)
                        st.session_state.logged_in     = True
                        st.session_state.role          = "Admin"
                        st.session_state.last_activity = __import__("datetime").datetime.now()
                        db.insert_log("Admin", f"Successful login: {username}")
                        st.rerun()
                    else:
                        db.record_failed_login("Admin", username)
                        count = db._login_attempts.get(f"Admin:{username.lower()}", {}).get("count", 1)
                        left  = max(0, 5 - count)
                        if left > 0:
                            st.error(f"Invalid Admin credentials. {left} attempt(s) remaining before lockout.")
                        else:
                            st.error(" Account locked for 5 minutes due to too many failed attempts.")

                elif clean_role == "Faculty":
                    if len(username) > 50 or len(password) > 100:
                        st.error("Invalid input length.")
                    elif db.check_faculty_login(username, password):
                        db.reset_login_attempts("Faculty", username)
                        st.session_state.logged_in        = True
                        st.session_state.role             = "Faculty"
                        st.session_state.faculty_username = username
                        st.session_state.is_super_faculty = db.is_super_faculty(username)
                        st.session_state.last_activity    = __import__("datetime").datetime.now()
                        db.insert_log("Faculty", f"Successful login: {username}")
                        st.rerun()
                    else:
                        db.record_failed_login("Faculty", username)
                        count = db._login_attempts.get(f"Faculty:{username.lower()}", {}).get("count", 1)
                        left  = max(0, 5 - count)
                        if left > 0:
                            st.error(f"Invalid Faculty credentials. {left} attempt(s) remaining before lockout.")
                        else:
                            st.error("Account locked for 5 minutes due to too many failed attempts.")

                elif clean_role == "Student":
                    if len(password) != 8 or not password.isdigit():
                        st.error("Password must be your date of birth in DDMMYYYY format.")
                    else:
                        result = db.check_student_login(username, password)
                        if result:
                            db.reset_login_attempts("Student", username)
                            st.session_state.logged_in     = True
                            st.session_state.role          = "Student"
                            st.session_state.student_id    = result[0]
                            st.session_state.last_activity = __import__("datetime").datetime.now()
                            st.rerun()
                        else:
                            db.record_failed_login("Student", username)
                            count = db._login_attempts.get(f"Student:{username.lower()}", {}).get("count", 1)
                            left  = max(0, 5 - count)
                            if left > 0:
                                st.error(f"Invalid credentials. {left} attempt(s) remaining before lockout.")
                            else:
                                st.error("Account locked for 5 minutes due to too many failed attempts.")

        #Demo account + dummy data (for visitors )
        st.markdown("""
            <div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:12px;
                        padding:12px 16px;margin-top:14px;font-size:13px;color:#312e81;line-height:1.7;">
                <b>Demo Student Account</b><br>
                Role: <b>Student</b><br>
                Enrollment Number: <b>2025C0001</b><br>
                Password (DOB): <b>23062007</b><br>
                <b>Facultie's usernames and passwords are   available in Dummy Data (1-faculty.csv)</b>
            </div>
        """, unsafe_allow_html=True)

        _zip = load_dummy_data_zip()
        if _zip:
            st.markdown("<div style='margin-top:10px;'></div>", unsafe_allow_html=True)
            st.download_button(
                "Download Dummy Data",
                data=_zip,
                file_name="academic_analytics_dummy_data.zip",
                mime="application/zip",
                use_container_width=True,
            )
            st.caption("Want to try the Faculty login? Faculty usernames and passwords are inside 1_faculty.csv in this zip. Faculty accounts can mark attendance and upload marks for their classes.")


# DASHBOARDS
else:

    if st.session_state.role == "Admin":
        admin.admin_dashboard()

    elif st.session_state.role == "Faculty":
        faculty.faculty_dashboard()

    elif st.session_state.role == "Student":
        student.student_dashboard()