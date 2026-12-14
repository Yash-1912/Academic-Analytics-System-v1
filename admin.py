import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import db
import plotly.express as px
import datetime


ADMIN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&display=swap');

/* ── GLOBAL ── */
html, body, [data-testid="stAppViewContainer"], .stApp {
    background: #f5f7fa !important;
    font-family: 'DM Sans', sans-serif !important;
    color: #1a1f36 !important;
}

header, footer, #MainMenu,
[data-testid="stToolbar"],
[data-testid="stDecoration"] { display: none !important; }

.block-container {
    padding: 2rem 2.5rem !important;
    max-width: 100% !important;
    background: #f5f7fa !important;
}

/* ── ALL TEXT GLOBALLY VISIBLE ── */
p, span, div, label, li, td, th, a,
h1, h2, h3, h4, h5, h6 {
    color: #1a1f36 !important;
    font-family: 'DM Sans', sans-serif !important;
}

/* ── SIDEBAR ── */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #e8ecf0 !important;
    padding-top: 0 !important;
}
section[data-testid="stSidebar"] > div { padding-top: 0 !important; }

/* Sidebar nav group label */
section[data-testid="stSidebar"] .stRadio > label,
section[data-testid="stSidebar"] .stRadio > label p {
    font-size: 10px !important;
    font-weight: 700 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: #8898aa !important;
    padding: 0 20px !important;
    margin-bottom: 4px !important;
    display: block !important;
}

section[data-testid="stSidebar"] .stRadio > div { gap: 2px !important; }

/* Each nav item */
section[data-testid="stSidebar"] .stRadio > div > label {
    padding: 10px 20px !important;
    border-radius: 0 !important;
    font-size: 13.5px !important;
    font-weight: 500 !important;
    color: #1a1f36 !important;
    background: transparent !important;
    border: none !important;
    border-left: 3px solid transparent !important;
    width: 100% !important;
    cursor: pointer !important;
    transition: all 0.15s !important;
}

section[data-testid="stSidebar"] .stRadio > div > label *,
section[data-testid="stSidebar"] .stRadio > div > label p,
section[data-testid="stSidebar"] .stRadio > div > label span,
section[data-testid="stSidebar"] .stRadio > div > label div {
    color: inherit !important;
    font-size: 13.5px !important;
    font-weight: inherit !important;
}

section[data-testid="stSidebar"] .stRadio > div > label > div:first-child {
    display: none !important;
}

section[data-testid="stSidebar"] .stRadio > div > label:hover {
    background: #f0f4ff !important;
    color: #1a3a8f !important;
    border-left: 3px solid #c7d3f5 !important;
}

section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) {
    background: #eef2ff !important;
    color: #1a3a8f !important;
    border-left: 3px solid #1a3a8f !important;
    font-weight: 600 !important;
}

section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) * {
    color: #1a3a8f !important;
}

/* ── TABS ── */
[data-testid="stTabs"] [role="tab"] {
    color: #5a6a7e !important;
    font-size: 13px !important;
    font-weight: 500 !important;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: #1a3a8f !important;
    font-weight: 600 !important;
    border-bottom-color: #1a3a8f !important;
}
[data-testid="stTabs"] [role="tab"] p,
[data-testid="stTabs"] [role="tab"] span {
    color: inherit !important;
}

