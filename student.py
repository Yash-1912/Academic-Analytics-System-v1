import streamlit as st
import streamlit.components.v1 as components
import db
import plotly.express as px
import pandas as pd

STUDENT_CSS = """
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

/* ── ALL TEXT GLOBALLY VISIBLE ── */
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

/* ── HEADINGS ── */
h1 { font-size: 24px !important; font-weight: 700 !important; color: #1a1f36 !important; margin-bottom: 4px !important; }
h2, h3 { color: #1a1f36 !important; }

/* ── METRIC CARDS ── */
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

/* ── INPUTS ── */
div[data-testid="stTextInput"] label {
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

/* ── SELECTBOX ── */
div[data-baseweb="select"] > div {
    background: #f8fafc !important; border-color: #e2e8f0 !important;
    border-radius: 8px !important; color: #1a1f36 !important;
}
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
div[data-baseweb="select"] p { color: #1a1f36 !important; font-size: 14px !important; }
[data-testid="stSelectboxVirtualDropdown"] * { color: #1a1f36 !important; background: #ffffff !important; }

/* ── DATAFRAME ── */
[data-testid="stDataFrame"] {
    border: 1px solid #e8ecf0 !important; border-radius: 12px !important; overflow: hidden !important;
}
[data-testid="stDataFrame"] * { color: #1a1f36 !important; }
[data-testid="stDataFrame"] th {
    background: #f8fafc !important; color: #5a6a7e !important;
    font-size: 11px !important; font-weight: 700 !important;
}
[data-testid="stDataFrame"] td { color: #1a1f36 !important; font-size: 13px !important; }

/* ── PROGRESS ── */
[data-testid="stProgress"] > div { background: #e8ecf0 !important; border-radius: 99px !important; }
[data-testid="stProgress"] > div > div { border-radius: 99px !important; }

/* ── BUTTONS ── */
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

/* ── ALERTS ── */
div[data-testid="stAlert"] { border-radius: 10px !important; font-size: 13px !important; }
div[data-testid="stAlert"] * { font-size: 13px !important; }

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


def student_dashboard():
    st.markdown(STUDENT_CSS, unsafe_allow_html=True)
    student_id = st.session_state.student_id

    st.sidebar.markdown("""
    <div style="background:#eef2ff;padding:22px 20px 18px 20px;margin-bottom:8px;border-bottom:2px solid #1a3a8f;">
        <div style="font-size:15px;font-weight:700;color:#1a3a8f;font-family:'DM Sans',sans-serif;">
            Academic Analytics</div>
        <div style="font-size:11px;color:#8898aa;margin-top:3px;
                    text-transform:uppercase;letter-spacing:0.05em;font-family:'DM Sans',sans-serif;">
            Student Portal</div>
    </div>""", unsafe_allow_html=True)

    menu = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "View Attendance", "Timetable", "Marks", "My Details", "Logout"]
    )

# DASHBOARD
    if menu == "Dashboard":
        profile = db.get_student_details(student_id)
        if not profile.empty:
            p = profile.iloc[0]
            name   = p["student_name"]; enrollment = p["enrollment_number"]
            dept   = p["department"];   program    = p["program"]
            sem    = p["semester"];     section    = p["section"]
            email  = p["email"];        phone      = p["phone_number"]
            status = p["status"]
            sc = "#16a34a" if status.lower() == "active" else "#dc2626"
            status_label = "On Roll" if status.lower() == "active" else "Inactive"
        else:
            status_label = "unknown"; name = "Student"
            section_header("Student Dashboard")
            st.warning("Student details not found"); return

        section_header("Student Dashboard", f"Welcome back, {name.split()[0]}!")

        # Profile card
        components.html(f"""
        <div style="background:#fff;border:1px solid #e8ecf0;border-radius:16px;
            padding:28px 36px;box-shadow:0 1px 4px rgba(0,0,0,0.05);
            margin-bottom:24px;font-family:'DM Sans',sans-serif;">
            <div style="display:flex;align-items:center;gap:20px;margin-bottom:24px;
                padding-bottom:20px;border-bottom:1px solid #f0f4f8;">
                <div style="width:60px;height:60px;border-radius:50%;background:#eef2ff;
                    display:flex;align-items:center;justify-content:center;
                    font-size:22px;font-weight:700;color:#1a3a8f;flex-shrink:0;">
                    {name[0].upper()}</div>
                <div>
                    <div style="font-size:20px;font-weight:700;color:#1a1f36;">{name}</div>
                    <div style="font-size:12px;color:#8898aa;margin-top:2px;">{enrollment}</div>
                </div>
                <div style="margin-left:auto;">
                    <span style="background:{sc}1a;color:{sc};border:1px solid {sc}40;
                        font-size:12px;font-weight:600;padding:5px 14px;border-radius:20px;">{status_label}</span>
                </div>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
                <div>
                    <div style="display:flex;gap:10px;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                        <span style="font-size:12px;color:#8898aa;font-weight:500;min-width:110px;">Department</span>
                        <span style="font-size:13px;color:#1a1f36;font-weight:600;">{dept}</span></div>
                    <div style="display:flex;gap:10px;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                        <span style="font-size:12px;color:#8898aa;font-weight:500;min-width:110px;">Program</span>
                        <span style="font-size:13px;color:#1a1f36;font-weight:600;">{program}</span></div>
                    <div style="display:flex;gap:10px;padding:10px 0;">
                        <span style="font-size:12px;color:#8898aa;font-weight:500;min-width:110px;">Section</span>
                        <span style="font-size:13px;color:#1a1f36;font-weight:600;">{section}</span></div>
                </div>
                <div>
                    <div style="display:flex;gap:10px;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                        <span style="font-size:12px;color:#8898aa;font-weight:500;min-width:110px;">Semester</span>
                        <span style="font-size:13px;color:#1a1f36;font-weight:600;">{sem}</span></div>
                    <div style="display:flex;gap:10px;padding:10px 0;border-bottom:1px solid #f0f4f8;">
                        <span style="font-size:12px;color:#8898aa;font-weight:500;min-width:110px;">Phone</span>
                        <span style="font-size:13px;color:#1a1f36;font-weight:600;">{phone}</span></div>
                    <div style="display:flex;gap:10px;padding:10px 0;">
                        <span style="font-size:12px;color:#8898aa;font-weight:500;min-width:110px;">Email</span>
                        <span style="font-size:13px;color:#1a1f36;font-weight:600;">{email}</span></div>
                </div>
            </div>
        </div>""", height=300, scrolling=False)


        # ── 3 QUICK CHARTS + "See Full Dashboard" button ──
        import plotly.graph_objects as go

        st.markdown("<div style='margin:24px 0 8px 0;'></div>", unsafe_allow_html=True)
        st.markdown('<div style="font-size:15px;font-weight:700;color:#1a1f36;margin-bottom:14px;"> Quick Analytics</div>', unsafe_allow_html=True)

        att_df   = db.get_student_subject_attendance(student_id)
        marks_df = db.get_student_marks(student_id, sem)

        if not att_df.empty:
            col1, col2, col3 = st.columns(3)

            with col1:
                # Chart 1 — Attendance bar
                colors = ["#16a34a" if x >= 75 else "#dc2626" for x in att_df["attendance_percentage"]]
                fig1 = go.Figure(go.Bar(
                    x=att_df["subject_name"],
                    y=att_df["attendance_percentage"],
                    marker_color=colors,
                    text=[f"{v}%" for v in att_df["attendance_percentage"]],
                    textposition="outside"
                ))
                fig1.add_hline(y=75, line_dash="dash", line_color="#f59e0b")
                fig1.update_layout(
                    title="Attendance %",
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=36,b=4,l=4,r=4), height=220,
                    yaxis=dict(range=[0,115], showgrid=False),
                    xaxis=dict(tickfont=dict(size=9), tickangle=-20),
                    font=dict(family="DM Sans", size=11, color="#1a1f36"),
                    showlegend=False, bargap=0.4
                )
                st.plotly_chart(fig1, use_container_width=True)

            with col2:
                # Chart 2 — Overall attendance donut
                total    = int(att_df["total_classes"].sum())
                attended = int(att_df["attended_classes"].sum())
                pct      = round(attended/total*100, 1) if total else 0
                fig2 = go.Figure(go.Pie(
                    labels=["Present","Absent"],
                    values=[attended, total - attended],
                    hole=0.65,
                    marker_colors=["#16a34a","#dc2626"],
                    textinfo="percent",
                    textfont=dict(size=11)
                ))
                fig2.update_layout(
                    title="Overall Attendance",
                    paper_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=36,b=4,l=4,r=4), height=220,
                    font=dict(family="DM Sans", size=11, color="#1a1f36"),
                    annotations=[dict(text=f"{pct}%", x=0.5, y=0.5,
                                      font_size=16, showarrow=False, font_color="#1a1f36")],
                    showlegend=False
                )
                st.plotly_chart(fig2, use_container_width=True)

            with col3:
                # Chart 3 — Total marks line or bar
                if not marks_df.empty and "total_marks" in marks_df.columns:
                    subj_col = "subject_name" if "subject_name" in marks_df.columns else marks_df.columns[0]
                    fig3 = go.Figure(go.Scatter(
                        x=marks_df[subj_col],
                        y=marks_df["total_marks"],
                        mode="lines+markers+text",
                        text=marks_df["total_marks"],
                        textposition="top center",
                        line=dict(color="#1a3a8f", width=2),
                        marker=dict(size=7, color="#1a3a8f"),
                        textfont=dict(size=10)
                    ))
                    fig3.update_layout(
                        title="Total Marks",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=36,b=4,l=4,r=4), height=220,
                        xaxis=dict(tickfont=dict(size=9), tickangle=-20, showgrid=False),
                        yaxis=dict(gridcolor="#f0f4f8"),
                        font=dict(family="DM Sans", size=11, color="#1a1f36"),
                        showlegend=False
                    )
                    st.plotly_chart(fig3, use_container_width=True)
                else:
                    st.info("Marks not uploaded yet")

        # ── See Full Dashboard button ──
        st.markdown("<div style='margin:8px 0 4px 0;'></div>", unsafe_allow_html=True)
        if st.button("See Full Dashboard →", key="student_full_dash", use_container_width=False):
            st.session_state["show_full_student_dashboard"] = True
            st.rerun()

        # ── FULL DASHBOARD — opens when button clicked ──
        if st.session_state.get("show_full_student_dashboard"):
            st.markdown("---")
            st.markdown('<div style="font-size:16px;font-weight:700;color:#1a1f36;margin-bottom:16px;">📊 Full Analytics Dashboard</div>', unsafe_allow_html=True)

            if st.button("✕ Close Dashboard", key="close_student_dash"):
                st.session_state["show_full_student_dashboard"] = False
                st.rerun()

            if not att_df.empty:
                c1, c2 = st.columns(2)
                with c1:
                    # Full attendance bar — bigger, with labels
                    fig_f1 = go.Figure(go.Bar(
                        x=att_df["subject_name"],
                        y=att_df["attendance_percentage"],
                        marker_color=["#16a34a" if x >= 75 else "#dc2626" for x in att_df["attendance_percentage"]],
                        text=[f"{v}%" for v in att_df["attendance_percentage"]],
                        textposition="outside"
                    ))
                    fig_f1.add_hline(y=75, line_dash="dash", line_color="#f59e0b",
                                     annotation_text="75% Required", annotation_position="top right")
                    fig_f1.update_layout(
                        title="Subject-wise Attendance %",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        yaxis=dict(range=[0,115], gridcolor="#f0f4f8"),
                        xaxis=dict(tickangle=-20),
                        font=dict(family="DM Sans", color="#1a1f36"),
                        showlegend=False, bargap=0.4
                    )
                    st.plotly_chart(fig_f1, use_container_width=True)

                with c2:
                    # Attended vs Absent per subject
                    fig_f2 = go.Figure()
                    fig_f2.add_trace(go.Bar(name="Attended", x=att_df["subject_name"],
                                            y=att_df["attended_classes"], marker_color="#16a34a"))
                    fig_f2.add_trace(go.Bar(name="Absent",
                                            x=att_df["subject_name"],
                                            y=att_df["total_classes"] - att_df["attended_classes"],
                                            marker_color="#dc2626"))
                    fig_f2.update_layout(
                        title="Classes Attended vs Absent",
                        barmode="stack",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        font=dict(family="DM Sans", color="#1a1f36"),
                        xaxis=dict(tickangle=-20),
                        legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"),
                        bargap=0.3
                    )
                    st.plotly_chart(fig_f2, use_container_width=True)

            if not marks_df.empty:
                subj_col   = "subject_name" if "subject_name" in marks_df.columns else marks_df.columns[0]
                mark_comps = [c for c in ["assignments","viva","internal_1","internal_2","final_exam"] if c in marks_df.columns]

                c3, c4 = st.columns(2)
                with c3:
                    # Grouped marks breakdown
                    fig_f3 = go.Figure()
                    clrs = ["#1a3a8f","#0369a1","#0f6e56","#7c3aed","#c2410c"]
                    for i, comp in enumerate(mark_comps):
                        fig_f3.add_trace(go.Bar(
                            name=comp.replace("_"," ").title(),
                            x=marks_df[subj_col],
                            y=marks_df[comp],
                            marker_color=clrs[i % len(clrs)]
                        ))
                    fig_f3.update_layout(
                        title="Marks Breakdown by Subject",
                        barmode="group",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        font=dict(family="DM Sans", color="#1a1f36"),
                        xaxis=dict(tickangle=-20),
                        legend=dict(orientation="h", y=-0.25, x=0.5, xanchor="center"),
                        bargap=0.3
                    )
                    st.plotly_chart(fig_f3, use_container_width=True)

                with c4:
                    if "result_status" in marks_df.columns:
                        rc = marks_df["result_status"].value_counts()
                        fig_f4 = go.Figure(go.Pie(
                            labels=rc.index.tolist(),
                            values=rc.values.tolist(),
                            hole=0.6,
                            marker_colors=[{"Pass":"#16a34a","Fail":"#dc2626"}.get(l,"#f59e0b") for l in rc.index.tolist()],
                            textinfo="label+percent",
                            textfont=dict(size=12)
                        ))
                        fig_f4.update_layout(
                            title="Pass / Fail Status",
                            paper_bgcolor="rgba(0,0,0,0)",
                            margin=dict(t=40,b=10,l=10,r=10),
                            font=dict(family="DM Sans", color="#1a1f36"),
                            showlegend=False
                        )
                        st.plotly_chart(fig_f4, use_container_width=True)

                # Grade distribution bar
                if "grade" in marks_df.columns:
                    grade_counts = marks_df["grade"].value_counts().reset_index()
                    grade_counts.columns = ["grade","count"]
                    fig_f5 = go.Figure(go.Bar(
                        x=grade_counts["grade"],
                        y=grade_counts["count"],
                        marker_color="#6366f1",
                        text=grade_counts["count"],
                        textposition="outside"
                    ))
                    fig_f5.update_layout(
                        title="Grade Distribution",
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(t=40,b=10,l=10,r=10),
                        font=dict(family="DM Sans", color="#1a1f36"),
                        showlegend=False, bargap=0.4
                    )
                    st.plotly_chart(fig_f5, use_container_width=True)


        # Attendance summary
        attendance = db.get_student_subject_attendance(student_id)
        if not attendance.empty:
            total      = int(attendance["total_classes"].sum())
            attended   = int(attendance["attended_classes"].sum())
            percentage = round((attended / total) * 100, 2) if total else 0
            pc = "#16a34a" if percentage >= 75 else "#dc2626"

            c1, c2, c3 = st.columns(3)
            with c1: stat_card("Total Classes",    total,            "#1a3a8f")
            with c2: stat_card("Classes Attended", attended,         "#0f6e56")
            with c3: stat_card("Attendance %",     f"{percentage}%", pc,)

            st.markdown("<div style='margin:16px 0 4px 0;'></div>", unsafe_allow_html=True)
            st.progress(min(percentage / 100, 1.0))

            if percentage < 75:
                st.markdown(f"""<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;
                    padding:12px 18px;margin-top:8px;font-size:13px;color:#dc2626;font-weight:500;
                    font-family:'DM Sans',sans-serif;">
                    Your attendance is <b>{percentage}%</b> — below the required 75%.
                    Please attend more classes.</div>""", unsafe_allow_html=True)
            else:
                st.markdown(f"""<div style="background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;
                    padding:12px 18px;margin-top:8px;font-size:13px;color:#16a34a;font-weight:500;
                    font-family:'DM Sans',sans-serif;">
                    Your attendance is <b>{percentage}%</b> — you're in good standing!</div>""", unsafe_allow_html=True)

            if "attendance_percentage" in attendance.columns:
                low = attendance[attendance["attendance_percentage"] < 75]
                if not low.empty:
                    st.markdown("<div style='margin:20px 0 8px 0;'></div>", unsafe_allow_html=True)
                    st.markdown('<div style="font-size:14px;font-weight:600;color:#1a1f36;margin-bottom:10px;">⚠️ Subject-wise Alerts</div>', unsafe_allow_html=True)
                    for _, row in low.iterrows():
                        st.markdown(f"""<div style="background:#fef2f2;border:1px solid #fecaca;
                            border-radius:8px;padding:10px 16px;margin-bottom:6px;font-size:13px;
                            color:#dc2626;font-family:'DM Sans',sans-serif;">
                            <b>{row['subject_name']}</b> — {row['attendance_percentage']}%</div>""",
                            unsafe_allow_html=True)
        else:
            st.info("Attendance data not available yet.")

