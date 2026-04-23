import os

import streamlit as st


GLOBAL_CSS = """
<style>
    .stApp {background-color: #FFFFFF !important; color: #000000 !important;}
    section[data-testid="stSidebar"] {background-color: #F8F9FA !important; border-right: 1px solid #E9ECEF !important;}
    h1, h2, h3, h4, h5, h6, p, span, label, div {
        color: #212529 !important;
        line-height: 1.6 !important;
    }
    .stTextInput input, .stTextArea textarea {
        background-color: #FFFFFF !important; color: #000000 !important; border: 1px solid #CED4DA !important;
    }
    .chunk-container {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-bottom: 15px;
        padding: 10px;
        background-color: #f8f9fa;
        border-radius: 8px;
        border: 1px solid #dee2e6;
    }
    .chunk-box {
        width: 32px;
        height: 32px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 6px;
        font-weight: bold;
        font-size: 14px;
        transition: all 0.3s ease;
    }
    .chunk-pending {
        background-color: #ffffff;
        border: 2px solid #dee2e6;
        color: #adb5bd;
    }
    .chunk-active {
        background-color: #e7f1ff;
        border: 2px solid #0d6efd;
        color: #0d6efd;
        box-shadow: 0 0 8px rgba(13, 110, 253, 0.3);
    }
    .chunk-done {
        background-color: #198754;
        border: 2px solid #198754;
        color: #ffffff;
    }
    button[kind="primary"] {background-color: #198754 !important; border-color: #198754 !important; color: #FFFFFF !important;}
    .block-container {padding-top: 2rem !important;}
</style>
"""


def bootstrap_environment():
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")


def configure_page():
    st.set_page_config(
        page_title="DeepFlow v8.3 (Refactor)",
        page_icon="🌊",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def apply_global_styles():
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)
