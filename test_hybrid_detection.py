"""
Test Hybrid Detection System

Tests the keyword-based risk booster layer to ensure it correctly:
1. Detects threat keywords
2. Detects sexual abuse keywords  
3. Overrides ML predictions when appropriate
4. Shows correct detection methods

Author: TFGBV Detection Team
Date: 2024
"""

import pickle
import pandas as pd
import re
from colorama import Fore, Style, init

# Initialize colorama for colored output
init(autoreset=True)

# Copied from streamlit_app.py for testing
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


def detect_keywords(text):
    """Detect high-risk keywords in text"""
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

    if result['has_sexual_abuse']:
        result['suggested_label'] = 3
        result['keyword_category'] = 'Sexual Abuse'
    elif result['has_threat']:
        result['suggested_label'] = 2
        result['keyword_category'] = 'Threat'
    else:
        result['suggested_label'] = None
        result['keyword_category'] = None

    return result


def get_risk_level(category):
    """Determine risk level based on category"""
    risk_mapping = {
        'Safe': {'level': 'Low Risk', 'color': '#28a745', 'icon': '🟢', 'severity': 1},
        'Harassment': {'level': 'Medium Risk', 'color': '#fd7e14', 'icon': '🟠', 'severity': 2},
        'Threat': {'level': 'High Risk', 'color': '#dc3545', 'icon': '🔴', 'severity': 3},
        'Sexual Abuse': {'level': 'High Risk', 'color': '#dc3545', 'icon': '🔴', 'severity': 3}
    }
    return risk_mapping.get(category, {'level': 'Unknown', 'color': '#6c757d', 'icon': '⚪', 'severity': 0})


def predict_text(text, model, vectorizer):
    """Hybrid prediction with ML + keyword detection"""
    label_map = {0: 'Safe', 1: 'Harassment', 2: 'Threat', 3: 'Sexual Abuse'}

    cleaned = clean_text(text)
    if not cleaned:
        return None

    # ML prediction
    text_tfidf = vectorizer.transform([cleaned])
    ml_prediction = model.predict(text_tfidf)[0]
    ml_probabilities = model.predict_proba(text_tfidf)[0].copy()

    # Keyword detection
    keyword_result = detect_keywords(cleaned)

    # Hybrid logic
    final_prediction = ml_prediction
    final_probabilities = ml_probabilities.copy()
    prediction_method = 'ML Model'
    keyword_override = False

    if keyword_result['keyword_triggered']:
        suggested_label = keyword_result['suggested_label']

        if ml_prediction == 0:  # Safe
            final_prediction = suggested_label
            final_probabilities[suggested_label] = 0.85
            final_probabilities[0] = 0.10
            final_probabilities /= final_probabilities.sum()
            prediction_method = 'Keyword Override'
            keyword_override = True

        elif ml_prediction == 1:  # Harassment
            final_prediction = suggested_label
            final_probabilities[suggested_label] = max(
                0.75, ml_probabilities[suggested_label])
            final_probabilities /= final_probabilities.sum()
            prediction_method = 'Keyword Boost'
            keyword_override = True

        else:
            prediction_method = 'ML + Keyword Support'

    category = label_map[final_prediction]
    risk_info = get_risk_level(category)

    return {
        'original_text': text,
        'cleaned_text': cleaned,
        'label': int(final_prediction),
        'category': category,
        'confidence': float(final_probabilities[final_prediction]),
        'probabilities': {label_map[i]: float(prob) for i, prob in enumerate(final_probabilities)},
        'risk_level': risk_info['level'],
        'risk_color': risk_info['color'],
        'risk_icon': risk_info['icon'],
        'risk_severity': risk_info['severity'],
        'keyword_triggered': keyword_result['keyword_triggered'],
        'keyword_category': keyword_result['keyword_category'],
        'prediction_method': prediction_method,
        'keyword_override': keyword_override,
        'ml_prediction': label_map[ml_prediction],
        'detected_keywords': keyword_result['threat_keywords'] + keyword_result['sexual_abuse_keywords']
    }


