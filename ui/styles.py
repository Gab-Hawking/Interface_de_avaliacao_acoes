import streamlit as st

CUSTOM_CSS = """
<style>
    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1E1E2E 0%, #252540 100%);
        border-radius: 12px;
        padding: 1rem;
        border: 1px solid #2D2D44;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 20px rgba(79, 195, 247, 0.15);
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #1E1E2E;
        border-radius: 8px 8px 0 0;
        padding: 10px 20px;
        color: #B0BEC5;
    }
    .stTabs [aria-selected="true"] {
        background-color: #252540 !important;
        color: #4FC3F7 !important;
    }

    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: #1E1E2E;
        border-radius: 8px;
    }

    /* Section divider */
    hr {
        border-color: #2D2D44;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Smooth animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .element-container {
        animation: fadeIn 0.3s ease-out;
    }

    /* Alert styling */
    .stAlert {
        border-radius: 8px;
    }

    /* Score badge */
    .score-badge {
        display: inline-block;
        font-size: 2.5rem;
        font-weight: 700;
        text-align: center;
        border-radius: 50%;
        width: 90px;
        height: 90px;
        line-height: 90px;
        margin: 0 auto;
    }

    /* Grade display */
    .grade-display {
        font-size: 3.5rem;
        font-weight: 800;
        letter-spacing: 2px;
        text-align: center;
    }

    /* Tooltip info icon */
    .tooltip-icon {
        color: #4FC3F7;
        cursor: help;
        font-size: 0.85rem;
    }
</style>
"""


def inject_styles():
    """Inject custom CSS into the Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
