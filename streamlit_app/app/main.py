"""
Credit Scoring System - Main Streamlit Application
Risk Assessment & Prediction Platform with Real ML Models
"""
import streamlit as st
import sys
import numpy as np
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent.parent / ".env"
    load_dotenv(env_path)
except ImportError:
    pass

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.config.settings import Settings
from app.config.theme import ThemeConfig
from app.components import (
    render_header,
    render_sidebar,
    render_score_display,
    render_input_form,
    render_shap_explanation,
    render_shap_chart,
    render_chat_section,
    render_explanation_section,
    get_default_inputs,
    validate_inputs
)
from app.components.shap_display import render_shap_summary, render_shap_waterfall
from app.services.scoring_service import scoring_service
from app.services.shap_service import shap_service
from app.services.gemini_service import gemini_service


# Page configuration
st.set_page_config(
    page_title=Settings.APP_NAME,
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom theme CSS
st.markdown(ThemeConfig.get_custom_css(), unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables"""
    if "risk_score" not in st.session_state:
        st.session_state.risk_score = None
    if "shap_values" not in st.session_state:
        st.session_state.shap_values = None
    if "user_inputs" not in st.session_state:
        st.session_state.user_inputs = get_default_inputs()
    if "feature_contributions" not in st.session_state:
        st.session_state.feature_contributions = None
    if "score_calculated" not in st.session_state:
        st.session_state.score_calculated = False
    if "model_initialized" not in st.session_state:
        st.session_state.model_initialized = False


def initialize_model():
    """Initialize the ML model"""
    if not st.session_state.model_initialized:
        success = scoring_service.initialize(model_name="lightgbm")
        st.session_state.model_initialized = success
        if success:
            st.sidebar.success("✓ LightGBM model loaded")
        else:
            st.sidebar.warning("⚠ Using mock scoring")


def main():
    """Main application entry point"""
    
    # Initialize session state
    initialize_session_state()
    
    # Render sidebar and get current page
    page = render_sidebar()
    
    # Initialize model
    initialize_model()
    
    # Render main header
    render_header()
    
    # Route to appropriate page
    if page == "🎯 Risk Assessment":
        render_assessment_page()
    elif page == "📊 Analysis":
        render_analysis_page()
    elif page == "💬 AI Assistant":
        render_chat_page()


def render_assessment_page():
    """Render the main assessment page"""
    
    st.markdown(
        """
        <div style="margin-bottom: 2rem;">
            <h2 style="color: #FFFFFF; font-size: 1.75rem; margin-bottom: 0.5rem;">
                🎯 Credit Risk Assessment
            </h2>
            <p style="color: #B0B8C4;">
                Enter loan and applicant information to assess default risk
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Two-column layout
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        # Input form
        user_inputs = render_input_form()
        
        # Calculate button
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
        
        col_btn1, col_btn2, col_btn3 = st.columns([1.2, 0.8, 2])
        
        with col_btn1:
            calculate_btn = st.button("🔍 Assess Risk", type="primary", width='stretch')
        
        with col_btn2:
            reset_btn = st.button("🔄 Reset", width='stretch')
        
        if reset_btn:
            st.session_state.risk_score = None
            st.session_state.shap_values = None
            st.session_state.score_calculated = False
            st.rerun()
        
        if calculate_btn:
            # Validate inputs
            is_valid, errors = validate_inputs(user_inputs)
            
            if not is_valid:
                for error in errors:
                    st.error(f"❌ {error}")
            else:
                st.session_state.user_inputs = user_inputs
                
                # Calculate score with real SHAP values
                with st.spinner("Analyzing risk profile..."):
                    score, contributions, features_df = scoring_service.calculate_score(user_inputs)
                    
                    # Calculate SHAP values using the real SHAP explainer
                    shap_values = shap_service.calculate_shap_values(
                        features_df=features_df,
                        user_inputs=user_inputs,
                        feature_contributions=contributions
                    )
                    
                    # Store in session state
                    st.session_state.risk_score = score
                    st.session_state.feature_contributions = contributions
                    st.session_state.shap_values = shap_values
                    st.session_state.features_df = features_df
                    st.session_state.score_calculated = True
                
                st.success("✅ Risk assessment complete!")
                st.rerun()
    
    with col2:
        # Score display
        if st.session_state.score_calculated and st.session_state.risk_score is not None:
            render_score_display(st.session_state.risk_score)
            
            # Quick insights
            st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
            
            score_factors = scoring_service.get_risk_factors(st.session_state.risk_score)
            
            st.markdown(
                f"""
                <div style="background-color: #1E2433; border: 1px solid #3A4556; 
                            border-radius: 12px; padding: 1.5rem; margin-top: 1.5rem;">
                    <h4 style="color: #FFFFFF; margin-bottom: 1rem; font-size: 1.1rem;">📋 Quick Summary</h4>
                    <div style="margin-bottom: 0.75rem; display: flex; justify-content: space-between;">
                        <span style="color: #B0B8C4; font-size: 0.9rem;">Approval Likelihood:</span>
                        <span style="color: #4A90D9; font-weight: 600; font-size: 0.9rem;">
                            {score_factors['approval_likelihood']}
                        </span>
                    </div>
                    <div style="margin-bottom: 0.75rem; display: flex; justify-content: space-between;">
                        <span style="color: #B0B8C4; font-size: 0.9rem;">Interest Rate Tier:</span>
                        <span style="color: #4A90D9; font-weight: 600; font-size: 0.9rem;">
                            {score_factors['interest_rate_tier']}
                        </span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span style="color: #B0B8C4; font-size: 0.9rem;">Recommendation:</span>
                        <span style="color: #4A90D9; font-weight: 600; font-size: 0.9rem;">
                            {score_factors['recommendation'][:30]}...
                        </span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            # Placeholder when no score
            st.markdown(
                """
                <div style="background: linear-gradient(135deg, #1A1F2E 0%, #252B3B 100%); 
                            border-radius: 20px; padding: 2.5rem; text-align: center; 
                            border: 1px solid #3A4556; opacity: 0.5;">
                    <div style="margin-bottom: 1rem;">
                        <span style="color: #6B7280; font-size: 0.9rem;">RISK SCORE</span>
                    </div>
                    <div style="font-size: 4rem; color: #3A4556; font-weight: 800;">---</div>
                    <div style="color: #3A4556; font-size: 1.25rem;">Waiting for data</div>
                    <p style="color: #6B7280; margin-top: 1.5rem; font-size: 0.9rem;">
                        Fill in the information and click "Assess Risk" to see results
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )


def render_analysis_page():
    """Render the analysis page with SHAP explanations"""
    
    st.markdown(
        """
        <div style="margin-bottom: 2rem;">
            <h2 style="color: #FFFFFF; font-size: 1.75rem; margin-bottom: 0.5rem;">
                📊 Detailed Analysis
            </h2>
            <p style="color: #B0B8C4;">
                Understand what factors influence your risk assessment
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    if not st.session_state.score_calculated or st.session_state.risk_score is None:
        st.warning("⚠️ Please complete a risk assessment first in the 'Risk Assessment' section.")
        return
    
    score = st.session_state.risk_score
    shap_values = st.session_state.shap_values
    user_inputs = st.session_state.user_inputs
    
    # Score summary at top
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        category = Settings.get_score_category(score)
        color = Settings.get_score_color(score)
        risk_pct = Settings.fico_to_risk_percentage(score)
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-value" style="color: {color};">{int(score)}</div>
                <div class="metric-label">FICO Score ({category}) - Risk: {risk_pct:.1f}%</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col2:
        risk_increasing = len([v for v in shap_values.values() if v > 0])
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-value" style="color: #FF4444;">{risk_increasing}</div>
                <div class="metric-label">Risk Increasing Factors</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col3:
        risk_reducing = len([v for v in shap_values.values() if v < 0])
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-value" style="color: #00C851;">{risk_reducing}</div>
                <div class="metric-label">Risk Reducing Factors</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)
    
    # Tabs for different analyses
    tab1, tab2, tab3 = st.tabs(["🔍 Feature Impact", "📈 Score Breakdown", "💡 Recommendations"])
    
    with tab1:
        formatted_shap = shap_service.format_shap_for_display(shap_values)
        render_shap_chart(formatted_shap)
        render_shap_explanation(formatted_shap)
        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
        render_shap_summary(formatted_shap)
    
    with tab2:
        # Get base value from SHAP explainer if available
        base_value = 0.0
        if hasattr(shap_service, 'explainer') and shap_service.explainer is not None:
            try:
                base_value = float(shap_service.explainer.expected_value)
                if isinstance(base_value, (list, np.ndarray)):
                    base_value = float(base_value[1] if len(base_value) > 1 else base_value[0])
            except:
                base_value = 0.0
        
        render_shap_waterfall(
            base_score=base_value,  # SHAP base value (expected model output)
            shap_values=shap_service.format_shap_for_display(shap_values),
            final_score=score
        )
    
    with tab3:
        render_explanation_section(score, shap_values, user_inputs)


def render_chat_page():
    """Render the AI chat assistant page"""
    
    st.markdown(
        """
        <div style="margin-bottom: 2rem;">
            <h2 style="color: #FFFFFF; font-size: 1.75rem; margin-bottom: 0.5rem;">
                💬 AI Risk Advisor
            </h2>
            <p style="color: #B0B8C4;">
                Ask questions about your risk assessment and get personalized advice
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Show current score context if available
    if st.session_state.score_calculated and st.session_state.risk_score is not None:
        score = st.session_state.risk_score
        category = Settings.get_score_category(score)
        color = Settings.get_score_color(score)
        
        risk_pct = Settings.fico_to_risk_percentage(score)
        st.markdown(
            f"""
            <div style="background: linear-gradient(135deg, #1E2433 0%, #252B3B 100%); 
                        border-radius: 12px; padding: 1rem 1.5rem; margin-bottom: 1.5rem;
                        display: flex; align-items: center; border: 1px solid #3A4556;">
                <div style="flex: 1;">
                    <span style="color: #6B7280; font-size: 0.85rem;">Current Assessment</span>
                    <div style="color: #FFFFFF; font-size: 1.1rem; font-weight: 600;">
                        <span style="color: {color}; font-size: 1.5rem;">{int(score)}</span> - {category} (Risk: {risk_pct:.1f}%)
                    </div>
                </div>
                <div style="color: #4A90D9; font-size: 0.9rem;">
                    ✨ AI will personalize responses based on your assessment
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.info("💡 Complete a risk assessment first for more personalized advice!")
    
    # Render chat section
    render_chat_section()


if __name__ == "__main__":
    main()