# VIEW ATTENDANCE
    elif menu == "View Attendance":
        section_header("📚 Subject-wise Attendance", "Detailed attendance breakdown by subject")
        attendance = db.get_student_subject_attendance(student_id)
        if not attendance.empty:
            total      = int(attendance["total_classes"].sum())
            attended   = int(attendance["attended_classes"].sum())
            percentage = round((attended / total) * 100, 2) if total else 0
            pc = "#16a34a" if percentage >= 75 else "#dc2626"

            c1, c2, c3 = st.columns(3)
            with c1: stat_card("Total Classes",    total,            "#1a3a8f")
            with c2: stat_card("Classes Attended", attended,         "#0f6e56")
            with c3: stat_card("Attendance %",     f"{percentage}%", pc)

            st.markdown("<div style='margin:20px 0 8px 0;'></div>", unsafe_allow_html=True)

            rows = ""
            for _, row in attendance.iterrows():
                pct = row.get("attendance_percentage", 0)
                bg  = "#f0fdf4" if pct >= 75 else "#fef2f2"
                tc  = "#16a34a" if pct >= 75 else "#dc2626"
                rows += f"""<tr>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;font-weight:500;
                        border-bottom:1px solid #f0f4f8;font-family:'DM Sans',sans-serif;">{row['subject_name']}</td>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;text-align:center;
                        border-bottom:1px solid #f0f4f8;">{row['total_classes']}</td>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;text-align:center;
                        border-bottom:1px solid #f0f4f8;">{row['attended_classes']}</td>
                    <td style="padding:12px 16px;text-align:center;border-bottom:1px solid #f0f4f8;">
                        <span style="background:{bg};color:{tc};font-size:12px;font-weight:600;
                            padding:4px 12px;border-radius:20px;">{pct}%</span></td>
                    </tr>"""
            components.html(f"""
            <div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                <table style="width:100%;border-collapse:collapse;">
                <thead><tr style="background:#f8fafc;">
                    <th style="padding:12px 16px;font-size:11px;font-weight:700;color:#8898aa;
                        text-transform:uppercase;letter-spacing:0.07em;text-align:left;
                        border-bottom:1px solid #e8ecf0;">Subject</th>
                    <th style="padding:12px 16px;font-size:11px;font-weight:700;color:#8898aa;
                        text-transform:uppercase;letter-spacing:0.07em;text-align:center;
                        border-bottom:1px solid #e8ecf0;">Total</th>
                    <th style="padding:12px 16px;font-size:11px;font-weight:700;color:#8898aa;
                        text-transform:uppercase;letter-spacing:0.07em;text-align:center;
                        border-bottom:1px solid #e8ecf0;">Attended</th>
                    <th style="padding:12px 16px;font-size:11px;font-weight:700;color:#8898aa;
                        text-transform:uppercase;letter-spacing:0.07em;text-align:center;
                        border-bottom:1px solid #e8ecf0;">Percentage</th>
                </tr></thead><tbody>{rows}</tbody></table></div>""",
            height=min(500, len(attendance)*55+80), scrolling=True)
        else:
            st.warning("No attendance records found.")

