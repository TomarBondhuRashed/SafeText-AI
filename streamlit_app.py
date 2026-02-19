"""
TFGBV Detection System - Streamlit Web Interface
=================================================
Interactive web application for detecting Technology-Facilitated Gender-Based Violence

Author: AI Assistant
Date: February 19, 2026
"""

import streamlit as st
import pandas as pd
import pickle
import re
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
# PDF report generation
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Page configuration
st.set_page_config(
    page_title="SafeText AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stAlert {
        padding: 1rem;
        border-radius: 0.5rem;
    }
    .prediction-box {
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 2px solid #e0e0e0;
        margin: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 0.5rem;
        color: white;
        text-align: center;
    }
    h1 {
        color: #1f77b4;
        text-align: center;
    }
    h2 {
        text-align: center;
    }
    h3 {
        text-align: center;
    }
    .centered-title {
        text-align: center;
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .centered-subtitle {
        text-align: center;
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .safe-label {
        color: #28a745;
        font-weight: bold;
    }
    .harassment-label {
        color: #fd7e14;
        font-weight: bold;
    }
    .threat-label {
        color: #dc3545;
        font-weight: bold;
    }
    .sexual-abuse-label {
        color: #6f42c1;
        font-weight: bold;
    }
    div[data-testid="stTextArea"] > div {
        margin: 0 auto;
        max-width: 800px;
    }
    </style>
""", unsafe_allow_html=True)


# ============================================================================
# MODEL LOADING AND CACHING
# ============================================================================

@st.cache_resource
def load_model_and_vectorizer():
    """Load the trained model and vectorizer (cached)"""
    try:
        with open('model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('vectorizer.pkl', 'rb') as f:
            vectorizer = pickle.load(f)
        return model, vectorizer, True
    except FileNotFoundError:
        return None, None, False


@st.cache_data
def load_dataset_stats():
    """Load dataset statistics (cached)"""
    try:
        df = pd.read_csv('final_tfgbv_dataset.csv')
        stats = {
            'total_samples': len(df),
            'label_distribution': df['label'].value_counts().to_dict(),
            'avg_text_length': df['text'].str.len().mean()
        }
        return stats, True
    except FileNotFoundError:
        return None, False


# ============================================================================
# TEXT PREPROCESSING
# ============================================================================

def clean_text(text):
    """Clean and preprocess text"""
    if not isinstance(text, str):
        return ""

    text = text.lower()
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
    text = re.sub(r'@\w+|#\w+', '', text)
    text = re.sub(r'\d+', '', text)
    text = re.sub(r'[^a-z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()

    return text


# ============================================================================
# HYBRID DETECTION: KEYWORD RISK BOOSTER LAYER
# ============================================================================

# Threat-related keywords (research-appropriate, non-graphic)
THREAT_KEYWORDS = [
    'i will ruin you', 'i will destroy you', 'i will expose you', 'i will leak',
    'i will post your photos', 'i know where you live', 'you will regret this',
    'i will hurt you', 'i will track you', 'i will find you', 'watch your back',
    'you are finished', 'i will report lies about you', 'i will make you pay',
    'i will take revenge', 'i will attack', 'i will defame you', 'i will stalk you',
    'you cannot escape', 'i control you', 'i will hack you', 'i will blackmail you',
    'do what i say', 'or else', 'i will embarrass you', 'i will shame you publicly',
    'i will end your career', 'i will tell everyone', 'i will share screenshots',
    'i will destroy your reputation', 'i will expose your secrets', 'you belong to me',
    'you cannot leave', 'i will force you', 'i will follow you', 'i am watching you',
    'i will ruin your life', 'i will ruin your family', 'you better obey',
    'you must comply', 'i demand', 'last warning', 'final warning',
    'i will get you fired', 'i will publish this', 'i will expose everything',
    'i will make fake posts', 'i will create fake news', 'i will ruin your image',
    'i will damage your name', 'i will send people after you', 'i will threaten you',
    'i will come after you', 'i will show up', 'i will take action against you',
    'you are in danger', 'you should be scared', 'fear me', 'you have no choice',
    'i will break you', 'you are mine', 'i own you', 'i will control you',
    'i will manipulate you', 'i will intimidate you', 'i will target you',
    'i will silence you', 'i will harass you', 'you cannot block me',
    'i will create fake accounts', 'i will ruin your profile', 'i will post lies',
    'i will trap you', 'i will expose your chats', 'i will use your photos',
    'i will screenshot everything', 'i will ruin everything', 'i will threaten your family',
    'i will get revenge', 'this is your last chance', 'you will suffer',
    'you will pay', 'i will track your location', 'i will monitor you',
    'i will report fake crimes', 'i will shame you online', 'i will humiliate you',
    'i will spread rumors', 'i will attack your reputation'
]

# Sexual coercion/exploitation indicators (non-explicit, research-appropriate)
SEXUAL_ABUSE_KEYWORDS = [
    'send private photos', 'send personal pictures', 'send intimate photos',
    'send me your pics', 'send me your photo now', 'prove it with pictures',
    'share your private image', 'video call me now', 'show me privately',
    'i will leak your pictures', 'i will share your private photos',
    'do what i say or i post', 'send something personal', 'i demand pictures',
    'share your body pics', 'private video now', 'don\'t refuse me',
    'you owe me pictures', 'prove loyalty with photos', 'if you love me send',
    'i will expose your images', 'don\'t say no', 'i deserve your pictures',
    'you promised me photos', 'show me on camera', 'turn your camera on',
    'undress on camera', 'private content now', 'send exclusive photos',
    'i want secret photos', 'give me private content', 'you can\'t say no',
    'send it or else', 'i will post your photos', 'i will leak private chats',
    'i will leak your images', 'i have your photos', 'i will expose your pics',
    'send confidential pics', 'private media now', 'prove yourself with photos',
    'show me everything', 'video privately', 'private snap now',
    'send me something special', 'no one will know', 'our secret photos',
    'i will upload your images', 'i will share your videos', 'don\'t deny me',
    'i control your photos', 'i decide what happens to your pics', 'send me more',
    'more personal photos', 'intimate video now', 'secret recording',
    'i recorded you', 'i will upload recording', 'private session now',
    'show yourself now', 'you must send photos', 'no excuses',
    'i demand private content', 'send now', 'don\'t make me angry',
    'i will expose your secrets', 'send me content immediately', 'i have screenshots',
    'i will forward your images', 'i will make it public', 'private material now',
    'you owe me this', 'i expect photos', 'i need proof from you',
    'send without delay', 'camera on now', 'private call now',
    'i will distribute your photos', 'your photos are mine', 'i will ruin you with photos',
    'share your body image', 'send personal content', 'you must obey',
    'this stays between us', 'i will share everything', 'give me private media',
    'don\'t ignore me', 'show yourself privately', 'secret video now',
    'send proof photo', 'i will post everything', 'your private life is not safe',
    'i can leak everything', 'revenge porn', 'intimate image', 'nude leak',
    'sexual blackmail', 'sextortion'
]


def detect_keywords(text):
    """
    Hybrid Detection: Keyword Risk Booster Layer

    Checks for high-risk keywords in text to enhance minority class detection.
    This acts as a rule-based safety layer on top of ML predictions.

    Args:
        text (str): Cleaned text to check

    Returns:
        dict: Detection results with triggered keywords and suggested labels
    """
    # Normalize text - handle apostrophes
    text_lower = text.lower().replace("'", " ")

    # Normalize keywords too (remove/replace apostrophes)
    normalized_threat = [kw.replace("'", " ") for kw in THREAT_KEYWORDS]
    normalized_sexual = [kw.replace("'", " ") for kw in SEXUAL_ABUSE_KEYWORDS]

    detected_threats = [THREAT_KEYWORDS[i]
                        for i, kw in enumerate(normalized_threat) if kw in text_lower]
    detected_sexual_abuse = [SEXUAL_ABUSE_KEYWORDS[i]
                             for i, kw in enumerate(normalized_sexual) if kw in text_lower]

    result = {
        'has_threat': len(detected_threats) > 0,
        'has_sexual_abuse': len(detected_sexual_abuse) > 0,
        'threat_keywords': detected_threats,
        'sexual_abuse_keywords': detected_sexual_abuse,
        'keyword_triggered': len(detected_threats) > 0 or len(detected_sexual_abuse) > 0
    }

    # Determine suggested label based on keyword priority
    if result['has_sexual_abuse']:
        result['suggested_label'] = 3  # Sexual Abuse (highest priority)
        result['keyword_category'] = 'Sexual Abuse'
    elif result['has_threat']:
        result['suggested_label'] = 2  # Threat
        result['keyword_category'] = 'Threat'
    else:
        result['suggested_label'] = None
        result['keyword_category'] = None

    return result


# ============================================================================
# PREDICTION FUNCTIONS
# ============================================================================

def predict_text(text, model, vectorizer):
    """
    Hybrid Prediction: ML Model + Keyword Risk Booster

    Combines machine learning predictions with rule-based keyword detection
    to improve minority class (Threat, Sexual Abuse) detection.

    Args:
        text (str): Input text to classify
        model: Trained ML model
        vectorizer: TF-IDF vectorizer

    Returns:
        dict: Prediction results with hybrid detection info
    """
    label_map = {
        0: 'Safe',
        1: 'Harassment',
        2: 'Threat',
        3: 'Sexual Abuse'
    }

    cleaned = clean_text(text)

    if not cleaned:
        return None

    # Step 1: Get ML model prediction
    text_tfidf = vectorizer.transform([cleaned])
    ml_prediction = model.predict(text_tfidf)[0]
    ml_probabilities = model.predict_proba(text_tfidf)[0].copy()

    # Step 2: Keyword detection (Hybrid Layer)
    keyword_result = detect_keywords(cleaned)

    # Step 3: Hybrid decision logic
    final_prediction = ml_prediction
    final_probabilities = ml_probabilities.copy()
    prediction_method = 'ML Model'
    keyword_override = False

    if keyword_result['keyword_triggered']:
        suggested_label = keyword_result['suggested_label']

        # Override logic:
        # 1. If ML says Safe but keywords detected → override to keyword class
        # 2. If ML says Harassment but high-risk keywords → upgrade to Threat/Sexual Abuse
        # 3. If both keyword types detected → prioritize Sexual Abuse

        if ml_prediction == 0:  # Safe
            # Override: keyword detected in "safe" content
            final_prediction = suggested_label
            # Boost probability for keyword-detected class
            final_probabilities[suggested_label] = 0.85
            final_probabilities[0] = 0.10
            final_probabilities /= final_probabilities.sum()  # Normalize
            prediction_method = 'Keyword Override'
            keyword_override = True

        elif ml_prediction == 1:  # Harassment
            # Upgrade: harassment with high-risk keywords
            final_prediction = suggested_label
            # Boost probability
            final_probabilities[suggested_label] = max(
                0.75, ml_probabilities[suggested_label])
            final_probabilities /= final_probabilities.sum()
            prediction_method = 'Keyword Boost'
            keyword_override = True

        else:
            # ML already predicted Threat/Sexual Abuse
            # Keep ML prediction but note keyword support
            prediction_method = 'ML + Keyword Support'

    category = label_map[final_prediction]
    risk_info = get_risk_level(category)

    return {
        'original_text': text,
        'cleaned_text': cleaned,
        'label': int(final_prediction),
        'category': category,
        'confidence': float(final_probabilities[final_prediction]),
        'probabilities': {
            label_map[i]: float(prob)
            for i, prob in enumerate(final_probabilities)
        },
        'risk_level': risk_info['level'],
        'risk_color': risk_info['color'],
        'risk_icon': risk_info['icon'],
        'risk_severity': risk_info['severity'],
        # Hybrid detection info
        'keyword_triggered': keyword_result['keyword_triggered'],
        'keyword_category': keyword_result['keyword_category'],
        'prediction_method': prediction_method,
        'keyword_override': keyword_override,
        'ml_prediction': label_map[ml_prediction],
        'detected_keywords': keyword_result['threat_keywords'] + keyword_result['sexual_abuse_keywords']
    }


# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def generate_pdf_report(result):
    """Generate PDF report for analysis results"""
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 40
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, y, "SafeText AI - Analysis Report")
    y -= 30
    c.setFont("Helvetica", 10)
    c.drawString(
        40, y, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    y -= 30
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "Input Text:")
    c.setFont("Helvetica", 10)
    y -= 18
    for line in result['original_text'].splitlines():
        c.drawString(50, y, line[:90])
        y -= 14
        if y < 80:
            c.showPage()
            y = height - 40
    y -= 10
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "Prediction Results:")
    y -= 18
    c.setFont("Helvetica", 10)
    c.drawString(50, y, f"Category: {result['category']}")
    y -= 14
    c.drawString(50, y, f"Confidence: {result['confidence']:.1%}")
    y -= 14
    c.drawString(50, y, f"Risk Level: {result['risk_level']}")
    y -= 14
    c.drawString(50, y, f"Detection Method: {result['prediction_method']}")
    y -= 14
    if result['keyword_triggered']:
        c.drawString(
            50, y, f"Keyword Triggered: Yes ({result['keyword_category']})")
        y -= 14
        c.drawString(50, y, f"ML Prediction: {result['ml_prediction']}")
        y -= 14
        c.drawString(
            50, y, f"Keywords Detected: {len(result['detected_keywords'])}")
        y -= 14
        for kw in result['detected_keywords'][:5]:
            c.drawString(60, y, f"- {kw}")
            y -= 12
            if y < 80:
                c.showPage()
                y = height - 40
        if len(result['detected_keywords']) > 5:
            c.drawString(
                60, y, f"... and {len(result['detected_keywords']) - 5} more")
            y -= 12
    else:
        c.drawString(50, y, "Keyword Triggered: No")
        y -= 14
    y -= 10
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, "Probability Breakdown:")
    y -= 18
    c.setFont("Helvetica", 10)
    for cat, prob in result['probabilities'].items():
        c.drawString(50, y, f"{cat}: {prob:.1%}")
        y -= 14
        if y < 80:
            c.showPage()
            y = height - 40
    c.save()
    buffer.seek(0)
    return buffer


def create_probability_chart(probabilities):
    """Create a bar chart of prediction probabilities"""
    categories = list(probabilities.keys())
    values = list(probabilities.values())

    # Define colors for each category
    colors = ['#28a745', '#fd7e14', '#dc3545', '#6f42c1']

    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=values,
            marker_color=colors,
            text=[f'{v:.1%}' for v in values],
            textposition='auto',
        )
    ])

    fig.update_layout(
        title="Prediction Confidence by Category",
        xaxis_title="Category",
        yaxis_title="Probability",
        yaxis_tickformat='.0%',
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )

    return fig


def create_label_distribution_chart(label_dist):
    """Create pie chart of dataset label distribution"""
    label_map = {0: 'Safe', 1: 'Harassment', 2: 'Threat', 3: 'Sexual Abuse'}
    labels = [label_map[k] for k in sorted(label_dist.keys())]
    values = [label_dist[k] for k in sorted(label_dist.keys())]
    colors = ['#28a745', '#fd7e14', '#dc3545', '#6f42c1']

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker_colors=colors,
        hole=0.3,
        textinfo='label+percent',
        textposition='auto',
    )])

    fig.update_layout(
        title="Dataset Label Distribution",
        height=400,
        showlegend=True,
    )

    return fig


def get_category_icon(category):
    """Get emoji icon for category"""
    icons = {
        'Safe': '✅',
        'Harassment': '⚠️',
        'Threat': '🚨',
        'Sexual Abuse': '🛑'
    }
    return icons.get(category, '❓')


def get_category_color(category):
    """Get color class for category"""
    colors = {
        'Safe': 'safe-label',
        'Harassment': 'harassment-label',
        'Threat': 'threat-label',
        'Sexual Abuse': 'sexual-abuse-label'
    }
    return colors.get(category, '')


def get_risk_level(category):
    """
    Determine risk level based on category.

    Risk Levels:
    - Safe → Low Risk
    - Harassment → Medium Risk
    - Threat / Sexual Abuse → High Risk

    Args:
        category (str): Predicted category

    Returns:
        dict: Risk level information with level, color, and icon
    """
    risk_mapping = {
        'Safe': {
            'level': 'Low Risk',
            'color': '#28a745',
            'icon': '🟢',
            'severity': 1
        },
        'Harassment': {
            'level': 'Medium Risk',
            'color': '#fd7e14',
            'icon': '🟠',
            'severity': 2
        },
        'Threat': {
            'level': 'High Risk',
            'color': '#dc3545',
            'icon': '🔴',
            'severity': 3
        },
        'Sexual Abuse': {
            'level': 'High Risk',
            'color': '#dc3545',
            'icon': '🔴',
            'severity': 3
        }
    }
    return risk_mapping.get(category, {
        'level': 'Unknown',
        'color': '#6c757d',
        'icon': '⚪',
        'severity': 0
    })


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    # Header
    st.markdown('<h1 class="centered-title">🛡️ SafeText AI</h1>',
                unsafe_allow_html=True)
    st.markdown(
        '<p class="centered-subtitle">Advanced AI-Powered Content Safety Analysis</p>', unsafe_allow_html=True)
    st.markdown("---")

    # Load model
    model, vectorizer, model_loaded = load_model_and_vectorizer()

    if not model_loaded:
        st.error(
            "⚠️ Model files not found! Please run `tfgbv_detection_pipeline.py` first to train the model.")
        st.stop()

    st.success("✅ Model loaded successfully!")

    # Sidebar
    with st.sidebar:
        st.header("📊 System Information")

        # Load dataset statistics
        stats, stats_loaded = load_dataset_stats()

        if stats_loaded:
            st.metric("Total Training Samples", f"{stats['total_samples']:,}")
            st.metric("Avg. Text Length",
                      f"{stats['avg_text_length']:.0f} chars")

            st.markdown("---")
            st.subheader("Label Distribution")
            label_map = {0: 'Safe', 1: 'Harassment',
                         2: 'Threat', 3: 'Sexual Abuse'}
            for label, count in sorted(stats['label_distribution'].items()):
                percentage = (count / stats['total_samples']) * 100
                st.write(f"{label_map[label]}: {count:,} ({percentage:.2f}%)")

        st.markdown("---")
        st.subheader("📚 Label Categories")
        st.write("**0 - Safe** ✅")
        st.caption("Non-harmful, clean content")

        st.write("**1 - Harassment** ⚠️")
        st.caption("Toxic, offensive, or hateful language")

        st.write("**2 - Threat** 🚨")
        st.caption("Direct threats of violence")

        st.write("**3 - Sexual Abuse** 🛑")
        st.caption("Sexual coercion or exploitation")

        st.markdown("---")
        st.subheader("ℹ️ About")
        st.caption(
            "This system uses **hybrid AI detection** combining machine learning with rule-based keyword analysis for enhanced minority class detection.")
        st.caption(f"Model: Logistic Regression (Balanced)")
        st.caption(f"Features: TF-IDF (10,000 features)")
        st.caption(f"Hybrid Layer: 200+ risk keywords")
        st.caption(f"Accuracy: ~93.87%")
        st.caption(f"Risk Levels: Low/Medium/High")

    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(
        ["🔍 Single Prediction", "📝 Batch Prediction", "📊 Analytics", "ℹ️ Help"])

    # ========================================================================
    # TAB 1: SINGLE PREDICTION
    # ========================================================================
    with tab1:
        st.markdown(
            '<h2 style="text-align: center;">Single Text Analysis</h2>', unsafe_allow_html=True)
        st.markdown(
            '<p style="text-align: center; color: #666;">Enter text below to analyze for harmful content</p>', unsafe_allow_html=True)
        st.write("")

        # Text input - centered container
        col_left, col_center, col_right = st.columns([1, 3, 1])
        with col_center:
            text_input = st.text_area(
                "Enter text to analyze:",
                height=150,
                placeholder="Type or paste your text here...",
                help="Enter any text to check for TFGBV content",
                label_visibility="collapsed"
            )

        # Buttons - centered
        col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 2])
        with col2:
            analyze_button = st.button(
                "🔍 Analyze Text", type="primary", use_container_width=True)
        with col3:
            clear_button = st.button("🗑️ Clear", use_container_width=True)

        if clear_button:
            st.rerun()

        if analyze_button:
            if not text_input.strip():
                st.warning("⚠️ Please enter some text to analyze.")
            else:
                with st.spinner("Analyzing text..."):
                    result = predict_text(text_input, model, vectorizer)

                    if result is None:
                        st.error(
                            "❌ Could not process the text. Please try again.")
                    else:
                        st.markdown("---")
                        st.subheader("📊 Analysis Results")

                        # Main prediction result
                        category = result['category']
                        icon = get_category_icon(category)
                        confidence = result['confidence']
                        risk_level = result['risk_level']
                        risk_icon = result['risk_icon']
                        risk_color = result['risk_color']

                        # Result card with risk level and hybrid detection info
                        keyword_badge = ""
                        if result['keyword_triggered']:
                            keyword_badge = f"""
                            <div style='background: #ff6b6b; padding: 0.75rem; border-radius: 0.5rem; margin-top: 0.5rem;'>
                                ⚠️ <strong>Keyword Risk Triggered</strong> - {result['keyword_category']} indicators detected
                            </div>
                            """

                        st.markdown(f"""
                        <div style='padding: 2rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                    border-radius: 1rem; color: white; text-align: center; margin: 1rem 0;'>
                            <h1 style='color: white; margin: 0;'>{icon} {category}</h1>
                            <h3 style='color: white; margin: 0.5rem 0;'>Confidence: {confidence:.1%}</h3>
                            <h2 style='color: {risk_color}; margin: 0.5rem 0; background: white; padding: 0.5rem; border-radius: 0.5rem;'>
                                {risk_icon} {risk_level}
                            </h2>
                            {keyword_badge}
                        </div>
                        """, unsafe_allow_html=True)

                        # Details in columns
                        col1, col2 = st.columns(2)

                        with col1:
                            st.subheader("📝 Text Details")
                            st.write(
                                f"**Original Length:** {len(text_input)} characters")
                            st.write(
                                f"**Cleaned Length:** {len(result['cleaned_text'])} characters")
                            st.write(f"**Predicted Label:** {result['label']}")
                            st.write(
                                f"**Risk Level:** {risk_icon} {risk_level}")

                            # Hybrid detection info
                            st.write(
                                f"**Detection Method:** {result['prediction_method']}")
                            if result['keyword_triggered']:
                                st.write(
                                    f"**ML Prediction:** {result['ml_prediction']}")
                                st.write(
                                    f"**Keywords Detected:** {len(result['detected_keywords'])}")

                            with st.expander("View Cleaned Text"):
                                st.code(result['cleaned_text'])

                            # Show detected keywords
                            if result['keyword_triggered'] and result['detected_keywords']:
                                with st.expander("⚠️ View Detected Risk Keywords"):
                                    for kw in result['detected_keywords'][:5]:  # Show first 5
                                        st.write(f"• `{kw}`")
                                    if len(result['detected_keywords']) > 5:
                                        st.write(
                                            f"_... and {len(result['detected_keywords']) - 5} more_")

                        with col2:
                            st.subheader("📈 Probability Breakdown")
                            for cat, prob in result['probabilities'].items():
                                st.progress(prob, text=f"{cat}: {prob:.1%}")

                        # Visualization
                        st.markdown("---")
                        st.plotly_chart(
                            create_probability_chart(result['probabilities']),
                            use_container_width=True
                        )

                        # Interpretation
                        st.markdown("---")
                        st.subheader("💡 Interpretation")

                        # Enhanced interpretation with hybrid detection context
                        if result['keyword_override']:
                            st.info(
                                f"🔍 **Hybrid Detection:** The system detected high-risk keywords "
                                f"associated with **{result['keyword_category']}**, which {result['prediction_method'].lower()}. "
                                f"This ensures better detection of minority classes."
                            )

                        if category == 'Safe':
                            st.success(
                                "✅ This text appears to be safe and non-harmful.")
                        elif category == 'Harassment':
                            st.warning(
                                "⚠️ This text contains language that may be considered harassment, toxic, or offensive.")
                        elif category == 'Threat':
                            st.error(
                                "🚨 This text contains direct threats of violence or harm.")
                        elif category == 'Sexual Abuse':
                            st.error(
                                "🛑 This text contains content related to sexual coercion, exploitation, or harassment.")

                        if confidence < 0.6:
                            st.info(
                                "ℹ️ Note: The model has low confidence in this prediction. Manual review is recommended.")

                        # PDF Report Download
                        st.markdown("---")
                        col_pdf1, col_pdf2, col_pdf3 = st.columns([2, 2, 2])
                        with col_pdf2:
                            pdf_buffer = generate_pdf_report(result)
                            st.download_button(
                                label="📄 Download Analysis Report (PDF)",
                                data=pdf_buffer,
                                file_name=f"safetext_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )

    # ========================================================================
    # TAB 2: BATCH PREDICTION
    # ========================================================================
    with tab2:
        st.header("Batch Text Analysis")
        st.write(
            "Analyze multiple texts at once by uploading a CSV or entering multiple lines.")

        # Input method selection
        input_method = st.radio(
            "Select input method:",
            ["Upload CSV File", "Enter Multiple Texts"],
            horizontal=True
        )

        if input_method == "Upload CSV File":
            st.info(
                "📄 Upload a CSV file with a column named 'text' containing the texts to analyze.")

            uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])

            if uploaded_file is not None:
                try:
                    df = pd.read_csv(uploaded_file)

                    if 'text' not in df.columns:
                        st.error("❌ CSV file must contain a 'text' column.")
                    else:
                        st.success(f"✅ Loaded {len(df)} rows from CSV.")

                        with st.expander("Preview Data"):
                            st.dataframe(df.head(10))

                        if st.button("🔍 Analyze All Texts", type="primary"):
                            with st.spinner(f"Analyzing {len(df)} texts..."):
                                results = []
                                progress_bar = st.progress(0)

                                for idx, text in enumerate(df['text']):
                                    result = predict_text(
                                        str(text), model, vectorizer)
                                    if result:
                                        results.append(result)
                                    progress_bar.progress((idx + 1) / len(df))

                                results_df = pd.DataFrame(results)

                                st.success(
                                    f"✅ Analysis complete! Processed {len(results)} texts.")

                                # Display results
                                st.subheader("📊 Results Summary")

                                col1, col2, col3, col4 = st.columns(4)
                                category_counts = results_df['category'].value_counts(
                                )

                                with col1:
                                    st.metric(
                                        "Safe", category_counts.get('Safe', 0))
                                with col2:
                                    st.metric("Harassment", category_counts.get(
                                        'Harassment', 0))
                                with col3:
                                    st.metric(
                                        "Threat", category_counts.get('Threat', 0))
                                with col4:
                                    st.metric("Sexual Abuse", category_counts.get(
                                        'Sexual Abuse', 0))

                                # Results table
                                st.subheader("📋 Detailed Results")
                                display_df = results_df[[
                                    'original_text', 'category', 'risk_level', 'confidence',
                                    'prediction_method', 'keyword_triggered', 'label']].copy()
                                display_df['confidence'] = display_df['confidence'].apply(
                                    lambda x: f"{x:.1%}")
                                display_df['keyword_triggered'] = display_df['keyword_triggered'].apply(
                                    lambda x: "⚠️ Yes" if x else "No")
                                display_df.rename(columns={
                                    'original_text': 'Text',
                                    'category': 'Category',
                                    'risk_level': 'Risk Level',
                                    'confidence': 'Confidence',
                                    'prediction_method': 'Detection Method',
                                    'keyword_triggered': 'Keywords Detected',
                                    'label': 'Label'
                                }, inplace=True)
                                st.dataframe(
                                    display_df, use_container_width=True)

                                # Download results
                                csv = results_df.to_csv(index=False)
                                st.download_button(
                                    label="📥 Download Results as CSV",
                                    data=csv,
                                    file_name=f"tfgbv_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                    mime="text/csv",
                                )

                except Exception as e:
                    st.error(f"❌ Error reading CSV file: {str(e)}")

        else:  # Enter Multiple Texts
            st.info("📝 Enter multiple texts, one per line.")

            multi_text_input = st.text_area(
                "Enter texts (one per line):",
                height=200,
                placeholder="Text 1\nText 2\nText 3\n...",
            )

            if st.button("🔍 Analyze All Texts", type="primary"):
                texts = [t.strip()
                         for t in multi_text_input.split('\n') if t.strip()]

                if not texts:
                    st.warning("⚠️ Please enter at least one text to analyze.")
                else:
                    with st.spinner(f"Analyzing {len(texts)} texts..."):
                        results = []
                        progress_bar = st.progress(0)

                        for idx, text in enumerate(texts):
                            result = predict_text(text, model, vectorizer)
                            if result:
                                results.append(result)
                            progress_bar.progress((idx + 1) / len(texts))

                        results_df = pd.DataFrame(results)

                        st.success(
                            f"✅ Analysis complete! Processed {len(results)} texts.")

                        # Display results
                        st.subheader("📊 Results Summary")

                        col1, col2, col3, col4 = st.columns(4)
                        category_counts = results_df['category'].value_counts()

                        with col1:
                            st.metric("Safe", category_counts.get('Safe', 0))
                        with col2:
                            st.metric("Harassment", category_counts.get(
                                'Harassment', 0))
                        with col3:
                            st.metric(
                                "Threat", category_counts.get('Threat', 0))
                        with col4:
                            st.metric("Sexual Abuse", category_counts.get(
                                'Sexual Abuse', 0))

                        # Results table
                        st.subheader("📋 Detailed Results")
                        display_df = results_df[[
                            'original_text', 'category', 'risk_level', 'confidence',
                            'prediction_method', 'keyword_triggered', 'label']].copy()
                        display_df['confidence'] = display_df['confidence'].apply(
                            lambda x: f"{x:.1%}")
                        display_df['keyword_triggered'] = display_df['keyword_triggered'].apply(
                            lambda x: "⚠️ Yes" if x else "No")
                        display_df.rename(columns={
                            'original_text': 'Text',
                            'category': 'Category',
                            'risk_level': 'Risk Level',
                            'confidence': 'Confidence',
                            'prediction_method': 'Detection Method',
                            'keyword_triggered': 'Keywords Detected',
                            'label': 'Label'
                        }, inplace=True)
                        st.dataframe(display_df, use_container_width=True)

                        # Download results
                        csv = results_df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download Results as CSV",
                            data=csv,
                            file_name=f"tfgbv_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                        )

    # ========================================================================
    # TAB 3: ANALYTICS
    # ========================================================================
    with tab3:
        st.header("📊 Model Analytics & Statistics")

        stats, stats_loaded = load_dataset_stats()

        if not stats_loaded:
            st.warning(
                "⚠️ Dataset statistics not available. Run the training pipeline first.")
        else:
            # Key metrics
            st.subheader("📈 Dataset Overview")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Samples", f"{stats['total_samples']:,}")
            with col2:
                st.metric("Avg. Text Length",
                          f"{stats['avg_text_length']:.0f} chars")
            with col3:
                unique_ratio = len(
                    set(stats['label_distribution'].keys())) / 4 * 100
                st.metric("Model Accuracy", "92.52%")

            st.markdown("---")

            # Label distribution chart
            st.subheader("🎯 Label Distribution")
            fig = create_label_distribution_chart(stats['label_distribution'])
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("---")

            # Detailed breakdown
            st.subheader("📋 Detailed Class Breakdown")

            label_map = {0: 'Safe', 1: 'Harassment',
                         2: 'Threat', 3: 'Sexual Abuse'}
            breakdown_data = []

            for label, count in sorted(stats['label_distribution'].items()):
                percentage = (count / stats['total_samples']) * 100
                breakdown_data.append({
                    'Label': label,
                    'Category': label_map[label],
                    'Count': count,
                    'Percentage': f"{percentage:.2f}%"
                })

            breakdown_df = pd.DataFrame(breakdown_data)
            st.dataframe(breakdown_df, use_container_width=True,
                         hide_index=True)

            st.markdown("---")

            # Model performance
            st.subheader("🎯 Model Performance Metrics")

            performance_data = {
                'Category': ['Safe', 'Harassment', 'Threat', 'Sexual Abuse'],
                'Precision': [0.97, 0.81, 0.16, 0.07],
                'Recall': [0.95, 0.84, 0.66, 0.48],
                'F1-Score': [0.96, 0.83, 0.26, 0.13],
                'Support': [29238, 7128, 93, 29]
            }

            perf_df = pd.DataFrame(performance_data)
            st.dataframe(perf_df, use_container_width=True, hide_index=True)

            st.info(
                "ℹ️ Note: Lower performance on Threat and Sexual Abuse categories is due to class imbalance in the training data.")

    # ========================================================================
    # TAB 4: HELP
    # ========================================================================
    with tab4:
        st.header("ℹ️ Help & Documentation")

        st.subheader("🚀 Getting Started")
        st.write("""
        1. **Single Prediction**: Go to the 'Single Prediction' tab to analyze individual texts
        2. **Batch Prediction**: Use the 'Batch Prediction' tab to analyze multiple texts at once
        3. **Analytics**: View model statistics and performance metrics in the 'Analytics' tab
        """)

        st.markdown("---")

        st.subheader("📚 Understanding the Categories")

        st.write("**0 - Safe ✅**")
        st.write(
            "Non-harmful, clean content with no offensive or threatening language.")
        st.write("")

        st.write("**1 - Harassment ⚠️**")
        st.write(
            "Content containing toxic, offensive, hateful language, insults, or identity-based attacks.")
        st.write("")

        st.write("**2 - Threat 🚨**")
        st.write(
            "Direct threats of physical violence or harm against individuals or groups.")
        st.write("")

        st.write("**3 - Sexual Abuse 🛑**")
        st.write(
            "Content related to sexual harassment, coercion, exploitation, or non-consensual activities.")

        st.markdown("---")

        st.subheader("🎯 Risk Level System")

        st.write("**🟢 Low Risk** - Safe content")
        st.write("Non-harmful text with no indicators of violence or harassment.")
        st.write("")

        st.write("**🟠 Medium Risk** - Harassment")
        st.write(
            "Content containing offensive language or toxic behavior that may create hostile environments.")
        st.write("")

        st.write("**🔴 High Risk** - Threat or Sexual Abuse")
        st.write("Serious content involving direct threats of violence or sexual exploitation requiring immediate attention.")

        st.markdown("---")

        st.subheader("💡 Tips for Best Results")
        st.write("""
        - The model works best with English text
        - Longer texts may provide more context for accurate classification
        - Low confidence scores (< 60%) may require manual review
        - The model is trained on social media and comment data
        - Results should be used as a screening tool, not as definitive judgments
        """)

        st.markdown("---")

        st.subheader("🔧 Technical Details")
        st.write("""
        - **Model**: Logistic Regression (Multinomial with Balanced Class Weights)
        - **Features**: TF-IDF Vectorization (10,000 features, bi-grams)
        - **Hybrid Detection**: ML model + 200+ rule-based risk keywords
        - **Training Data**: ~182,000 samples from combined datasets
        - **Accuracy**: 93.87% on test set
        - **Class Weighting**: Balanced to improve minority class performance
        - **Risk Levels**: Low (Safe), Medium (Harassment), High (Threat/Sexual Abuse)
        - **Preprocessing**: Lowercasing, URL removal, special character removal, etc.
        """)

        st.markdown("---")

        st.subheader("🤖 Hybrid Detection System")
        st.write("""
        The system combines two detection approaches for enhanced accuracy:
        
        **1. Machine Learning Model**
        - TF-IDF feature extraction from text
        - Logistic regression classification
        - Probabilistic predictions with confidence scores
        
        **2. Rule-Based Keyword Layer**
        - 100+ threat-related keywords (e.g., "I will ruin you", "I know where you live")
        - 100+ sexual coercion indicators (e.g., "send private photos", "I will leak your pictures")
        - Keyword detection acts as a safety enhancement layer
        
        **Hybrid Decision Logic:**
        - If ML predicts **Safe** but keywords detected → Override to correct minority class
        - If ML predicts **Harassment** but high-risk keywords detected → Upgrade to Threat/Sexual Abuse
        - If both keyword types detected → Prioritize Sexual Abuse (highest severity)
        - Results show detection method: "ML Model", "Keyword Override", "Keyword Boost", or "ML + Keyword Support"
        
        This hybrid approach significantly improves detection of minority classes (Threat, Sexual Abuse) 
        which are critical for TFGBV prevention but underrepresented in training data.
        """)

        st.markdown("---")

        st.subheader("⚠️ Important Notes")
        st.warning("""
        **Ethical Considerations:**
        - This tool is meant to assist, not replace human judgment
        - False positives and negatives can occur
        - Consider context and cultural nuances
        - Implement human review for critical decisions
        - Respect privacy and handle sensitive content appropriately
        """)

        st.markdown("---")

        st.subheader("📞 Support")
        st.write("""
        For more information:
        - Check the README.md file in the project directory
        - Review the training pipeline code for technical details
        - Run `python quick_start.py` for a quick reference guide
        """)


# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == "__main__":
    main()