/* ── HEADINGS ── */
h1 { font-size: 24px !important; font-weight: 700 !important; color: #1a1f36 !important; margin-bottom: 4px !important; }
h2, h3 { color: #1a1f36 !important; }

/* ── METRIC CARDS ── */
[data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #e8ecf0 !important;
    border-radius: 12px !important;
    padding: 20px 24px !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05) !important;
}
[data-testid="stMetricLabel"] p {
    font-size: 12px !important; font-weight: 600 !important;
    color: #8898aa !important; text-transform: uppercase !important; letter-spacing: 0.07em !important;
}
[data-testid="stMetricValue"] { font-size: 28px !important; font-weight: 700 !important; color: #1a3a8f !important; }

/* ── INPUTS ── */
div[data-testid="stTextInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stDateInput"] label,
div[data-testid="stFileUploader"] label,
div[data-testid="stNumberInput"] label {
    font-size: 11.5px !important; font-weight: 600 !important;
    color: #5a6a7e !important; text-transform: uppercase !important; letter-spacing: 0.07em !important;
}

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    background: #f8fafc !important; border: 1px solid #e2e8f0 !important;
    border-radius: 8px !important; font-size: 14px !important; color: #1a1f36 !important;
}
div[data-testid="stTextInput"] input:focus,
div[data-testid="stNumberInput"] input:focus {
    border-color: #1a3a8f !important;
    box-shadow: 0 0 0 3px rgba(26,58,143,0.08) !important; background: #ffffff !important;
}
div[data-testid="stTextInput"] input::placeholder { color: #a0aec0 !important; }

/* ── DATE INPUT ── */
div[data-testid="stDateInput"] input,
div[data-testid="stDateInput"] > div > div {
    background: #f8fafc !important; color: #1a1f36 !important;
    border: 1px solid #e2e8f0 !important; border-radius: 8px !important;
}

/* ── SELECTBOX ── */
div[data-baseweb="select"] > div {
    background: #f8fafc !important; border-color: #e2e8f0 !important;
    border-radius: 8px !important; color: #1a1f36 !important;
}
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
div[data-baseweb="select"] p {
    color: #1a1f36 !important; font-size: 14px !important;
}
/* Dropdown list */
ul[data-testid="stSelectboxVirtualDropdown"] li,
ul[data-testid="stSelectboxVirtualDropdown"] span,
[data-testid="stSelectboxVirtualDropdown"] * {
    color: #1a1f36 !important; background: #ffffff !important;
}

/* ── MAIN AREA RADIO (Manual Entry/Upload CSV) ── */
div[data-testid="stRadio"] > label,
div[data-testid="stRadio"] > label p {
    color: #5a6a7e !important; font-size: 11.5px !important;
    font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.07em !important;
}
div[data-testid="stRadio"] > div > label {
    color: #1a1f36 !important;
}
div[data-testid="stRadio"] > div > label p,
div[data-testid="stRadio"] > div > label span,
div[data-testid="stRadio"] > div > label div {
    color: #1a1f36 !important;
}

/* ── DATAFRAME / TABLE ── */
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    border: 1px solid #e8ecf0 !important; border-radius: 12px !important; overflow: hidden !important;
}
/* DataFrame text */
[data-testid="stDataFrame"] *,
[data-testid="stDataEditor"] * {
    color: #1a1f36 !important;
}
/* DataFrame header */
[data-testid="stDataFrame"] th,
[data-testid="stDataEditor"] th {
    background: #f8fafc !important; color: #5a6a7e !important;
    font-size: 11px !important; font-weight: 700 !important;
    text-transform: uppercase !important; letter-spacing: 0.05em !important;
}
/* DataFrame cells */
[data-testid="stDataFrame"] td,
[data-testid="stDataEditor"] td {
    color: #1a1f36 !important; font-size: 13px !important;
}

/* ── FILE UPLOADER ── */
[data-testid="stFileUploader"] {
    background: #f8fafc !important;
    border: 2px dashed #dde3ee !important;
    border-radius: 12px !important; padding: 16px !important;
}
[data-testid="stFileUploader"] * { color: #1a1f36 !important; }
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span { color: #8898aa !important; }

/* ── BUTTONS ── */
div[data-testid="stButton"] > button {
    background: #1a3a8f !important; color: #ffffff !important;
    border: none !important; border-radius: 8px !important;
    font-size: 13.5px !important; font-weight: 600 !important;
    padding: 10px 22px !important; letter-spacing: 0.02em !important;
    transition: all 0.2s !important; box-shadow: 0 2px 6px rgba(26,58,143,0.2) !important;
}
div[data-testid="stButton"] > button:hover {
    background: #0f2460 !important; box-shadow: 0 4px 14px rgba(26,58,143,0.3) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button * { color: #ffffff !important; }

/* ── ALERTS ── */
div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 13px !important; }
div[data-testid="stAlert"] * { font-size: 13px !important; }

/* ── CHECKBOX ── */
div[data-testid="stCheckbox"] label p,
div[data-testid="stCheckbox"] label span {
    color: #1a1f36 !important; font-size: 13.5px !important;
}

/* ── MULTISELECT ── */
div[data-testid="stMultiSelect"] span,
div[data-testid="stMultiSelect"] div { color: #1a1f36 !important; }

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #f1f5f9; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 99px; }

/* ── HIDE SIDEBAR COLLAPSE BUTTON (the arrow) ── */
[data-testid="collapsedControl"] {
    display: none !important;
}

button[data-testid="baseButton-headerNoPadding"] {
    display: none !important;
}

/* Hide the collapse/expand chevron arrow */
[data-testid="stSidebarCollapseButton"] {
    display: none !important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {
    display: none !important;
}

/* Keep sidebar always visible and fixed width */
section[data-testid="stSidebar"] {
    min-width: 240px !important;
    max-width: 240px !important;
    width: 240px !important;
    transform: none !important;
    visibility: visible !important;
    display: block !important;
}

/* Remove the floating arrow that appears on left edge */
[data-testid="collapsedControl"] {
    display: none !important;
    visibility: hidden !important;
    pointer-events: none !important;
}

/* Ensure sidebar never hides */
section[data-testid="stSidebar"][aria-expanded="false"] {
    margin-left: 0 !important;
    transform: translateX(0) !important;
}


/* ── DATAFRAME LIGHT THEME OVERRIDE ── */
[data-testid="stDataFrame"] > div,
[data-testid="stDataEditor"] > div {
    background: #ffffff !important;
    border-radius: 12px !important;
    border: 1px solid #e8ecf0 !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05) !important;
    overflow: hidden !important;
}

[data-testid="stDataFrame"] iframe,
[data-testid="stDataEditor"] iframe {
    background: #ffffff !important;
}

/* Toolbar */
[data-testid="stElementToolbar"] {
    background: #f8fafc !important;
    border-bottom: 1px solid #e8ecf0 !important;
}

/* Column config header */
[data-testid="stDataFrame"] [data-testid="stDataFrameResizable"],
[data-testid="stDataEditor"] [data-testid="stDataFrameResizable"] {
    background: #ffffff !important;
}

</style>
"""


def section_header(title, subtitle=""):
    sub = f'<p style="font-size:13px;color:#8898aa;margin:2px 0 20px 0;font-family:DM Sans,sans-serif;">{subtitle}</p>' if subtitle else '<div style="margin-bottom:20px;"></div>'
    st.markdown(f'<h1 style="margin:0 0 4px 0;color:#1a1f36;font-family:DM Sans,sans-serif;">{title}</h1>{sub}', unsafe_allow_html=True)


def stat_card(label, value, color="#1a3a8f", icon=""):
    st.markdown(f"""
    <div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                padding:22px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
        <div style="font-size:11px;font-weight:700;color:#8898aa;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:10px;font-family:'DM Sans',sans-serif;">
            {icon}&nbsp;{label}</div>
        <div style="font-size:32px;font-weight:700;color:{color};letter-spacing:-0.5px;
                    font-family:'DM Sans',sans-serif;">{value}</div>
    </div>""", unsafe_allow_html=True)


def admin_login():
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False
    st.subheader("🔐 Admin Login")
    username = st.text_input("Username", key="admin_user")
    password = st.text_input("Password", type="password", key="admin_pass")
    if st.button("Login", key="admin_login_btn"):
        if db.check_admin_login(username, password):
            st.session_state.admin_logged_in = True
            st.toast(" Login Successful", icon="✅")
        else:
            st.error("Invalid Credentials")
    if st.session_state.admin_logged_in:
        admin_dashboard()


def admin_dashboard():
    st.markdown(ADMIN_CSS, unsafe_allow_html=True)

    st.sidebar.markdown("""
    <div style="background:#eef2ff;padding:22px 20px 18px 20px;margin-bottom:8px;border-bottom:2px solid #1a3a8f;">
        <div style="font-size:15px;font-weight:700;color:#1a3a8f;font-family:'DM Sans',sans-serif;">
             Academic Analytics</div>
        <div style="font-size:11px;color:#8898aa;margin-top:3px;
                    text-transform:uppercase;letter-spacing:0.05em;font-family:'DM Sans',sans-serif;">
            Admin Portal</div>
    </div>""", unsafe_allow_html=True)

    menu = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "Add Faculty", "Upload Students", "Upload Subjects",
         "Upload Timetable", "View Timetable",
         "View Students", "Search Students", "View Faculty",
         "Email Alerts", "Logout"]
    )

# DASHBOARD
    if menu == "Dashboard":

        # ── Toast notifications ──
        if "toast_msg" in st.session_state:
            msg  = st.session_state.pop("toast_msg")
            typ  = st.session_state.pop("toast_type","success")
            if typ == "success": st.toast(msg, icon="✅")
            elif typ == "error": st.toast(msg, icon="❌")
            else: st.toast(msg, icon="ℹ️")

        # ── Data ──
        students       = db.get_all_students()
        faculty        = db.get_all_faculty()
        total_students = len(students)
        total_faculty  = len(faculty)
        defaulters     = db.get_defaulters()
        below_75       = len(defaulters)
        above_75       = total_students - below_75
        now            = db.now_ist()
        server_time    = now.strftime("%d %b %Y, %H:%M")
        greeting       = "Good Morning" if now.hour < 12 else "Good Afternoon" if now.hour < 17 else "Good Evening"
        att_rate       = round((above_75 / total_students) * 100, 1) if total_students else 0

        try:
            active_s = students[students["status"]=="Active"].shape[0] if "status" in students.columns else total_students
            active_f = faculty[faculty["status"]=="Active"].shape[0]   if "status" in faculty.columns else total_faculty
        except:
            active_s, active_f = total_students, total_faculty

        # ── Welcome Banner ──
        components.html(f"""
        <div style="background:linear-gradient(135deg,#1a3a8f 0%,#2563eb 100%);
            border-radius:16px;padding:28px 32px;margin-bottom:4px;
            font-family:'DM Sans',sans-serif;box-shadow:0 4px 20px rgba(26,58,143,0.25);">
            <div style="font-size:13px;color:rgba(255,255,255,0.7);font-weight:500;margin-bottom:4px;">{greeting} 👋</div>
            <div style="font-size:26px;font-weight:700;color:#ffffff;margin-bottom:6px;">Admin Dashboard</div>
            <div style="font-size:13px;color:rgba(255,255,255,0.65);">
                 {now.strftime("%A, %d %B %Y")} &nbsp;·&nbsp; {now.strftime("%H:%M")}</div>
        </div>""", height=115)

        # ── 4 Stat Cards ──
        total_sections = students["section"].nunique() if not students.empty and "section" in students.columns else 0

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            components.html(f"""<div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                padding:22px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;
                border-left:4px solid #1a3a8f;">
                <div style="font-size:11px;font-weight:700;color:#8898aa;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:8px;"> Total Students</div>
                <div style="font-size:34px;font-weight:700;color:#1a3a8f;">{total_students}</div>
                <div style="font-size:11px;color:#8898aa;margin-top:6px;">{active_s} active enrolled</div>
                </div>""", height=115)
        with c2:
            components.html(f"""<div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                padding:22px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;
                border-left:4px solid #0f6e56;">
                <div style="font-size:11px;font-weight:700;color:#8898aa;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:8px;">Total Faculty</div>
                <div style="font-size:34px;font-weight:700;color:#0f6e56;">{total_faculty}</div>
                <div style="font-size:11px;color:#8898aa;margin-top:6px;">{active_f} active members</div>
                </div>""", height=115)
        with c3:
            components.html(f"""<div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                padding:22px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;
                border-left:4px solid #7c3aed;">
                <div style="font-size:11px;font-weight:700;color:#8898aa;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:8px;"> Total Sections</div>
                <div style="font-size:34px;font-weight:700;color:#7c3aed;">{total_sections}</div>
                <div style="font-size:11px;color:#8898aa;margin-top:6px;">Across all semesters</div>
                </div>""", height=115)
        with c4:
            components.html(f"""<div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                padding:22px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;
                border-left:4px solid #dc2626;">
                <div style="font-size:11px;font-weight:700;color:#8898aa;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:8px;"> Defaulters</div>
                <div style="font-size:34px;font-weight:700;color:#dc2626;">{below_75}</div>
                <div style="font-size:11px;color:#8898aa;margin-top:6px;">Below 75% attendance</div>
                </div>""", height=115)

        st.markdown("<div style='margin:16px 0 8px 0;'></div>", unsafe_allow_html=True)

        # ── 3 Charts ──
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:20px 24px 4px;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;font-family:'DM Sans',sans-serif;">🎯 Attendance Overview</div>
                <div style="font-size:12px;color:#8898aa;margin-bottom:4px;">Above vs below 75%</div>
                </div>""", unsafe_allow_html=True)
            fig_pie = px.pie(
                pd.DataFrame({"Category":["Above 75%","Below 75%"],"Students":[above_75,below_75]}),
                names="Category", values="Students", color="Category",
                color_discrete_map={"Above 75%":"#16a34a","Below 75%":"#dc2626"}, hole=0.5)
            fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=10,b=10,l=10,r=10),
                legend=dict(font=dict(size=11,color="#1a1f36"),orientation="h",
                    yanchor="bottom",y=-0.25,xanchor="center",x=0.5),
                font=dict(family="DM Sans",color="#1a1f36"),
                annotations=[dict(text=f"{att_rate}%",x=0.5,y=0.5,font_size=18,
                    showarrow=False,font_color="#1a1f36",font_family="DM Sans")])
            fig_pie.update_traces(textfont=dict(size=12,color="#ffffff"),textinfo="percent")
            st.plotly_chart(fig_pie, use_container_width=True)

        with col2:
            st.markdown("""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:20px 24px 4px;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;font-family:'DM Sans',sans-serif;">🏫 Students by Department</div>
                <div style="font-size:12px;color:#8898aa;margin-bottom:4px;">Enrollment per department</div>
                </div>""", unsafe_allow_html=True)
            if not students.empty:
                dc = students["department"].value_counts().reset_index()
                dc.columns = ["Department","Students"]
                fig_bar = px.bar(dc, x="Department", y="Students",
                    color="Department", color_discrete_sequence=["#1a3a8f","#2563eb","#60a5fa"])
                fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=10,b=10,l=10,r=10),showlegend=False,
                    xaxis=dict(showgrid=False,tickfont=dict(size=12,color="#1a1f36")),
                    yaxis=dict(showgrid=True,gridcolor="#f0f4f8",tickfont=dict(size=12,color="#1a1f36")),
                    font=dict(family="DM Sans",color="#1a1f36"),bargap=0.4)
                fig_bar.update_traces(marker_line_width=0)
                st.plotly_chart(fig_bar, use_container_width=True)

        with col3:
            st.markdown("""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:20px 24px 4px;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;font-family:'DM Sans',sans-serif;">📅 Students by Semester</div>
                <div style="font-size:12px;color:#8898aa;margin-bottom:4px;">Distribution across semesters</div>
                </div>""", unsafe_allow_html=True)
            if not students.empty and "semester" in students.columns:
                sem_c = students["semester"].value_counts().sort_index().reset_index()
                sem_c.columns = ["Semester","Students"]
                sem_c["Semester"] = "Sem " + sem_c["Semester"].astype(str)
                fig_sem = px.bar(sem_c, x="Semester", y="Students",
                    color_discrete_sequence=["#7c3aed"])
                fig_sem.update_layout(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=10,b=10,l=10,r=10),
                    xaxis=dict(showgrid=False,tickfont=dict(size=11,color="#1a1f36")),
                    yaxis=dict(showgrid=True,gridcolor="#f0f4f8",tickfont=dict(size=11,color="#1a1f36")),
                    font=dict(family="DM Sans",color="#1a1f36"),bargap=0.4)
                fig_sem.update_traces(marker_line_width=0)
                st.plotly_chart(fig_sem, use_container_width=True)

        st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)

        # ── Bottom Row ──
        col1, col2, col3 = st.columns([1.4, 1, 0.9])

        with col1:
            logs = db.get_recent_logs()
            rows_html = ""
            if logs:
                role_colors = {"Admin":"#1a3a8f","Faculty":"#0f6e56","Student":"#7c3aed"}
                for log in logs:
                    rc = role_colors.get(log["user_role"], "#8898aa")
                    icon = "🛡️" if log["user_role"]=="Admin" else "👨‍🏫" if log["user_role"]=="Faculty" else "🎓"
                    rows_html += f"""<div style="display:flex;align-items:flex-start;gap:12px;
                        padding:11px 0;border-bottom:1px solid #f0f4f8;">
                        <div style="width:32px;height:32px;border-radius:50%;background:{rc}18;
                            display:flex;align-items:center;justify-content:center;
                            flex-shrink:0;font-size:13px;">{icon}</div>
                        <div style="flex:1;">
                            <div style="font-size:12.5px;color:#1a1f36;font-weight:500;
                                line-height:1.4;font-family:'DM Sans',sans-serif;">{log["action"]}</div>
                            <div style="font-size:11px;color:#8898aa;margin-top:3px;font-family:'DM Sans',sans-serif;">
                                <span style="background:{rc}18;color:{rc};font-size:10px;font-weight:600;
                                    padding:2px 8px;border-radius:10px;">{log["user_role"]}</span>
                                &nbsp;{log["log_time"]}</div>
                        </div></div>"""
            else:
                rows_html = '<div style="color:#8898aa;font-size:13px;padding:16px 0;text-align:center;">No recent activity</div>'
            components.html(f"""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:20px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;margin-bottom:4px;">📌 Recent Activity</div>
                <div style="font-size:12px;color:#8898aa;margin-bottom:12px;">Latest system actions</div>
                {rows_html}</div>""", height=340, scrolling=True)

        with col2:
            def_rows = ""
            if not defaulters.empty:
                for i,(_, row) in enumerate(defaulters.head(5).iterrows()):
                    def_rows += f"""<div style="display:flex;align-items:center;gap:10px;
                        padding:10px 0;border-bottom:1px solid #f0f4f8;">
                        <div style="width:26px;height:26px;border-radius:50%;background:#fef2f2;
                            display:flex;align-items:center;justify-content:center;
                            font-size:11px;font-weight:700;color:#dc2626;flex-shrink:0;">{i+1}</div>
                        <div style="flex:1;">
                            <div style="font-size:12.5px;color:#1a1f36;font-weight:500;
                                font-family:'DM Sans',sans-serif;">{row.get("student_name","—")}</div>
                            <div style="font-size:11px;color:#8898aa;font-family:'DM Sans',sans-serif;">
                                {row.get("enrollment_number","")}</div>
                        </div>
                        <span style="background:#fef2f2;color:#dc2626;font-size:10px;
                            font-weight:600;padding:3px 8px;border-radius:8px;">Low</span>
                        </div>"""
            else:
                def_rows = '<div style="color:#16a34a;font-size:13px;padding:16px 0;text-align:center;">No defaulters!</div>'
            components.html(f"""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:20px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;margin-bottom:4px;">⚠️ Top Defaulters</div>
                <div style="font-size:12px;color:#8898aa;margin-bottom:12px;">Students below 75%</div>
                {def_rows}</div>""", height=340, scrolling=True)

        with col3:
            components.html(f"""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:20px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;margin-bottom:16px;">System Info</div>
                <div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                    <span style="font-size:12px;color:#8898aa;font-weight:500;">Database</span>
                    <span style="font-size:12px;font-weight:600;color:#16a34a;">● Live</span></div>
                <div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                    <span style="font-size:12px;color:#8898aa;font-weight:500;">Active Students</span>
                    <span style="font-size:12px;font-weight:600;color:#1a1f36;">{active_s}</span></div>
                <div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                    <span style="font-size:12px;color:#8898aa;font-weight:500;">Active Faculty</span>
                    <span style="font-size:12px;font-weight:600;color:#1a1f36;">{active_f}</span></div>
                <div style="display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                    <span style="font-size:12px;color:#8898aa;font-weight:500;">Defaulters</span>
                    <span style="font-size:12px;font-weight:600;color:#dc2626;">{below_75}</span></div>
                <div style="display:flex;justify-content:space-between;padding:10px 0;">
                    <span style="font-size:12px;color:#8898aa;font-weight:500;">Server Time</span>
                    <span style="font-size:12px;font-weight:600;color:#1a1f36;">{server_time}</span></div>
                <div style="margin-top:16px;background:linear-gradient(135deg,#eef2ff,#f0fdf4);
                    border-radius:10px;padding:12px 14px;border:1px solid #e0e7ff;">
                    <div style="font-size:12px;color:#1a3a8f;font-weight:700;">✅ All Systems Normal</div>
                    <div style="font-size:11px;color:#8898aa;margin-top:3px;">Updated: {server_time}</div>
                </div></div>""", height=340, scrolling=False)

