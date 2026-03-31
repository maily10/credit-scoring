"""
Theme Configuration for Streamlit Application
"""


class ThemeConfig:
    """Dark Blue Professional Theme Configuration"""
    
    # Primary Colors
    PRIMARY_COLOR = "#4A90D9"
    PRIMARY_DARK = "#2C5282"
    PRIMARY_LIGHT = "#6BA3E0"
    
    # Background Colors
    BG_PRIMARY = "#0E1117"
    BG_SECONDARY = "#1A1F2E"
    BG_TERTIARY = "#252B3B"
    BG_CARD = "#1E2433"
    
    # Gradient Colors
    GRADIENT_START = "#2C5282"
    GRADIENT_END = "#6B8DD6"
    
    # Text Colors
    TEXT_PRIMARY = "#FFFFFF"
    TEXT_SECONDARY = "#B0B8C4"
    TEXT_MUTED = "#6B7280"
    
    # Accent Colors
    ACCENT_SUCCESS = "#00C851"
    ACCENT_WARNING = "#FFBB33"
    ACCENT_ERROR = "#FF4444"
    ACCENT_INFO = "#33B5E5"
    
    # Border Colors
    BORDER_COLOR = "#3A4556"
    BORDER_LIGHT = "#4A5568"
    
    @classmethod
    def get_custom_css(cls) -> str:
        """Generate custom CSS for the application"""
        return f"""
        <style>
            /* Main App Styling */
            .stApp {{
                background-color: {cls.BG_PRIMARY};
            }}
            
            /* Header Styling */
            .main-header {{
                background: linear-gradient(135deg, {cls.GRADIENT_START} 0%, {cls.GRADIENT_END} 100%);
                padding: 2rem 2.5rem;
                border-radius: 16px;
                margin-bottom: 2rem;
                box-shadow: 0 8px 32px rgba(74, 144, 217, 0.15);
            }}
            
            .main-header h1 {{
                color: {cls.TEXT_PRIMARY};
                font-size: 2.5rem;
                font-weight: 700;
                margin-bottom: 0.5rem;
                letter-spacing: -0.5px;
            }}
            
            .main-header p {{
                color: {cls.TEXT_SECONDARY};
                font-size: 1.1rem;
                margin: 0;
            }}
            
            /* Card Styling */
            .custom-card {{
                background-color: {cls.BG_CARD};
                border: 1px solid {cls.BORDER_COLOR};
                border-radius: 12px;
                padding: 1.5rem;
                margin-bottom: 1rem;
                box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
            }}
            
            .custom-card h3 {{
                color: {cls.TEXT_PRIMARY};
                font-size: 1.25rem;
                font-weight: 600;
                margin-bottom: 1rem;
                padding-bottom: 0.75rem;
                border-bottom: 1px solid {cls.BORDER_COLOR};
            }}
            
            /* Score Display */
            .score-container {{
                background: linear-gradient(135deg, {cls.BG_SECONDARY} 0%, {cls.BG_TERTIARY} 100%);
                border-radius: 20px;
                padding: 2.5rem;
                text-align: center;
                border: 1px solid {cls.BORDER_COLOR};
                box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            }}
            
            .score-value {{
                font-size: 5rem;
                font-weight: 800;
                line-height: 1;
                margin-bottom: 0.5rem;
                text-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
            }}
            
            .score-category {{
                font-size: 1.5rem;
                font-weight: 600;
                margin-bottom: 0.5rem;
            }}
            
            .score-range {{
                color: {cls.TEXT_MUTED};
                font-size: 0.9rem;
            }}
            
            /* Progress Bar for Score */
            .score-progress {{
                background-color: {cls.BG_TERTIARY};
                border-radius: 10px;
                height: 12px;
                margin-top: 1.5rem;
                overflow: hidden;
            }}
            
            .score-progress-bar {{
                height: 100%;
                border-radius: 10px;
                transition: width 0.5s ease-in-out;
            }}
            
            /* SHAP Section */
            .shap-container {{
                background-color: {cls.BG_CARD};
                border-radius: 12px;
                padding: 1.5rem;
                border: 1px solid {cls.BORDER_COLOR};
            }}
            
            .shap-feature {{
                display: flex;
                align-items: center;
                padding: 0.75rem 0;
                border-bottom: 1px solid {cls.BORDER_COLOR};
            }}
            
            .shap-feature:last-child {{
                border-bottom: none;
            }}
            
            .shap-bar-positive {{
                background: linear-gradient(90deg, {cls.ACCENT_SUCCESS} 0%, #00E676 100%);
            }}
            
            .shap-bar-negative {{
                background: linear-gradient(90deg, #FF6B6B 0%, {cls.ACCENT_ERROR} 100%);
            }}
            
            /* Chat Section */
            .chat-container {{
                background-color: {cls.BG_CARD};
                border-radius: 12px;
                padding: 1.5rem;
                border: 1px solid {cls.BORDER_COLOR};
                height: 500px;
                overflow-y: auto;
            }}
            
            .chat-message {{
                padding: 1rem;
                border-radius: 12px;
                margin-bottom: 1rem;
                max-width: 85%;
            }}
            
            .chat-message.user {{
                background: linear-gradient(135deg, {cls.PRIMARY_COLOR} 0%, {cls.PRIMARY_LIGHT} 100%);
                margin-left: auto;
            }}
            
            .chat-message.assistant {{
                background-color: {cls.BG_TERTIARY};
                border: 1px solid {cls.BORDER_COLOR};
            }}
            
            /* Input Fields */
            .stTextInput > div > div > input {{
                background-color: {cls.BG_TERTIARY};
                border: 1px solid {cls.BORDER_COLOR};
                border-radius: 8px;
                color: {cls.TEXT_PRIMARY};
            }}
            
            .stNumberInput > div > div > input {{
                background-color: {cls.BG_TERTIARY};
                border: 1px solid {cls.BORDER_COLOR};
                border-radius: 8px;
                color: {cls.TEXT_PRIMARY};
            }}
            
            .stSelectbox > div > div {{
                background-color: {cls.BG_TERTIARY};
                border: 1px solid {cls.BORDER_COLOR};
                border-radius: 8px;
            }}
            
            /* Buttons */
            .stButton > button {{
                background: linear-gradient(135deg, {cls.PRIMARY_COLOR} 0%, {cls.PRIMARY_DARK} 100%);
                color: {cls.TEXT_PRIMARY};
                border: none;
                border-radius: 8px;
                padding: 0.75rem 2rem;
                font-weight: 600;
                transition: all 0.3s ease;
                box-shadow: 0 4px 12px rgba(74, 144, 217, 0.3);
            }}
            
            .stButton > button:hover {{
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(74, 144, 217, 0.4);
            }}
            
            /* Tabs */
            .stTabs [data-baseweb="tab-list"] {{
                background-color: {cls.BG_SECONDARY};
                border-radius: 12px;
                padding: 0.5rem;
                gap: 0.5rem;
            }}
            
            .stTabs [data-baseweb="tab"] {{
                background-color: transparent;
                border-radius: 8px;
                color: {cls.TEXT_SECONDARY};
                padding: 0.75rem 1.5rem;
            }}
            
            .stTabs [aria-selected="true"] {{
                background: linear-gradient(135deg, {cls.PRIMARY_COLOR} 0%, {cls.PRIMARY_DARK} 100%);
                color: {cls.TEXT_PRIMARY};
            }}
            
            /* Expander */
            .streamlit-expanderHeader {{
                background-color: {cls.BG_SECONDARY};
                border-radius: 8px;
                color: {cls.TEXT_PRIMARY};
            }}
            
            /* Metrics */
            .metric-card {{
                background-color: {cls.BG_CARD};
                border: 1px solid {cls.BORDER_COLOR};
                border-radius: 12px;
                padding: 1.25rem;
                text-align: center;
            }}
            
            .metric-value {{
                font-size: 2rem;
                font-weight: 700;
                color: {cls.PRIMARY_COLOR};
            }}
            
            .metric-label {{
                font-size: 0.875rem;
                color: {cls.TEXT_SECONDARY};
                margin-top: 0.5rem;
            }}
            
            /* Sidebar */
            section[data-testid="stSidebar"] {{
                background-color: {cls.BG_SECONDARY};
                border-right: 1px solid {cls.BORDER_COLOR};
            }}
            
            section[data-testid="stSidebar"] .stMarkdown h1,
            section[data-testid="stSidebar"] .stMarkdown h2,
            section[data-testid="stSidebar"] .stMarkdown h3 {{
                color: {cls.TEXT_PRIMARY};
            }}
            
            /* Divider */
            .custom-divider {{
                height: 1px;
                background: linear-gradient(90deg, transparent 0%, {cls.BORDER_COLOR} 50%, transparent 100%);
                margin: 1.5rem 0;
            }}
            
            /* Tooltip */
            .tooltip {{
                background-color: {cls.BG_TERTIARY};
                color: {cls.TEXT_PRIMARY};
                padding: 0.5rem 1rem;
                border-radius: 6px;
                font-size: 0.875rem;
            }}
            
            /* Animation */
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(10px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
            
            .fade-in {{
                animation: fadeIn 0.5s ease-out;
            }}
            
            /* Scrollbar */
            ::-webkit-scrollbar {{
                width: 8px;
                height: 8px;
            }}
            
            ::-webkit-scrollbar-track {{
                background: {cls.BG_SECONDARY};
            }}
            
            ::-webkit-scrollbar-thumb {{
                background: {cls.BORDER_COLOR};
                border-radius: 4px;
            }}
            
            ::-webkit-scrollbar-thumb:hover {{
                background: {cls.BORDER_LIGHT};
            }}
            
            /* Hide Streamlit Elements */
            #MainMenu {{visibility: hidden;}}
            footer {{visibility: hidden;}}
            
            /* Improvement Tips */
            .improvement-tip {{
                background-color: {cls.BG_TERTIARY};
                border-left: 4px solid {cls.PRIMARY_COLOR};
                padding: 1rem 1.25rem;
                margin: 0.75rem 0;
                border-radius: 0 8px 8px 0;
            }}
            
            .improvement-tip.high-impact {{
                border-left-color: {cls.ACCENT_SUCCESS};
            }}
            
            .improvement-tip.medium-impact {{
                border-left-color: {cls.ACCENT_WARNING};
            }}
            
            .improvement-tip.low-impact {{
                border-left-color: {cls.ACCENT_INFO};
            }}
        </style>
        """