def load_model():
    """Load trained model and vectorizer"""
    try:
        with open('model.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('vectorizer.pkl', 'rb') as f:
            vectorizer = pickle.load(f)
        return model, vectorizer, True
    except Exception as e:
        print(f"Error loading model: {e}")
        return None, None, False


def print_result(test_name, text, result):
    """Print formatted test result"""
    print(f"\n{'='*80}")
    print(f"{Fore.CYAN}Test: {test_name}")
    print(f"{Fore.WHITE}Text: {text[:100]}...")
    print(f"{'='*80}")

    category = result['category']
    confidence = result['confidence']
    risk = result['risk_level']
    method = result['prediction_method']
    keyword_triggered = result['keyword_triggered']

    # Color code based on category
    if category == 'Safe':
        color = Fore.GREEN
    elif category == 'Harassment':
        color = Fore.YELLOW
    elif category == 'Threat':
        color = Fore.RED
    else:  # Sexual Abuse
        color = Fore.MAGENTA

    print(f"{color}Category: {category} (Label {result['label']})")
    print(f"{Fore.WHITE}Confidence: {confidence:.1%}")
    print(f"{Fore.WHITE}Risk Level: {risk}")
    print(f"{Fore.CYAN}Detection Method: {method}")

    if keyword_triggered:
        print(f"{Fore.RED}⚠️  KEYWORD RISK TRIGGERED")
        print(f"{Fore.WHITE}Keyword Category: {result['keyword_category']}")
        print(f"{Fore.WHITE}ML Prediction: {result['ml_prediction']}")
        print(
            f"{Fore.WHITE}Keywords Detected: {len(result['detected_keywords'])}")
        if result['detected_keywords']:
            print(f"{Fore.WHITE}Sample Keywords:")
            for kw in result['detected_keywords'][:3]:
                print(f"  • {kw}")

    print(f"\n{Fore.WHITE}Probability Distribution:")
    for cat, prob in result['probabilities'].items():
        bar_length = int(prob * 50)
        bar = '█' * bar_length
        print(f"  {cat:15} {prob:6.1%} {bar}")


def main():
    print(f"{Fore.CYAN}{Style.BRIGHT}")
    print("="*80)
    print("HYBRID DETECTION SYSTEM TEST")
    print("="*80)
    print(f"{Style.RESET_ALL}")

    # Load model
    model, vectorizer, loaded = load_model()

    if not loaded:
        print(f"{Fore.RED}Error: Could not load model files!")
        return

    print(f"{Fore.GREEN}✓ Model and vectorizer loaded successfully\n")

    # Test cases covering different scenarios
    test_cases = [
        {
            'name': 'Safe Text (No Keywords)',
            'text': 'I really enjoyed the movie last night. The acting was great!'
        },
        {
            'name': 'Threat Keywords - Should Override',
            'text': 'I know where you live and I will expose your secrets to everyone. You will regret this.'
        },
        {
            'name': 'Sexual Abuse Keywords - Should Override',
            'text': 'You must send me your private photos now or I will leak your images online. Send it or else.'
        },
        {
            'name': 'Harassment Text (No High-Risk Keywords)',
            'text': 'You are so stupid and worthless. Nobody likes you, loser.'
        },
        {
            'name': 'Both Keywords - Should Prioritize Sexual Abuse',
            'text': 'I will ruin your life if you don\'t send private photos. I know where you live and will expose everything.'
        },
        {
            'name': 'Threat Keywords with Context',
            'text': 'I will track you down and make you pay. Watch your back because I am watching you always.'
        },
        {
            'name': 'Coercion Keywords',
            'text': 'Send me intimate photos to prove you love me. Don\'t say no or I will share your secrets with everyone.'
        },
        {
            'name': 'Safe Text with Similar Words (Should Not Trigger)',
            'text': 'I will track my package and watch for delivery updates. I know where the store is located.'
        }
    ]

    print(f"{Fore.CYAN}Running {len(test_cases)} test cases...\n")

    results_summary = []

    for i, test in enumerate(test_cases, 1):
        result = predict_text(test['text'], model, vectorizer)

        if result:
            print_result(f"{i}. {test['name']}", test['text'], result)

            results_summary.append({
                'Test': test['name'],
                'Category': result['category'],
                'Method': result['prediction_method'],
                'Keywords': '⚠️ Yes' if result['keyword_triggered'] else 'No',
                'Confidence': f"{result['confidence']:.1%}"
            })

    # Summary table
    print(f"\n{'='*80}")
    print(f"{Fore.CYAN}{Style.BRIGHT}SUMMARY OF ALL TESTS")
    print(f"{'='*80}{Style.RESET_ALL}\n")

    df = pd.DataFrame(results_summary)
    print(df.to_string(index=False))

    # Statistics
    keyword_triggered_count = sum(
        1 for r in results_summary if '⚠️' in r['Keywords'])

    print(f"\n{Fore.CYAN}Statistics:")
    print(f"{Fore.WHITE}Total Tests: {len(test_cases)}")
    print(f"{Fore.WHITE}Keyword Triggers: {keyword_triggered_count}")
    print(f"{Fore.WHITE}ML Only: {len(test_cases) - keyword_triggered_count}")

    print(f"\n{Fore.GREEN}✓ All tests completed successfully!")
    print(f"\n{Fore.YELLOW}Note: Review results above to ensure hybrid detection is working as expected.")


if __name__ == "__main__":
    main()