# ADD FACULTY
    elif menu == "Add Faculty":
        section_header("Add Faculty", "Create a new faculty account manually or via CSV")
        method = st.radio("Select Method", ["Manual Entry", "Upload CSV"], horizontal=True)
        st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)

        if method == "Manual Entry":
            c1, c2 = st.columns(2)
            with c1:
                name         = st.text_input("Faculty Name")
                email        = st.text_input("Email")
                phone        = st.text_input("Phone Number")
                dept         = st.text_input("Department")
            with c2:
                designation  = st.text_input("Designation")
                joining_date = st.date_input("Joining Date")
                username     = st.text_input("Username")
                password     = st.text_input("Password", type="password")
            st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
            if st.button("➕ Create Faculty"):
                db.add_faculty(name, email, phone, dept, designation, joining_date, username, password)
                db.insert_log("Admin", f"Added new faculty: {name}")
                st.toast(" Faculty Added Successfully!", icon="✅")
        else:
            file = st.file_uploader("Upload faculty.csv", type=["csv"])
            if file is not None:
                df = pd.read_csv(file)
                st.dataframe(df, use_container_width=True, hide_index=True)

                # Check if faculty table already has data
                existing_count = db.get_table_count("faculty")
                if existing_count > 0:
                    st.warning(f"⚠️ Faculty table already has **{existing_count} records**. What do you want to do?")
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Replace — Delete old data and upload new", use_container_width=True, key="fac_replace"):
                            db.clear_table("faculty")
                            db.insert_faculty_data(df)
                            db.insert_log("Admin", f"Replaced faculty data with {len(df)} new records")
                            st.toast(f" Faculty data replaced with {len(df)} new records!", icon="✅")
                    with col2:
                        if st.button("⏭ Skip — Keep existing data, cancel upload", use_container_width=True, key="fac_skip"):
                            st.info("Upload skipped. Existing faculty data is unchanged.")
                else:
                    if st.button("Upload Faculty Data"):
                        db.insert_faculty_data(df)
                        db.insert_log("Admin", f"Uploaded {len(df)} faculty records")
                        st.toast(f" {len(df)} Faculty Records Uploaded!", icon="✅")