# TIMETABLE
    elif menu == "Timetable":
        section_header("My Timetable", "Your weekly class schedule")

        tt = db.get_student_timetable(student_id)

        if tt.empty:
            st.info("No timetable found. Ask your admin to upload the timetable.")
        else:
            # Day selector buttons
            days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
            days_available = [d for d in days_order if d in tt["day"].values]

            if "student_tt_day" not in st.session_state:
                today = db.now_ist().strftime("%A")
                st.session_state.student_tt_day = today if today in days_available else days_available[0]

            # Show day buttons in a row
            cols = st.columns(len(days_available))
            for i, day in enumerate(days_available):
                with cols[i]:
                    btn_type = "primary" if st.session_state.student_tt_day == day else "secondary"
                    if st.button(day, key=f"stt_{day}", use_container_width=True, type=btn_type):
                        st.session_state.student_tt_day = day
                        st.rerun()

            st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)

            # Filter for selected day and sort by time properly
            selected = st.session_state.student_tt_day
            day_tt   = tt[tt["day"] == selected].copy()

            # ── FIXED SLOT ORDER ──────────────────────────────────
            # Position each slot exactly as it appears in the timetable CSV:
            # 0: 8:05 AM - 9:45 AM
            # 1: RECESS (first)
            # 2: 10:05 AM - 11:05 AM
            # 3: 11:05 AM - 12:05 PM
            # 4: RECESS (second)
            # 5: 12:45 PM - 1:30 PM
            # 6: 1:30 PM - 2:30 PM
            # ── Dynamic slot ordering — reads from actual DB data ──
            # Get all unique non-RECESS time slots and sort them by actual time
            from datetime import datetime as _dt

            def parse_time(ts):
                """Convert time string like 8:05 AM to datetime for sorting."""
                try:
                    return _dt.strptime(ts.split(" - ")[0].strip(), "%I:%M %p")
                except Exception:
                    return _dt.max

            # Get all unique real time slots from this day's data — sorted by time
            real_slots_sorted = sorted(
                day_tt[~day_tt["subject_name"].str.upper().isin(["RECESS","SELF STUDY","BREAK","LUNCH","FREE"])]["time_slot"].unique(),
                key=parse_time
            )

            # Build dynamic SLOT_ORDER from actual DB data
            recess_counter = [0]
            recess_positions = [1, 4]  # standard: recess after slot 0 and slot 3

            # Map each real slot to a position, leaving gaps for RECESS
            slot_pos_map = {}
            pos = 0
            for ts in real_slots_sorted:
                # Insert recess gap at position 1 and 4
                while pos in recess_positions:
                    pos += 1
                slot_pos_map[ts] = pos
                pos += 1

            def get_sort_pos(row):
                ts = str(row["time_slot"]).strip()
                sn = str(row.get("subject_name","")).strip().upper()
                if sn in ["RECESS"] or ts.upper() == "RECESS":
                    idx = recess_counter[0]
                    recess_counter[0] += 1
                    return recess_positions[idx] if idx < len(recess_positions) else 99
                return slot_pos_map.get(ts, 99)

            day_tt["_pos"] = day_tt.apply(get_sort_pos, axis=1)
            day_tt = day_tt.sort_values("_pos").drop(columns=["_pos"])

            # Dedup only LEC/LAB — preserve RECESS rows as-is
            seen      = set()
            keep_idx  = []
            for idx, row in day_tt.iterrows():
                if row["type"] in ["LEC", "LAB"]:
                    key = (str(row["time_slot"]), str(row.get("subject_id","")))
                    if key not in seen:
                        seen.add(key)
                        keep_idx.append(idx)
                else:
                    keep_idx.append(idx)
            day_tt = day_tt.loc[keep_idx]

            if day_tt.empty:
                st.info(f"No classes on {selected}.")
            else:
                for _, row in day_tt.iterrows():
                    slot_type    = str(row.get("type") or "LEC").strip()
                    subject_name = str(row.get("subject_name") or "").strip()
                    time_slot    = str(row.get("time_slot") or "—").strip()
                    faculty      = str(row.get("faculty_name") or "—").strip()

                    # RECESS — show as a visual divider
                    if subject_name.upper() == "RECESS" or time_slot.upper() == "RECESS":
                        st.markdown("---")
                        st.caption("Recess")
                        continue

                    # SELF STUDY / FREE — show as small muted line
                    if slot_type == "FREE" or subject_name in ["", "—", "SELF STUDY"]:
                        label = subject_name if subject_name and subject_name not in ["—", ""] else "Free Period"
                        st.caption(f" {time_slot}  —  {label}")
                        continue

                    # Normal LEC / LAB — show as a proper card
                    with st.container(border=True):
                        col1, col2 = st.columns([5, 1])
                        with col1:
                            st.markdown(f"**{subject_name}**")
                            st.caption(f"\u200d {faculty}  |  {time_slot}")
                        

            st.write("")
            total_slots = len(tt)
            lec_count   = len(tt[tt["type"] == "LEC"])
            lab_count   = len(tt[tt["type"] == "LAB"])
            c1, c2, c3  = st.columns(3)
            with c1: stat_card("Total Slots/Week", total_slots, "#1a3a8f")
            with c2: stat_card("Lectures",         lec_count,   "#0369a1")
            with c3: stat_card("Labs",             lab_count,   "#0f6e56")

