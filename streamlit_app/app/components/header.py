"""
Header Component for Credit Scoring System
"""
import streamlit as st
from app.config.settings import Settings


def render_header():
    """Render the main header of the application"""
    st.markdown(
        f"""
        <div class="main-header">
            <h1>💳 {Settings.APP_NAME.upper()}</h1>
            <p>{Settings.APP_DESCRIPTION}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_section_header(title: str, icon: str = "", description: str = ""):
    """Render a section header"""
    st.markdown(
        f"""
        <div style="margin-bottom: 1rem;">
            <h2 style="color: #FFFFFF; font-size: 1.5rem; font-weight: 600; margin-bottom: 0.25rem;">
                {icon} {title}
            </h2>
            {f'<p style="color: #B0B8C4; font-size: 0.9rem; margin: 0;">{description}</p>' if description else ''}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_card_header(title: str, icon: str = ""):
    """Render a card header"""
    st.markdown(
        f"""
        <h3 style="color: #FFFFFF; font-size: 1.1rem; font-weight: 600; margin-bottom: 1rem; 
                   padding-bottom: 0.75rem; border-bottom: 1px solid #3A4556;">
            {icon} {title}
        </h3>
        """,
        unsafe_allow_html=True
    )