# =========================================================
# UPLOAD STUDENTS
# =========================================================
    elif menu == "Upload Students":
        section_header("Upload Students", "Bulk upload student records from a CSV file")
        file = st.file_uploader("Upload students.csv", type=["csv"])
        if file is not None:
            df = pd.read_csv(file)
            st.dataframe(df, use_container_width=True, hide_index=True)

            existing_count = db.get_table_count("students")
            if existing_count > 0:
                st.warning(f"⚠️ Students table already has **{existing_count} records**. What do you want to do?")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(" Replace — Delete old data and upload new", use_container_width=True, key="stu_replace"):
                        db.clear_table("students")
                        db.insert_students_data(df)
                        db.insert_log("Admin", f"Replaced student data with {len(df)} new records")
                        st.toast(f" Student data replaced with {len(df)} new records!", icon="✅")
                with col2:
                    if st.button("⏭ Skip — Keep existing data, cancel upload", use_container_width=True, key="stu_skip"):
                        st.info("Upload skipped. Existing student data is unchanged.")
            else:
                if st.button(" Save Students"):
                    db.insert_students_data(df)
                    db.insert_log("Admin", f"Uploaded {len(df)} student records")
                    st.toast(" Students Uploaded Successfully!", icon="✅")

# =========================================================
# UPLOAD SUBJECTS
# =========================================================
    elif menu == "Upload Subjects":
        section_header("Upload Subjects", "Bulk upload subject records from a CSV file")
        file = st.file_uploader("Upload subjects.csv", type=["csv"])
        if file is not None:
            df = pd.read_csv(file)
            st.dataframe(df, use_container_width=True, hide_index=True)

            existing_count = db.get_table_count("subjects")
            if existing_count > 0:
                st.warning(f"Subjects table already has **{existing_count} records**. What do you want to do?")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Replace — Delete old data and upload new", use_container_width=True, key="sub_replace"):
                        db.clear_table("subjects")
                        db.insert_subjects_data(df)
                        db.insert_log("Admin", f"Replaced subjects with {len(df)} new records")
                        st.toast(f"Subjects replaced with {len(df)} new records!", icon="✅")
                with col2:
                    if st.button("⏭ Skip — Keep existing data, cancel upload", use_container_width=True, key="sub_skip"):
                        st.info("Upload skipped. Existing subjects are unchanged.")
            else:
                if st.button("Save Subjects"):
                    db.insert_subjects_data(df)
                    db.insert_log("Admin", f"Uploaded {len(df)} subjects")
                    st.toast(" Subjects Uploaded!", icon="✅")

