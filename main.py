"""
SentimentScope — NLP Sentiment Analysis Desktop Application
=============================================================
Entry point. Downloads required NLTK data and launches the GUI.

Author: Prajwal
Version: 1.0.0
"""

import sys
import os

# Fix Windows console encoding for emoji/unicode
if sys.platform == "win32":
    os.environ["PYTHONIOENCODING"] = "utf-8"
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Ensure the project root is in the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def download_nltk_data():
    """Download required NLTK data files if not present."""
    import nltk
    required = ["vader_lexicon", "punkt", "punkt_tab"]
    for item in required:
        try:
            nltk.data.find(f"tokenizers/{item}" if "punkt" in item else f"sentiment/{item}")
        except LookupError:
            print(f"  Downloading NLTK data: {item}...")
            nltk.download(item, quiet=True)


def main():
    print("=" * 50)
    print("  SentimentScope - NLP Sentiment Analyzer")
    print("=" * 50)
    print()
    print("  Initializing application...")

    # Download NLTK data
    print("  Checking NLP resources...")
    download_nltk_data()
    print("  [OK] NLP resources ready")

    # Launch GUI
    print("  [OK] Launching application...")
    print()

    from app.sentiment_app import SentimentApp
    app = SentimentApp()
    app.run()


if __name__ == "__main__":
    main()
