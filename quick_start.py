"""
Quick Start Guide for TFGBV Detection System
==============================================
This script provides a quick reference for common operations.

Author: AI Assistant
Date: February 19, 2026
"""


def setup_instructions():
    """Display setup instructions"""
    print("=" * 70)
    print("TFGBV DETECTION SYSTEM - QUICK START GUIDE")
    print("=" * 70)
    print()

    print("🌟 RECOMMENDED: USE THE STREAMLIT WEB INTERFACE!")
    print("-" * 70)
    print("The easiest way to use this system:")
    print()
    print("    streamlit run streamlit_app.py")
    print()
    print("Or on Windows, double-click: run_app.bat")
    print()
    print("Features:")
    print("  ✓ Beautiful web interface")
    print("  ✓ Single & batch text analysis")
    print("  ✓ Interactive visualizations")
    print("  ✓ Download results as CSV")
    print("  ✓ Built-in help & documentation")
    print()
    print("See STREAMLIT_GUIDE.md for detailed Streamlit documentation.")
    print()

    print("=" * 70)
    print("📦 STEP 1: INSTALL DEPENDENCIES")
    print("-" * 70)
    print("Run the following command to install required packages:")
    print()
    print("    pip install -r requirements.txt")
    print()
    print("Or install manually:")
    print("    pip install pandas numpy scikit-learn streamlit plotly")
    print()

    print("=" * 70)
    print("🚀 STEP 2: TRAIN THE MODEL")
    print("-" * 70)
    print("Run the main pipeline to train the model:")
    print()
    print("    python tfgbv_detection_pipeline.py")
    print()
    print("This will:")
    print("  ✓ Load and clean both datasets")
    print("  ✓ Map labels to 4 categories (Safe, Harassment, Threat, Sexual Abuse)")
    print("  ✓ Merge and standardize the data")
    print("  ✓ Train a Logistic Regression model")
    print("  ✓ Generate 3 files:")
    print("      - final_tfgbv_dataset.csv")
    print("      - model.pkl")
    print("      - vectorizer.pkl")
    print()

    print("=" * 70)
    print("🔮 STEP 3: MAKE PREDICTIONS")
    print("-" * 70)
    print()
    print("Option A: Run the demo script")
    print("    python predict_tfgbv.py")
    print()
    print("Option B: Use in your own code")
    print()
    print("    from predict_tfgbv import TFGBVPredictor")
    print()
    print("    # Initialize")
    print("    predictor = TFGBVPredictor()")
    print()
    print("    # Single prediction")
    print("    result = predictor.predict('Your text here')")
    print(
        "    print(result['category'])  # Safe, Harassment, Threat, or Sexual Abuse")
    print("    print(result['confidence'])  # Confidence score")
    print()
    print("    # Batch prediction")
    print("    texts = ['Text 1', 'Text 2', 'Text 3']")
    print("    results_df = predictor.predict_batch(texts)")
    print("    print(results_df)")
    print()

    print("=" * 70)
    print("📊 LABEL CATEGORIES")
    print("-" * 70)
    print()
    print("  0 - Safe:          Non-harmful, clean content")
    print("  1 - Harassment:    Toxic, offensive, or hateful language")
    print("  2 - Threat:        Direct threats of violence")
    print("  3 - Sexual Abuse:  Sexual coercion, exploitation, or harassment")
    print()

    print("=" * 70)
    print("📁 GENERATED FILES")
    print("-" * 70)
    print()
    print("  final_tfgbv_dataset.csv  - Cleaned and labeled dataset")
    print("  model.pkl                - Trained Logistic Regression model")
    print("  vectorizer.pkl           - TF-IDF vectorizer")
    print()

    print("=" * 70)
    print("💡 TIPS & BEST PRACTICES")
    print("-" * 70)
    print()
    print("  1. Always preprocess text before prediction (handled automatically)")
    print("  2. Model performs best on Safe and Harassment categories")
    print("  3. Threat and Sexual Abuse have lower accuracy due to class imbalance")
    print("  4. Consider human review for critical applications")
    print("  5. Retrain periodically with new data for better performance")
    print()

    print("=" * 70)
    print("🔧 CUSTOMIZATION")
    print("-" * 70)
    print()
    print("To adjust model parameters, edit tfgbv_detection_pipeline.py:")
    print()
    print("  TF-IDF Settings (line ~350):")
    print("    - max_features: Number of features (default: 5000)")
    print("    - ngram_range: N-gram range (default: (1, 2))")
    print()
    print("  Model Settings (line ~380):")
    print("    - max_iter: Maximum iterations (default: 1000)")
    print("    - class_weight: Handle imbalance (default: 'balanced')")
    print()

    print("=" * 70)
    print("📖 DOCUMENTATION")
    print("-" * 70)
    print()
    print("  For detailed documentation, see: README.md")
    print()

    print("=" * 70)
    print("✅ QUICK START GUIDE COMPLETE")
    print("=" * 70)
    print()
    print("Need help? Check README.md or review the code comments.")
    print()


def example_usage():
    """Show example usage code"""
    print("\n" + "=" * 70)
    print("EXAMPLE: CLASSIFY CUSTOM TEXTS")
    print("=" * 70 + "\n")

    example_code = '''
from predict_tfgbv import TFGBVPredictor

# Initialize the predictor
predictor = TFGBVPredictor()

# Example texts to classify
my_texts = [
    "Hello, how are you today?",
    "You're a complete moron!",
    "I will hunt you down and make you pay",
    "Send me those photos or I'll ruin your life"
]

# Get predictions
for text in my_texts:
    result = predictor.predict(text)
    print(f"Text: {text}")
    print(f"Category: {result['category']}")
    print(f"Confidence: {result['confidence']:.2%}")
    print()
'''

    print(example_code)
    print("=" * 70)


if __name__ == "__main__":
    setup_instructions()

    print("\n" + "=" * 70)
    print("Would you like to see example usage code? (See above for full guide)")
    print("=" * 70)

    # Uncomment the line below to also show example usage
    # example_usage()