# VIEW STUDENTS
    elif menu == "View Students":
        section_header("Student Management", "View and edit all student records")
        df = db.get_all_students()
        edited_df = st.data_editor(df, use_container_width=True, disabled=["student_id"], hide_index=True)
        st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
        if st.button("Save Changes"):
            db.update_student_data(edited_df)
            st.toast("Student Data Updated!", icon="✅")

# =========================================================
# SEARCH STUDENTS
# =========================================================
    elif menu == "Search Students":
        section_header("🔍 Search Students", "Filter by name, enrollment, semester or section")
        c1, c2 = st.columns(2)
        with c1:
            name       = st.text_input("Search by Student Name")
            enrollment = st.text_input("Search by Enrollment Number")
        with c2:
            semester = st.selectbox("Filter by Semester", ["", 1, 2, 3, 4, 5, 6, 7, 8])
            section  = st.selectbox("Filter by Section",  ["", "A", "B", "C"])
        st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
        if st.button("Search"):
            data = db.search_students(
                name=name, enrollment=enrollment,
                semester=semester if semester != "" else None,
                section=section  if section  != "" else None
            )
            if not data.empty:
                st.dataframe(data, use_container_width=True, hide_index=True)
            else:
                st.info("No students found matching your criteria.")

# =========================================================
# VIEW FACULTY
# =========================================================
    elif menu == "View Faculty":
        section_header("Faculty Management", "View and edit all faculty records")
        df = db.get_all_faculty()
        edited_df = st.data_editor(df, use_container_width=True, num_rows="dynamic", hide_index=True)
        st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
        if st.button("Save Changes"):
            db.update_faculty_data(edited_df)
            st.toast("Faculty Data Updated!", icon="✅")


