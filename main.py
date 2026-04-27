import pandas as pd
import pickle
import re

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import classification_report

# -------------------------------
# 1. Load Dataset
# -------------------------------
print("Loading dataset...")

data = pd.read_csv("dataset.csv")
data = data[['text', 'fraudulent']].dropna()

# -------------------------------
# 2. Train-Test Split
# -------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    data['text'],
    data['fraudulent'],
    test_size=0.2,
    random_state=42,
    stratify=data['fraudulent']
)

# -------------------------------
# 3. Advanced ML Pipeline
# -------------------------------
model = Pipeline([
    ('tfidf', TfidfVectorizer(
        stop_words='english',
        max_features=30000,
        ngram_range=(1,3)
    )),
    ('clf', CalibratedClassifierCV(
        LinearSVC(),
        method='sigmoid'
    ))
])

# -------------------------------
# 4. Train Model
# -------------------------------
print("Training model...")
model.fit(X_train, y_train)

# -------------------------------
# 5. Evaluate Model
# -------------------------------
y_pred = model.predict(X_test)

print("\nModel Evaluation:")
print(classification_report(y_test, y_pred, zero_division=0))

# -------------------------------
# 6. Save Model
# -------------------------------
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("\nModel saved successfully!")

# -------------------------------
# 7. Improved Suspicious Score
# -------------------------------
def rule_based_check(text):
    text = text.lower()
    score = 0

    # 🔴 Strong indicators
    if re.search(r'\b(pay|payment|registration|fee)\b', text):
        score += 3

    if re.search(r'(₹?\d{4,})', text):
        score += 2.5

    if re.search(r'(earn|income|profit)', text):
        score += 1.5

    # 🟠 Medium
    if "no experience" in text:
        score += 2

    if "whatsapp" in text:
        score += 2

    # 🟡 Weak
    if "work from home" in text:
        score += 1.5

    if "limited seats" in text or "apply now" in text:
        score += 1

    if "instant joining" in text:
        score += 1

    return min(round(score, 1), 10)

# -------------------------------
# 8. Reason Generator
# -------------------------------
def get_reasons(text):
    reasons = []
    text = text.lower()

    if "no experience" in text:
        reasons.append("No experience required (suspicious)")

    if re.search(r'\b(pay|registration|fee)\b', text):
        reasons.append("Asking for payment")

    if re.search(r'(₹?\d{4,})', text):
        reasons.append("Unrealistic salary or amount")

    if "whatsapp" in text:
        reasons.append("Unverified contact method")

    if "work from home" in text:
        reasons.append("Common scam pattern")

    return reasons

# -------------------------------
# 9. Prediction Function
# -------------------------------
def predict_job(text):
    with open("model.pkl", "rb") as f:
        loaded_model = pickle.load(f)

    prob = loaded_model.predict_proba([text])[0]
    ml_fake = prob[1]

    score = rule_based_check(text)

    rule_component = score / 10

    # 🔥 Smart fusion
    final_fake = (0.65 * ml_fake) + (0.35 * rule_component)

    # Smooth extremes
    if final_fake > 0.9:
        final_fake = 0.9 + (final_fake - 0.9) * 0.5

    final_fake = min(final_fake, 0.97)
    final_real = 1 - final_fake

    # Better threshold
    pred = 1 if final_fake > 0.55 else 0

    return pred, final_fake, final_real, score

# -------------------------------
# 10. User Interface
# -------------------------------
print("\n=== Fake Job Detector (Advanced) ===")

while True:
    user_input = input("\nEnter job description (or type 'exit'): ")

    if user_input.lower() == "exit":
        break

    pred, fake_prob, real_prob, score = predict_job(user_input)
    reasons = get_reasons(user_input)

    print("\n" + "="*50)
    print("📊 JOB ANALYSIS RESULT")
    print("="*50)

    # Risk Level
    if pred == 1:
        if fake_prob > 0.85 or score >= 7:
            risk = "🔴 HIGH RISK (Likely Scam)"
        else:
            risk = "🟠 MEDIUM RISK"
    else:
        risk = "🟢 LOW RISK (Likely Genuine)"

    print(f"\nResult: {risk}")

    print("\n📈 Confidence Scores:")
    print(f"Fake Probability   : {fake_prob*100:.2f}%")
    print(f"Genuine Probability: {real_prob*100:.2f}%")

    print(f"\n🚨 Suspicious Score: {score}/10")

    if reasons:
        print("\n⚠️ Reasons Detected:")
        for r in reasons:
            print(f"- {r}")
    else:
        print("\n✅ No major suspicious patterns detected")

    print("="*50)