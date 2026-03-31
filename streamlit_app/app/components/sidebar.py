"""
Sidebar Component for Credit Scoring System
"""
import streamlit as st
from app.config.settings import Settings


def render_sidebar():
    """Render the sidebar with navigation and info"""
    with st.sidebar:
        # Logo and Title
        st.markdown(
            """
            <div style="text-align: center; padding: 1rem 0 2rem 0;">
                <h2 style="color: #4A90D9; font-size: 1.5rem; font-weight: 700; margin-bottom: 0.5rem;">
                    💳 Credit Risk
                </h2>
                <p style="color: #B0B8C4; font-size: 0.85rem;">AI-Powered Assessment</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.divider()
        
        # Navigation
        st.markdown("### 📍 Navigation")
        page = st.radio(
            "Select Section",
            options=["🎯 Risk Assessment", "📊 Analysis", "💬 AI Assistant"],
            label_visibility="collapsed"
        )
        
        st.divider()
        
        # Risk Score Legend
        st.markdown("### 📈 Risk Score Guide")
        
        for category, (min_score, max_score) in Settings.SCORE_CATEGORIES.items():
            color = Settings.SCORE_COLORS[category]
            st.markdown(
                f"""
                <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                    <div style="width: 12px; height: 12px; background-color: {color}; 
                                border-radius: 3px; margin-right: 0.75rem;"></div>
                    <span style="color: #FFFFFF; font-size: 0.9rem; flex: 1;">{category}</span>
                    <span style="color: #B0B8C4; font-size: 0.8rem;">{min_score}-{max_score}%</span>
                </div>
                """,
                unsafe_allow_html=True
            )
        
        st.divider()
        
        # Quick Stats
        st.markdown("### 📊 Current Assessment")
        if 'risk_score' in st.session_state and st.session_state.risk_score is not None:
            score = st.session_state.risk_score
            category = Settings.get_score_category(score)
            color = Settings.get_score_color(score)
            risk_pct = Settings.fico_to_risk_percentage(score)
            
            st.markdown(
                f"""
                <div style="background-color: #1E2433; border-radius: 12px; padding: 1rem; 
                            text-align: center; border: 1px solid #3A4556;">
                    <div style="font-size: 2.5rem; font-weight: 800; color: {color};">{int(score)}</div>
                    <div style="color: #B0B8C4; font-size: 0.85rem; margin-top: 0.25rem;">{category}</div>
                    <div style="color: #6B7280; font-size: 0.75rem; margin-top: 0.5rem;">Risk: {risk_pct:.1f}%</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.info("Enter information to see risk score")
        
        st.divider()
        
        # AI Status indicator
        from app.services.gemini_service import gemini_service
        if not gemini_service._initialized:
            gemini_service.initialize()
        
        if gemini_service._initialized:
            ai_status = "🤖 AI Assistant: Active"
            ai_color = "#00C851"
        else:
            ai_status = "🤖 AI Assistant: Offline"
            ai_color = "#FF8800"
        
        st.markdown(
            f"""
            <div style="text-align: center; padding: 0.5rem; background-color: rgba(0,0,0,0.2); 
                        border-radius: 8px; margin-bottom: 0.5rem;">
                <span style="color: {ai_color}; font-size: 0.75rem; font-weight: 600;">
                    {ai_status}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Footer
        st.markdown(
            f"""
            <div style="text-align: center; padding-top: 1rem;">
                <p style="color: #6B7280; font-size: 0.75rem;">
                    Version {Settings.VERSION}<br>
                    Powered by ML Models & Gemini 2.5
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    return page
