import streamlit as st

def apply_custom_ui():

    st.set_page_config(
        page_title="Academic Analytics System",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.markdown("""
    <style>

    /* ── HIDE SIDEBAR COLLAPSE ARROW ── */
    [data-testid="collapsedControl"]                 { display: none !important; }
    [data-testid="stSidebarCollapseButton"]          { display: none !important; }
    button[data-testid="baseButton-headerNoPadding"] { display: none !important; }
    section[data-testid="stSidebar"] {
        min-width: 240px !important;
        max-width: 240px !important;
        transform: none !important;
    }
    section[data-testid="stSidebar"][aria-expanded="false"] {
        margin-left: 0 !important;
        transform: translateX(0) !important;
    }

    /* MAIN BACKGROUND */
    .stApp {
        background-color: #ffffff !important;
        color: #000000 !important;
    }

    /* REMOVE HEADER FOOTER */
    header {visibility:hidden;}
    footer {visibility:hidden;}

    /* SIDEBAR */
    section[data-testid="stSidebar"] {
        background-color: #f8fafc !important;
    }

    /* FORCE WHITE EVERYWHERE */
    .block-container {
        background-color: #ffffff !important;
    }

    /* TEXT */
    h1, h2, h3, h4, h5, h6, p, span, label {
        color: #000000 !important;
    }

    /* INPUT */
    input, textarea {
        background-color: #ffffff !important;
        color: black !important;
        border: 1px solid #ccc !important;
    }

    /* SELECTBOX */
    div[data-baseweb="select"] {
        background-color: white !important;
        color: black !important;
    }

    /* BUTTON */
    .stButton>button {
        background-color: #2563eb;
        color: white;
        border-radius: 6px;
    }

    /* TABLE */
    .stDataFrame {
        background-color: white !important;
    }

    </style>
    """, unsafe_allow_html=True)