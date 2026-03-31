"""
Application Settings and Configuration
Updated to use FICO-like credit score scale (300-850)
"""
import os
from dataclasses import dataclass
from typing import Optional
from pathlib import Path


@dataclass
class Settings:
    """Application settings configuration"""
    
    # Application Info
    APP_NAME: str = "Credit Scoring System"
    APP_DESCRIPTION: str = "Advanced Risk Assessment & Prediction Platform"
    VERSION: str = "1.0.0"
    
    # Paths - relative to this file's location
    BASE_DIR: Path = Path(__file__).parent.parent.parent.parent  # e:\20251\da
    MODELS_DIR: Path = BASE_DIR / "train_model" / "saved_models"
    PROCESSED_DIR: Path = BASE_DIR / "processed" / "processed_data"
    
    # Default model to use
    DEFAULT_MODEL: str = "logistic_regression"
    
    # API Keys (loaded from environment)
    GOOGLE_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None  # Backward compatibility
    
    # FICO-like Credit Score Range (300-850)
    SCORE_MIN: int = 300
    SCORE_MAX: int = 850
    
    # Score Categories based on FICO scale
    # Higher score = lower risk (opposite of probability)
    SCORE_CATEGORIES = {
        "Exceptional": (800, 850),   # Excellent credit, very low risk
        "Very Good": (740, 799),      # Very good credit, low risk
        "Good": (670, 739),           # Good credit, moderate-low risk
        "Fair": (580, 669),           # Fair credit, moderate-high risk
        "Poor": (300, 579)            # Poor credit, high risk
    }
    
    # Score Category Colors (green for high score/low risk, red for low score/high risk)
    SCORE_COLORS = {
        "Exceptional": "#00C851",    # Green - excellent
        "Very Good": "#33B5E5",      # Blue - very good
        "Good": "#FFBB33",           # Yellow - good
        "Fair": "#FF8800",           # Orange - fair
        "Poor": "#FF4444"            # Red - poor
    }
    
    def __post_init__(self):
        """Load environment variables after initialization"""
        self.GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", self.GOOGLE_API_KEY)
        self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", self.GEMINI_API_KEY)
    
    @classmethod
    def get_score_category(cls, score: float) -> str:
        """Get the category name for a given FICO-like score"""
        for category, (min_score, max_score) in cls.SCORE_CATEGORIES.items():
            if min_score <= score <= max_score:
                return category
        return "Unknown"
    
    @classmethod
    def get_score_color(cls, score: float) -> str:
        """Get the color for a given score"""
        category = cls.get_score_category(score)
        return cls.SCORE_COLORS.get(category, "#FFFFFF")
    
    @classmethod
    def probability_to_fico(cls, probability: float) -> int:
        """Convert default probability (0-1) to FICO-like score (300-850)
        
        Lower probability of default = Higher FICO score
        probability 0% -> FICO 850
        probability 100% -> FICO 300
        """
        # Inverse mapping: high probability = low score
        fico_score = cls.SCORE_MAX - (probability * (cls.SCORE_MAX - cls.SCORE_MIN))
        return int(max(cls.SCORE_MIN, min(cls.SCORE_MAX, fico_score)))
    
    @classmethod
    def fico_to_risk_percentage(cls, fico_score: float) -> float:
        """Convert FICO score (300-850) to risk percentage (0-100)
        
        Higher FICO = Lower risk %
        FICO 850 -> 0% risk
        FICO 300 -> 100% risk
        """
        # Inverse mapping: high FICO = low risk
        risk_percentage = 100 - ((fico_score - cls.SCORE_MIN) / (cls.SCORE_MAX - cls.SCORE_MIN) * 100)
        return max(0, min(100, risk_percentage))


# Global settings instance
settings = Settings()

