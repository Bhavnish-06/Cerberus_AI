
import streamlit as st


def load_theme():

    st.markdown("""
    <style>

    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main background */
    .stApp {
        background: #172B3A;
        color: #E8F1EF;
    }

    header, footer {
        visibility: hidden;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #122431;
        border-right: 1px solid #294454;
    }

    section[data-testid="stSidebar"] * {
        color: #DCEAE8;
    }

    /* Headings */
    h1, h2, h3, h4 {
        color: #E8F1EF !important;
        font-weight: 700;
    }

    p, label {
        color: #C0D3D5;
    }

    /* Hero */
    .hero {
        background: #24485A;
        border: 1px solid #355B6B;
        border-radius: 14px;
        padding: 22px 25px;
        margin-bottom: 22px;
    }

    .hero h1 {
        color: #E8F1EF !important;
        margin: 0 0 7px 0;
        font-size: 30px;
    }

    .hero p {
        color: #B5D9D5;
        font-size: 14px;
        margin: 0;
    }

    /* Cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #24485A;
        border: 1px solid #355B6B;
        border-radius: 13px;
        padding: 15px;
    }

    /* Metrics */
    div[data-testid="stMetric"] {
        background: #24485A;
        border: 1px solid #355B6B;
        border-radius: 12px;
        padding: 15px;
    }

    div[data-testid="stMetricLabel"] {
        color: #B5D9D5;
    }

    div[data-testid="stMetricValue"] {
        color: #72C7B5;
    }

    /* Buttons */
    .stButton > button {
        background: #56B4B0;
        color: #102B35;
        border: 1px solid #70C7BE;
        border-radius: 9px;
        min-height: 42px;
        font-weight: 600;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        background: #72C7B5;
        color: #102B35;
        border-color: #91D8C9;
    }

    /* Inputs */
    .stTextInput input,
    .stTextArea textarea {
        background: #203C4D;
        color: #E8F1EF;
        border: 1px solid #456477;
        border-radius: 9px;
    }

    .stTextInput input:focus,
    .stTextArea textarea:focus {
        border-color: #72C7B5;
    }

    /* Dropdowns */
    [data-baseweb="select"] > div {
        background: #203C4D;
        border-color: #456477;
        border-radius: 9px;
    }

    /* Chat */
    [data-testid="stChatMessage"] {
        background: #24485A;
        border: 1px solid #355B6B;
        border-radius: 12px;
        padding: 13px;
        margin-bottom: 10px;
    }

    [data-testid="stChatInput"] {
        background: #24485A;
        border-color: #456477;
    }

    /* Tables */
    [data-testid="stDataFrame"] {
        border: 1px solid #355B6B;
        border-radius: 10px;
    }

    /* Divider */
    hr {
        border-color: #355B6B;
    }

    /* Alerts */
    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-thumb {
        background: #438C8C;
        border-radius: 10px;
    }

    ::-webkit-scrollbar-track {
        background: #122431;
    }

    </style>
    """, unsafe_allow_html=True)


def hero(title, subtitle):

    st.markdown(f"""
    <div class="hero">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)
