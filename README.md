# TFGBV Detection System

## Technology-Facilitated Gender-Based Violence Detection using NLP

This project implements a machine learning pipeline to detect Technology-Facilitated Gender-Based Violence (TFGBV) in text data using Natural Language Processing.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Dataset](#dataset)
- [Label Categories](#label-categories)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Model Performance](#model-performance)
- [File Structure](#file-structure)
- [Technical Details](#technical-details)

---

## 🎯 Overview

The TFGBV Detection System uses machine learning to classify text into four categories:

- **0 - Safe**: Non-harmful content
- **1 - Harassment**: Toxic, offensive, or hateful content
- **2 - Threat**: Direct threats of violence
- **3 - Sexual Abuse**: Sexual coercion, exploitation, or harassment

---

## 📊 Dataset

### Input Datasets

1. **Dataset A**: `hate_speech_&_offensive_data.csv`
   - Source: Twitter hate speech dataset
   - Original labels: hate_speech, offensive_language, neither
   - Size: ~24,783 rows

2. **Dataset B**: `toxic_severe_toxic_obscene_threat_insult_identity_hate.csv`
   - Source: Toxic comment classification dataset
   - Original labels: toxic, severe_toxic, obscene, threat, insult, identity_hate
   - Size: ~159,571 rows

### Final Dataset

- **Output**: `final_tfgbv_dataset.csv`
- **Total rows**: ~182,440
- **Columns**: `text`, `label`
- **Class distribution**:
  - Safe (0): 80.13%
  - Harassment (1): 19.53%
  - Threat (2): 0.26%
  - Sexual Abuse (3): 0.08%

---

## 🏷️ Label Categories

### 0 - Safe

Clean, non-harmful content with no offensive or threatening language.

### 1 - Harassment

Content containing:

- Toxic or offensive language
- Hate speech
- Insults or identity-based attacks
- General harassment or bullying

### 2 - Threat

Direct threats of physical violence or harm.

### 3 - Sexual Abuse

Sexual harassment, coercion, or exploitation including:

- Sexual assault references
- Non-consensual activities
- Sexual blackmail/sextortion
- Revenge porn threats
- Unwanted sexual advances

---

## ✨ Features

### Data Preprocessing

- ✅ Lowercase conversion
- ✅ URL removal
- ✅ Special character removal
- ✅ Number removal
- ✅ Whitespace normalization
- ✅ Duplicate removal
- ✅ Missing value handling

### Label Mapping

- ✅ Intelligent multi-label to single-label conversion
- ✅ Priority-based classification
- ✅ Sexual abuse keyword detection
- ✅ Context-aware labeling

### Model Training

- ✅ TF-IDF feature extraction (5,000 features)
- ✅ N-gram range: (1, 2)
- ✅ Logistic Regression with balanced class weights
- ✅ 80/20 train-test split
- ✅ Stratified sampling

---

## 🚀 Installation

### Requirements

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install pandas numpy scikit-learn streamlit plotly
```

### Python Version

- Python 3.7 or higher

---

## 💻 Usage

### 🌟 Option 1: Use the Streamlit Web Interface (Recommended)

**The easiest way to use the TFGBV Detection System!**

```bash
streamlit run streamlit_app.py
```

Or double-click `run_app.bat` on Windows.

The app will automatically open in your browser at `http://localhost:8501`

**Features:**

- 🔍 Single text analysis with visual results
- 📝 Batch prediction (upload CSV or enter multiple texts)
- 📊 Interactive analytics and visualizations
- 📥 Download results as CSV
- 💡 Built-in help and documentation

See [STREAMLIT_GUIDE.md](STREAMLIT_GUIDE.md) for detailed Streamlit documentation.

---

### Option 2: Command Line Training

### 1. Train the Model

```bash
python tfgbv_detection_pipeline.py
```

This will:

- Load and clean both datasets
- Map labels to standardized categories
- Merge and deduplicate data
- Train the model
- Generate output files

### 2. Make Predictions (Python API)

```python
from predict_tfgbv import TFGBVPredictor

# Initialize predictor
predictor = TFGBVPredictor()

# Single prediction
result = predictor.predict("Your text here")
print(result['category'])  # Output: Safe, Harassment, Threat, or Sexual Abuse

# Batch prediction
texts = ["Text 1", "Text 2", "Text 3"]
results_df = predictor.predict_batch(texts)
print(results_df)
```

### 3. Run Prediction Demo

```bash
python predict_tfgbv.py
```

**💡 Tip**: For most users, the Streamlit web interface is easier and more feature-rich than the command line!

---

## 📈 Model Performance

### Overall Performance

- **Accuracy**: 92.52%
- **Test Set Size**: 36,488 samples

### Per-Class Performance

| Category         | Precision | Recall | F1-Score | Support |
| ---------------- | --------- | ------ | -------- | ------- |
| Safe (0)         | 0.97      | 0.95   | 0.96     | 29,238  |
| Harassment (1)   | 0.81      | 0.84   | 0.83     | 7,128   |
| Threat (2)       | 0.16      | 0.66   | 0.26     | 93      |
| Sexual Abuse (3) | 0.07      | 0.48   | 0.13     | 29      |

### Confusion Matrix

```
          Predicted
          0      1      2      3
Actual
   0   27,688  1,353   130    67
   1      853  5,994   178   103
   2        8     21    61     3
   3        2     10     3    14
```

### Notes

- The model performs excellently on Safe and Harassment categories
- Threat and Sexual Abuse categories have lower performance due to class imbalance
- Consider collecting more samples for minority classes to improve performance

---

## 📁 File Structure

```
ready datasets/
│
├── hate_speech_&_offensive_data.csv          # Input dataset A
├── toxic_severe_toxic_obscene_threat_insult_identity_hate.csv  # Input dataset B
│
├── tfgbv_detection_pipeline.py               # Main training pipeline
├── predict_tfgbv.py                          # Prediction module
├── streamlit_app.py                          # ⭐ Streamlit web interface
├── quick_start.py                            # Quick reference guide
├── README.md                                 # This file
├── STREAMLIT_GUIDE.md                        # Streamlit documentation
├── requirements.txt                          # Python dependencies
├── run_app.bat                               # Windows: Launch Streamlit app
│
├── final_tfgbv_dataset.csv                   # Generated: Cleaned dataset
├── model.pkl                                 # Generated: Trained model
└── vectorizer.pkl                            # Generated: TF-IDF vectorizer
```

---

## 🔧 Technical Details

### Text Preprocessing Pipeline

```python
def clean_text(text):
    1. Convert to lowercase
    2. Remove URLs (http://, www., https://)
    3. Remove mentions (@username) and hashtags (#tag)
    4. Remove numbers
    5. Remove special characters (keep only letters and spaces)
    6. Remove extra whitespace
```

### Label Mapping Logic

#### Dataset A Mapping

```
Original → New
--------------
class 2 (neither) → 0 (Safe)
class 0 (hate_speech) → 1 (Harassment)
class 1 (offensive_language) → 1 (Harassment)
+ Sexual keywords → 3 (Sexual Abuse)
```

#### Dataset B Mapping (Priority Order)

```
1. threat == 1 → 2 (Threat)
2. obscene == 1 AND sexual keywords → 3 (Sexual Abuse)
3. toxic OR severe_toxic OR insult OR identity_hate OR obscene == 1 → 1 (Harassment)
4. All labels == 0 → 0 (Safe)
```

### Sexual Abuse Keywords

The system uses a curated list of non-explicit keywords to detect sexual abuse content:

- Sexual assault/violence references
- Coercion and exploitation terms
- Non-consensual activity indicators
- Blackmail and extortion terms
- Harassment and predatory behavior

### TF-IDF Configuration

```python
TfidfVectorizer(
    max_features=5000,
    ngram_range=(1, 2),
    stop_words='english',
    min_df=2,
    max_df=0.95
)
```

### Model Configuration

```python
LogisticRegression(
    multi_class='multinomial',
    solver='lbfgs',
    max_iter=1000,
    random_state=42,
    class_weight='balanced'
)
```

---

## 🎓 Best Practices

### Data Quality

- Always clean and preprocess text before prediction
- Remove duplicates to prevent data leakage
- Use stratified sampling for class imbalance

### Model Deployment

- Save model and vectorizer for consistent predictions
- Version control your models
- Monitor performance on new data
- Retrain periodically with updated data

### Ethical Considerations

- Handle sensitive content with care
- Respect user privacy
- Be transparent about model limitations
- Consider false positive/negative implications
- Implement human review for critical cases

---

## 🔄 Future Improvements

1. **Class Imbalance**: Collect more samples for Threat and Sexual Abuse categories
2. **Advanced Models**: Experiment with deep learning (LSTM, BERT)
3. **Multilingual Support**: Extend to other languages
4. **Real-time Detection**: Implement streaming API
5. **Explainability**: Add LIME/SHAP for model interpretability
6. **Multi-label Classification**: Support multiple categories per text
7. **Active Learning**: Implement feedback loop for continuous improvement

---

## 📝 License

This project is for educational and research purposes.

---

## 👥 Contact

For questions or feedback about this TFGBV detection system, please reach out to the project maintainer.

---

## 🙏 Acknowledgments

- Dataset A: Twitter Hate Speech Dataset
- Dataset B: Toxic Comment Classification Challenge Dataset
- Built with: scikit-learn, pandas, numpy

---

**Note**: This model is a tool to assist in detecting TFGBV content but should not be the sole decision-maker in content moderation. Human oversight is recommended for critical applications.
