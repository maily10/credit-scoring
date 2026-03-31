"""
Input Form Component for Credit Scoring System
Updated to support all 30 features from Optuna-tuned LightGBM model
"""
import streamlit as st
from typing import Dict, Any


# Input fields configuration for credit risk assessment with 30 Optuna model features
INPUT_FIELDS = {
    "loan_info": [
        {"name": "credit_amount", "label": "Credit Amount ($)", "type": "number", "min": 10000, "max": 5000000, "default": 500000},
        {"name": "annuity_amount", "label": "Annuity Amount ($)", "type": "number", "min": 1000, "max": 100000, "default": 25000},
        {"name": "goods_price", "label": "Goods Price ($)", "type": "number", "min": 10000, "max": 5000000, "default": 450000},
    ],
    "personal_info": [
        {"name": "age", "label": "Age", "type": "number", "min": 18, "max": 80, "default": 35},
        {"name": "annual_income", "label": "Annual Income ($)", "type": "number", "min": 10000, "max": 10000000, "default": 150000},
        {"name": "employment_length", "label": "Employment Length (years)", "type": "number", "min": 0, "max": 50, "default": 5},
        {"name": "family_size", "label": "Family Size", "type": "number", "min": 1, "max": 20, "default": 2},
    ],
    "registration_info": [
        {"name": "days_registration", "label": "Days Since Registration", "type": "number", "min": -20000, "max": 0, "default": -5000, "help": "Negative value - days ago"},
        {"name": "days_id_publish", "label": "Days Since ID Published", "type": "number", "min": -10000, "max": 0, "default": -3000, "help": "Negative value - days ago"},
    ],
    "external_scores": [
        {"name": "ext_source_1", "label": "External Score 1 (0-1)", "type": "slider", "min": 0.0, "max": 1.0, "default": 0.5},
        {"name": "ext_source_2", "label": "External Score 2 (0-1)", "type": "slider", "min": 0.0, "max": 1.0, "default": 0.5},
        {"name": "ext_source_3", "label": "External Score 3 (0-1)", "type": "slider", "min": 0.0, "max": 1.0, "default": 0.5},
    ],
    "property_info": [
        {"name": "own_car", "label": "Owns Car", "type": "checkbox", "default": False},
        {"name": "car_age", "label": "Car Age (years)", "type": "number", "min": 0, "max": 50, "default": 5},
        {"name": "region_population", "label": "Region Population Relative", "type": "slider", "min": 0.0, "max": 0.1, "default": 0.02},
        {"name": "organization_type", "label": "Organization Type Score", "type": "slider", "min": 0.0, "max": 0.5, "default": 0.1, "help": "Target encoded org type"},
    ],
    "bureau_info": [
        {"name": "bureau_debt_credit_ratio", "label": "Bureau Debt/Credit Ratio", "type": "slider", "min": 0.0, "max": 1.0, "default": 0.3, "help": "Max debt to credit ratio from bureau"},
        {"name": "bureau_days_credit", "label": "Bureau Days Credit", "type": "number", "min": -3000, "max": 0, "default": -500, "help": "Days since last credit (negative)"},
    ],
    "previous_app_info": [
        {"name": "prev_credit_goods_ratio", "label": "Prev Credit/Goods Ratio", "type": "slider", "min": 0.5, "max": 2.0, "default": 1.0, "help": "Mean credit to goods ratio from previous apps"},
        {"name": "prev_annuity_mean", "label": "Prev Annuity Mean ($)", "type": "number", "min": 0, "max": 100000, "default": 20000, "help": "Mean annuity from previous apps"},
        {"name": "prev_cnt_payment_mean", "label": "Prev Payment Count Mean", "type": "number", "min": 0, "max": 60, "default": 12, "help": "Mean payment count from previous apps"},
    ],
    "pos_info": [
        {"name": "pos_cnt_instalment_future", "label": "POS Future Instalments", "type": "number", "min": 0, "max": 60, "default": 6, "help": "Mean future instalments from POS"},
        {"name": "pos_months_balance", "label": "POS Months Balance", "type": "number", "min": -100, "max": 0, "default": -12, "help": "Max months balance from POS (negative)"},
    ],
}


