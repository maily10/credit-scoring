"""
Credit Scoring System - Application Entry Point
Run with: streamlit run run.py
"""
import subprocess
import sys
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ Loaded .env from: {env_path}")
    else:
        print(f"Warning: .env file not found at {env_path}")
except ImportError:
    print("Warning: python-dotenv not installed. Install with: pip install python-dotenv")


def main():
    """Launch the Streamlit application"""
    app_path = Path(__file__).parent / "app" / "main.py"
    
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        str(app_path),
        "--server.port=8501",
        "--theme.primaryColor=#4A90D9",
        "--theme.backgroundColor=#0E1117",
        "--theme.secondaryBackgroundColor=#1A1F2E",
        "--theme.textColor=#FFFFFF"
    ])


if __name__ == "__main__":
    main()
