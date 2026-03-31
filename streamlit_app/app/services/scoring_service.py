"""
Credit Scoring Service
Handles credit score prediction using actual trained ML models
"""
import os
import pickle
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional
from pathlib import Path


class ScoringService:
    """Service for calculating credit scores using trained models"""
    
    # Available models
    AVAILABLE_MODELS = {
        "lightgbm": "lightgbm_optuna.pkl",  # Updated to use Optuna-tuned model
        "random_forest": "random_forest.pkl",
        "random_forest_weighted": "random_forest_weighted.pkl",
        "decision_tree": "decision_tree.pkl",
        "logistic_regression": "threshold_tuning/logistic_regression.pkl",
        "knn": "knn.pkl"
    }
    
    def __init__(self, models_dir: str = None):
        """Initialize the scoring service
        
        Args:
            models_dir: Directory containing saved models. If None, uses default from settings.
        """
        if models_dir is None:
            from app.config.settings import Settings
            self.models_dir = Settings.MODELS_DIR
        else:
            self.models_dir = Path(models_dir)
        
        self.model = None
        self.model_name = None
        self.feature_names = None
        self.scaler = None
        self._initialized = False
        self.shap_explainer = None  # Will be initialized with model
        
    def initialize(self, model_name: str = "lightgbm") -> bool:
        """Initialize the scoring service with a specific model
        
        Args:
            model_name: Name of the model to load
            
        Returns:
            True if initialization successful, False otherwise
        """
        if model_name not in self.AVAILABLE_MODELS:
            print(f"Model '{model_name}' not available. Available models: {list(self.AVAILABLE_MODELS.keys())}")
            return False
        
        model_file = self.models_dir / self.AVAILABLE_MODELS[model_name]
        
        if not model_file.exists():
            print(f"Model file not found: {model_file}")
            return False
        
        try:
            # Load the model
            with open(model_file, 'rb') as f:
                loaded_data = pickle.load(f)
            
            # Reset threshold/scaler
            self.threshold = None
            
            # Handle dictionary format (for models with metadata like threshold)
            if isinstance(loaded_data, dict) and 'model' in loaded_data:
                self.model = loaded_data['model']
                if 'threshold' in loaded_data:
                    self.threshold = loaded_data['threshold']
                    print(f"✓ Loaded threshold: {self.threshold}")
            else:
                self.model = loaded_data
            
            # Load scaler if exists (specific for Logistic Regression or models needing scaling)
            # Assuming scaler is in the base models directory
            scaler_file = self.models_dir / "scaler.pkl"
            if model_name == 'logistic_regression' and scaler_file.exists():
                try:
                    with open(scaler_file, 'rb') as f:
                        self.scaler = pickle.load(f)
                        print(f"✓ Loaded scaler from {scaler_file}")
                except Exception as e:
                    print(f"Warning: Could not load scaler: {e}")

            self.model_name = model_name
            
            # Try to load selected features for logistic regression
            if model_name == "logistic_regression":
                features_file = self.models_dir / "logistic_regression_features.pkl"
                if features_file.exists():
                    with open(features_file, 'rb') as f:
                        self.feature_names = pickle.load(f)
                    print(f"✓ Loaded {len(self.feature_names)} features from file")

            # Try to load selected features for lightgbm (Optuna tuned)
            if model_name == "lightgbm":
                # First try optuna features file
                features_file = self.models_dir / "lightgbm_optuna_features.pkl"
                if features_file.exists():
                    with open(features_file, 'rb') as f:
                        self.feature_names = pickle.load(f)
                    print(f"✓ Loaded {len(self.feature_names)} features from Optuna model")
                else:
                    # Fallback to old features file
                    features_file = self.models_dir / "lightgbm_selected_features.pkl"
                    if features_file.exists():
                        with open(features_file, 'rb') as f:
                            self.feature_names = pickle.load(f)
            
            # If no specific features, try to get from model
            if self.feature_names is None:
                if hasattr(self.model, 'feature_names_in_'):
                    self.feature_names = list(self.model.feature_names_in_)
                elif hasattr(self.model, 'feature_name_'):
                    self.feature_names = self.model.feature_name_
            
            self._initialized = True
            print(f"✓ Model '{model_name}' loaded successfully")
            
            # Initialize SHAP explainer
            try:
                from app.services.shap_service import shap_service
                shap_service.initialize(self.model, self.feature_names)
                self.shap_explainer = shap_service
            except Exception as e:
                print(f"Warning: Could not initialize SHAP explainer: {e}")
            
            return True
            
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def get_available_models(self) -> Dict[str, bool]:
        """Get list of available models and their status
        
        Returns:
            Dictionary mapping model name to availability status
        """
        status = {}
        for name, filename in self.AVAILABLE_MODELS.items():
            model_path = self.models_dir / filename
            status[name] = model_path.exists()
        return status
    
    def predict(self, features: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Make predictions using the loaded model
        
        Args:
            features: DataFrame with features for prediction
            
        Returns:
            Tuple of (predictions, probabilities)
        """
        if not self._initialized:
            raise ValueError("Model not initialized. Call initialize() first.")
        
        # Align features if we know the expected feature names
        if self.feature_names is not None:
            # Find common features
            common_features = [f for f in self.feature_names if f in features.columns]
            missing_features = [f for f in self.feature_names if f not in features.columns]
            
            if missing_features:
                print(f"Warning: Missing features: {missing_features[:5]}...")
                # Add missing features with zeros
                for f in missing_features:
                    features[f] = 0
            
            features = features[self.feature_names]
        
        # Scale features if scaler is available and model is Logistic Regression
        if self.scaler is not None and self.model_name == 'logistic_regression':
            try:
                # Scale features
                features_scaled = self.scaler.transform(features)
                # Convert back to DataFrame to preserve structure
                features = pd.DataFrame(features_scaled, index=features.index, columns=features.columns)
            except Exception as e:
                print(f"Warning: Scaling failed (using unscaled features): {e}")

        # Get probabilities if available
        y_prob = None
        if hasattr(self.model, 'predict_proba'):
            try:
                y_prob_all = self.model.predict_proba(features)
                if len(y_prob_all.shape) > 1:
                    y_prob = y_prob_all[:, 1]  # Probability of class 1 (default)
            except Exception as e:
                print(f"Warning: predict_proba failed: {e}")

        # Make predictions
        if self.threshold is not None and y_prob is not None:
            y_pred = (y_prob >= self.threshold).astype(int)
        else:
            y_pred = self.model.predict(features)
        
        # Fallback for y_prob
        if y_prob is None:
            y_prob = y_pred.astype(float)
        
        return y_pred, y_prob
    
    def calculate_score(self, user_inputs: Dict[str, Any]) -> Tuple[float, Dict[str, float], pd.DataFrame]:
        """Calculate credit score based on user inputs
        
        This converts user-friendly inputs to model features and returns a FICO-like score.
        
        Args:
            user_inputs: Dictionary of user input values
            
        Returns:
            Tuple of (fico_score, feature_contributions, features_df)
            fico_score: FICO-like credit score (300-850)
            feature_contributions: SHAP values or feature importance contributions
            features_df: DataFrame of features used for prediction
        """
        from app.config.settings import Settings
        
        if not self._initialized:
            # Return mock score if model not initialized
            score, contributions = self._calculate_mock_score(user_inputs)
            return score, contributions, pd.DataFrame()
        
        try:
            # Convert user inputs to model features
            features_df = self._prepare_features(user_inputs)
            
            # Make prediction - get probability of default
            _, y_prob = self.predict(features_df)
            probability = float(y_prob[0])
            
            # Convert probability to FICO-like score (300-850)
            # Lower probability of default = Higher FICO score
            fico_score = Settings.probability_to_fico(probability)
            
            # Get SHAP values if explainer is available
            if self.shap_explainer and self.shap_explainer._initialized:
                contributions = self.shap_explainer.calculate_shap_values(features_df)
            else:
                # Fallback to feature importance contributions
                contributions = self._get_feature_contributions(features_df, probability)
            
            return fico_score, contributions, features_df
            
        except Exception as e:
            print(f"Error in prediction: {e}")
            score, contributions = self._calculate_mock_score(user_inputs)
            return score, contributions, pd.DataFrame()
    
    def _prepare_features(self, user_inputs: Dict[str, Any]) -> pd.DataFrame:
        """Prepare features DataFrame from user inputs
        
        Args:
            user_inputs: User input dictionary
            
        Returns:
            DataFrame ready for prediction
        """
        # Create a row with all required features
        if self.feature_names is None:
            raise ValueError("Feature names not available")
        
        # Initialize with zeros
        features = {name: 0.0 for name in self.feature_names}
        
        # Map user inputs to the 30 features from Optuna model
        # Get raw inputs with defaults
        age = user_inputs.get('age', 35)
        income = user_inputs.get('annual_income', 150000)
        credit_amount = user_inputs.get('credit_amount', 500000)
        annuity_amount = user_inputs.get('annuity_amount', 25000)
        goods_price = user_inputs.get('goods_price', 450000)
        employment_years = user_inputs.get('employment_length', 5)
        car_age = user_inputs.get('car_age', 5)
        ext_source_1 = user_inputs.get('ext_source_1', 0.5)
        ext_source_2 = user_inputs.get('ext_source_2', 0.5)
        ext_source_3 = user_inputs.get('ext_source_3', 0.5)
        region_population = user_inputs.get('region_population', 0.02)
        organization_type = user_inputs.get('organization_type', 0.1)
        
        # Bureau data from user inputs
        bureau_debt_ratio = user_inputs.get('bureau_debt_credit_ratio', 0.3)
        bureau_days_credit = user_inputs.get('bureau_days_credit', -500)
        
        # Previous application data
        prev_credit_goods_ratio = user_inputs.get('prev_credit_goods_ratio', 1.0)
        prev_annuity_mean = user_inputs.get('prev_annuity_mean', 20000)
        prev_cnt_payment_mean = user_inputs.get('prev_cnt_payment_mean', 12)
        
        # POS data
        pos_cnt_instalment_future = user_inputs.get('pos_cnt_instalment_future', 6)
        pos_months_balance = user_inputs.get('pos_months_balance', -12)
        
        # Other registration data
        days_registration = user_inputs.get('days_registration', -5000)
        days_id_publish = user_inputs.get('days_id_publish', -3000)
        
        # Feature mapping for all 30 Optuna features
        feature_mapping = {
            # Core features
            'DAYS_BIRTH': -age * 365,
            'DAYS_EMPLOYED': -employment_years * 365,
            'DAYS_ID_PUBLISH': days_id_publish,
            'DAYS_REGISTRATION': days_registration,
            
            # Amount features
            'AMT_ANNUITY': annuity_amount,
            'AMT_GOODS_PRICE': goods_price,
            
            # Calculated ratios
            'PAYMENT_RATE': annuity_amount / max(credit_amount, 1),
            'CREDIT_TERM': credit_amount / max(annuity_amount, 1),
            'CREDIT_TO_GOODS': credit_amount / max(goods_price, 1),
            'CREDIT_PER_PERSON': credit_amount / max(user_inputs.get('family_size', 2), 1),
            'ANNUITY_TO_INCOME': annuity_amount / max(income, 1),
            'EMPLOYED_AGE_RATIO': employment_years / max(age, 1),
            
            # External source features
            'EXT_SOURCE_1': ext_source_1,
            'EXT_SOURCE_2': ext_source_2,
            'EXT_SOURCE_3': ext_source_3,
            'EXT_SOURCE_MEAN': (ext_source_1 + ext_source_2 + ext_source_3) / 3,
            'EXT_SOURCE_STD': np.std([ext_source_1, ext_source_2, ext_source_3]),
            'EXT_SOURCE_MIN': min(ext_source_1, ext_source_2, ext_source_3),
            'EXT_SOURCE_1_2': ext_source_1 * ext_source_2,
            'EXT_SOURCE_2_3': ext_source_2 * ext_source_3,
            
            # Car and property
            'OWN_CAR_AGE': car_age if user_inputs.get('own_car', False) else 0,
            
            # Region and organization
            'REGION_POPULATION_RELATIVE': region_population,
            'ORGANIZATION_TYPE_TE': organization_type,
            
            # Bureau data features
            'BUREAU_DEBT_CREDIT_RATIO_MAX': bureau_debt_ratio,
            'BUREAU_DAYS_CREDIT_MAX': bureau_days_credit,
            
            # Previous application features
            'PREV_CREDIT_GOODS_RATIO_MEAN': prev_credit_goods_ratio,
            'PREV_AMT_ANNUITY_MEAN': prev_annuity_mean,
            'PREV_CNT_PAYMENT_MEAN': prev_cnt_payment_mean,
            
            # POS cash balance features
            'POS_CNT_INSTALMENT_FUTURE_MEAN': pos_cnt_instalment_future,
            'POS_MONTHS_BALANCE_MAX': pos_months_balance,
        }
        
        # Apply mappings where features exist
        for feat_name, value in feature_mapping.items():
            if feat_name in features:
                features[feat_name] = value
        
        return pd.DataFrame([features])
    
    def _get_feature_contributions(self, features_df: pd.DataFrame, probability: float) -> Dict[str, float]:
        """Get feature contributions to the prediction
        
        Args:
            features_df: Features used for prediction
            probability: Predicted probability
            
        Returns:
            Dictionary of feature contributions
        """
        contributions = {}
        
        # Try to get feature importance from model
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
            feature_names = self.feature_names or features_df.columns.tolist()
            
            for i, name in enumerate(feature_names[:len(importances)]):
                # Scale importance by feature value and probability
                value = features_df.iloc[0].get(name, 0)
                
                # Normalize importance to a contribution score
                contribution = importances[i] * (probability - 0.5) * 100
                
                # Simplify feature names for display
                display_name = self._format_feature_name(name)
                contributions[display_name] = round(contribution, 2)
        else:
            # Fallback: generate mock contributions based on known important features
            key_features = {
                'External Score 1': 15.0 * (1 - probability),
                'External Score 2': 20.0 * (1 - probability),
                'External Score 3': 12.0 * (1 - probability),
                'Credit Amount': -10.0 * probability,
                'Income': 8.0 * (1 - probability),
                'Employment': 5.0 * (1 - probability),
            }
            contributions = key_features
        
        # Sort by absolute value and take top 10
        sorted_contributions = dict(
            sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)[:10]
        )
        
        return sorted_contributions
    
    def _format_feature_name(self, name: str) -> str:
        """Format feature name for display"""
        # Common replacements
        replacements = {
            'EXT_SOURCE': 'External Score',
            'AMT_': '',
            'DAYS_': '',
            'CNT_': 'Count ',
            'FLAG_': '',
            '_RATIO': ' Ratio',
            '_PERCENT': ' %',
            '_': ' ',
        }
        
        result = name
        for old, new in replacements.items():
            result = result.replace(old, new)
        
        return result.strip().title()
    
    def _calculate_mock_score(self, user_inputs: Dict[str, Any]) -> Tuple[float, Dict[str, float]]:
        """Calculate mock FICO score when model is not available
        
        Uses same feature engineering as _prepare_features() to ensure consistency
        Returns FICO score (300-850) and feature contributions
        """
        from app.config.settings import Settings
        
        # Extract user inputs with defaults (same as _prepare_features)
        age = user_inputs.get('age', 35)
        income = user_inputs.get('annual_income', 150000)
        credit_amount = user_inputs.get('credit_amount', 500000)
        annuity_amount = user_inputs.get('annuity_amount', 25000)
        goods_price = user_inputs.get('goods_price', 450000)
        employment_years = user_inputs.get('employment_length', 5)
        car_age = user_inputs.get('car_age', 5)
        ext_source_1 = user_inputs.get('ext_source_1', 0.5)
        ext_source_2 = user_inputs.get('ext_source_2', 0.5)
        ext_source_3 = user_inputs.get('ext_source_3', 0.5)
        region_population = user_inputs.get('region_population', 0.02)
        organization_type = user_inputs.get('organization_type', 0.1)
        bureau_debt_ratio = user_inputs.get('bureau_debt_credit_ratio', 0.3)
        bureau_days_credit = user_inputs.get('bureau_days_credit', -500)
        prev_credit_goods_ratio = user_inputs.get('prev_credit_goods_ratio', 1.0)
        prev_annuity_mean = user_inputs.get('prev_annuity_mean', 20000)
        prev_cnt_payment_mean = user_inputs.get('prev_cnt_payment_mean', 12)
        pos_cnt_instalment_future = user_inputs.get('pos_cnt_instalment_future', 6)
        pos_months_balance = user_inputs.get('pos_months_balance', -12)
        days_registration = user_inputs.get('days_registration', -5000)
        days_id_publish = user_inputs.get('days_id_publish', -3000)
        family_size = user_inputs.get('family_size', 2)
        own_car = user_inputs.get('own_car', False)
        
        # Calculate derived features (same as _prepare_features)
        days_birth = -age * 365
        days_employed = -employment_years * 365
        payment_rate = annuity_amount / max(credit_amount, 1)
        credit_term = credit_amount / max(annuity_amount, 1)
        credit_to_goods = credit_amount / max(goods_price, 1)
        credit_per_person = credit_amount / max(family_size, 1)
        annuity_to_income = annuity_amount / max(income, 1)
        employed_age_ratio = employment_years / max(age, 1)
        ext_source_mean = (ext_source_1 + ext_source_2 + ext_source_3) / 3
        ext_source_std = np.std([ext_source_1, ext_source_2, ext_source_3])
        ext_source_min = min(ext_source_1, ext_source_2, ext_source_3)
        ext_source_1_2 = ext_source_1 * ext_source_2
        ext_source_2_3 = ext_source_2 * ext_source_3
        own_car_age_val = car_age if own_car else 0
        
        # Base risk probability
        base_risk_prob = 0.30
        contributions = {}
        
        # Feature importance-based scoring (simplified model simulation)
        # External sources are most important
        ext_contrib = (1 - ext_source_mean) * 0.3  # Higher ext score = lower risk
        base_risk_prob += ext_contrib
        contributions['EXT_SOURCE_2'] = ext_contrib * 0.4  # Most important
        contributions['EXT_SOURCE_1'] = ext_contrib * 0.3
        contributions['EXT_SOURCE_3'] = ext_contrib * 0.2
        contributions['EXT_SOURCE_MEAN'] = ext_contrib * 0.35
        contributions['EXT_SOURCE_STD'] = ext_source_std * 0.02
        contributions['EXT_SOURCE_MIN'] = (1 - ext_source_min) * 0.05
        contributions['EXT_SOURCE_1_2'] = -ext_source_1_2 * 0.05
        contributions['EXT_SOURCE_2_3'] = -ext_source_2_3 * 0.06
        
        # Age factor
        age_contrib = -0.05 if 25 <= age <= 55 else 0.03
        base_risk_prob += age_contrib
        contributions['DAYS_BIRTH'] = age_contrib
        
        # Employment
        emp_contrib = -0.04 if employment_years >= 5 else 0.02
        base_risk_prob += emp_contrib
        contributions['DAYS_EMPLOYED'] = emp_contrib
        contributions['EMPLOYED_AGE_RATIO'] = -employed_age_ratio * 0.02
        
        # Credit ratios
        if annuity_to_income > 0.3:
            ratio_contrib = 0.10
        elif annuity_to_income > 0.15:
            ratio_contrib = 0.03
        else:
            ratio_contrib = -0.05
        base_risk_prob += ratio_contrib
        contributions['ANNUITY_TO_INCOME'] = ratio_contrib
        contributions['PAYMENT_RATE'] = payment_rate * 0.05
        contributions['CREDIT_TERM'] = (credit_term / 20) * 0.02
        contributions['CREDIT_TO_GOODS'] = (credit_to_goods - 1) * 0.03
        contributions['CREDIT_PER_PERSON'] = (credit_per_person / 100000) * 0.01
        
        # Amount features
        contributions['AMT_ANNUITY'] = (annuity_amount / 50000 - 1) * 0.03
        contributions['AMT_GOODS_PRICE'] = -(goods_price / 1000000) * 0.02
        
        # Bureau features
        contributions['BUREAU_DEBT_CREDIT_RATIO_MAX'] = bureau_debt_ratio * 0.04
        contributions['BUREAU_DAYS_CREDIT_MAX'] = (bureau_days_credit / -1000) * 0.02
        
        # Previous application features
        contributions['PREV_CREDIT_GOODS_RATIO_MEAN'] = (prev_credit_goods_ratio - 1) * 0.02
        contributions['PREV_AMT_ANNUITY_MEAN'] = -(prev_annuity_mean / 50000) * 0.01
        contributions['PREV_CNT_PAYMENT_MEAN'] = -(prev_cnt_payment_mean / 20) * 0.01
        
        # POS features
        contributions['POS_CNT_INSTALMENT_FUTURE_MEAN'] = -(pos_cnt_instalment_future / 10) * 0.01
        contributions['POS_MONTHS_BALANCE_MAX'] = (pos_months_balance / -20) * 0.01
        
        # Other features
        contributions['OWN_CAR_AGE'] = -(own_car_age_val / 10) * 0.01
        contributions['REGION_POPULATION_RELATIVE'] = region_population * 0.5
        contributions['ORGANIZATION_TYPE_TE'] = -organization_type * 0.02
        contributions['DAYS_ID_PUBLISH'] = (days_id_publish / -5000) * 0.01
        contributions['DAYS_REGISTRATION'] = (days_registration / -10000) * 0.02
        
        # Clamp risk probability to valid range [0, 1]
        risk_prob = max(0.0, min(1.0, base_risk_prob))
        
        # Convert to FICO score (300-850)
        fico_score = Settings.probability_to_fico(risk_prob)
        
        return float(fico_score), contributions
    
    def get_risk_factors(self, score: float) -> Dict[str, str]:
        """Get risk assessment factors based on FICO score
        
        Args:
            score: FICO credit score (300-850)
            
        Returns:
            Dictionary with risk assessment information
        """
        from app.config.settings import Settings
        
        category = Settings.get_score_category(score)
        
        # Based on FICO score ranges
        if score >= 800:  # Exceptional
            approval = "Very High (95%+)"
            rate_tier = "Best Available"
            recommendation = "Excellent candidate for approval"
        elif score >= 740:  # Very Good
            approval = "High (80-95%)"
            rate_tier = "Prime"
            recommendation = "Good candidate with favorable terms"
        elif score >= 670:  # Good
            approval = "Moderate (60-80%)"
            rate_tier = "Near-Prime"
            recommendation = "Standard approval likely"
        elif score >= 580:  # Fair
            approval = "Low (30-60%)"
            rate_tier = "Subprime"
            recommendation = "May require additional documentation"
        else:  # Poor
            approval = "Very Low (<30%)"
            rate_tier = "High Risk"
            recommendation = "Additional review required"
        
        return {
            "category": category,
            "approval_likelihood": approval,
            "interest_rate_tier": rate_tier,
            "recommendation": recommendation,
            "fico_score": int(score)
        }


# Singleton instance
scoring_service = ScoringService()
