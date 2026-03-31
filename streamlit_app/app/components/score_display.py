"""
Score Display Component for Credit Scoring System
Updated for FICO-like score scale (300-850)
"""
import streamlit as st
from app.config.settings import Settings
from app.config.theme import ThemeConfig


def render_score_display(score: float):
    """Render the credit score display with gauge and details
    
    Args:
        score: FICO-like credit score (300-850)
    """
    category = Settings.get_score_category(score)
    color = Settings.get_score_color(score)
    
    # Calculate progress percentage (normalized to 0-100 for visual display)
    # FICO range: 300-850, so we normalize
    progress = ((score - Settings.SCORE_MIN) / (Settings.SCORE_MAX - Settings.SCORE_MIN)) * 100
    
    # Calculate risk percentage for display
    risk_percentage = Settings.fico_to_risk_percentage(score)
    
    # Container with styling
    st.markdown(
        f"""
        <div style="background: linear-gradient(135deg, #1A1F2E 0%, #252B3B 100%); 
                    border-radius: 20px; padding: 2.5rem; text-align: center; 
                    border: 1px solid #3A4556; box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);">
            <div style="margin-bottom: 1rem;">
                <span style="color: #B0B8C4; font-size: 0.9rem; text-transform: uppercase; 
                             letter-spacing: 1px;">CREDIT SCORE</span>
            </div>
            <div style="font-size: 5rem; font-weight: 800; line-height: 1; 
                        margin-bottom: 0.5rem; color: {color}; 
                        text-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);">{int(score)}</div>
            <div style="font-size: 1.5rem; font-weight: 600; margin-bottom: 0.5rem; color: {color};">{category}</div>
            <div style="color: #6B7280; font-size: 0.9rem;">FICO Score Scale (300-850) | Risk: {risk_percentage:.1f}%</div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Progress bar - for FICO, left is poor (red), right is excellent (green)
    st.markdown(
        f"""
        <div style="background-color: #252B3B; border-radius: 10px; height: 12px; 
                    margin-top: 1.5rem; overflow: hidden;">
            <div style="height: 100%; width: {progress}%; border-radius: 10px; 
                        background: linear-gradient(90deg, #FF4444 0%, #FFBB33 50%, #00C851 100%);"></div>
        </div>
        <div style="display: flex; justify-content: space-between; margin-top: 0.5rem;">
            <span style="color: #6B7280; font-size: 0.7rem;">Poor (300)</span>
            <span style="color: #6B7280; font-size: 0.7rem;">Fair</span>
            <span style="color: #6B7280; font-size: 0.7rem;">Good</span>
            <span style="color: #6B7280; font-size: 0.7rem;">Very Good</span>
            <span style="color: #6B7280; font-size: 0.7rem;">Exceptional (850)</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    
    # Score breakdown metrics - 2x2 grid
    col1, col2 = st.columns(2)
    
    with col1:
        render_metric_card("Category", category, color)
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        approval_chance = calculate_approval_chance(score)
        render_metric_card("Approval Odds", approval_chance, ThemeConfig.ACCENT_INFO)
    
    with col2:
        risk_level = get_risk_level(score)
        render_metric_card("Risk Level", risk_level, ThemeConfig.PRIMARY_COLOR)
        st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        rate_impact = get_rate_impact(score)
        render_metric_card("Rate Impact", rate_impact, ThemeConfig.ACCENT_WARNING)


def render_metric_card(label: str, value: str, color: str):
    """Render a single metric card"""
    st.markdown(
        f"""
        <div style="background-color: #1E2433; border: 1px solid #3A4556; 
                    border-radius: 12px; padding: 1.25rem; text-align: center;">
            <div style="font-size: 1.75rem; font-weight: 700; color: {color}; margin-bottom: 0.5rem;">{value}</div>
            <div style="font-size: 0.8rem; color: #B0B8C4;">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def calculate_approval_chance(score: float) -> str:
    """Calculate approval chance based on FICO score"""
    if score >= 800:
        return "Very High"
    elif score >= 740:
        return "High"
    elif score >= 670:
        return "Moderate"
    elif score >= 580:
        return "Low"
    else:
        return "Very Low"


def get_risk_level(score: float) -> str:
    """Get risk level description based on FICO score"""
    if score >= 800:
        return "Minimal"
    elif score >= 740:
        return "Low"
    elif score >= 670:
        return "Moderate"
    elif score >= 580:
        return "Elevated"
    else:
        return "High"


def get_rate_impact(score: float) -> str:
    """Get interest rate impact based on FICO score"""
    if score >= 800:
        return "Best Rates"
    elif score >= 740:
        return "Good Rates"
    elif score >= 670:
        return "Standard"
    elif score >= 580:
        return "Higher Rates"
    else:
        return "Premium Rates"