# MARKS
    elif menu == "Marks":
        section_header("My Marks", "Subject-wise marks and SGPA")
        semester = db.get_student_current_semester(student_id)
        marks    = db.get_student_marks(student_id, semester)
        sgpa     = db.get_student_sgpa(student_id, semester)

        if not marks.empty:
            c1, c2 = st.columns(2)
            with c1: stat_card("Current Semester", semester, "#1a3a8f")
            with c2: stat_card("SGPA", sgpa, "#16a34a" if float(sgpa) >= 6 else "#dc2626")
            st.markdown("<div style='margin:20px 0 8px 0;'></div>", unsafe_allow_html=True)

            def gc(g):
                if g in ["O","A"]: return "#16a34a"
                if g in ["B","C"]: return "#1a3a8f"
                if g in ["D","E"]: return "#d97706"
                return "#dc2626"

            rows = ""
            for _, row in marks.iterrows():
                g = str(row["grade"]); c = gc(g)
                rows += f"""<tr>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;font-weight:500;
                        border-bottom:1px solid #f0f4f8;font-family:'DM Sans',sans-serif;">{row['subject_name']}</td>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;text-align:center;border-bottom:1px solid #f0f4f8;">{row['assignments']}</td>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;text-align:center;border-bottom:1px solid #f0f4f8;">{row['viva']}</td>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;text-align:center;border-bottom:1px solid #f0f4f8;">{row['internal_1']}</td>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;text-align:center;border-bottom:1px solid #f0f4f8;">{row['internal_2']}</td>
                    <td style="padding:12px 16px;font-size:13px;color:#1a1f36;text-align:center;border-bottom:1px solid #f0f4f8;">{row['final_exam']}</td>
                    <td style="padding:12px 16px;font-size:13px;font-weight:600;color:#1a1f36;text-align:center;border-bottom:1px solid #f0f4f8;">{row['total_marks']}</td>
                    <td style="padding:12px 16px;text-align:center;border-bottom:1px solid #f0f4f8;">
                        <span style="background:{c}1a;color:{c};font-size:12px;font-weight:700;
                            padding:4px 12px;border-radius:20px;">{g}</span></td>
                    </tr>"""

            components.html(f"""
            <div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                <table style="width:100%;border-collapse:collapse;">
                <thead><tr style="background:#f8fafc;">
                    {"".join(f'<th style="padding:12px 16px;font-size:11px;font-weight:700;color:#8898aa;text-transform:uppercase;letter-spacing:0.07em;text-align:{"left" if h=="Subject" else "center"};border-bottom:1px solid #e8ecf0;">{h}</th>' for h in ["Subject","Assign","Viva","Int 1","Int 2","Final","Total","Grade"])}
                </tr></thead><tbody>{rows}</tbody></table></div>""",
            height=min(500, len(marks)*55+80), scrolling=True)

            st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
            student_name = db.get_student_name(student_id)
            pdf_file = db.generate_marksheet(student_name, student_id, semester, marks, sgpa)
            import os
            with open(pdf_file, "rb") as f:
                st.download_button(label="📥 Download Marksheet PDF", data=f,
                    file_name=os.path.basename(pdf_file), mime="application/pdf")
        else:
            st.warning("Marks not uploaded yet for your current semester.")

