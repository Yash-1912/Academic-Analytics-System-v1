import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import db
from datetime import datetime


FACULTY_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&display=swap');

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

p, span, div, label, li, td, th, a, h1, h2, h3, h4, h5, h6 {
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

section[data-testid="stSidebar"] .stRadio > label,
section[data-testid="stSidebar"] .stRadio > label p {
    font-size: 10px !important; font-weight: 700 !important;
    letter-spacing: 0.1em !important; text-transform: uppercase !important;
    color: #8898aa !important; padding: 0 20px !important;
    margin-bottom: 4px !important; display: block !important;
}
section[data-testid="stSidebar"] .stRadio > div { gap: 2px !important; }
section[data-testid="stSidebar"] .stRadio > div > label {
    padding: 10px 20px !important; border-radius: 0 !important;
    font-size: 13.5px !important; font-weight: 500 !important;
    color: #1a1f36 !important; background: transparent !important;
    border: none !important; border-left: 3px solid transparent !important;
    width: 100% !important; cursor: pointer !important; transition: all 0.15s !important;
}
section[data-testid="stSidebar"] .stRadio > div > label *,
section[data-testid="stSidebar"] .stRadio > div > label p,
section[data-testid="stSidebar"] .stRadio > div > label span,
section[data-testid="stSidebar"] .stRadio > div > label div {
    color: inherit !important; font-size: 13.5px !important; font-weight: inherit !important;
}
section[data-testid="stSidebar"] .stRadio > div > label > div:first-child { display: none !important; }
section[data-testid="stSidebar"] .stRadio > div > label:hover {
    background: #f0f4ff !important; color: #1a3a8f !important;
    border-left: 3px solid #c7d3f5 !important;
}
section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) {
    background: #eef2ff !important; color: #1a3a8f !important;
    border-left: 3px solid #1a3a8f !important; font-weight: 600 !important;
}
section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) * {
    color: #1a3a8f !important;
}

/* ── HIDE SIDEBAR COLLAPSE BUTTON ── */
[data-testid="collapsedControl"]                 { display: none !important; }
[data-testid="stSidebarCollapseButton"]          { display: none !important; }
button[data-testid="baseButton-headerNoPadding"] { display: none !important; }
section[data-testid="stSidebar"] {
    min-width: 240px !important; max-width: 240px !important;
    transform: none !important;
}
section[data-testid="stSidebar"][aria-expanded="false"] {
    margin-left: 0 !important; transform: translateX(0) !important;
}

