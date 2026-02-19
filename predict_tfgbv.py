"""
TFGBV Prediction Module
========================
This module provides functionality to make predictions using the trained TFGBV detection model.

Author: AI Assistant
Date: February 19, 2026
"""

import pickle
import re
import pandas as pd


class TFGBVPredictor:
    """
    A predictor class for detecting TFGBV in text data.
    """

    def __init__(self, model_path='model.pkl', vectorizer_path='vectorizer.pkl'):
        """
        Initialize the predictor by loading the trained model and vectorizer.

        Args:
            model_path (str): Path to the saved model file
            vectorizer_path (str): Path to the saved vectorizer file
        """
        print("🔄 Loading model and vectorizer...")

        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)

        with open(vectorizer_path, 'rb') as f:
            self.vectorizer = pickle.load(f)

        self.label_map = {
            0: 'Safe',
            1: 'Harassment',
            2: 'Threat',
            3: 'Sexual Abuse'
        }

        print("✅ Model loaded successfully!\n")

    def clean_text(self, text):
        """
        Clean and preprocess text (same as training pipeline).

        Args:
            text (str): Raw text to clean

        Returns:
            str: Cleaned text
        """
        if not isinstance(text, str):
            return ""

        # Lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)

        # Remove user mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)

        # Remove numbers
        text = re.sub(r'\d+', '', text)

        # Remove special characters
        text = re.sub(r'[^a-z\s]', ' ', text)

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def predict(self, text):
        """
        Predict the TFGBV category for a single text.

        Args:
            text (str): Text to classify

        Returns:
            dict: Prediction result with label and category name
        """
        # Clean the text
        cleaned = self.clean_text(text)

        # Vectorize
        text_tfidf = self.vectorizer.transform([cleaned])

        # Predict
        prediction = self.model.predict(text_tfidf)[0]
        probabilities = self.model.predict_proba(text_tfidf)[0]

        return {
            'text': text,
            'cleaned_text': cleaned,
            'label': int(prediction),
            'category': self.label_map[prediction],
            'confidence': float(probabilities[prediction]),
            'probabilities': {
                self.label_map[i]: float(prob)
                for i, prob in enumerate(probabilities)
            }
        }

    def predict_batch(self, texts):
        """
        Predict TFGBV categories for multiple texts.

        Args:
            texts (list): List of texts to classify

        Returns:
            pd.DataFrame: DataFrame with predictions
        """
        results = []

        for text in texts:
            result = self.predict(text)
            results.append(result)

        return pd.DataFrame(results)


def main():
    """
    Example usage of the TFGBV predictor.
    """
    print("=" * 70)
    print("TFGBV PREDICTION DEMO")
    print("=" * 70 + "\n")

    # Initialize predictor
    predictor = TFGBVPredictor()

    # Example texts to classify
    test_texts = [
        "Have a wonderful day! The weather is beautiful.",
        "You're such an idiot, nobody likes you.",
        "I'm going to find you and hurt you badly.",
        "I will share your private photos unless you do what I say.",
        "Great work on the project! Keep it up.",
        "Shut up you worthless piece of trash"
    ]

    print("🔍 Analyzing sample texts...\n")
    print("=" * 70)

    for i, text in enumerate(test_texts, 1):
        result = predictor.predict(text)

        print(
            f"\n📝 Text {i}: \"{text[:60]}{'...' if len(text) > 60 else ''}\"")
        print(
            f"   🏷️  Category: {result['category']} (Label: {result['label']})")
        print(f"   📊 Confidence: {result['confidence']:.2%}")
        print(f"   📈 Probabilities:")
        for category, prob in result['probabilities'].items():
            print(f"      - {category}: {prob:.2%}")

    print("\n" + "=" * 70)

    # Batch prediction
    print("\n🔄 Batch Prediction Demo\n")
    results_df = predictor.predict_batch(test_texts)
    print(results_df[['category', 'confidence']].to_string(index=False))

    print("\n" + "=" * 70)
    print("✅ Prediction demo completed!")
    print("=" * 70)


if __name__ == "__main__":
    main()