# UPLOAD TIMETABLE
    elif menu == "Upload Timetable":
        section_header("Upload Timetable", "Bulk upload timetable slots from a CSV file")

        components.html("""
        <div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:12px;
            padding:14px 20px;margin-bottom:16px;font-family:'DM Sans',sans-serif;">
            <div style="font-size:13px;font-weight:700;color:#1a3a8f;margin-bottom:6px;">
                Required CSV Columns:</div>
            <div style="font-size:13px;color:#4338ca;font-family:monospace;">
                Time | Monday | Tuesday | Wednesday | Thursday | Friday | Saturday
            </div>
            <div style="font-size:11px;color:#6366f1;margin-top:8px;">
                One file per class (e.g. Sem4_CSE_A.csv) — pick its Semester / Department / Section below<br>
                Time format: 8:05 AM - 9:45 AM &nbsp;·&nbsp; each cell: SUB401 - Operating Systems LEC (Faculty)<br>
                Semester must match the students' and subjects' semester in your database
            </div>
        </div>""", height=110)

        file = st.file_uploader("Upload timetable.csv", type=["csv"])

        if file is not None:
            df = pd.read_csv(file)
            st.dataframe(df, use_container_width=True, hide_index=True)

            c1, c2, c3 = st.columns(3)
            c1.metric("Total Rows", len(df))
            c2.metric("Days", len([c for c in df.columns if str(c).strip() in ("Monday","Tuesday","Wednesday","Thursday","Friday","Saturday")]))
            c3.metric("Time Rows", df["Time"].nunique() if "Time" in df.columns else "—")

            st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)

            # Inputs
            semester = st.selectbox("Semester", [1,2,3,4,5,6,7,8], index=1)
            department = st.selectbox("Department", ["CSE","IT"])
            section = st.selectbox("Section", ["A","B","C"])

        
            if st.button("Save Timetable", key="save_timetable_btn"):
                count = db.insert_timetable_bulk(df, semester, department, section)
                db.insert_log("Admin", f"Uploaded {count} timetable slots")
                st.toast(f"{count} timetable slots uploaded!", icon="✅")