h1 { font-size: 24px !important; font-weight: 700 !important; color: #1a1f36 !important; margin-bottom: 4px !important; }
h2, h3 { color: #1a1f36 !important; }

[data-testid="stMetric"] {
    background: #ffffff !important; border: 1px solid #e8ecf0 !important;
    border-radius: 12px !important; padding: 20px 24px !important;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05) !important;
}
[data-testid="stMetricLabel"] p {
    font-size: 12px !important; font-weight: 600 !important; color: #8898aa !important;
    text-transform: uppercase !important; letter-spacing: 0.07em !important;
}
[data-testid="stMetricValue"] { font-size: 28px !important; font-weight: 700 !important; color: #1a3a8f !important; }

div[data-testid="stTextInput"] label,
div[data-testid="stSelectbox"] label,
div[data-testid="stDateInput"] label,
div[data-testid="stFileUploader"] label {
    font-size: 11.5px !important; font-weight: 600 !important;
    color: #5a6a7e !important; text-transform: uppercase !important; letter-spacing: 0.07em !important;
}
div[data-testid="stTextInput"] input {
    background: #f8fafc !important; border: 1px solid #e2e8f0 !important;
    border-radius: 8px !important; font-size: 14px !important; color: #1a1f36 !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #1a3a8f !important;
    box-shadow: 0 0 0 3px rgba(26,58,143,0.08) !important; background: #ffffff !important;
}
div[data-testid="stTextInput"] input::placeholder { color: #a0aec0 !important; }

div[data-testid="stDateInput"] input,
div[data-testid="stDateInput"] > div > div {
    background: #f8fafc !important; color: #1a1f36 !important;
    border: 1px solid #e2e8f0 !important; border-radius: 8px !important;
}

div[data-baseweb="select"] > div {
    background: #f8fafc !important; border-color: #e2e8f0 !important;
    border-radius: 8px !important; color: #1a1f36 !important;
}
div[data-baseweb="select"] span, div[data-baseweb="select"] div,
div[data-baseweb="select"] p { color: #1a1f36 !important; font-size: 14px !important; }
[data-testid="stSelectboxVirtualDropdown"] * { color: #1a1f36 !important; background: #ffffff !important; }

div[data-testid="stRadio"] > label,
div[data-testid="stRadio"] > label p {
    color: #5a6a7e !important; font-size: 11.5px !important;
    font-weight: 600 !important; text-transform: uppercase !important; letter-spacing: 0.07em !important;
}
div[data-testid="stRadio"] > div > label { color: #1a1f36 !important; }
div[data-testid="stRadio"] > div > label p,
div[data-testid="stRadio"] > div > label span,
div[data-testid="stRadio"] > div > label div { color: #1a1f36 !important; }

/* ── CHECKBOX CARDS ── */
div[data-testid="stCheckbox"] input { display: none !important; }
div[data-testid="stCheckbox"] label {
    display: flex !important; align-items: center !important; gap: 12px !important;
    background: #ffffff !important; border: 1.5px solid #e2e8f0 !important;
    border-radius: 10px !important; padding: 12px 18px !important;
    cursor: pointer !important; transition: all 0.15s ease !important;
    margin-bottom: 6px !important; width: 100% !important;
}
div[data-testid="stCheckbox"] label:hover { border-color: #1a3a8f !important; background: #f0f4ff !important; }
div[data-testid="stCheckbox"]:has(input:checked) label { background: #f0fdf4 !important; border-color: #16a34a !important; }
div[data-testid="stCheckbox"] label p,
div[data-testid="stCheckbox"] label span { font-size: 13.5px !important; font-weight: 500 !important; color: #1a1f36 !important; margin: 0 !important; }
div[data-testid="stCheckbox"]:has(input:checked) label p,
div[data-testid="stCheckbox"]:has(input:checked) label span { color: #15803d !important; }
div[data-testid="stCheckbox"] label > div:first-child { display: none !important; }

[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    border: 1px solid #e8ecf0 !important; border-radius: 12px !important; overflow: hidden !important;
}
[data-testid="stDataFrame"] *, [data-testid="stDataEditor"] * { color: #1a1f36 !important; }
[data-testid="stDataFrame"] th, [data-testid="stDataEditor"] th {
    background: #f8fafc !important; color: #5a6a7e !important;
    font-size: 11px !important; font-weight: 700 !important;
}
[data-testid="stDataFrame"] td, [data-testid="stDataEditor"] td { color: #1a1f36 !important; font-size: 13px !important; }

[data-testid="stFileUploader"] {
    background: #f8fafc !important; border: 2px dashed #dde3ee !important;
    border-radius: 12px !important; padding: 16px !important;
}
[data-testid="stFileUploader"] * { color: #1a1f36 !important; }
[data-testid="stFileUploader"] small, [data-testid="stFileUploader"] span { color: #8898aa !important; }

div[data-testid="stButton"] > button {
    background: #1a3a8f !important; color: #ffffff !important;
    border: none !important; border-radius: 8px !important;
    font-size: 13.5px !important; font-weight: 600 !important; padding: 10px 22px !important;
    letter-spacing: 0.02em !important; transition: all 0.2s !important;
    box-shadow: 0 2px 6px rgba(26,58,143,0.2) !important;
}
div[data-testid="stButton"] > button:hover {
    background: #0f2460 !important; box-shadow: 0 4px 14px rgba(26,58,143,0.3) !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button * { color: #ffffff !important; }

div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 13px !important; }
div[data-testid="stAlert"] * { font-size: 13px !important; }

/* ── DATAFRAME LIGHT THEME ── */
[data-testid="stDataFrame"] > div, [data-testid="stDataEditor"] > div {
    background: #ffffff !important; border-radius: 12px !important;
    border: 1px solid #e8ecf0 !important; box-shadow: 0 1px 4px rgba(0,0,0,0.05) !important;
    overflow: hidden !important;
}
[data-testid="stDataFrame"] iframe, [data-testid="stDataEditor"] iframe { background: #ffffff !important; }

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #f1f5f9; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 99px; }
</style>
"""


def section_header(title, subtitle=""):
    sub = f'<p style="font-size:13px;color:#8898aa;margin:2px 0 20px 0;font-family:DM Sans,sans-serif;">{subtitle}</p>' if subtitle else '<div style="margin-bottom:20px;"></div>'
    st.markdown(f'<h1 style="margin:0 0 4px 0;color:#1a1f36;font-family:DM Sans,sans-serif;">{title}</h1>{sub}', unsafe_allow_html=True)


def info_card(label, value, color="#1a3a8f", icon="", sub=""):
    st.markdown(f"""
    <div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                padding:22px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);
                border-left:4px solid {color};">
        <div style="font-size:11px;font-weight:700;color:#8898aa;text-transform:uppercase;
                    letter-spacing:0.08em;margin-bottom:8px;font-family:'DM Sans',sans-serif;">
            {icon}&nbsp;{label}</div>
        <div style="font-size:32px;font-weight:700;color:{color};letter-spacing:-0.5px;
                    font-family:'DM Sans',sans-serif;">{value}</div>
        <div style="font-size:11px;color:#8898aa;margin-top:6px;font-family:'DM Sans',sans-serif;">{sub}</div>
    </div>""", unsafe_allow_html=True)


def faculty_login():
    if "faculty_logged_in" not in st.session_state:
        st.session_state.faculty_logged_in = False
    st.subheader("Faculty Login")
    username = st.text_input("Username", key="fac_user")
    password = st.text_input("Password", type="password", key="fac_pass")
    if st.button("Login", key="fac_login_btn"):
        if db.check_faculty_login(username, password):
            st.session_state.faculty_logged_in = True
            st.session_state.faculty_username = username
            st.toast("Login Successful", icon="✅")
        else:
            st.error("Invalid Credentials")
    if st.session_state.faculty_logged_in:
        faculty_dashboard()


def faculty_dashboard():
    st.markdown(FACULTY_CSS, unsafe_allow_html=True)

    # ── Check if this is a Super Faculty ──
    if db.is_super_faculty(st.session_state.faculty_username):
        super_faculty_dashboard()
    else:
        normal_faculty_dashboard()



def super_faculty_dashboard():

    import plotly.express as px

    SUPER_CSS = """
    <style>
    section[data-testid="stSidebar"] {
        background: #0f172a !important;
        border-right: none !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label {
        color: rgba(255,255,255,0.75) !important;
        border-left: 3px solid transparent !important;
        padding: 10px 20px !important;
        font-size: 13.5px !important;
        font-weight: 500 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label * {
        color: rgba(255,255,255,0.75) !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label:hover {
        background: rgba(255,255,255,0.08) !important;
        color: #ffffff !important;
        border-left: 3px solid #6366f1 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label:hover * {
        color: #ffffff !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) {
        background: rgba(99,102,241,0.2) !important;
        color: #ffffff !important;
        border-left: 3px solid #6366f1 !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label:has(input:checked) * {
        color: #ffffff !important;
    }
    section[data-testid="stSidebar"] .stRadio > label {
        color: rgba(255,255,255,0.4) !important;
        padding: 0 20px !important;
        font-size: 10px !important;
        letter-spacing: 0.1em !important;
        text-transform: uppercase !important;
    }
    section[data-testid="stSidebar"] .stRadio > label * {
        color: rgba(255,255,255,0.4) !important;
    }
    </style>
    """
    st.markdown(SUPER_CSS, unsafe_allow_html=True)

    # Dark sidebar brand
    st.sidebar.markdown("""
    <div style="background:linear-gradient(135deg,#6366f1,#4338ca);
                padding:24px 20px 20px 20px;margin-bottom:8px;">
        <div style="font-size:13px;color:rgba(255,255,255,0.6);font-weight:500;
                    letter-spacing:0.08em;text-transform:uppercase;margin-bottom:4px;">
            Super Faculty</div>
        <div style="font-size:16px;font-weight:700;color:#ffffff;font-family:'DM Sans',sans-serif;">
             HOD Portal</div>
        <div style="margin-top:10px;background:rgba(255,255,255,0.15);border-radius:6px;
                    padding:5px 10px;font-size:11px;color:rgba(255,255,255,0.8);
                    display:inline-block;">Admin-Level Access</div>
    </div>
    """, unsafe_allow_html=True)

    menu = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "My Timetable", "All Students", "All Attendance",
         "Upload Bulk Attendance", "All Defaulters",
         "Upload Marks", "All Subjects", "Logout"]
    )

    # ── SUPER DASHBOARD ──
    if menu == "Dashboard":

        section_header("Super Faculty Dashboard",
                       "System-wide overview — all departments & semesters")

        students  = db.get_all_students()
        faculty_d = db.get_all_faculty()
        defaulters = db.get_all_defaulters_detailed()

        total_s   = len(students)
        total_f   = len(faculty_d)
        total_def = len(defaulters)
        total_dept = students['department'].nunique() if not students.empty else 0

        c1, c2, c3, c4 = st.columns(4)
        with c1: info_card("Total Students(All Departments)",    total_s,    "#6366f1")
        with c2: info_card("Total Faculty (All Departments)",     total_f,    "#0f6e56")
        with c3: info_card("Active Departments",       total_dept, "#0369a1")
        with c4: info_card("Defaulters(Below 75%)",        total_def,  "#dc2626")

        st.markdown("<div style='margin:24px 0 8px;'></div>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:18px 24px 4px;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;">Dept-wise Attendance</div>
                <div style="font-size:12px;color:#8898aa;margin-bottom:4px;">Avg % per department</div>
                </div>""", unsafe_allow_html=True)

            dept_att = db.get_all_attendance_summary()
            if not dept_att.empty:
                fig = px.bar(dept_att, x="department", y="avg_attendance",
                             color_discrete_sequence=["#6366f1"],
                             labels={"avg_attendance": "Avg Attendance %"})
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=10,b=10,l=10,r=10),
                    xaxis=dict(showgrid=False, tickfont=dict(size=12, color="#1a1f36")),
                    yaxis=dict(showgrid=True, gridcolor="#f0f4f8",
                               tickfont=dict(size=12, color="#1a1f36"), range=[0,100]),
                    font=dict(family="DM Sans", color="#1a1f36"), bargap=0.35
                )
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No attendance data available")

        with col2:
            st.markdown("""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:18px 24px 4px;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;">Semester-wise Attendance</div>
                <div style="font-size:12px;color:#8898aa;margin-bottom:4px;">Avg % per semester</div>
                </div>""", unsafe_allow_html=True)

            sem_att = db.get_semester_wise_attendance()
            if not sem_att.empty:
                fig2 = px.line(sem_att, x="semester", y="avg_attendance",
                               markers=True, color_discrete_sequence=["#6366f1"])
                fig2.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=10,b=10,l=10,r=10),
                    xaxis=dict(showgrid=False, tickfont=dict(size=12, color="#1a1f36")),
                    yaxis=dict(showgrid=True, gridcolor="#f0f4f8",
                               tickfont=dict(size=12, color="#1a1f36"), range=[0,100]),
                    font=dict(family="DM Sans", color="#1a1f36")
                )
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No semester data available")

                
        # ── Super Faculty quick charts ──
        import plotly.graph_objects as go
        dept_marks  = db.get_dept_marks_summary()
        result_data = db.get_overall_result_summary()

        st.markdown("<div style='margin:24px 0 8px 0;'></div>", unsafe_allow_html=True)
        st.markdown('<div style="font-size:15px;font-weight:700;color:#1a1f36;margin-bottom:14px;">Quick Analytics</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)

        with col1:
            if not dept_marks.empty:
                fig1 = go.Figure(go.Bar(
                    x=dept_marks["department"],
                    y=dept_marks["avg_marks"],
                    marker_color="#6366f1",
                    text=[f"{v}" for v in dept_marks["avg_marks"]],
                    textposition="outside"
                ))
                fig1.update_layout(
                    title="Avg Marks by Dept",
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=36,b=4,l=4,r=4), height=220,
                    yaxis=dict(gridcolor="#f0f4f8", showgrid=False),
                    xaxis=dict(tickfont=dict(size=9)),
                    font=dict(family="DM Sans", size=11, color="#1a1f36"),
                    showlegend=False, bargap=0.4
                )
                st.plotly_chart(fig1, use_container_width=True)

        with col2:
            if not result_data.empty:
                fig2 = go.Figure(go.Pie(
                    labels=result_data["result_status"],
                    values=result_data["count"],
                    hole=0.65,
                    marker_colors=[{"Pass":"#16a34a","Fail":"#dc2626"}.get(l,"#f59e0b") for l in result_data["result_status"]],
                    textinfo="percent",
                    textfont=dict(size=11)
                ))
                fig2.update_layout(
                    title="Pass / Fail",
                    paper_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=36,b=4,l=4,r=4), height=220,
                    font=dict(family="DM Sans", size=11, color="#1a1f36"),
                    showlegend=False
                )
                st.plotly_chart(fig2, use_container_width=True)

        with col3:
            dept_att = db.get_all_attendance_summary()
            if not dept_att.empty:
                fig3 = go.Figure(go.Bar(
                    x=dept_att["department"],
                    y=dept_att["avg_attendance"],
                    marker_color=["#16a34a" if x >= 75 else "#dc2626" for x in dept_att["avg_attendance"]],
                    text=[f"{v}%" for v in dept_att["avg_attendance"]],
                    textposition="outside"
                ))
                fig3.update_layout(
                    title="Avg Attendance by Dept",
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=36,b=4,l=4,r=4), height=220,
                    yaxis=dict(range=[0,115], showgrid=False),
                    xaxis=dict(tickfont=dict(size=9)),
                    font=dict(family="DM Sans", size=11, color="#1a1f36"),
                    showlegend=False, bargap=0.4
                )
                st.plotly_chart(fig3, use_container_width=True)

        if st.button("See Full Dashboard →", key="super_full_dash"):
            st.session_state["show_full_super_dashboard"] = True
            st.rerun()

        if st.session_state.get("show_full_super_dashboard"):
            st.markdown("---")
            st.markdown('<div style="font-size:16px;font-weight:700;color:#1a1f36;margin-bottom:16px;">Full HOD Dashboard</div>', unsafe_allow_html=True)
            if st.button("✕ Close", key="close_super_dash"):
                st.session_state["show_full_super_dashboard"] = False
                st.rerun()
            c1, c2 = st.columns(2)
            with c1:
                if not dept_marks.empty:
                    fig_f1 = go.Figure(go.Bar(
                        x=dept_marks["department"], y=dept_marks["avg_marks"],
                        marker_color="#6366f1",
                        text=[f"{v}" for v in dept_marks["avg_marks"]],
                        textposition="outside"
                    ))
                    fig_f1.update_layout(title="Avg Marks by Department",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        font=dict(family="DM Sans", color="#1a1f36"),
                        yaxis=dict(gridcolor="#f0f4f8"), showlegend=False, bargap=0.4)
                    st.plotly_chart(fig_f1, use_container_width=True)
            with c2:
                if not result_data.empty:
                    fig_f2 = go.Figure(go.Pie(
                        labels=result_data["result_status"], values=result_data["count"],
                        hole=0.6, marker_colors=[{"Pass":"#16a34a","Fail":"#dc2626"}.get(l,"#f59e0b") for l in result_data["result_status"]],
                        textinfo="label+percent", textfont=dict(size=12)
                    ))
                    fig_f2.update_layout(title="Overall Pass / Fail",
                        paper_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        font=dict(family="DM Sans", color="#1a1f36"), showlegend=False)
                    st.plotly_chart(fig_f2, use_container_width=True)

    # ── MY TIMETABLE (Super Faculty) ──
    elif menu == "My Timetable":
        _render_timetable_page()

    # ── ALL STUDENTS ──
    elif menu == "All Students":

        section_header("All Students", "View all students across all departments")

        students = db.get_all_students()

        if not students.empty:
            # Filter row
            c1, c2, c3 = st.columns(3)
            with c1:
                depts = ["All"] + sorted(students["department"].dropna().unique().tolist())
                dept_filter = st.selectbox("Filter by Department", depts)
            with c2:
                sems = ["All"] + sorted(students["semester"].dropna().unique().tolist())
                sem_filter = st.selectbox("Filter by Semester", sems)
            with c3:
                secs = ["All"] + sorted(students["section"].dropna().unique().tolist())
                sec_filter = st.selectbox("Filter by Section", secs)

            filtered = students.copy()
            if dept_filter != "All":
                filtered = filtered[filtered["department"] == dept_filter]
            if sem_filter != "All":
                filtered = filtered[filtered["semester"] == sem_filter]
            if sec_filter != "All":
                filtered = filtered[filtered["section"] == sec_filter]

            st.markdown(f"<div style='font-size:13px;color:#8898aa;margin:8px 0;'>"
                        f"Showing {len(filtered)} students</div>", unsafe_allow_html=True)
            st.dataframe(filtered, use_container_width=True, hide_index=True)
        else:
            st.warning("No students found")



    elif menu == "All Attendance":

        section_header("All Attendance", "Subject-wise attendance across all departments")

        tab1, tab2 = st.tabs(["Subject Wise", "Department Wise"])

        with tab1:
            subj_att = db.get_subject_wise_attendance()
            if not subj_att.empty:
                st.dataframe(subj_att, use_container_width=True, hide_index=True)
            else:
                st.info("No attendance data available")

        with tab2:
            dept_att = db.get_all_attendance_summary()
            if not dept_att.empty:
                st.dataframe(dept_att, use_container_width=True, hide_index=True)
            else:
                st.info("No department data available")

    # ── UPLOAD BULK ATTENDANCE ──
    elif menu == "Upload Bulk Attendance":

        section_header("Upload Bulk Attendance",
                       "Upload attendance.csv for all students, all departments at once")

        components.html("""
        <div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:12px;
            padding:16px 20px;margin-bottom:16px;font-family:'DM Sans',sans-serif;">
            <div style="font-size:13px;font-weight:700;color:#4338ca;margin-bottom:6px;">
                Required CSV Columns:</div>
            <div style="font-size:13px;color:#4338ca;font-family:monospace;">
                attendance_id &nbsp;|&nbsp; student_id &nbsp;|&nbsp; subject_id &nbsp;|&nbsp;
                total_classes &nbsp;|&nbsp; attended_classes &nbsp;|&nbsp;
                attendance_percentage &nbsp;|&nbsp; semester &nbsp;|&nbsp; academic_year
            </div>
            <div style="font-size:11px;color:#6366f1;margin-top:8px;">
                Existing records will be updated automatically (no duplicates)
            </div>
        </div>""", height=110)

        file = st.file_uploader("Upload attendance.csv", type=["csv"])

        if file is not None:
            df = pd.read_csv(file)
            df = db.normalize_columns(df)
            df.columns = [c.strip().lower() for c in df.columns]

            c1, c2, c3 = st.columns(3)
            c1.metric("Total Records",   len(df))
            c2.metric("Total Classes",   int(df['total_classes'].sum())   if 'total_classes'    in df.columns else "—")
            c3.metric("Avg Attendance",  f"{round(df['attendance_percentage'].mean(), 1)}%" if 'attendance_percentage' in df.columns else "—")

            st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("<div style='margin:12px 0;'></div>", unsafe_allow_html=True)
            if st.button("Upload All Attendance"):
                db.insert_bulk_attendance_csv(df, st.session_state.faculty_username)
                db.insert_log("SuperFaculty",
                    f"{st.session_state.faculty_username} bulk uploaded {len(df)} attendance records")
                st.success(f"{len(df)} attendance records uploaded successfully!")

    # ── ALL DEFAULTERS ──
    elif menu == "All Defaulters":

        section_header("All Defaulters",
                       "Students below 75% attendance — all departments")

        data = db.get_all_defaulters_detailed()

        if not data.empty:

            c1, c2 = st.columns(2)
            with c1:
                depts = ["All"] + sorted(data["department"].dropna().unique().tolist())
                dept_f = st.selectbox("Filter by Department", depts)
            with c2:
                sems = ["All"] + sorted(data["semester"].dropna().unique().tolist())
                sem_f = st.selectbox("Filter by Semester", sems)

            filtered = data.copy()
            if dept_f != "All":
                filtered = filtered[filtered["department"] == dept_f]
            if sem_f != "All":
                filtered = filtered[filtered["semester"] == sem_f]

            components.html(f"""
            <div style="background:linear-gradient(135deg,#fef2f2,#fee2e2);
                border:1px solid #fecaca;border-radius:12px;padding:14px 20px;
                margin-bottom:12px;font-family:'DM Sans',sans-serif;">
                <div style="font-size:13px;font-weight:700;color:#dc2626;">
                    {len(filtered)} students below 75% attendance</div>
            </div>""", height=60)

            st.dataframe(filtered, use_container_width=True, hide_index=True)

        else:
            components.html("""
            <div style="background:linear-gradient(135deg,#f0fdf4,#dcfce7);
                border:1px solid #bbf7d0;border-radius:14px;padding:20px 24px;
                font-family:'DM Sans',sans-serif;">
                <div style="font-size:14px;font-weight:700;color:#15803d;">
                    No Defaulters Found!</div>
                <div style="font-size:12px;color:#16a34a;margin-top:4px;">
                    All students have attendance above 75%</div>
            </div>""", height=80)

    # ── UPLOAD MARKS ──
    elif menu == "Upload Marks":

        section_header("Upload Marks", "Upload marks for any subject across all departments")

        all_subjects = db.get_all_subjects()

        if all_subjects.empty:
            st.warning("No subjects found in the system.")
            return

        c1, c2 = st.columns(2)
        with c1:
            depts = sorted(all_subjects["department"].dropna().unique().tolist())
            dept_sel = st.selectbox("Select Department", depts)

        dept_subjects = all_subjects[all_subjects["department"] == dept_sel]

        with c2:
            subject_sel = st.selectbox("Select Subject", dept_subjects["subject_name"])

        subject_id = dept_subjects.loc[
            dept_subjects["subject_name"] == subject_sel, "subject_id"
        ].values[0]

        semester = db.get_subject_semester(subject_id)

        components.html(f"""
        <div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:10px;
            padding:12px 18px;margin:8px 0 12px;font-family:'DM Sans',sans-serif;
            display:flex;gap:32px;">
            <div>
                <div style="font-size:11px;color:#8898aa;font-weight:600;text-transform:uppercase;">
                    Subject ID</div>
                <div style="font-size:18px;font-weight:700;color:#4338ca;">{subject_id}</div>
            </div>
            <div>
                <div style="font-size:11px;color:#8898aa;font-weight:600;text-transform:uppercase;">
                    Semester</div>
                <div style="font-size:18px;font-weight:700;color:#4338ca;">{semester}</div>
            </div>
        </div>""", height=70)

        components.html("""
        <div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:12px;
            padding:14px 20px;margin-bottom:12px;font-size:13px;color:#4338ca;
            font-family:'DM Sans',sans-serif;">
            <b>CSV Format:</b>
            student_id, assignments, viva, internal_1, internal_2, final_exam
        </div>""", height=55)

        file = st.file_uploader("Upload Marks CSV", type=["csv"])

        if file is not None:
            df = pd.read_csv(file)
            df = db.normalize_columns(df)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
            if st.button("Save Marks"):
                db.insert_student_marks_bulk(df, subject_id, semester)
                db.insert_log("SuperFaculty",
                    f"{st.session_state.faculty_username} uploaded marks for {subject_sel}")
                st.success(f"Marks uploaded for {subject_sel}!")

    # ── ALL SUBJECTS ──
    elif menu == "All Subjects":

        section_header("All Subjects", "View all subjects across all departments")

        all_subjects = db.get_all_subjects()

        if not all_subjects.empty:
            c1, c2 = st.columns(2)
            with c1:
                depts = ["All"] + sorted(all_subjects["department"].dropna().unique().tolist())
                dept_f = st.selectbox("Filter by Department", depts)
            with c2:
                sems = ["All"] + sorted(all_subjects["semester"].dropna().unique().tolist())
                sem_f = st.selectbox("Filter by Semester", sems)

            filtered = all_subjects.copy()
            if dept_f != "All":
                filtered = filtered[filtered["department"] == dept_f]
            if sem_f != "All":
                filtered = filtered[filtered["semester"] == sem_f]

            st.markdown(f"<div style='font-size:13px;color:#8898aa;margin:8px 0;'>"
                        f"Showing {len(filtered)} subjects</div>", unsafe_allow_html=True)
            st.dataframe(filtered, use_container_width=True, hide_index=True)
        else:
            st.warning("No subjects found")

    # ── LOGOUT ──
    elif menu == "Logout":
        st.session_state.logged_in        = False
        st.session_state.faculty_logged_in = False
        st.session_state.role             = None
        st.rerun()


# TIMETABLE PAGE — shared by both normal & super faculty
def _render_timetable_page():
    """Renders the full My Timetable page — app-style card UI."""
    section_header("My Timetable", "Your weekly schedule at a glance")

    faculty_id = db.get_faculty_id(st.session_state.faculty_username)
    df         = db.get_faculty_timetable(faculty_id)
    now        = db.now_ist()
    today      = now.strftime("%A")

    # Badge colours for slot types
    TYPE_BADGE = {
        "LEC":   ("#b2ebf2", "#00838f"),
        "LAB":   ("#fce4ec", "#c62828"),
        "TUT":   ("#ede7f6", "#6a1b9a"),
        "OTHER": ("#f3e5f5", "#7b1fa2"),
    }
    DEFAULT_BADGE = ("#e8eaf6", "#3949ab")

    if df.empty:
        st.info("No timetable data found for your subjects. Ask the admin to upload the timetable.")
        return

    # ── Day selector strip ──
    days_order   = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    days_in_data = [d for d in days_order if d in df["day"].values]
    if not days_in_data:
        st.warning("No timetable data available.")
        return

    default_day = today if today in days_in_data else days_in_data[0]
    if "tt_selected_day" not in st.session_state:
        st.session_state.tt_selected_day = default_day

    # ── Day strip — show day name only (no date numbers) ──
    day_strip_cols = st.columns(len(days_in_data))
    for idx, day in enumerate(days_in_data):
        is_selected = (st.session_state.tt_selected_day == day)
        with day_strip_cols[idx]:
            if st.button(
                day,                          # ← full day name: "Monday", "Tuesday" …
                key=f"day_btn_{day}",
                use_container_width=True,
                type="primary" if is_selected else "secondary"
            ):
                st.session_state.tt_selected_day = day
                st.rerun()

    st.markdown("<div style='margin-bottom:16px;'></div>", unsafe_allow_html=True)

    selected_day = st.session_state.tt_selected_day
    day_df = df[df["day"] == selected_day].copy()

    def _parse_start(ts):
        try:
            return datetime.strptime(ts.split(" - ")[0].strip(), "%I:%M %p")
        except Exception:
            return datetime.min

    day_df = day_df.sort_values("time_slot", key=lambda c: c.apply(_parse_start))

    # ── RECESS boundaries (fixed, display-only) ──
    # Anything with start < 10:00 AM  → before first recess
    # Anything with start < 12:30 PM  → before second recess
    # We insert RECESS dividers based on the actual DB slots, not hardcoded keys.
    from datetime import datetime as _dt
    RECESS1_AFTER  = _dt.strptime("9:46 AM",  "%I:%M %p")   # after LAB slot
    RECESS2_AFTER  = _dt.strptime("12:06 PM", "%I:%M %p")   # after mid-morning lectures

    def _render_slot_card(row, TYPE_BADGE, DEFAULT_BADGE):
        stype        = str(row.get("type", "LEC")).upper()
        bg_b, tc_b   = TYPE_BADGE.get(stype, DEFAULT_BADGE)
        type_display = {"LEC":"Lecture","LAB":"Lab","TUT":"Tutorial","OTHER":"Other"}.get(stype, stype)
        subj         = row.get("subject_name", "")
        faculty_name = row.get("faculty_name", "")
        room         = row.get("room", "")
        sem          = row.get("semester", "")
        sec          = row.get("section", "")
        ts           = str(row.get("time_slot", ""))
        if " - " in ts:
            start_s, end_s = [p.strip() for p in ts.split(" - ", 1)]
        else:
            start_s, end_s = ts, ""
        time_label = f"{start_s}<br>to<br>{end_s}"
        meta_parts = []
        if faculty_name: meta_parts.append(faculty_name)
        if room:         meta_parts.append(room)
        if not meta_parts:
            meta_parts.append(f"Sem {sem} · Sec {sec}")
        else:
            meta_parts.append(f"Sem {sem} · Sec {sec}")
        meta_line = "<br>".join(meta_parts)
        return f"""
        <div style="display:flex;background:#ffffff;border:1px solid #eeeeee;
                    border-radius:14px;padding:16px 20px;margin:8px 0;
                    box-shadow:0 1px 4px rgba(0,0,0,0.04);font-family:'DM Sans',sans-serif;">
            <div style="min-width:80px;font-size:11px;font-weight:600;color:#9e9e9e;
                        line-height:1.6;text-align:right;padding-right:18px;
                        border-right:2px solid #f0f0f0;">
                {time_label}
            </div>
            <div style="padding-left:18px;flex:1;">
                <div style="margin-bottom:6px;">
                    <span style="background:{bg_b};color:{tc_b};font-size:11px;
                                 font-weight:700;padding:3px 10px;border-radius:20px;">
                        {type_display}
                    </span>
                </div>
                <div style="font-size:15px;font-weight:700;color:#1a1f36;margin-bottom:4px;">
                    {subj}
                </div>
                <div style="font-size:12px;color:#8898aa;line-height:1.7;">
                    {meta_line}
                </div>
            </div>
        </div>"""

    RECESS_HTML = """
    <div style="background:#f9fbe7;border-radius:10px;padding:12px 0;
                text-align:center;margin:8px 0;font-weight:700;
                font-size:13px;letter-spacing:0.12em;color:#afb42b;
                font-family:'DM Sans',sans-serif;">
        RECESS
    </div>"""

    # ── Build cards: walk sorted DB rows, inject RECESS dividers ──
    cards_html   = ""
    recess1_done = False
    recess2_done = False

    if day_df.empty:
        # No classes — still show the recess structure with empty slots
        cards_html += f"""
        <div style="display:flex;background:#ffffff;border:1px solid #eeeeee;
                    border-radius:14px;padding:16px 20px;margin:8px 0;
                    min-height:70px;align-items:center;font-family:'DM Sans',sans-serif;">
            <div style="padding-left:18px;font-size:13px;color:#bdbdbd;font-style:italic;">
                No classes scheduled for {selected_day}
            </div>
        </div>"""
    else:
        for _, row in day_df.iterrows():
            ts = str(row.get("time_slot", ""))
            try:
                slot_start = _dt.strptime(ts.split(" - ")[0].strip(), "%I:%M %p")
            except Exception:
                slot_start = _dt.min

            # Inject first RECESS before slots that start after LAB time
            if not recess1_done and slot_start >= RECESS1_AFTER:
                cards_html   += RECESS_HTML
                recess1_done  = True

            # Inject second RECESS before afternoon slots
            if not recess2_done and slot_start >= RECESS2_AFTER:
                cards_html   += RECESS_HTML
                recess2_done  = True

            cards_html += _render_slot_card(row, TYPE_BADGE, DEFAULT_BADGE)

        # If day has no slots past recess boundaries, still show both recesses
        if not recess1_done:
            cards_html += RECESS_HTML
        if not recess2_done:
            cards_html += RECESS_HTML

    total_cards_h = max(500, len(day_df) * 110 + 200)
    components.html(f"""
    <div style="font-family:'DM Sans',sans-serif;padding:4px 2px;">
        {cards_html}
    </div>""", height=total_cards_h, scrolling=True)

    # ── Summary stat cards (unchanged) ──
    st.markdown("<div style='margin:24px 0 8px;'></div>", unsafe_allow_html=True)
    total_slots = len(df)
    lec_slots   = len(df[df["type"] == "LEC"])
    lab_slots   = len(df[df["type"] == "LAB"])
    days_count  = df["day"].nunique()
    c1, c2, c3, c4 = st.columns(4)
    with c1: info_card("Total Slots / Week", total_slots, "#1a3a8f", "📅", "All scheduled slots")
    with c2: info_card("Lectures",           lec_slots,  "#0369a1", "📖", "LEC type slots")
    with c3: info_card("Labs",               lab_slots,  "#0f6e56", "🔬", "LAB type slots")
    with c4: info_card("Active Days",        days_count, "#7c3aed", "📆", "Days with classes")


# NORMAL FACULTY DASHBOARD (renamed from faculty_dashboard)
def normal_faculty_dashboard():

    # Sidebar brand
    st.sidebar.markdown("""
    <div style="background:#eef2ff;padding:22px 20px 18px 20px;margin-bottom:8px;
                border-bottom:2px solid #1a3a8f;">
        <div style="font-size:15px;font-weight:700;color:#1a3a8f;font-family:'DM Sans',sans-serif;">
            Academic Analytics</div>
        <div style="font-size:11px;color:#8898aa;margin-top:3px;text-transform:uppercase;
                    letter-spacing:0.05em;font-family:'DM Sans',sans-serif;">Faculty Portal</div>
    </div>""", unsafe_allow_html=True)

    menu = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "My Timetable", "My Classes", "View Students", "Student Profile",
         "Defaulters", "View Attendance", "Upload Marks", "Logout"]
    )

# DASHBOARD
    if menu == "Dashboard":

        # Toast
        if "toast_msg" in st.session_state:
            msg = st.session_state.pop("toast_msg")
            typ = st.session_state.pop("toast_type", "success")
            st.toast(msg, icon="✅" if typ == "success" else "❌")

        faculty_id = db.get_faculty_id(st.session_state.faculty_username)
        subjects   = db.get_faculty_subjects(faculty_id)
        total_subj = len(subjects) if not subjects.empty else 0
        now = db.now_ist()
        greeting   = "Good Morning" if now.hour < 12 else "Good Afternoon" if now.hour < 17 else "Good Evening"

        # Welcome Banner
        components.html(f"""
        <div style="background:linear-gradient(135deg,#0f6e56 0%,#16a34a 100%);
            border-radius:16px;padding:28px 32px;margin-bottom:4px;
            font-family:'DM Sans',sans-serif;box-shadow:0 4px 20px rgba(15,110,86,0.25);">
            <div style="font-size:13px;color:rgba(255,255,255,0.75);font-weight:500;margin-bottom:4px;">
                {greeting} </div>
            <div style="font-size:26px;font-weight:700;color:#ffffff;margin-bottom:6px;">
                {st.session_state.faculty_username}'s Dashboard</div>
            <div style="font-size:13px;color:rgba(255,255,255,0.65);">
                {now.strftime("%A, %d %B %Y")} &nbsp;·&nbsp; {now.strftime("%H:%M")}</div>
        </div>""", height=115)

        st.markdown("<div style='margin:12px 0 8px 0;'></div>", unsafe_allow_html=True)

        # Stat Cards
        c1, c2, c3 = st.columns(3)
        with c1: info_card("Subjects Assigned", total_subj, "#1a3a8f", "Your teaching load")
        with c2: info_card("Faculty ID", str(faculty_id) if faculty_id else "—", "#0f6e56", "🪪", "Your unique ID")
        with c3: info_card("Status", "Active", "#16a34a", "Currently teaching")

        st.markdown("<div style='margin:20px 0 8px 0;'></div>", unsafe_allow_html=True)

        # Subjects Table
        if not subjects.empty:
            rows = ""
            colors = ["#1a3a8f","#0f6e56","#7c3aed","#c2410c","#0369a1"]
            for i, (_, row) in enumerate(subjects.iterrows()):
                bg = colors[i % len(colors)]
                rows += f"""<tr>
                    <td style="padding:14px 16px;border-bottom:1px solid #f0f4f8;">
                        <div style="display:flex;align-items:center;gap:10px;">
                            <div style="width:34px;height:34px;border-radius:8px;background:{bg}18;
                                display:flex;align-items:center;justify-content:center;
                                font-size:13px;font-weight:700;color:{bg};flex-shrink:0;">
                                {row['subject_id'][-3:] if len(str(row['subject_id']))>=3 else row['subject_id']}
                            </div>
                            <div>
                                <div style="font-size:13px;color:#1a1f36;font-weight:600;
                                    font-family:'DM Sans',sans-serif;">{row['subject_name']}</div>
                                <div style="font-size:11px;color:#8898aa;font-family:'DM Sans',sans-serif;">
                                    ID: {row['subject_id']}</div>
                            </div>
                        </div>
                    </td>
                    <td style="padding:14px 16px;border-bottom:1px solid #f0f4f8;text-align:right;">
                        <span style="background:{bg}18;color:{bg};font-size:11px;font-weight:600;
                            padding:4px 12px;border-radius:20px;font-family:'DM Sans',sans-serif;">
                            Active</span>
                    </td></tr>"""

            components.html(f"""
            <div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                <div style="padding:18px 24px;border-bottom:1px solid #f0f4f8;
                    display:flex;justify-content:space-between;align-items:center;">
                    <div>
                        <div style="font-size:15px;font-weight:600;color:#1a1f36;">Subjects You Teach</div>
                        <div style="font-size:12px;color:#8898aa;margin-top:2px;">{total_subj} subjects assigned</div>
                    </div>
                </div>
                <table style="width:100%;border-collapse:collapse;">
                    <thead><tr style="background:#f8fafc;">
                        <th style="padding:10px 16px;font-size:11px;font-weight:700;color:#8898aa;
                            text-transform:uppercase;letter-spacing:0.07em;text-align:left;
                            border-bottom:1px solid #e8ecf0;">Subject</th>
                        <th style="padding:10px 16px;font-size:11px;font-weight:700;color:#8898aa;
                            text-transform:uppercase;letter-spacing:0.07em;text-align:right;
                            border-bottom:1px solid #e8ecf0;">Status</th>
                    </tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>""", height=min(450, total_subj * 68 + 110), scrolling=True)
        else:
            st.warning("No subjects assigned yet.")

        # ── 3 QUICK CHARTS + "See Full Dashboard" button ──
        import plotly.graph_objects as go
        faculty_id    = db.get_faculty_id(st.session_state.faculty_username)
        att_summary   = db.get_faculty_attendance_summary(faculty_id)
        marks_summary = db.get_faculty_marks_summary(faculty_id)

        st.markdown("<div style='margin:24px 0 8px 0;'></div>", unsafe_allow_html=True)
        st.markdown('<div style="font-size:15px;font-weight:700;color:#1a1f36;margin-bottom:14px;">📊 Quick Analytics</div>', unsafe_allow_html=True)

        if not att_summary.empty:
            col1, col2, col3 = st.columns(3)

            with col1:
                # Chart 1 — Avg attendance per subject
                colors = ["#16a34a" if x >= 75 else "#dc2626" for x in att_summary["avg_attendance"]]
                fig1 = go.Figure(go.Bar(
                    x=att_summary["subject_name"],
                    y=att_summary["avg_attendance"],
                    marker_color=colors,
                    text=[f"{v}%" for v in att_summary["avg_attendance"]],
                    textposition="outside"
                ))
                fig1.add_hline(y=75, line_dash="dash", line_color="#f59e0b")
                fig1.update_layout(
                    title="Avg Attendance %",
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=36,b=4,l=4,r=4), height=220,
                    yaxis=dict(range=[0,115], showgrid=False),
                    xaxis=dict(tickfont=dict(size=9), tickangle=-20),
                    font=dict(family="DM Sans", size=11, color="#1a1f36"),
                    showlegend=False, bargap=0.4
                )
                st.plotly_chart(fig1, use_container_width=True)

            with col2:
                # Chart 2 — Good vs Defaulter students donut
                if "defaulter_count" in att_summary.columns:
                    total_s = int(att_summary["total_students"].sum())
                    def_s   = int(att_summary["defaulter_count"].sum())
                    good_s  = total_s - def_s
                    fig2 = go.Figure(go.Pie(
                        labels=["Good (≥75%)", "Defaulters"],
                        values=[good_s, def_s],
                        hole=0.65,
                        marker_colors=["#16a34a","#dc2626"],
                        textinfo="percent",
                        textfont=dict(size=11)
                    ))
                    fig2.update_layout(
                        title="Student Standing",
                        paper_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=36,b=4,l=4,r=4), height=220,
                        font=dict(family="DM Sans", size=11, color="#1a1f36"),
                        showlegend=False
                    )
                    st.plotly_chart(fig2, use_container_width=True)

            with col3:
                # Chart 3 — Avg marks line
                if not marks_summary.empty:
                    fig3 = go.Figure(go.Scatter(
                        x=marks_summary["subject_name"],
                        y=marks_summary["avg_total_marks"],
                        mode="lines+markers+text",
                        text=[f"{v}" for v in marks_summary["avg_total_marks"]],
                        textposition="top center",
                        line=dict(color="#0f6e56", width=2),
                        marker=dict(size=7, color="#0f6e56"),
                        textfont=dict(size=10)
                    ))
                    fig3.update_layout(
                        title="Avg Marks",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=36,b=4,l=4,r=4), height=220,
                        xaxis=dict(tickfont=dict(size=9), tickangle=-20, showgrid=False),
                        yaxis=dict(gridcolor="#f0f4f8"),
                        font=dict(family="DM Sans", size=11, color="#1a1f36"),
                        showlegend=False
                    )
                    st.plotly_chart(fig3, use_container_width=True)

        # ── See Full Dashboard button ──
        st.markdown("<div style='margin:8px 0 4px 0;'></div>", unsafe_allow_html=True)
        if st.button("See Full Dashboard →", key="faculty_full_dash", use_container_width=False):
            st.session_state["show_full_faculty_dashboard"] = True
            st.rerun()

        # ── FULL DASHBOARD ──
        if st.session_state.get("show_full_faculty_dashboard"):
            st.markdown("---")
            st.markdown('<div style="font-size:16px;font-weight:700;color:#1a1f36;margin-bottom:16px;"> Full Teaching Analytics</div>', unsafe_allow_html=True)

            if st.button("✕ Close Dashboard", key="close_faculty_dash"):
                st.session_state["show_full_faculty_dashboard"] = False
                st.rerun()

            if not att_summary.empty:
                c1, c2 = st.columns(2)
                with c1:
                    # Full attendance bar with annotation
                    fig_f1 = go.Figure(go.Bar(
                        x=att_summary["subject_name"],
                        y=att_summary["avg_attendance"],
                        marker_color=["#16a34a" if x >= 75 else "#dc2626" for x in att_summary["avg_attendance"]],
                        text=[f"{v}%" for v in att_summary["avg_attendance"]],
                        textposition="outside"
                    ))
                    fig_f1.add_hline(y=75, line_dash="dash", line_color="#f59e0b",
                                     annotation_text="75% Min", annotation_position="top right")
                    fig_f1.update_layout(
                        title="Avg Attendance % by Subject",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        yaxis=dict(range=[0,115], gridcolor="#f0f4f8"),
                        xaxis=dict(tickangle=-20),
                        font=dict(family="DM Sans", color="#1a1f36"),
                        showlegend=False, bargap=0.4
                    )
                    st.plotly_chart(fig_f1, use_container_width=True)

                with c2:
                    # Students per subject bar
                    fig_f2 = go.Figure()
                    fig_f2.add_trace(go.Bar(
                        name="Total Students",
                        x=att_summary["subject_name"],
                        y=att_summary["total_students"],
                        marker_color="#1a3a8f"
                    ))
                    fig_f2.add_trace(go.Bar(
                        name="Defaulters",
                        x=att_summary["subject_name"],
                        y=att_summary["defaulter_count"],
                        marker_color="#dc2626"
                    ))
                    fig_f2.update_layout(
                        title="Total Students vs Defaulters",
                        barmode="group",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        font=dict(family="DM Sans", color="#1a1f36"),
                        xaxis=dict(tickangle=-20),
                        legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"),
                        bargap=0.3
                    )
                    st.plotly_chart(fig_f2, use_container_width=True)

            if not marks_summary.empty:
                fig_f3 = go.Figure(go.Bar(
                    x=marks_summary["subject_name"],
                    y=marks_summary["avg_total_marks"],
                    marker_color="#0f6e56",
                    text=[f"{v}" for v in marks_summary["avg_total_marks"]],
                    textposition="outside"
                ))
                fig_f3.update_layout(
                    title="Avg Total Marks per Subject",
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=40,b=10,l=10,r=10),
                    font=dict(family="DM Sans", color="#1a1f36"),
                    yaxis=dict(gridcolor="#f0f4f8"),
                    xaxis=dict(tickangle=-20),
                    showlegend=False, bargap=0.4
                )
                st.plotly_chart(fig_f3, use_container_width=True)

# MY TIMETABLE
    elif menu == "My Timetable":
        _render_timetable_page()




# MY CLASSES  (with timetable time-guard)
    elif menu == "My Classes":
        section_header("My Classes", "Take attendance — only during your scheduled time slot")

        faculty_id = db.get_faculty_id(st.session_state.faculty_username)
        semesters  = db.get_faculty_semesters(faculty_id)
        if len(semesters) == 0:
            st.warning("No semesters assigned"); return

        now = db.now_ist()
        today_name = now.strftime("%A")

        # ── Today's slots reminder banner ──
        today_slots = db.get_faculty_today_slots(faculty_id)
        if not today_slots.empty:
            slot_text = " &nbsp;·&nbsp; ".join(
                f"<b>{r['time_slot']}</b> — {r['subject_name']} "
                f"(Sem {r['semester']} Sec {r['section']} {r['type']})"
                for _, r in today_slots.iterrows()
            )
            components.html(f"""
            <div style="background:linear-gradient(135deg,#eef2ff,#f0fdf4);
                border:1px solid #c7d2fe;border-radius:14px;padding:14px 22px;
                margin-bottom:16px;font-family:'DM Sans',sans-serif;">
                <div style="font-size:13px;font-weight:700;color:#1a3a8f;margin-bottom:5px;">
                    Today ({today_name}) — Your Scheduled Slots</div>
                <div style="font-size:12px;color:#5a6a7e;">{slot_text}</div>
            </div>""", height=80)

        # ── Selection row ──
        components.html("""<div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
            padding:16px 24px;margin-bottom:16px;box-shadow:0 1px 4px rgba(0,0,0,0.05);
            font-family:'DM Sans',sans-serif;">
            <div style="font-size:13px;font-weight:600;color:#1a1f36;margin-bottom:2px;">🎯 Select Class</div>
            <div style="font-size:12px;color:#8898aa;">
                Attendance saves only during the scheduled time slot (±15 min buffer)</div>
            </div>""", height=72)

        c1, c2, c3, c4 = st.columns(4)
        with c1: semester = st.selectbox("Semester", semesters)
        with c2:
            sections = db.get_sections_for_faculty(faculty_id, semester)
            if len(sections) == 0: st.warning("No sections found for your department"); return
            section = st.selectbox("Section", sections)
        with c3:
            subjects = db.get_faculty_subjects(faculty_id)
            if subjects.empty: st.warning("No subjects assigned"); return
            subject_name = st.selectbox("Subject", subjects["subject_name"])
        with c4:
            date = st.date_input("Date", value=now.date())

        subject_id  = subjects.loc[subjects["subject_name"] == subject_name, "subject_id"].values[0]
        departments = db.get_department_for_faculty_subject(faculty_id, semester)
        dept_filter = departments[0] if departments else None
        students    = db.get_students_by_class(semester, section, department=dept_filter)

        st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)



        # TIME GUARD — block attendance outside scheduled slot
        allowed, reason, slot_info = db.is_attendance_allowed(
            faculty_id, subject_id, semester, section
        )

        if not allowed:
            components.html(f"""
            <div style="background:#fef2f2;border:1.5px solid #fca5a5;border-radius:14px;
                padding:22px 28px;font-family:'DM Sans',sans-serif;">
                <div style="font-size:16px;font-weight:700;color:#dc2626;margin-bottom:10px;">
                     Attendance Locked</div>
                <div style="font-size:13px;color:#7f1d1d;line-height:1.8;">
                    {reason.replace(chr(10), '<br>')}
                </div>
                <div style="margin-top:14px;padding-top:12px;border-top:1px solid #fecaca;
                    font-size:12px;color:#ef4444;">
                    Current time: <b>{now.strftime("%I:%M %p")}</b>
                    &nbsp;·&nbsp; Day: <b>{today_name}</b>
                </div>
            </div>""", height=200)
            return   # ← attendance UI completely blocked

        # Slot matched — show green unlock banner
        if slot_info:
            bg  = "#eef2ff" if slot_info.get("type") == "LEC" else "#f0fdf4"
            tc  = "#1a3a8f" if slot_info.get("type") == "LEC" else "#15803d"
            components.html(f"""
            <div style="background:{bg};border:1.5px solid {tc}55;border-radius:12px;
                padding:13px 22px;font-family:'DM Sans',sans-serif;margin-bottom:12px;
                display:flex;align-items:center;gap:16px;">
                <div style="font-size:22px;"></div>
                <div>
                    <div style="font-size:13px;font-weight:700;color:{tc};">
                        Attendance Unlocked — Active Slot</div>
                    <div style="font-size:12px;color:#5a6a7e;margin-top:3px;">
                        {slot_info['time_slot']} &nbsp;·&nbsp; {slot_info.get('type','—')}
                        &nbsp;·&nbsp; Current time: {now.strftime("%I:%M %p")}
                    </div>
                </div>
            </div>""", height=78)

        # Checkbox CSS
        st.markdown("""<style>
        div[data-testid="stCheckbox"] input { display: none !important; }
        div[data-testid="stCheckbox"] label {
            display: flex !important; align-items: center !important; gap: 12px !important;
            background: #ffffff !important; border: 1.5px solid #e2e8f0 !important;
            border-radius: 10px !important; padding: 12px 18px !important;
            cursor: pointer !important; transition: all 0.15s ease !important;
            margin-bottom: 6px !important; width: 100% !important; }
        div[data-testid="stCheckbox"] label:hover { border-color: #1a3a8f !important; background: #f0f4ff !important; }
        div[data-testid="stCheckbox"]:has(input:checked) label { background: #f0fdf4 !important; border-color: #16a34a !important; }
        div[data-testid="stCheckbox"] label p,
        div[data-testid="stCheckbox"] label span { font-size: 13.5px !important; font-weight: 500 !important; color: #1a1f36 !important; margin: 0 !important; }
        div[data-testid="stCheckbox"]:has(input:checked) label p,
        div[data-testid="stCheckbox"]:has(input:checked) label span { color: #15803d !important; }
        div[data-testid="stCheckbox"] label > div:first-child { display: none !important; }
        </style>""", unsafe_allow_html=True)

        if students.empty:
            st.warning("No students found for this class.")
        else:
            total = len(students)
            components.html(f"""
            <div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                padding:16px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);margin-bottom:12px;
                display:flex;align-items:center;justify-content:space-between;
                font-family:'DM Sans',sans-serif;">
                <div>
                    <div style="font-size:14px;font-weight:600;color:#1a1f36;"> Mark Attendance</div>
                    <div style="font-size:12px;color:#8898aa;margin-top:2px;">
                         Checked = <b style="color:#16a34a;">Present</b> &nbsp;|&nbsp;
                        Unchecked = <b style="color:#dc2626;">Absent</b></div>
                </div>
                <div style="background:#eef2ff;border-radius:8px;padding:8px 16px;text-align:center;">
                    <div style="font-size:20px;font-weight:700;color:#1a3a8f;">{total}</div>
                    <div style="font-size:10px;color:#8898aa;text-transform:uppercase;letter-spacing:0.06em;">Students</div>
                </div>
            </div>""", height=80)

            student_list = list(students.iterrows())
            for i in range(0, len(student_list), 3):
                cols = st.columns(3)
                for j, col in enumerate(cols):
                    if i + j < len(student_list):
                        _, row = student_list[i + j]
                        with col:
                            st.checkbox(
                                f"✓  {row['enrollment_number']}  —  {row['student_name']}",
                                value=True, key=f"att_{row['student_id']}"
                            )

            attendance = {
                row["student_id"]: ("Present" if st.session_state.get(f"att_{row['student_id']}", True) else "Absent")
                for _, row in students.iterrows()
            }
            present_count = sum(1 for v in attendance.values() if v == "Present")
            absent_count  = total - present_count

            st.markdown("<div style='margin:16px 0 8px 0;'></div>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            with c1: info_card("Total Students", total,         "#1a3a8f", "In this class")
            with c2: info_card("Present",        present_count, "#16a34a", "Marked present")
            with c3: info_card("Absent",         absent_count,  "#dc2626", "Marked absent")

            st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)

            if st.button("💾 Save Attendance", use_container_width=True):
                final = {
                    row["student_id"]: ("Present" if st.session_state.get(f"att_{row['student_id']}", True) else "Absent")
                    for _, row in students.iterrows()
                }
                fp = sum(1 for v in final.values() if v == "Present")
                fa = total - fp
                try:
                    per_day = db.get_sessions_per_day(subject_id, semester, section, date)
                    saved = [db.insert_daily_attendance(sid, subject_id, semester, section, date, status, per_day)
                             for sid, status in final.items()]
                except Exception as e:
                    st.error(f"Could not save attendance: {e}")
                    return
                if not any(saved):
                    st.warning(f" Attendance for {subject_name} on {date} is already saved — nothing was added.")
                    return
                db.insert_log("Faculty",
                    f"{st.session_state.faculty_username} took attendance for {subject_name} — {fp} Present, {fa} Absent")
                st.session_state["att_saved"] = {"total": total, "present": fp, "absent": fa}
                st.rerun()

            if "att_saved" in st.session_state:
                s = st.session_state["att_saved"]
                components.html(f"""
                <div style="background:linear-gradient(135deg,#f0fdf4,#dcfce7);border:1px solid #bbf7d0;
                    border-radius:14px;padding:20px 28px;font-family:'DM Sans',sans-serif;">
                    <div style="font-size:16px;font-weight:700;color:#15803d;margin-bottom:12px;">
                        Attendance Saved Successfully!</div>
                    <div style="display:flex;gap:32px;">
                        <div style="text-align:center;">
                            <div style="font-size:24px;font-weight:700;color:#1a3a8f;">{s['total']}</div>
                            <div style="font-size:11px;color:#8898aa;text-transform:uppercase;letter-spacing:0.06em;">Total</div>
                        </div>
                        <div style="text-align:center;">
                            <div style="font-size:24px;font-weight:700;color:#16a34a;">{s['present']}</div>
                            <div style="font-size:11px;color:#8898aa;text-transform:uppercase;letter-spacing:0.06em;">Present</div>
                        </div>
                        <div style="text-align:center;">
                            <div style="font-size:24px;font-weight:700;color:#dc2626;">{s['absent']}</div>
                            <div style="font-size:11px;color:#8898aa;text-transform:uppercase;letter-spacing:0.06em;">Absent</div>
                        </div>
                    </div>
                </div>""", height=130)
                del st.session_state["att_saved"]

# VIEW STUDENTS
    elif menu == "View Students":
        section_header("👨‍🎓 View Students", "Students from your assigned semesters and sections only")

        faculty_id = db.get_faculty_id(st.session_state.faculty_username)
        semesters  = db.get_faculty_semesters(faculty_id)

        if not semesters:
            st.warning("No semesters assigned to you.")
        else:
            # ── Pill radio CSS ──
            st.markdown("""
            <style>
            .pill-radio [data-testid="stRadio"] > label { display: none !important; }
            .pill-radio [data-testid="stRadio"] > div {
                display: flex !important; flex-direction: row !important;
                gap: 10px !important; width: 100% !important; margin-bottom: 0 !important;
            }
            .pill-radio [data-testid="stRadio"] > div > label {
                flex: 1 !important; background: #eef2ff !important;
                border: 2px solid #c7d2fe !important; border-radius: 10px !important;
                padding: 0 !important; height: 48px !important;
                display: flex !important; align-items: center !important;
                justify-content: center !important; font-size: 14px !important;
                font-weight: 600 !important; color: #1a3a8f !important;
                cursor: pointer !important; transition: all 0.15s !important;
            }
            .pill-radio [data-testid="stRadio"] > div > label > div:first-child { display: none !important; }
            .pill-radio [data-testid="stRadio"] > div > label > div { color: inherit !important; }
            .pill-radio [data-testid="stRadio"] > div > label:has(input:checked) {
                background: #1a3a8f !important; border-color: #1a3a8f !important; color: #ffffff !important;
            }
            .pill-radio [data-testid="stRadio"] > div > label:hover { background: #dde6ff !important; border-color: #1a3a8f !important; }
            .pill-radio [data-testid="stRadio"] > div > label:has(input:checked):hover { background: #1a3a8f !important; }

            .pill-radio-green [data-testid="stRadio"] > label { display: none !important; }
            .pill-radio-green [data-testid="stRadio"] > div {
                display: flex !important; flex-direction: row !important;
                gap: 10px !important; width: 100% !important; margin-bottom: 0 !important;
            }
            .pill-radio-green [data-testid="stRadio"] > div > label {
                flex: 1 !important; background: #f0fdf4 !important;
                border: 2px solid #bbf7d0 !important; border-radius: 10px !important;
                padding: 0 !important; height: 48px !important;
                display: flex !important; align-items: center !important;
                justify-content: center !important; font-size: 14px !important;
                font-weight: 600 !important; color: #0f6e56 !important;
                cursor: pointer !important; transition: all 0.15s !important;
            }
            .pill-radio-green [data-testid="stRadio"] > div > label > div:first-child { display: none !important; }
            .pill-radio-green [data-testid="stRadio"] > div > label > div { color: inherit !important; }
            .pill-radio-green [data-testid="stRadio"] > div > label:has(input:checked) {
                background: #0f6e56 !important; border-color: #0f6e56 !important; color: #ffffff !important;
            }
            .pill-radio-green [data-testid="stRadio"] > div > label:hover { background: #dcfce7 !important; border-color: #0f6e56 !important; }
            .pill-radio-green [data-testid="stRadio"] > div > label:has(input:checked):hover { background: #0f6e56 !important; }
            </style>""", unsafe_allow_html=True)

            # ── STEP 1: Semester ──
            st.markdown("""<div style="font-size:12px;font-weight:700;color:#5a6a7e;
                text-transform:uppercase;letter-spacing:0.07em;margin-bottom:10px;">
                Select Semester</div>""", unsafe_allow_html=True)

            if "vs_semester" not in st.session_state or st.session_state.vs_semester not in semesters:
                st.session_state.vs_semester = semesters[0]

            sem_labels = [f"Semester {s}" for s in semesters]
            cur_sem_label = f"Semester {st.session_state.vs_semester}"

            st.markdown('<div class="pill-radio">', unsafe_allow_html=True)
            sel_sem_label = st.radio("Semester", sem_labels,
                index=sem_labels.index(cur_sem_label), horizontal=True, key="vs_sem_radio")
            st.markdown('</div>', unsafe_allow_html=True)

            new_sem = int(sel_sem_label.split()[-1])
            if new_sem != st.session_state.vs_semester:
                st.session_state.vs_semester = new_sem
                st.session_state.vs_section  = None
                st.rerun()

            selected_sem = st.session_state.vs_semester
            st.markdown("<div style='margin:14px 0 4px;'></div>", unsafe_allow_html=True)

            # ── STEP 2: Section (only sections faculty teaches in) ──
            sections = db.get_sections_for_faculty(faculty_id, selected_sem)

            if not sections:
                components.html(f"""
                <div style="background:#fefce8;border:1px solid #fde68a;border-radius:10px;
                    padding:14px 20px;font-family:'DM Sans',sans-serif;">
                    <div style="font-size:13px;color:#92400e;font-weight:600;">
                         No sections found for Semester {selected_sem}</div>
                </div>""", height=55)
            else:
                st.markdown("""<div style="font-size:12px;font-weight:700;color:#5a6a7e;
                    text-transform:uppercase;letter-spacing:0.07em;margin-bottom:10px;">
                    Select Section</div>""", unsafe_allow_html=True)

                if "vs_section" not in st.session_state or st.session_state.vs_section not in sections:
                    st.session_state.vs_section = sections[0]

                sec_labels = [f"Section {s}" for s in sections]
                cur_sec_label = f"Section {st.session_state.vs_section}"

                st.markdown('<div class="pill-radio-green">', unsafe_allow_html=True)
                sel_sec_label = st.radio("Section", sec_labels,
                    index=sec_labels.index(cur_sec_label), horizontal=True, key="vs_sec_radio")
                st.markdown('</div>', unsafe_allow_html=True)

                new_sec = sel_sec_label.split()[-1]
                if new_sec != st.session_state.vs_section:
                    st.session_state.vs_section = new_sec
                    st.rerun()

                selected_sec = st.session_state.vs_section
                st.markdown("<div style='margin:14px 0;'></div>", unsafe_allow_html=True)

                # ── STEP 3: Show students (filtered by faculty's department) ──
                departments = db.get_department_for_faculty_subject(faculty_id, selected_sem)
                dept_filter = departments[0] if len(departments) == 1 else None

                students = db.get_students_by_class_full(selected_sem, selected_sec, dept_filter)

                if students.empty:
                    st.warning(f"No students found in Semester {selected_sem}, Section {selected_sec}.")
                else:
                    # Header summary card
                    components.html(f"""
                    <div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                        padding:16px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);
                        display:flex;align-items:center;justify-content:space-between;
                        font-family:'DM Sans',sans-serif;margin-bottom:12px;">
                        <div>
                            <div style="font-size:14px;font-weight:700;color:#1a1f36;">
                                 Semester {selected_sem} — Section {selected_sec}
                                {f"&nbsp;·&nbsp; {dept_filter}" if dept_filter else ""}
                            </div>
                            <div style="font-size:12px;color:#8898aa;margin-top:2px;">
                                Students from your assigned class only
                            </div>
                        </div>
                        <div style="background:#eef2ff;border-radius:10px;padding:10px 20px;text-align:center;">
                            <div style="font-size:24px;font-weight:700;color:#1a3a8f;">{len(students)}</div>
                            <div style="font-size:10px;color:#8898aa;text-transform:uppercase;letter-spacing:0.06em;">Students</div>
                        </div>
                    </div>""", height=80)

                    st.dataframe(students, use_container_width=True, hide_index=True)

# STUDENT PROFILE
    elif menu == "Student Profile":
        section_header(" Student Profile", "View individual student details and attendance")

        faculty_id = db.get_faculty_id(st.session_state.faculty_username)

        student_id = st.text_input("Enter Student ID", placeholder="e.g. 5000")

        if st.button("🔍 Show Profile"):
            st.session_state["profile_student_id"] = student_id
            # Reset subject selection when new search
            if "profile_subject" in st.session_state:
                del st.session_state["profile_subject"]

        if "profile_student_id" in st.session_state and st.session_state["profile_student_id"]:
            sid = st.session_state["profile_student_id"]
            profile = db.get_student_profile(sid)

            if not profile.empty:
                p = profile.iloc[0]

                # ── Profile Card ──
                components.html(f"""
                <div style="background:#ffffff;border:1px solid #e8ecf0;border-radius:14px;
                    padding:24px 28px;box-shadow:0 1px 4px rgba(0,0,0,0.05);
                    font-family:'DM Sans',sans-serif;margin-bottom:16px;">
                    <div style="display:flex;align-items:center;gap:16px;margin-bottom:20px;
                        padding-bottom:16px;border-bottom:1px solid #f0f4f8;">
                        <div style="width:50px;height:50px;border-radius:50%;background:#eef2ff;
                            display:flex;align-items:center;justify-content:center;
                            font-size:20px;font-weight:700;color:#1a3a8f;flex-shrink:0;">
                            {str(p.get("student_name","S"))[0].upper()}</div>
                        <div>
                            <div style="font-size:17px;font-weight:700;color:#1a1f36;">
                                {p.get("student_name","—")}</div>
                            <div style="font-size:12px;color:#8898aa;margin-top:2px;">
                                {p.get("enrollment_number","")}</div>
                        </div>
                    </div>
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
                        <div style="padding:8px 0;border-bottom:1px solid #f0f4f8;display:flex;gap:10px;">
                            <span style="font-size:12px;color:#8898aa;min-width:100px;">Department</span>
                            <span style="font-size:13px;color:#1a1f36;font-weight:600;">{p.get("department","—")}</span>
                        </div>
                        <div style="padding:8px 0;border-bottom:1px solid #f0f4f8;display:flex;gap:10px;">
                            <span style="font-size:12px;color:#8898aa;min-width:100px;">Program</span>
                            <span style="font-size:13px;color:#1a1f36;font-weight:600;">{p.get("program","—")}</span>
                        </div>
                        <div style="padding:8px 0;border-bottom:1px solid #f0f4f8;display:flex;gap:10px;">
                            <span style="font-size:12px;color:#8898aa;min-width:100px;">Semester</span>
                            <span style="font-size:13px;color:#1a1f36;font-weight:600;">{p.get("semester","—")}</span>
                        </div>
                        <div style="padding:8px 0;border-bottom:1px solid #f0f4f8;display:flex;gap:10px;">
                            <span style="font-size:12px;color:#8898aa;min-width:100px;">Section</span>
                            <span style="font-size:13px;color:#1a1f36;font-weight:600;">{p.get("section","—")}</span>
                        </div>
                        <div style="padding:8px 0;display:flex;gap:10px;">
                            <span style="font-size:12px;color:#8898aa;min-width:100px;">Phone</span>
                            <span style="font-size:13px;color:#1a1f36;font-weight:600;">{p.get("phone_number","—")}</span>
                        </div>
                        <div style="padding:8px 0;display:flex;gap:10px;">
                            <span style="font-size:12px;color:#8898aa;min-width:100px;">Email</span>
                            <span style="font-size:13px;color:#1a1f36;font-weight:600;">{p.get("email","—")}</span>
                        </div>
                    </div>
                </div>""", height=280)

                # ── Attendance: only faculty's subjects ──
                att_df = db.get_student_attendance_for_faculty(sid, faculty_id)

                if att_df.empty:
                    components.html("""
                    <div style="background:#fefce8;border:1px solid #fde68a;border-radius:10px;
                        padding:14px 20px;font-family:'DM Sans',sans-serif;">
                        <div style="font-size:13px;color:#92400e;font-weight:600;">
                            ⚠️ No attendance records found for your subjects for this student.</div>
                    </div>""", height=55)
                else:
                    st.markdown("""<div style="font-size:13px;font-weight:700;color:#1a1f36;
                        margin-bottom:12px;"> Attendance Summary</div>""",
                        unsafe_allow_html=True)

                    # If faculty teaches >1 subject → show subject selector
                    if len(att_df) > 1:
                        subject_options = ["All Subjects"] + att_df["subject_name"].tolist()
                        selected_subject = st.selectbox(
                            "Filter by Subject", subject_options,
                            key="profile_subject"
                        )
                    else:
                        selected_subject = "All Subjects"

                    # Filter rows
                    if selected_subject == "All Subjects":
                        display_df = att_df
                    else:
                        display_df = att_df[att_df["subject_name"] == selected_subject]

                    # Show metric cards for each subject row
                    for _, row in display_df.iterrows():
                        subj  = row["subject_name"]
                        total = int(row["total_classes"])
                        att   = int(row["attended_classes"])
                        pct   = float(row["attendance_percentage"])
                        color = "#16a34a" if pct >= 75 else "#dc2626"
                        sub   = "Good standing" if pct >= 75 else "⚠️ Below 75%"

                        # Subject label
                        st.markdown(f"""
                        <div style="font-size:12px;font-weight:700;color:#8898aa;
                            text-transform:uppercase;letter-spacing:0.07em;
                            margin:16px 0 8px 0;">
                             {subj}
                        </div>""", unsafe_allow_html=True)

                        c1, c2, c3 = st.columns(3)
                        with c1: info_card("Total Classes", total,    "#1a3a8f", "All classes held")
                        with c2: info_card("Attended",      att,      "#0f6e56", "Classes attended")
                        with c3: info_card("Attendance %",  f"{pct}%", color, sub)

            else:
                st.warning("Student not found.")

# DEFAULTERS
    elif menu == "Defaulters":
        section_header("Defaulters", "Students with attendance below 75%")

        data = db.get_defaulters()

        if not data.empty:
            # Summary card
            components.html(f"""
            <div style="background:linear-gradient(135deg,#fef2f2,#fee2e2);border:1px solid #fecaca;
                border-radius:14px;padding:18px 24px;margin-bottom:16px;
                font-family:'DM Sans',sans-serif;">
                <div style="font-size:13px;font-weight:700;color:#dc2626;">
                     {len(data)} students are below 75% attendance</div>
                <div style="font-size:12px;color:#ef4444;margin-top:4px;">
                    These students require immediate attention</div>
            </div>""", height=75)

            st.dataframe(data, use_container_width=True, hide_index=True)
        else:
            components.html("""
            <div style="background:linear-gradient(135deg,#f0fdf4,#dcfce7);border:1px solid #bbf7d0;
                border-radius:14px;padding:20px 24px;font-family:'DM Sans',sans-serif;">
                <div style="font-size:14px;font-weight:700;color:#15803d;">✅ No Defaulters Found!</div>
                <div style="font-size:12px;color:#16a34a;margin-top:4px;">
                    All students have attendance above 75%</div>
            </div>""", height=80)


# VIEW ATTENDANCE
    elif menu == "View Attendance":
        section_header(" View Attendance", "Check attendance by student or section")

        option = st.radio("View Type", ["Student Wise", "Section Wise"], horizontal=True)
        st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)

        if option == "Student Wise":
            student_id = st.text_input("Enter Student ID", placeholder="e.g. 5000")
            if st.button("🔍 Show Attendance"):
                fid  = db.get_faculty_id(st.session_state.faculty_username)
                data = db.get_student_attendance_for_faculty(student_id, fid)
                if not data.empty:
                    st.dataframe(data, use_container_width=True, hide_index=True)
                else:
                    st.warning("No attendance found for this student")
        else:
            section = st.text_input("Enter Section", placeholder="e.g. A")
            if st.button("🔍 Show Section Attendance"):
                data = db.get_section_attendance(section)
                if not data.empty:
                    st.dataframe(data, use_container_width=True, hide_index=True)
                else:
                    st.warning("No records found for this section")

# UPLOAD MARKS
    elif menu == "Upload Marks":
        section_header(" Upload Marks", "Upload student marks via CSV for your subject")

        faculty_id = db.get_faculty_id(st.session_state.faculty_username)
        subjects   = db.get_faculty_subjects(faculty_id)
        if subjects.empty:
            st.warning("No subjects assigned to you."); return

        c1, c2 = st.columns(2)
        with c1:
            subject    = st.selectbox("Select Subject", subjects["subject_name"])
        subject_id = subjects.loc[subjects["subject_name"] == subject, "subject_id"].values[0]
        semester   = db.get_subject_semester(subject_id)
        with c2:
            components.html(f"""
            <div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:10px;
                padding:14px 18px;margin-top:22px;font-family:'DM Sans',sans-serif;">
                <div style="font-size:11px;color:#8898aa;font-weight:600;text-transform:uppercase;
                    letter-spacing:0.07em;">Semester</div>
                <div style="font-size:22px;font-weight:700;color:#1a3a8f;margin-top:4px;">{semester}</div>
            </div>""", height=80)

        st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

        components.html("""<div style="background:#eef2ff;border:1px solid #c7d2fe;border-radius:12px;
            padding:14px 20px;margin-bottom:12px;font-size:13px;color:#1a3a8f;
            font-family:'DM Sans',sans-serif;">
            <b>CSV Format:</b> student_id, assignments, viva, internal_1, internal_2, final_exam
            </div>""", height=55)
 
        file = st.file_uploader("Upload Marks CSV", type=["csv"])
        if file is not None:
            df = pd.read_csv(file)
            df = db.normalize_columns(df)
            st.markdown('<div style="font-size:13px;font-weight:600;color:#1a1f36;margin-bottom:8px;">Preview</div>',
                        unsafe_allow_html=True)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
            if st.button(" Save Marks"):
                db.insert_student_marks_bulk(df, subject_id, semester)
                db.insert_log("Faculty", f"{st.session_state.faculty_username} uploaded marks for {subject}")
                st.toast(f"Marks uploaded for {subject}!", icon="✅")

# =========================================================
# LOGOUT
# =========================================================
    elif menu == "Logout":
        st.session_state.logged_in       = False
        st.session_state.faculty_logged_in = False
        st.session_state.role            = None
        st.rerun()