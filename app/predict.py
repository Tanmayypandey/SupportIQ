
import joblib
import re
from pathlib import Path


# ================================================
# 1. PROJECT CONFIGURATION
# ================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "logistic_regression.pkl"
VECTORIZER_PATH = BASE_DIR / "models" / "tfidf_vectorizer.pkl"


# ================================================
# 2. LOAD TRAINED MODEL AND VECTORIZER
# ================================================

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Trained model not found: {MODEL_PATH}"
    )

if not VECTORIZER_PATH.exists():
    raise FileNotFoundError(
        f"TF-IDF vectorizer not found: {VECTORIZER_PATH}"
    )

try:
    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)

except Exception as e:
    raise RuntimeError(
        f"Unable to load SupportIQ ML models: {e}"
    ) from e


# ================================================
# 3. TEXT CLEANING AND VALIDATION
# ================================================

def clean_text(text):

    if not isinstance(text, str):
        raise TypeError(
            "Complaint must be a text string."
        )

    if not text.strip():
        raise ValueError(
            "Complaint cannot be empty."
        )

    text = text.lower()

    text = re.sub(r"http\S+|www\S+", "", text)
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        raise ValueError(
            "Complaint contains no valid text after cleaning."
        )

    return text


# ================================================
# 4. COMPLAINT PREDICTION
# ================================================

def predict_complaint(complaint):

    cleaned_complaint = clean_text(complaint)

    transformed_text = vectorizer.transform(
        [cleaned_complaint]
    )

    if transformed_text.nnz == 0:
        raise ValueError(
            "Complaint does not contain recognizable words for prediction."
        )

    prediction = model.predict(
        transformed_text
    )[0]

    probabilities = model.predict_proba(
        transformed_text
    )[0]

    if len(probabilities) == 0:
        raise ValueError(
            "Model could not generate prediction probabilities."
        )

    confidence = max(probabilities) * 100

    if not 0 <= confidence <= 100:
        raise ValueError(
            "Model generated an invalid confidence score."
        )

    return {
        "predicted_category": prediction,
        "confidence": round(confidence, 2)
    }


# ================================================
# 5. CONFIDENCE INTERPRETATION
# ================================================

def interpret_confidence(confidence):

    if confidence >= 80:
        return "High Confidence"

    elif confidence >= 60:
        return "Medium Confidence"

    else:
        return "Low Confidence"


# ================================================
# 6. CONFIDENCE EXPLANATION
# ================================================

def get_confidence_explanation(confidence_level):

    explanations = {

        "High Confidence": (
            "The model has a relatively strong preference "
            "for this complaint category."
        ),

        "Medium Confidence": (
            "The model shows a moderate preference. "
            "The prediction may need additional attention."
        ),

        "Low Confidence": (
            "The model is less certain about this category. "
            "Human review is recommended."
        )
    }

    return explanations.get(
        confidence_level,
        "Confidence information is unavailable."
    )


# ================================================
# 7. URGENCY DETECTION
# ================================================

def detect_urgency(text):

    high_urgency_keywords = [
        "fraud",
        "unauthorized",
        "scam",
        "identity theft",
        "threatening",
        "harassment",
        "stolen",
        "money stolen",
        "account hacked"
    ]

    medium_urgency_keywords = [
        "incorrect charge",
        "extra fees",
        "payment issue",
        "wrong balance",
        "not received",
        "repeated calls",
        "account blocked"
    ]

    text = text.lower()

    if any(
        keyword in text
        for keyword in high_urgency_keywords
    ):
        return "High"

    elif any(
        keyword in text
        for keyword in medium_urgency_keywords
    ):
        return "Medium"

    else:
        return "Low"


# ================================================
# 8. ESCALATION DECISION
# ================================================

def escalation_decision(urgency, confidence):

    if urgency == "High":
        return "Immediate Escalation"

    elif confidence < 60:
        return "Human Review"

    elif urgency == "Medium":
        return "Priority Review"

    else:
        return "Normal Processing"


# ================================================
# 9. HUMAN REVIEW PRIORITY
# ================================================

def get_review_priority(urgency, confidence):

    if urgency == "High":
        return "Critical"

    elif confidence < 60:
        return "High"

    elif urgency == "Medium" or confidence < 80:
        return "Medium"

    else:
        return "Low"


# ================================================
# 10. HUMAN REVIEW REASON
# ================================================

def get_review_reason(urgency, confidence):

    reasons = []

    if urgency == "High":
        reasons.append(
            "High urgency detected. "
            "Immediate human attention is required."
        )

    if confidence < 60:
        reasons.append(
            "Low prediction confidence. "
            "Category verification is recommended."
        )

    elif confidence < 80:
        reasons.append(
            "Moderate prediction confidence. "
            "Additional verification may be helpful."
        )

    if urgency == "Medium":
        reasons.append(
            "Medium urgency detected. "
            "Priority attention is recommended."
        )

    if not reasons:
        reasons.append(
            "No major review concerns detected. "
            "Routine processing is recommended."
        )

    return " ".join(reasons)


# ================================================
# 11. COMPLETE COMPLAINT ANALYSIS
# ================================================

def analyze_complaint(complaint):

    try:

        # ML Prediction
        prediction_result = predict_complaint(
            complaint
        )

        # Confidence Analysis
        confidence = prediction_result["confidence"]

        confidence_level = interpret_confidence(
            confidence
        )

        confidence_explanation = get_confidence_explanation(
            confidence_level
        )

        # Urgency Analysis
        urgency = detect_urgency(
            complaint
        )

        # Escalation Decision
        escalation = escalation_decision(
            urgency,
            confidence
        )

        # Human Review Priority
        review_priority = get_review_priority(
            urgency,
            confidence
        )

        # Human Review Reason
        review_reason = get_review_reason(
            urgency,
            confidence
        )

        # Final Result
        return {

            "Complaint": complaint,

            "Predicted Category": (
                prediction_result["predicted_category"]
            ),

            "Confidence": confidence,

            "Confidence Level": confidence_level,

            "Confidence Explanation": confidence_explanation,

            "Urgency": urgency,

            "Escalation Decision": escalation,

            "Review Priority": review_priority,

            "Review Reason": review_reason
        }

    except (TypeError, ValueError):
        raise

    except Exception as e:
        raise RuntimeError(
            f"Unable to analyze complaint: {e}"
        ) from e
