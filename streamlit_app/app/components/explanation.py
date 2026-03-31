"""
Explanation Section Component for Credit Scoring System
"""
import streamlit as st
from typing import Dict, List
from app.config.settings import Settings


def render_explanation_section(score: float, shap_values: Dict[str, float], user_inputs: Dict):
    """Render the AI explanation section with improvement tips"""
    
    col_header, col_button = st.columns([4, 1])
    
    with col_header:
        st.markdown(
            """
            <div class="custom-card">
                <h3 style="color: #FFFFFF; font-size: 1.25rem; margin-bottom: 0.5rem;">
                    🤖 AI-Powered Analysis
                </h3>
                <p style="color: #B0B8C4; font-size: 0.85rem;">
                    Personalized insights and recommendations
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col_button:
        if st.button("🤖 Ask AI", type="primary", use_container_width=True, key="ask_ai_analysis"):
            # Initialize Gemini if not already
            from app.services.gemini_service import gemini_service
            if not gemini_service._initialized:
                gemini_service.initialize()
            
            # Generate AI explanation
            with st.spinner("AI is analyzing your profile..."):
                ai_explanation = gemini_service.generate_score_explanation(score, shap_values, user_inputs)
                st.session_state.ai_explanation = ai_explanation
    
    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    
    # Check if AI explanation is available
    if 'ai_explanation' in st.session_state and st.session_state.ai_explanation:
        explanation = st.session_state.ai_explanation
        border_color = "#00C851"  # Green for AI
        title = "🤖 AI-Generated Analysis"
    else:
        explanation = generate_score_explanation(score, shap_values, user_inputs)
        border_color = "#4A90D9"  # Blue for standard
        title = "📋 Risk Summary"
    
    # Display explanation
    st.markdown(
        f"""
        <div style="background-color: #1E2433; border-radius: 12px; padding: 1.5rem; 
                    border-left: 4px solid {border_color}; margin-bottom: 1.5rem;">
            <h4 style="color: {border_color}; font-size: 1rem; margin-bottom: 1rem;">
                {title}
            </h4>
            <p style="color: #FFFFFF; font-size: 0.95rem; line-height: 1.7;">
                {explanation}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Improvement suggestions
    st.markdown("### 💡 Risk Reduction Tips")
    
    tips = generate_improvement_tips(score, shap_values, user_inputs)
    
    for tip in tips:
        impact_class = tip["impact"].lower()
        impact_color = {
            "high": "#00C851",
            "medium": "#FFBB33",
            "low": "#33B5E5"
        }.get(impact_class, "#4A90D9")
        
        st.markdown(
            f"""
            <div class="improvement-tip {impact_class}-impact" style="border-left-color: {impact_color};">
                <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 0.5rem;">
                    <h4 style="color: #FFFFFF; font-size: 1rem; margin: 0;">
                        {tip['icon']} {tip['title']}
                    </h4>
                    <span style="background-color: {impact_color}; color: #000; padding: 0.25rem 0.75rem; 
                                 border-radius: 12px; font-size: 0.75rem; font-weight: 600;">
                        {tip['impact']} Impact
                    </span>
                </div>
                <p style="color: #B0B8C4; font-size: 0.9rem; margin: 0; line-height: 1.6;">
                    {tip['description']}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


def generate_score_explanation(score: float, shap_values: Dict[str, float], user_inputs: Dict) -> str:
    """Generate a natural language explanation of the score"""
    
    category = Settings.get_score_category(score)
    
    # Find top positive and negative factors
    sorted_factors = sorted(shap_values.items(), key=lambda x: x[1], reverse=True)
    top_positive = [f for f in sorted_factors if f[1] > 0][:2]
    top_negative = [f for f in sorted_factors if f[1] < 0][:2]
    
    from app.config.settings import Settings as SettingsClass
    risk_pct = SettingsClass.fico_to_risk_percentage(score)
    explanation = f"Your credit score of <strong>{int(score)}</strong> (FICO) places you in the <strong>{category}</strong> category with a risk level of <strong>{risk_pct:.1f}%</strong>. "
    
    if top_negative:
        factors = " and ".join([f[0].replace("_", " ").title() for f in top_negative])
        explanation += f"Your score benefits from your strong <strong>{factors}</strong>. "
    
    if top_positive:
        factors = " and ".join([f[0].replace("_", " ").title() for f in top_positive])
        explanation += f"However, <strong>{factors}</strong> are contributing to higher risk. "
    
    if score <= 25:
        explanation += "You present a low-risk profile and should qualify for favorable terms."
    elif score <= 50:
        explanation += "You have a moderate risk profile with room for improvement."
    else:
        explanation += "There are opportunities to significantly reduce your risk level."
    
    return explanation


def generate_improvement_tips(score: float, shap_values: Dict[str, float], user_inputs: Dict) -> List[Dict]:
    """Generate personalized improvement tips"""
    
    tips = []
    
    # Check loan to income ratio
    credit = user_inputs.get('credit_amount', 500000)
    income = user_inputs.get('annual_income', 150000)
    
    if credit / max(income, 1) > 4:
        tips.append({
            "icon": "💰",
            "title": "Consider Lower Loan Amount",
            "description": "Your loan amount is high relative to income. Consider reducing the loan amount to lower your risk profile.",
            "impact": "High"
        })
    
    # Check external scores
    ext_scores = [
        user_inputs.get('ext_source_1', 0.5),
        user_inputs.get('ext_source_2', 0.5),
        user_inputs.get('ext_source_3', 0.5)
    ]
    avg_ext = sum(ext_scores) / len(ext_scores)
    
    if avg_ext < 0.5:
        tips.append({
            "icon": "📊",
            "title": "Improve External Credit Scores",
            "description": "Your external credit scores are below average. Focus on improving your credit bureau ratings.",
            "impact": "High"
        })
    
    # Check employment length
    if user_inputs.get('employment_length', 5) < 2:
        tips.append({
            "icon": "💼",
            "title": "Build Employment Stability",
            "description": "Longer employment tenure improves your creditworthiness. Consider staying longer with current employer.",
            "impact": "Medium"
        })
    
    # Check age
    if user_inputs.get('age', 35) < 25:
        tips.append({
            "icon": "📅",
            "title": "Build Financial History",
            "description": "Young applicants benefit from building a longer financial track record over time.",
            "impact": "Low"
        })
    
    # General tip for good scores
    if score <= 25 and len(tips) < 2:
        tips.append({
            "icon": "🌟",
            "title": "Maintain Current Profile",
            "description": "You're doing well! Continue maintaining your current financial practices.",
            "impact": "Low"
        })
    
    return tips[:5]
