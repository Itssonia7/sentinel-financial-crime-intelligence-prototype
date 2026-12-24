import streamlit as st


def apply_theme():

    st.markdown("""
    <style>

    :root {
        --bg: #070D19;
        --surface: #0D1929;
        --surface-light: #12243A;
        --border: rgba(91,153,205,0.20);
        --blue: #38BDF8;
        --purple: #A78BFA;
        --text: #E6F0FA;
        --muted: #8DA3B9;
    }

    /* =========================================
       APPLICATION BACKGROUND
       ========================================= */

    .stApp {
        background:
            radial-gradient(
                ellipse at 5% 0%,
                rgba(25,105,170,0.17),
                transparent 42%
            ),
            radial-gradient(
                ellipse at 95% 5%,
                rgba(105,65,180,0.12),
                transparent 42%
            ),
            linear-gradient(
                145deg,
                #070D19,
                #091525 55%,
                #070D19
            );
        background-attachment: fixed;
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(7,13,25,0.88);
        border-bottom: 1px solid var(--border);
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1 {
        color: #F0F7FF !important;
        font-size: 2.3rem !important;
        font-weight: 750 !important;
        letter-spacing: -1px;
    }

    h2 {
        color: #DCEBFA !important;
        font-weight: 650 !important;
    }

    h3 {
        color: #CBE4FA !important;
        font-weight: 650 !important;
    }

    hr {
        border-color: var(--border);
    }

    /* =========================================
       SIDEBAR CONTAINER
       ========================================= */

    [data-testid="stSidebar"] {
        background:
            radial-gradient(
                ellipse at 15% 0%,
                rgba(32,115,177,0.19),
                transparent 48%
            ),
            linear-gradient(
                180deg,
                #091625,
                #08111F 65%,
                #070F1C
            );

        border-right: 1px solid rgba(91,153,205,0.25);
        min-width: 275px;
        max-width: 275px;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    /* =========================================
       BRAND IDENTITY
       ========================================= */

    [data-testid="stSidebar"] h1 {
        font-size: 1.75rem !important;
        font-weight: 800 !important;
        letter-spacing: -0.8px;
        color: #F0F8FF !important;
        text-shadow: 0 0 18px rgba(56,189,248,0.13);
        margin-bottom: 2px;
    }

    [data-testid="stSidebar"] h1 + div p {
        color: #78B8DC !important;
        font-size: 0.68rem;
        letter-spacing: 1.5px;
        font-weight: 600;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(91,153,205,0.22);
        margin-top: 1.15rem;
        margin-bottom: 1.15rem;
    }

    [data-testid="stSidebar"] h3 {
        color: #70BFE8 !important;
        font-size: 0.78rem !important;
        letter-spacing: 1.5px;
        font-weight: 750 !important;
    }

    /* =========================================
       CUSTOM SIDEBAR NAVIGATION
       ========================================= */

    [data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 7px !important;
    }

    [data-testid="stSidebar"] div[role="radiogroup"] label {
        min-height: 43px;
        display: flex;
        align-items: center;
        padding: 8px 12px;
        margin: 0;
        border: 1px solid transparent;
        border-radius: 9px;
        background: transparent;
        transition: all 0.2s ease;
    }

    /* Hide default radio circle. */

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label > div:first-child {
        display: none !important;
    }

    /* Navigation text. */

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label > div:last-child {
        flex: 1;
    }

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label p {
        color: #AFC3D7;
        font-size: 0.88rem;
        font-weight: 550;
        margin: 0;
        transition: color 0.2s ease;
    }

    /* Inactive navigation indicator. */

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label::before {
        content: "";
        width: 7px;
        height: 7px;
        min-width: 7px;
        border-radius: 50%;
        border: 1px solid #50677F;
        margin-right: 12px;
        transition: all 0.2s ease;
    }

    /* Hover effect. */

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label:hover {
        background: rgba(56,189,248,0.075);
        border-color: rgba(56,189,248,0.18);
    }

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label:hover p {
        color: #E8F6FF;
    }

    /* Active navigation item. */

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label:has(input:checked) {
        background: linear-gradient(
            105deg,
            rgba(27,111,168,0.31),
            rgba(111,77,177,0.16)
        );

        border-color: rgba(56,189,248,0.34);

        box-shadow:
            inset 3px 0 0 #38BDF8,
            0 4px 15px rgba(0,0,0,0.14);
    }

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label:has(input:checked)::before {
        background: #38BDF8;
        border-color: #38BDF8;

        box-shadow:
            0 0 7px #38BDF8,
            0 0 15px rgba(56,189,248,0.7);
    }

    [data-testid="stSidebar"]
    div[role="radiogroup"]
    label:has(input:checked) p {
        color: #F0F9FF;
        font-weight: 700;
    }

    /* =========================================
       BACKEND STATUS
       ========================================= */

    .status-online {
        display: inline-flex;
        align-items: center;
        gap: 8px;

        padding: 9px 12px;

        background: rgba(16,185,129,0.09);
        border: 1px solid rgba(52,211,153,0.25);
        border-radius: 8px;

        color: #51E6B1 !important;
        font-size: 0.75rem;
        font-weight: 750;
        letter-spacing: 0.8px;
    }

    .status-offline {
        display: inline-flex;
        padding: 9px 12px;

        background: rgba(239,68,68,0.09);
        border: 1px solid rgba(248,113,113,0.25);
        border-radius: 8px;

        color: #FCA5A5 !important;
        font-size: 0.75rem;
        font-weight: 750;
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #728BA5 !important;
        font-size: 0.70rem;
    }

    /* =========================================
       MAIN CONTENT METRIC CARDS
       ========================================= */

    div[data-testid="stMetric"] {
        background: linear-gradient(
            145deg,
            rgba(17,37,60,0.96),
            rgba(10,24,41,0.96)
        );

        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 19px;

        box-shadow:
            0 8px 25px rgba(0,0,0,0.20),
            inset 0 1px 0 rgba(160,210,255,0.04);

        transition: all 0.2s ease;
    }

    div[data-testid="stMetric"]:hover {
        border-color: rgba(56,189,248,0.45);
        box-shadow: 0 0 20px rgba(56,189,248,0.09);
        transform: translateY(-2px);
    }

    div[data-testid="stMetricLabel"] {
        color: #9BB4CC !important;
    }

    div[data-testid="stMetricValue"] {
        color: #F0F7FF !important;
        font-weight: 750;
    }

    /* =========================================
       BUTTONS
       ========================================= */

    .stButton > button {
        border-radius: 8px;

        border: 1px solid rgba(56,189,248,0.35);

        background: linear-gradient(
            110deg,
            rgba(19,70,110,0.90),
            rgba(67,55,117,0.90)
        );

        color: #ECF7FF;
        font-weight: 650;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        border-color: var(--blue);
        color: white;
        box-shadow: 0 0 18px rgba(56,189,248,0.16);
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(
            110deg,
            #1478B6,
            #7251B8
        );
        border: 1px solid rgba(159,207,255,0.4);
    }

    /* =========================================
       INPUTS
       ========================================= */

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div {
        background: rgba(13,27,45,0.95);
        border: 1px solid rgba(91,153,205,0.27);
        border-radius: 8px;
        color: #E6F0FA;
    }

    /* =========================================
       TABLES
       ========================================= */

    div[data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 10px;
        overflow: hidden;
        background: rgba(10,22,37,0.85);
    }

    /* =========================================
       ALERTS
       ========================================= */

    div[data-testid="stAlert"] {
        border-radius: 9px;
        border: 1px solid var(--border);
        background: rgba(15,34,56,0.88);
    }

    /* =========================================
       FOOTER
       ========================================= */

    [data-testid="stBottom"] {
        background: transparent;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """, unsafe_allow_html=True)
