"""
SHAP Service for Credit Scoring System
Handles SHAP value calculation and interpretation using real SHAP library
"""
from typing import Dict, Any, List, Tuple, Optional
import numpy as np
import pandas as pd
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("Warning: SHAP library not available. Install with: pip install shap")

from app.config.settings import Settings


class ShapService:
    """Service for calculating and interpreting SHAP values"""
    
    # Feature display names mapping
    FEATURE_NAMES = {
        # Core features
        "DAYS_BIRTH": "Age",
        "DAYS_EMPLOYED": "Employment Duration",
        "DAYS_ID_PUBLISH": "ID Publication Date",
        "DAYS_REGISTRATION": "Registration Date",
        
        # Amount features
        "AMT_ANNUITY": "Annuity Amount",
        "AMT_GOODS_PRICE": "Goods Price",
        
        # Ratio features
        "PAYMENT_RATE": "Payment Rate",
        "CREDIT_TERM": "Credit Term",
        "CREDIT_TO_GOODS": "Credit to Goods Ratio",
        "CREDIT_PER_PERSON": "Credit Per Person",
        "ANNUITY_TO_INCOME": "Annuity to Income",
        "EMPLOYED_AGE_RATIO": "Employment to Age Ratio",
        
        # External sources
        "EXT_SOURCE_1": "External Score 1",
        "EXT_SOURCE_2": "External Score 2",
        "EXT_SOURCE_3": "External Score 3",
        "EXT_SOURCE_MEAN": "External Score Mean",
        "EXT_SOURCE_STD": "External Score Std",
        "EXT_SOURCE_MIN": "External Score Min",
        "EXT_SOURCE_1_2": "External Score 1×2",
        "EXT_SOURCE_2_3": "External Score 2×3",
        
        # Other features
        "OWN_CAR_AGE": "Car Age",
        "REGION_POPULATION_RELATIVE": "Region Population",
        "ORGANIZATION_TYPE_TE": "Organization Type",
        
        # Bureau features
        "BUREAU_DEBT_CREDIT_RATIO_MAX": "Bureau Debt Ratio",
        "BUREAU_DAYS_CREDIT_MAX": "Bureau Credit Days",
        
        # Previous application features
        "PREV_CREDIT_GOODS_RATIO_MEAN": "Prev Credit Goods Ratio",
        "PREV_AMT_ANNUITY_MEAN": "Prev Annuity Mean",
        "PREV_CNT_PAYMENT_MEAN": "Prev Payment Count Mean",
        
        # POS features
        "POS_CNT_INSTALMENT_FUTURE_MEAN": "POS Future Instalments",
        "POS_MONTHS_BALANCE_MAX": "POS Months Balance",
    }
    
    def __init__(self):
        """Initialize SHAP service"""
        self.explainer: Optional[shap.TreeExplainer] = None
        self.model = None
        self.feature_names = None
        self._initialized = False
    
    def initialize(self, model, feature_names: List[str] = None) -> bool:
        """Initialize SHAP explainer with the model
        
        Args:
            model: Trained model (LightGBM, RandomForest, etc.)
            feature_names: List of feature names
            
        Returns:
            True if initialization successful
        """
        if not SHAP_AVAILABLE:
            print("SHAP library not available")
            return False
        
        try:
            self.model = model
            self.feature_names = feature_names
            
            # Create TreeExplainer for tree-based models
            self.explainer = shap.TreeExplainer(model)
            self._initialized = True
            print("✓ SHAP explainer initialized successfully")
            return True
            
        except Exception as e:
            print(f"Error initializing SHAP explainer: {e}")
            self._initialized = False
            return False
    
    def calculate_shap_values(self, features_df: pd.DataFrame, 
                              user_inputs: Dict[str, Any] = None,
                              feature_contributions: Dict[str, float] = None) -> Dict[str, float]:
        """
        Calculate SHAP values for the prediction
        
        Args:
            features_df: DataFrame with features for prediction
            user_inputs: User input values (for fallback)
            feature_contributions: Feature contributions from scoring service (fallback)
            
        Returns:
            Dictionary of SHAP values for each feature
        """
        # Try to use real SHAP if available
        if self._initialized and self.explainer is not None:
            try:
                # Calculate SHAP values
                shap_values = self.explainer.shap_values(features_df)
                
                # Handle different SHAP output formats
                if isinstance(shap_values, list):
                    # For binary classification, take class 1 (default risk)
                    shap_values = shap_values[1] if len(shap_values) > 1 else shap_values[0]
                
                # Convert to dictionary
                if len(shap_values.shape) > 1:
                    shap_values = shap_values[0]  # Take first sample
                
                shap_dict = {}
                feature_names = self.feature_names or features_df.columns.tolist()
                
                for i, feature in enumerate(feature_names[:len(shap_values)]):
                    shap_dict[feature] = float(shap_values[i])
                
                return shap_dict
                
            except Exception as e:
                print(f"Error calculating SHAP values: {e}")
                # Fall through to fallback
        
        # Fallback: Use feature contributions if provided
        if feature_contributions:
            return feature_contributions
        
        # Last resort: return empty dict
        return {}
    
    def get_feature_importance(self, shap_values: Dict[str, float]) -> List[Tuple[str, float, str]]:
        """
        Get sorted feature importance with display names
        
        Args:
            shap_values: Dictionary of SHAP values
            
        Returns:
            List of tuples (display_name, value, direction)
        """
        importance = []
        
        for feature, value in shap_values.items():
            display_name = self.FEATURE_NAMES.get(feature, feature.replace("_", " ").title())
            direction = "positive" if value >= 0 else "negative"
            importance.append((display_name, value, direction))
        
        # Sort by absolute value
        importance.sort(key=lambda x: abs(x[1]), reverse=True)
        
        return importance
    
    def get_top_factors(self, shap_values: Dict[str, float], n: int = 5) -> Dict[str, List]:
        """
        Get top positive and negative factors
        
        Args:
            shap_values: Dictionary of SHAP values
            n: Number of top factors to return
            
        Returns:
            Dictionary with 'positive' and 'negative' factor lists
        """
        sorted_factors = sorted(shap_values.items(), key=lambda x: x[1], reverse=True)
        
        positive = []
        negative = []
        
        for feature, value in sorted_factors:
            display_name = self.FEATURE_NAMES.get(feature, feature.replace("_", " ").title())
            if value > 0:
                positive.append({"feature": display_name, "value": value})
            else:
                negative.append({"feature": display_name, "value": value})
        
        return {
            "positive": positive[:n],
            "negative": negative[:n]
        }
    
    def generate_explanation_text(self, shap_values: Dict[str, float], score: float) -> str:
        """
        Generate a text explanation based on SHAP values
        
        Args:
            shap_values: Dictionary of SHAP values
            score: The predicted risk score (0-100)
            
        Returns:
            Human-readable explanation string
        """
        factors = self.get_top_factors(shap_values, n=3)
        category = Settings.get_score_category(score)
        
        explanation = f"Your risk score of {score:.1f}% ({category}) is primarily influenced by:\n\n"
        
        if factors["positive"]:
            explanation += "**Risk Increasing Factors:**\n"
            for factor in factors["positive"]:
                explanation += f"• {factor['feature']}: Contributing +{factor['value']:.1f} points\n"
        
        if factors["negative"]:
            explanation += "\n**Risk Reducing Factors:**\n"
            for factor in factors["negative"]:
                explanation += f"• {factor['feature']}: Reducing risk by {abs(factor['value']):.1f} points\n"
        
        return explanation
    
    def format_shap_for_display(self, shap_values: Dict[str, float]) -> Dict[str, float]:
        """
        Format SHAP values for display with proper names
        
        Args:
            shap_values: Raw SHAP values
            
        Returns:
            SHAP values with display-friendly names (keeping full precision)
        """
        formatted = {}
        for feature, value in shap_values.items():
            display_name = self.FEATURE_NAMES.get(feature, feature.replace("_", " ").title())
            # Keep more precision for real SHAP values
            formatted[display_name] = value
        
        return formatted


# Singleton instance
shap_service = ShapService()