def render_input_form() -> Dict[str, Any]:
    """Render the input form for credit risk assessment and return the collected data"""
    
    user_inputs = {}
    
    # Loan Information Section
    with st.expander("💰 Loan Information", expanded=True):
        cols = st.columns(3)
        for idx, field in enumerate(INPUT_FIELDS["loan_info"]):
            with cols[idx % 3]:
                user_inputs[field["name"]] = render_field(field)
    
    # Personal Information Section
    with st.expander("👤 Personal Information", expanded=True):
        cols = st.columns(4)
        for idx, field in enumerate(INPUT_FIELDS["personal_info"]):
            with cols[idx % 4]:
                user_inputs[field["name"]] = render_field(field)
    
    # Registration Information Section
    with st.expander("📅 Registration Information", expanded=False):
        cols = st.columns(2)
        for idx, field in enumerate(INPUT_FIELDS["registration_info"]):
            with cols[idx % 2]:
                user_inputs[field["name"]] = render_field(field)
    
    # External Scores Section
    with st.expander("📊 External Credit Scores", expanded=True):
        cols = st.columns(3)
        for idx, field in enumerate(INPUT_FIELDS["external_scores"]):
            with cols[idx % 3]:
                user_inputs[field["name"]] = render_field(field)
    
    # Property Information Section
    with st.expander("🏠 Property & Organization", expanded=False):
        cols = st.columns(4)
        for idx, field in enumerate(INPUT_FIELDS["property_info"]):
            with cols[idx % 4]:
                user_inputs[field["name"]] = render_field(field)
    
    # Bureau Information Section
    with st.expander("🏦 Credit Bureau History", expanded=False):
        cols = st.columns(2)
        for idx, field in enumerate(INPUT_FIELDS["bureau_info"]):
            with cols[idx % 2]:
                user_inputs[field["name"]] = render_field(field)
    
    # Previous Application Section
    with st.expander("📝 Previous Applications", expanded=False):
        cols = st.columns(3)
        for idx, field in enumerate(INPUT_FIELDS["previous_app_info"]):
            with cols[idx % 3]:
                user_inputs[field["name"]] = render_field(field)
    
    # POS Cash Balance Section
    with st.expander("💳 POS Cash Balance", expanded=False):
        cols = st.columns(2)
        for idx, field in enumerate(INPUT_FIELDS["pos_info"]):
            with cols[idx % 2]:
                user_inputs[field["name"]] = render_field(field)
    
    return user_inputs


def render_field(field: Dict[str, Any]) -> Any:
    """Render a single input field based on its type"""
    field_type = field.get("type", "number")
    help_text = field.get("help", None)
    
    if field_type == "number":
        return st.number_input(
            label=field["label"],
            min_value=field.get("min", 0),
            max_value=field.get("max", 1000000),
            value=field.get("default", 0),
            step=1 if isinstance(field.get("default", 0), int) else 0.01,
            key=f"input_{field['name']}",
            help=help_text
        )
    
    elif field_type == "slider":
        return st.slider(
            label=field["label"],
            min_value=float(field.get("min", 0)),
            max_value=float(field.get("max", 1)),
            value=float(field.get("default", 0.5)),
            step=0.01,
            key=f"input_{field['name']}",
            help=help_text
        )
    
    elif field_type == "checkbox":
        return st.checkbox(
            label=field["label"],
            value=field.get("default", False),
            key=f"input_{field['name']}",
            help=help_text
        )
    
    elif field_type == "select":
        return st.selectbox(
            label=field["label"],
            options=field.get("options", []),
            index=field.get("default_index", 0),
            key=f"input_{field['name']}",
            help=help_text
        )
    
    return None


def get_default_inputs() -> Dict[str, Any]:
    """Get default input values"""
    defaults = {}
    for category in INPUT_FIELDS.values():
        for field in category:
            defaults[field["name"]] = field.get("default")
    return defaults


def validate_inputs(inputs: Dict[str, Any]) -> tuple:
    """Validate user inputs and return validation status and errors"""
    errors = []
    
    # Credit amount validation
    if inputs.get("credit_amount", 0) <= 0:
        errors.append("Credit amount must be positive")
    
    # Income validation
    if inputs.get("annual_income", 0) <= 0:
        errors.append("Annual income must be positive")
    
    # Age validation
    age = inputs.get("age", 0)
    if age < 18 or age > 100:
        errors.append("Age must be between 18 and 100")
    
    # External scores validation
    for field in ["ext_source_1", "ext_source_2", "ext_source_3"]:
        value = inputs.get(field, 0)
        if value < 0 or value > 1:
            errors.append(f"{field} must be between 0 and 1")
    
    return len(errors) == 0, errors