# MY DETAILS
    elif menu == "My Details":
        section_header("My Details", "Your personal and academic information")
        profile = db.get_student_details(student_id)
        if not profile.empty:
            p = profile.iloc[0]

            def ri(label, value):
                return f"""<div style="display:flex;align-items:center;gap:12px;padding:11px 0;
                    border-bottom:1px solid #f0f4f8;font-family:'DM Sans',sans-serif;">
                    <span style="font-size:12px;color:#8898aa;font-weight:500;min-width:140px;">{label}</span>
                    <span style="font-size:13px;color:#1a1f36;font-weight:600;">{value or '—'}</span></div>"""

            c1, c2 = st.columns(2)
            with c1:
                components.html(f"""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                    padding:20px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                    <div style="font-size:14px;font-weight:600;color:#1a1f36;margin-bottom:12px;"> Academic Info</div>
                    {ri("Enrollment No.", p['enrollment_number'])}
                    {ri("Full Name", p['student_name'])}
                    {ri("Department", p['department'])}
                    {ri("Program", p['program'])}
                    {ri("Semester", p['semester'])}
                    {ri("Section", p['section'])}
                    </div>""", height=300, scrolling=False)
            with c2:
                components.html(f"""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                    padding:20px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);font-family:'DM Sans',sans-serif;">
                    <div style="font-size:14px;font-weight:600;color:#1a1f36;margin-bottom:12px;">Personal Info</div>
                    {ri("Blood Group", p.get('blood_group','—'))}
                    {ri("Nationality", p.get('nationality','—'))}
                    {ri("Region", p.get('region','—'))}
                    {ri("Domicile State", p.get('domicile_state','—'))}
                    {ri("Father Name", p.get('father_name','—'))}
                    {ri("Mother Name", p.get('mother_name','—'))}
                    </div>""", height=300, scrolling=False)

            st.markdown("<div style='margin:20px 0 8px 0;'></div>", unsafe_allow_html=True)
            st.markdown("""<div style="background:#fff;border:1px solid #e8ecf0;border-radius:14px;
                padding:20px 24px;box-shadow:0 1px 4px rgba(0,0,0,0.05);margin-bottom:16px;
                font-family:'DM Sans',sans-serif;">
                <div style="font-size:14px;font-weight:600;color:#1a1f36;margin-bottom:4px;"> Update Contact Info</div>
                <div style="font-size:12px;color:#8898aa;">Edit your phone or email below</div>
                </div>""", unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1: phone = st.text_input("Phone Number", value=p["phone_number"])
            with col2: email = st.text_input("Email", value=p["email"])
            if st.button("Update Contact Info"):
                db.update_student_contact(student_id, phone, email)
                st.toast("Contact information updated successfully!", icon="✅")
        else:
            st.warning("Student details not found.")

# LOGOUT
    elif menu == "Logout":
        st.session_state.logged_in = False
        st.session_state.role = None
        st.session_state.student_id = None
        st.rerun()