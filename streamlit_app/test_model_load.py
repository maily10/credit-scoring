"""
Quick test to check if model loads correctly
"""
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.scoring_service import scoring_service

print("=" * 60)
print("Testing Model Load")
print("=" * 60)

# Test model path
from app.config.settings import Settings
print(f"\nBase DIR: {Settings.BASE_DIR}")
print(f"Models DIR: {Settings.MODELS_DIR}")
print(f"Models DIR exists: {Settings.MODELS_DIR.exists()}")

# List available models
print(f"\nAvailable models:")
status = scoring_service.get_available_models()
for name, available in status.items():
    status_icon = "✓" if available else "✗"
    print(f"  {status_icon} {name}")

# Try to initialize
print(f"\nTrying to initialize LightGBM model...")
success = scoring_service.initialize(model_name="lightgbm")

if success:
    print("✓ Model loaded successfully!")
    print(f"  Model: {scoring_service.model}")
    print(f"  Features: {len(scoring_service.feature_names) if scoring_service.feature_names else 0}")
    
    # Test prediction
    print("\nTesting prediction with sample data...")
    test_inputs = {
        'age': 35,
        'annual_income': 150000,
        'credit_amount': 500000,
        'annuity_amount': 25000,
        'goods_price': 450000,
        'employment_length': 5,
        'ext_source_1': 0.5,
        'ext_source_2': 0.5,
        'ext_source_3': 0.5,
    }
    
    score, contributions, features_df = scoring_service.calculate_score(test_inputs)
    print(f"\n✓ Prediction successful!")
    print(f"  FICO Score: {int(score)}")
    print(f"  Category: {Settings.get_score_category(score)}")
    print(f"  Risk %: {Settings.fico_to_risk_percentage(score):.1f}%")
    print(f"  Top contributions: {list(contributions.items())[:3]}")
    
else:
    print("✗ Model failed to load - will use mock scoring")
    print("\nTesting mock prediction...")
    test_inputs = {
        'age': 35,
        'annual_income': 150000,
        'credit_amount': 500000,
        'employment_length': 5,
    }
    
    score, contributions, _ = scoring_service.calculate_score(test_inputs)
    print(f"\n✓ Mock prediction:")
    print(f"  FICO Score: {int(score)}")
    print(f"  Category: {Settings.get_score_category(score)}")
    print(f"  Risk %: {Settings.fico_to_risk_percentage(score):.1f}%")

print("\n" + "=" * 60)
