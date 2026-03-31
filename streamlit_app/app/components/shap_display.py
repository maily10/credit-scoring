"""
SHAP Display Component for Credit Scoring System
"""
import streamlit as st
from typing import Dict, List, Any
from app.config.theme import ThemeConfig


def render_shap_chart(shap_values: Dict[str, float]):
    """Render a visual chart showing top factors impact using Plotly
    
    SHAP values represent the impact on log-odds. We display them scaled for better visualization.
    Positive SHAP = increases default risk (bad for credit score)
    Negative SHAP = decreases default risk (good for credit score)
    """
    import plotly.graph_objects as go
    
    # Get top 10 factors by absolute value
    sorted_factors = sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)[:10]
    
    if not sorted_factors:
        return
    
    # Prepare data
    features = [f for f, _ in sorted_factors]
    values = [v for _, v in sorted_factors]
    
    # Separate positive and negative values
    # Red = positive SHAP = increases risk, Green = negative SHAP = reduces risk
    colors = ['#FF4444' if v >= 0 else '#00C851' for v in values]
    
    # Create horizontal bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        y=features,
        x=values,
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color='rgba(255, 255, 255, 0.2)', width=1)
        ),
        text=[f"{v:+.4f}" for v in values],  # Show 4 decimal places for SHAP values
        textposition='outside',
        textfont=dict(size=12, color='#FFFFFF', family='sans-serif'),
        hovertemplate='<b>%{y}</b><br>SHAP Impact: %{x:+.6f}<extra></extra>'
    ))
    
    # Update layout with dark theme
    fig.update_layout(
        title={
            'text': '📊 Risk Factor Analysis (SHAP Values)',
            'font': {'size': 20, 'color': '#FFFFFF', 'family': 'sans-serif'},
            'x': 0.5,
            'xanchor': 'center'
        },
        xaxis=dict(
            title='SHAP Impact on Default Probability',
            title_font=dict(size=14, color='#B0B8C4'),
            tickfont=dict(size=11, color='#B0B8C4'),
            gridcolor='rgba(58, 69, 86, 0.5)',
            zeroline=True,
            zerolinecolor='rgba(255, 255, 255, 0.3)',
            zerolinewidth=2
        ),
        yaxis=dict(
            title_font=dict(size=14, color='#B0B8C4'),
            tickfont=dict(size=11, color='#FFFFFF'),
            gridcolor='rgba(58, 69, 86, 0.3)'
        ),
        plot_bgcolor='#1E2433',
        paper_bgcolor='#1E2433',
        height=500,
        margin=dict(l=20, r=80, t=80, b=60),
        hovermode='closest',
        showlegend=False
    )
    
    # Add annotation
    fig.add_annotation(
        text="Red bars increase risk (↑ probability) | Green bars reduce risk (↓ probability)",
        xref="paper", yref="paper",
        x=0.5, y=-0.12,
        showarrow=False,
        font=dict(size=11, color='#6B7280'),
        xanchor='center'
    )
    
    # Display the chart
    st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def render_shap_explanation(shap_values: Dict[str, float], feature_names: Dict[str, str] = None):
    """Render SHAP feature importance visualization"""
    
    st.markdown(
        """
        <div class="custom-card">
            <h3 style="color: #FFFFFF; font-size: 1.25rem; margin-bottom: 0.5rem;">
                🔍 Feature Impact Analysis
            </h3>
            <p style="color: #B0B8C4; font-size: 0.85rem; margin-bottom: 1.5rem;">
                Understanding which factors influence your risk assessment
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Sort features by absolute SHAP value
    sorted_features = sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)
    
    # Calculate max value for scaling
    max_value = max(abs(v) for v in shap_values.values()) if shap_values else 1
    
    # Render each feature
    for feature, value in sorted_features:
        display_name = feature_names.get(feature, feature) if feature_names else feature
        render_shap_bar(display_name, value, max_value)


def render_shap_bar(feature_name: str, value: float, max_value: float):
    """Render a single SHAP feature bar"""
    
    # Calculate bar width as percentage
    bar_width = abs(value) / max_value * 100 if max_value > 0 else 0
    
    # Determine color and direction based on positive/negative value
    if value >= 0:
        bar_color = f"linear-gradient(90deg, #FF6B6B 0%, {ThemeConfig.ACCENT_ERROR} 100%)"
        direction = "positive"
        icon = "📈"
        impact_text = "Increases risk"
    else:
        bar_color = f"linear-gradient(90deg, {ThemeConfig.ACCENT_SUCCESS} 0%, #00E676 100%)"
        direction = "negative"
        icon = "📉"
        impact_text = "Reduces risk"
    
    st.markdown(
        f"""
        <div style="padding: 0.75rem 0; border-bottom: 1px solid #3A4556;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                <div style="display: flex; align-items: center;">
                    <span style="margin-right: 0.5rem;">{icon}</span>
                    <span style="color: #FFFFFF; font-size: 0.95rem; font-weight: 500;">{feature_name}</span>
                </div>
                <div style=\"display: flex; align-items: center;\">
                    <span style=\"color: {'#FF4444' if value >= 0 else '#00C851'}; font-size: 0.9rem; font-weight: 600;\">
                        {'+' if value >= 0 else ''}{value:.6f}
                    </span>
                    <span style=\"color: #6B7280; font-size: 0.75rem; margin-left: 0.5rem;\">
                        ({impact_text})
                    </span>
                </div>
            </div>
            <div style="background-color: #252B3B; border-radius: 6px; height: 8px; overflow: hidden;">
                <div style="height: 100%; width: {bar_width}%; background: {bar_color}; 
                            border-radius: 6px; transition: width 0.5s ease;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_shap_summary(shap_values: Dict[str, float]):
    """Render a summary of SHAP analysis"""
    
    positive_factors = [(k, v) for k, v in shap_values.items() if v > 0]
    negative_factors = [(k, v) for k, v in shap_values.items() if v < 0]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            """
            <div style="background-color: rgba(255, 68, 68, 0.1); border: 1px solid #FF4444; 
                        border-radius: 12px; padding: 1.25rem;">
                <h4 style="color: #FF4444; font-size: 1rem; margin-bottom: 1rem;">
                    ⚠️ Risk Increasing Factors
                </h4>
            """,
            unsafe_allow_html=True
        )
        
        if positive_factors:
            for feature, value in sorted(positive_factors, key=lambda x: x[1], reverse=True)[:5]:
                st.markdown(
                    f"""
                    <div style="display: flex; justify-content: space-between; padding: 0.25rem 0;">
                        <span style="color: #FFFFFF; font-size: 0.85rem;">{feature}</span>
                        <span style="color: #FF4444; font-size: 0.85rem; font-weight: 600;">+{value:.2f}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.markdown("<p style='color: #6B7280; font-size: 0.85rem;'>No risk increasing factors</p>", unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown(
            """
            <div style="background-color: rgba(0, 200, 81, 0.1); border: 1px solid #00C851; 
                        border-radius: 12px; padding: 1.25rem;">
                <h4 style="color: #00C851; font-size: 1rem; margin-bottom: 1rem;">
                    ✅ Risk Reducing Factors
                </h4>
            """,
            unsafe_allow_html=True
        )
        
        if negative_factors:
            for feature, value in sorted(negative_factors, key=lambda x: x[1])[:5]:
                st.markdown(
                    f"""
                    <div style="display: flex; justify-content: space-between; padding: 0.25rem 0;">
                        <span style="color: #FFFFFF; font-size: 0.85rem;">{feature}</span>
                        <span style="color: #00C851; font-size: 0.85rem; font-weight: 600;">{value:.2f}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.markdown("<p style='color: #6B7280; font-size: 0.85rem;'>No risk reducing factors</p>", unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)


def render_shap_waterfall(base_score: float, shap_values: Dict[str, float], final_score: float):
    """Render a waterfall chart showing how SHAP values affect the prediction
    
    Note: SHAP values are in log-odds space. We show the contribution pattern.
    """
    from app.config.settings import Settings
    
    st.markdown(
        """
        <div class="custom-card">
            <h3 style="color: #FFFFFF;">📊 SHAP Value Breakdown</h3>
            <p style="color: #B0B8C4; font-size: 0.85rem;">
                How features contribute to the prediction (in log-odds space)
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Show base value (model's expected output)
    st.markdown(
        f"""
        <div style="display: flex; align-items: center; padding: 1rem; background-color: #1E2433; 
                    border-radius: 8px; margin-bottom: 0.5rem;">
            <span style="color: #B0B8C4; flex: 1;">Base Value (Model Average)</span>
            <span style="color: #FFFFFF; font-size: 1.1rem; font-weight: 600;">{base_score:.6f}</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Feature contributions (SHAP values)
    sorted_features = sorted(shap_values.items(), key=lambda x: abs(x[1]), reverse=True)
    for feature, value in sorted_features[:10]:
        color = "#FF4444" if value >= 0 else "#00C851"
        sign = "+" if value >= 0 else ""
        
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; padding: 0.75rem 1rem; 
                        border-left: 3px solid {color}; margin-left: 1rem; margin-bottom: 0.25rem;">
                <span style="color: #FFFFFF; flex: 1; font-size: 0.9rem;">{feature}</span>
                <span style="color: {color}; font-weight: 600; font-family: monospace;">{sign}{value:.6f}</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # Final FICO score
    risk_pct = Settings.fico_to_risk_percentage(final_score)
    category = Settings.get_score_category(final_score)
    color = Settings.get_score_color(final_score)
    
    st.markdown(
        f"""
        <div style="display: flex; align-items: center; padding: 1rem; 
                    background: linear-gradient(135deg, #2C5282 0%, #6B8DD6 100%); 
                    border-radius: 8px; margin-top: 0.5rem;">
            <span style="color: #FFFFFF; flex: 1; font-weight: 600;">Final Credit Score</span>
            <span style="color: #FFFFFF; font-size: 1.5rem; font-weight: 700;">{int(final_score)}</span>
        </div>
        <div style="text-align: center; margin-top: 0.5rem; color: #B0B8C4; font-size: 0.85rem;">
            FICO: {int(final_score)} ({category}) | Risk: {risk_pct:.1f}%
        </div>
        """,
        unsafe_allow_html=True
    )
