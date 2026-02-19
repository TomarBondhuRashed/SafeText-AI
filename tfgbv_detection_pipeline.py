"""
TFGBV (Technology-Facilitated Gender-Based Violence) Detection Pipeline
=========================================================================
This module provides a complete end-to-end pipeline for building an NLP model
to detect Technology-Facilitated Gender-Based Violence from text data.

Author: AI Assistant
Date: February 19, 2026
"""

import pandas as pd
import numpy as np
import re
import pickle
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')


# ============================================================================
# STEP 1: DATA PREPROCESSING FUNCTIONS
# ============================================================================

def clean_text(text):
    """
    Clean and preprocess text data.

    Preprocessing steps:
    - Lowercase text
    - Remove URLs
    - Remove special characters
    - Remove numbers
    - Remove extra whitespace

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

    # Remove user mentions and hashtags (Twitter-specific)
    text = re.sub(r'@\w+|#\w+', '', text)

    # Remove numbers
    text = re.sub(r'\d+', '', text)

    # Remove special characters (keep only letters and spaces)
    text = re.sub(r'[^a-z\s]', ' ', text)

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def load_and_clean_dataset(file_path, text_column):
    """
    Load a dataset and apply cleaning operations.

    Args:
        file_path (str): Path to the CSV file
        text_column (str): Name of the text column to clean

    Returns:
        pd.DataFrame: Cleaned dataset
    """
    print(f"\n📂 Loading dataset: {file_path}")
    df = pd.read_csv(file_path)
    print(f"   ✓ Loaded {len(df)} rows")

    # Drop missing values
    initial_rows = len(df)
    df = df.dropna(subset=[text_column])
    if len(df) < initial_rows:
        print(f"   ✓ Dropped {initial_rows - len(df)} rows with missing text")

    # Clean text
    print(f"   🧹 Cleaning text data...")
    df['cleaned_text'] = df[text_column].apply(clean_text)

    # Remove empty texts after cleaning
    df = df[df['cleaned_text'].str.len() > 0]

    # Remove duplicates
    initial_rows = len(df)
    df = df.drop_duplicates(subset=['cleaned_text'])
    if len(df) < initial_rows:
        print(f"   ✓ Dropped {initial_rows - len(df)} duplicate rows")

    print(f"   ✅ Final dataset size: {len(df)} rows")

    return df


# ============================================================================
# STEP 2 & 3: LABEL MAPPING LOGIC WITH SEXUAL ABUSE DETECTION
# ============================================================================

# Sexual abuse keywords for detection (non-explicit, focus on coercion/exploitation)
SEXUAL_ABUSE_KEYWORDS = [
    'rape', 'sexual assault', 'molest', 'grope', 'sexual abuse',
    'sexual harassment', 'non-consensual', 'forced sex', 'sexual coercion',
    'sexual exploitation', 'sexual violence', 'unwanted sexual', 'sexual predator',
    'revenge porn', 'sextortion', 'nude leak', 'intimate image', 'underage',
    'sexual blackmail', 'sexual threat', 'sexually harass'
]


def contains_sexual_abuse_keywords(text):
    """
    Check if text contains sexual abuse-related keywords.

    Args:
        text (str): Text to check

    Returns:
        bool: True if sexual abuse keywords are found
    """
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in SEXUAL_ABUSE_KEYWORDS)


def map_labels_dataset_a(df):
    """
    Map labels for Dataset A (hate_speech_&_offensive_data.csv).

    Original labels:
    - 0: hate_speech
    - 1: offensive_language
    - 2: neither

    New labels:
    - 0: Safe (neither)
    - 1: Harassment (hate_speech or offensive_language)

    Args:
        df (pd.DataFrame): Dataset A with 'class' column

    Returns:
        pd.DataFrame: Dataset with standardized 'label' column
    """
    print("\n🏷️  Mapping labels for Dataset A...")

    def map_label_a(row):
        class_val = row['class']
        text = row['cleaned_text']

        # Check for sexual abuse keywords first
        if contains_sexual_abuse_keywords(text):
            return 3  # Sexual Abuse

        # Class 2 = neither → Safe
        if class_val == 2:
            return 0  # Safe

        # Class 0 (hate_speech) or Class 1 (offensive_language) → Harassment
        if class_val in [0, 1]:
            return 1  # Harassment

        return 1  # Default to Harassment

    df['label'] = df.apply(map_label_a, axis=1)

    print(f"   ✓ Label distribution:")
    for label, count in sorted(df['label'].value_counts().items()):
        label_name = ['Safe', 'Harassment', 'Threat', 'Sexual Abuse'][label]
        print(f"      {label} ({label_name}): {count}")

    return df[['cleaned_text', 'label']]


def map_labels_dataset_b(df):
    """
    Map labels for Dataset B (toxic_severe_toxic_obscene_threat_insult_identity_hate.csv).

    Original labels (binary):
    - toxic, severe_toxic, obscene, threat, insult, identity_hate

    New labels (priority order):
    - 2: Threat (if threat == 1)
    - 3: Sexual Abuse (if obscene == 1 AND contains sexual keywords)
    - 1: Harassment (if toxic OR severe_toxic OR insult OR identity_hate == 1)
    - 0: Safe (if all labels == 0)

    Args:
        df (pd.DataFrame): Dataset B with multiple binary label columns

    Returns:
        pd.DataFrame: Dataset with standardized 'label' column
    """
    print("\n🏷️  Mapping labels for Dataset B...")

    def map_label_b(row):
        text = row['cleaned_text']

        # Priority 1: Threat
        if row['threat'] == 1:
            return 2  # Threat

        # Priority 2: Sexual Abuse (obscene + sexual keywords)
        if row['obscene'] == 1 and contains_sexual_abuse_keywords(text):
            return 3  # Sexual Abuse

        # Priority 3: Harassment
        if (row['toxic'] == 1 or row['severe_toxic'] == 1 or
                row['insult'] == 1 or row['identity_hate'] == 1 or row['obscene'] == 1):
            return 1  # Harassment

        # Default: Safe
        return 0  # Safe

    df['label'] = df.apply(map_label_b, axis=1)

    print(f"   ✓ Label distribution:")
    for label, count in sorted(df['label'].value_counts().items()):
        label_name = ['Safe', 'Harassment', 'Threat', 'Sexual Abuse'][label]
        print(f"      {label} ({label_name}): {count}")

    return df[['cleaned_text', 'label']]


# ============================================================================
# STEP 4 & 5: DATASET MERGING AND STANDARDIZATION
# ============================================================================

def merge_datasets(df_a, df_b):
    """
    Merge and standardize both datasets.

    Args:
        df_a (pd.DataFrame): Processed Dataset A
        df_b (pd.DataFrame): Processed Dataset B

    Returns:
        pd.DataFrame: Merged and standardized dataset
    """
    print("\n🔗 Merging datasets...")

    # Concatenate datasets
    merged_df = pd.concat([df_a, df_b], ignore_index=True)
    print(f"   ✓ Combined size: {len(merged_df)} rows")

    # Remove duplicates after merge
    initial_rows = len(merged_df)
    merged_df = merged_df.drop_duplicates(subset=['cleaned_text'])
    if len(merged_df) < initial_rows:
        print(
            f"   ✓ Dropped {initial_rows - len(merged_df)} duplicate rows after merge")

    # Shuffle dataset
    merged_df = merged_df.sample(
        frac=1, random_state=42).reset_index(drop=True)
    print(f"   ✓ Dataset shuffled")

    # Rename column for clarity
    merged_df = merged_df.rename(columns={'cleaned_text': 'text'})

    # Final label distribution
    print(f"\n📊 Final Label Distribution:")
    print(f"   Total rows: {len(merged_df)}")
    for label, count in sorted(merged_df['label'].value_counts().items()):
        label_name = ['Safe', 'Harassment', 'Threat', 'Sexual Abuse'][label]
        percentage = (count / len(merged_df)) * 100
        print(f"   {label} ({label_name}): {count} ({percentage:.2f}%)")

    return merged_df


def save_dataset(df, output_path):
    """
    Save the final dataset to CSV.

    Args:
        df (pd.DataFrame): Dataset to save
        output_path (str): Output file path
    """
    df.to_csv(output_path, index=False)
    print(f"\n💾 Dataset saved to: {output_path}")


# ============================================================================
# STEP 6: TF-IDF FEATURE ENGINEERING
# ============================================================================

def create_tfidf_features(X_train, X_test):
    """
    Create TF-IDF features from text data.

    Args:
        X_train (pd.Series): Training text data
        X_test (pd.Series): Testing text data

    Returns:
        tuple: (X_train_tfidf, X_test_tfidf, vectorizer)
    """
    print("\n🔢 Creating TF-IDF features...")

    vectorizer = TfidfVectorizer(
        max_features=10000,  # Increased for better feature representation
        ngram_range=(1, 2),
        stop_words='english',
        min_df=2,  # Ignore terms that appear in less than 2 documents
        max_df=0.95  # Ignore terms that appear in more than 95% of documents
    )

    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)

    print(f"   ✓ Feature matrix shape: {X_train_tfidf.shape}")
    print(
        f"   ✓ Number of features: {len(vectorizer.get_feature_names_out())}")

    return X_train_tfidf, X_test_tfidf, vectorizer


# ============================================================================
# STEP 7: MODEL TRAINING
# ============================================================================

def train_model(X_train, y_train, X_test, y_test):
    """
    Train a Logistic Regression model for multi-class classification.

    Args:
        X_train: Training features
        y_train: Training labels
        X_test: Testing features
        y_test: Testing labels

    Returns:
        tuple: (model, accuracy, y_pred)
    """
    print("\n🤖 Training Logistic Regression model...")

    # Train model
    model = LogisticRegression(
        multi_class='multinomial',
        solver='lbfgs',
        max_iter=1000,
        random_state=42,
        class_weight='balanced'  # Handle class imbalance
    )

    model.fit(X_train, y_train)
    print(f"   ✓ Model trained successfully")

    # Predictions
    y_pred = model.predict(X_test)

    # Accuracy
    accuracy = accuracy_score(y_test, y_pred)

    return model, accuracy, y_pred


def evaluate_model(y_test, y_pred):
    """
    Evaluate and print model performance metrics.

    Args:
        y_test: True labels
        y_pred: Predicted labels
    """
    print("\n📈 Model Evaluation Results:")
    print("=" * 70)

    # Accuracy
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n🎯 Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")

    # Classification Report
    print("\n📋 Classification Report:")
    print("-" * 70)
    target_names = ['Safe (0)', 'Harassment (1)',
                    'Threat (2)', 'Sexual Abuse (3)']
    print(classification_report(y_test, y_pred,
          target_names=target_names, zero_division=0))

    # Per-Class Precision and Recall
    print("\n📊 Per-Class Performance (Precision & Recall):")
    print("-" * 70)
    from sklearn.metrics import precision_recall_fscore_support
    precision, recall, f1, support = precision_recall_fscore_support(
        y_test, y_pred, zero_division=0
    )

    label_names = ['Safe', 'Harassment', 'Threat', 'Sexual Abuse']
    for i, name in enumerate(label_names):
        print(
            f"   {name:15s} - Precision: {precision[i]:.4f} | Recall: {recall[i]:.4f} | F1: {f1[i]:.4f} | Support: {support[i]:5d}")

    # Confusion Matrix
    print("\n🔢 Confusion Matrix:")
    print("-" * 70)
    cm = confusion_matrix(y_test, y_pred)
    print("\n          Predicted")
    print("          0    1    2    3")
    print("Actual")
    for i, row in enumerate(cm):
        print(f"   {i}     ", end="")
        for val in row:
            print(f"{val:5d}", end="")
        print()

    print("\nLegend: 0=Safe, 1=Harassment, 2=Threat, 3=Sexual Abuse")
    print("=" * 70)


def save_model_and_vectorizer(model, vectorizer, model_path='model.pkl', vectorizer_path='vectorizer.pkl'):
    """
    Save the trained model and vectorizer to disk.

    Args:
        model: Trained model
        vectorizer: Fitted TF-IDF vectorizer
        model_path (str): Path to save the model
        vectorizer_path (str): Path to save the vectorizer
    """
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    print(f"\n💾 Model saved to: {model_path}")

    with open(vectorizer_path, 'wb') as f:
        pickle.dump(vectorizer, f)
    print(f"💾 Vectorizer saved to: {vectorizer_path}")


# ============================================================================
# MAIN PIPELINE
# ============================================================================

def main():
    """
    Main pipeline to execute all steps of the TFGBV detection system.
    """
    print("=" * 70)
    print("TFGBV DETECTION PIPELINE - FAIRNESS-AWARE AI")
    print("Technology-Facilitated Gender-Based Violence Detection System")
    print("=" * 70)

    # STEP 1: Load existing dataset
    print("\n" + "=" * 70)
    print("STEP 1: DATA LOADING")
    print("=" * 70)

    print("\n📂 Loading final_tfgbv_dataset.csv...")
    final_dataset = pd.read_csv('final_tfgbv_dataset.csv')
    print(f"   ✓ Loaded {len(final_dataset)} rows")

    # Display class distribution
    print("\n📊 Class Distribution Analysis:")
    print("-" * 70)
    label_map = {0: 'Safe', 1: 'Harassment', 2: 'Threat', 3: 'Sexual Abuse'}
    total = len(final_dataset)

    print(
        f"\n{'Label':<5} {'Category':<15} {'Count':<10} {'Percentage':<12} {'Status'}")
    print("-" * 70)

    for label in sorted(final_dataset['label'].unique()):
        count = (final_dataset['label'] == label).sum()
        percentage = (count / total) * 100
        status = "⚠️ MINORITY" if percentage < 1 else "✅" if percentage > 10 else "⚡"
        print(
            f"{label:<5} {label_map[label]:<15} {count:<10} {percentage:<11.2f}% {status}")

    print("\n⚖️ Class Imbalance Strategy: Using 'balanced' class weights")
    print("   This gives higher weights to minority classes (Threat, Sexual Abuse)")

    # STEP 2: Train/Test Split
    print("\n" + "=" * 70)
    print("STEP 2: TRAIN/TEST SPLIT (80/20 with Stratification)")
    print("=" * 70)

    X = final_dataset['text']
    y = final_dataset['label']

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print(
        f"\n✓ Training set size: {len(X_train)} ({len(X_train)/len(X)*100:.1f}%)")
    print(f"✓ Testing set size: {len(X_test)} ({len(X_test)/len(X)*100:.1f}%)")

    # Show distribution in train/test
    print("\n📊 Training Set Distribution:")
    for label in sorted(y_train.unique()):
        count = (y_train == label).sum()
        percentage = (count / len(y_train)) * 100
        print(f"   {label_map[label]:<15}: {count:>6} ({percentage:>5.2f}%)")

    # STEP 3: TF-IDF Feature Engineering
    print("\n" + "=" * 70)
    print("STEP 3: TF-IDF FEATURE ENGINEERING")
    print("=" * 70)

    X_train_tfidf, X_test_tfidf, vectorizer = create_tfidf_features(
        X_train, X_test)

    # STEP 4: Model Training with Class Weighting
    print("\n" + "=" * 70)
    print("STEP 4: MODEL TRAINING WITH BALANCED CLASS WEIGHTS")
    print("=" * 70)

    model, accuracy, y_pred = train_model(
        X_train_tfidf, y_train, X_test_tfidf, y_test)

    # STEP 5: Model Evaluation
    evaluate_model(y_test, y_pred)

    # STEP 6: Save model and vectorizer
    save_model_and_vectorizer(model, vectorizer)

    print("\n" + "=" * 70)
    print("✅ PIPELINE COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    print("\n🎯 Hackathon Ready: Fairness-Aware Classification")
    print("\nGenerated files:")
    print("  1. model.pkl - Logistic Regression with balanced class weights")
    print("  2. vectorizer.pkl - TF-IDF vectorizer (10,000 features, bi-grams)")
    print("\nKey Features:")
    print("  ✓ Balanced class weights for minority class protection")
    print("  ✓ Enhanced feature extraction (10,000 TF-IDF features)")
    print("  ✓ Per-class precision/recall metrics for fairness evaluation")
    print("  ✓ Stratified sampling to preserve class distribution")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