# =========================================================
# VIEW TIMETABLE
# =========================================================
    elif menu == "View Timetable":
        section_header("View Timetable", "All timetable slots across all classes")

        tt = db.get_all_timetable()
        if tt.empty:
            st.info("No timetable data found. Please upload via 'Upload Timetable'.")
        else:
            # Filters
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                depts = ["All"] + sorted(tt["department"].dropna().unique().tolist())
                dept_f = st.selectbox("Department", depts, key="tt_dept")
            with c2:
                sems = ["All"] + sorted(tt["semester"].dropna().unique().tolist())
                sem_f = st.selectbox("Semester", sems, key="tt_sem")
            with c3:
                secs = ["All"] + sorted(tt["section"].dropna().unique().tolist())
                sec_f = st.selectbox("Section", secs, key="tt_sec")
            with c4:
                days = ["All", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
                day_f = st.selectbox("Day", days, key="tt_day")

            filtered = tt.copy()
            if dept_f != "All": filtered = filtered[filtered["department"] == dept_f]
            if sem_f  != "All": filtered = filtered[filtered["semester"]   == sem_f]
            if sec_f  != "All": filtered = filtered[filtered["section"]    == sec_f]
            if day_f  != "All": filtered = filtered[filtered["day"]        == day_f]

            st.markdown(f"<div style='font-size:13px;color:#8898aa;margin:8px 0;'>"
                        f"Showing {len(filtered)} slots</div>", unsafe_allow_html=True)
            st.dataframe(filtered, use_container_width=True, hide_index=True)

# EMAIL ALERTS 
    elif menu == "Email Alerts":
        section_header("Email Alerts", "Send attendance warning emails to defaulter students")

        # Show setup instructions if email not configured
        import os
        if not db._cfg("EMAIL_SENDER"):
            st.warning("⚠️ Email not configured. Add EMAIL_SENDER and EMAIL_PASSWORD to your .env file (or Streamlit secrets).")
            st.code("""

# Get App Password from:
# Gmail → Settings → Security → 2-Step Verification → App Passwords
            """)

        # Load defaulters with emails
        defaulters = db.get_defaulters_with_email()

        if defaulters.empty:
            st.success("No defaulters found! All students are above 75% attendance.")
        else:
            st.error(f"{len(defaulters)} students are below 75% attendance.")
            st.dataframe(defaulters, use_container_width=True, hide_index=True)

            st.markdown("---")

            col1, col2 = st.columns(2)

            # Send to ALL defaulters
            with col1:
                if st.button("Send Alert to ALL Defaulters", use_container_width=True):
                    sent = 0
                    failed = 0
                    for _, row in defaulters.iterrows():
                        if row["email"]:
                            success = db.send_defaulter_email(
                                row["email"],
                                row["student_name"],
                                row["avg_attendance"]
                            )
                            if success:
                                sent += 1
                            else:
                                failed += 1
                    db.insert_log("Admin", f"Sent defaulter email alerts: {sent} sent, {failed} failed")
                    if sent > 0:
                        st.success(f"Emails sent to {sent} students!")
                    if failed > 0:
                        st.warning(f"{failed} emails failed. Check your .env email settings.")

            # Send to ONE student by enrollment number
            with col2:
                enroll = st.text_input("Or enter Enrollment Number to send to one student")
                if st.button("Send to This Student", use_container_width=True):
                    match = defaulters[defaulters["enrollment_number"] == enroll]
                    if match.empty:
                        st.warning("Student not found in defaulter list.")
                    else:
                        row = match.iloc[0]
                        success = db.send_defaulter_email(
                            row["email"],
                            row["student_name"],
                            row["avg_attendance"]
                        )
                        if success:
                            st.success(f"Email sent to {row['student_name']}!")
                        else:
                            st.error("Email failed. Check your .env settings.")

# =========================================================
# LOGOUT
# =========================================================
    elif menu == "Logout":
        st.session_state.logged_in = False
        st.session_state.role = None
        st.rerun()