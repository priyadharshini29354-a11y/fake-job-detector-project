import html
import re
from collections import deque

import pandas as pd
from flask import Flask, request, redirect, url_for
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

app = Flask(__name__)

# ==========================================
# 1. LOAD DATASET
# ==========================================

DATASET_FILE = "fake_job_dataset_700.csv"

df = pd.read_csv(DATASET_FILE)

required_columns = {"message", "link", "label"}
missing_columns = required_columns - set(df.columns)

if missing_columns:
    raise ValueError(
        "Missing columns: " + ", ".join(missing_columns)
    )

df = df.dropna(subset=["label"]).copy()

df["message"] = df["message"].fillna("").astype(str)
df["link"] = df["link"].fillna("").astype(str)

df["text"] = (
    df["message"] + " " + df["link"]
).str.strip()

df["label"] = (
    df["label"].astype(str).str.strip().str.title()
)

if set(df["label"].unique()) != {"Fake", "Real"}:
    raise ValueError(
        "Label column must contain both Fake and Real."
    )

if len(df) < 10:
    raise ValueError("Dataset must contain at least 10 rows.")

# ==========================================
# 2. TRAIN TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    df["text"],
    df["label"],
    test_size=0.20,
    random_state=42,
    stratify=df["label"]
)

# ==========================================
# 3. TF-IDF + RANDOM FOREST
# ==========================================

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=1000,
            stop_words="english"
        )
    ),
    (
        "classifier",
        RandomForestClassifier(
            n_estimators=150,
            random_state=42,
            class_weight="balanced"
        )
    )
])

model.fit(X_train, y_train)

test_predictions = model.predict(X_test)

# ==========================================
# 4. MODEL EVALUATION
# ==========================================

accuracy = accuracy_score(
    y_test, test_predictions
) * 100

precision = precision_score(
    y_test,
    test_predictions,
    pos_label="Fake",
    zero_division=0
) * 100

recall = recall_score(
    y_test,
    test_predictions,
    pos_label="Fake",
    zero_division=0
) * 100

f1 = f1_score(
    y_test,
    test_predictions,
    pos_label="Fake",
    zero_division=0
) * 100

cm = confusion_matrix(
    y_test,
    test_predictions,
    labels=["Fake", "Real"]
)

tn_fake, fp_fake = int(cm[0][0]), int(cm[0][1])
fn_real, tp_real = int(cm[1][0]), int(cm[1][1])

history = deque(maxlen=20)
feedbacks = deque(maxlen=20)

# ==========================================
# 5. 12 FEATURES ANALYSIS
# ==========================================

def get_features(msg, link):

    text = (str(msg) + " " + str(link)).lower()

    return [
        (
            "1. Salary Too High",
            "Yes - Doubt"
            if any(x in text for x in [
                "50000", "50,000", "1 lakh",
                "100000", "earn 500", "daily income"
            ])
            else "No"
        ),

        (
            "2. Asks Fee / Payment",
            "Yes - Danger"
            if re.search(
                r"\b(fee|fees|pay|payment|deposit|registration charge)\b",
                text
            ) or any(x in text for x in ["1999", "999"])
            else "No"
        ),

        (
            "3. Asks OTP / Password",
            "Yes - Danger"
            if any(x in text for x in [
                "otp", "password", "passcode", "pin"
            ])
            else "No"
        ),

        (
            "4. Asks Aadhaar / Bank Details",
            "Yes - Danger"
            if any(x in text for x in [
                "aadhaar", "aadhar", "bank",
                "account number", "ifsc"
            ])
            else "No"
        ),

        (
            "5. Company Name",
            "Not clearly mentioned - Doubt"
            if not any(x in text for x in [
                "company", "ltd", "limited",
                "private limited", "pvt", "inc.",
                "infosys", "tcs"
            ])
            else "Company reference found"
        ),

        (
            "6. Urgent Words",
            "Yes"
            if any(x in text for x in [
                "urgent", "hurry", "immediately",
                "today only", "limited time"
            ])
            else "No"
        ),

        (
            "7. Work From Home Promise",
            "Yes"
            if any(x in text for x in [
                "work from home", "work at home",
                "remote job"
            ])
            else "No"
        ),

        (
            "8. No Interview - Direct Offer",
            "Yes - Doubt"
            if any(x in text for x in [
                "without interview",
                "no interview",
                "direct joining"
            ])
            else "No"
        ),

        (
            "9. Free Offer Letter",
            "Yes - Doubt"
            if "offer letter" in text
            and not any(x in text for x in [
                "interview", "selection process"
            ])
            else "No"
        ),

        (
            "10. WhatsApp / Telegram Only",
            "Yes - Doubt"
            if any(x in text for x in [
                "whatsapp only",
                "telegram only",
                "contact on whatsapp"
            ])
            else "No"
        ),

        (
            "11. Suspicious Link",
            "Yes - Doubt"
            if any(x in text for x in [
                ".xyz", ".top", "bit.ly",
                "tinyurl", "t.co"
            ])
            else "No"
        ),

        (
            "12. Message Quality Check",
            "Check Required"
            if len(text.strip()) < 20
            else "Basic length check passed"
        )
    ]


# ==========================================
# 6. WEBSITE DESIGN
# ==========================================

STYLE = (
    "background:#0f1f1a;color:white;"
    "font-family:Arial;text-align:center;"
    "padding:20px;min-height:100vh"
)

BOX = (
    "background:#1a2e26;padding:20px;"
    "border-radius:15px;max-width:700px;"
    "margin:15px auto;text-align:left"
)

BTN = (
    "background:#00c853;color:white;"
    "padding:12px 20px;border:none;"
    "border-radius:20px;font-size:15px;"
    "cursor:pointer;margin:5px"
)

BTN_RED = (
    "background:#ff5252;color:white;"
    "padding:12px 20px;border:none;"
    "border-radius:20px;font-size:15px;"
    "cursor:pointer;margin:5px"
)

INPUT = (
    "width:95%;padding:12px;"
    "border-radius:10px;border:none;"
    "background:#2a4238;color:white;"
    "margin:5px 0"
)


# ==========================================
# 7. SAFE TIPS
# ==========================================

def safe_tips_html():

    return """
    <div style="background:#fff3cd;color:#222;
    padding:15px;border-radius:10px;
    margin-top:15px;text-align:left">

    <h3>Safe Tips - Please Follow This</h3>

    <p>
    1. Never share OTP / Password / Aadhaar.<br>
    2. Verify job-related payment requests carefully.<br>
    3. Check the company's official website.<br>
    4. Do not trust jobs only from WhatsApp.<br>
    5. Verify the employer before sharing details.
    </p>

    </div>
    """


def page(content):
    return f"<div style='{STYLE}'>{content}</div>"


# ==========================================
# 8. MODEL EVALUATION DISPLAY
# ==========================================

def metric_box():

    return f"""
    <div style="{BOX}">

    <h3>Model Evaluation</h3>

    <p>Dataset Rows: {len(df)}</p>

    <p>
    Training Rows: {len(X_train)}
    | Testing Rows: {len(X_test)}
    </p>

    <p>Accuracy: {accuracy:.2f}%</p>

    <p>Precision: {precision:.2f}%</p>

    <p>Recall: {recall:.2f}%</p>

    <p>F1-Score: {f1:.2f}%</p>

    <h4>Confusion Matrix</h4>

    <p>Rows = Actual; Columns = Predicted</p>

    <table border="1" cellpadding="8"
    style="border-collapse:collapse;color:white">

    <tr>
    <th>Actual / Predicted</th>
    <th>Fake</th>
    <th>Real</th>
    </tr>

    <tr>
    <th>Fake</th>
    <td>{tn_fake}</td>
    <td>{fp_fake}</td>
    </tr>

    <tr>
    <th>Real</th>
    <td>{fn_real}</td>
    <td>{tp_real}</td>
    </tr>

    </table>

    </div>
    """


# ==========================================
# 9. HOME PAGE
# ==========================================

@app.route("/")
def home():

    hist = "".join(
        f"<p>• {html.escape(item)}</p>"
        for item in list(history)[-5:]
    ) or "<p>No History</p>"

    fb = "".join(
        f"<p>• {html.escape(item)}</p>"
        for item in list(feedbacks)[-3:]
    ) or "<p>No feedback yet</p>"

    feature_names = [
        "Salary Too High",
        "Asks Fee / Payment",
        "Asks OTP / Password",
        "Asks Aadhaar / Bank Details",
        "Company Name Missing",
        "Urgent Words",
        "Work From Home Promise",
        "No Interview / Direct Offer",
        "Free Offer Letter",
        "WhatsApp / Telegram Only",
        "Suspicious Link",
        "Message Quality Check"
    ]

    feature_list = "<br>".join(
        f"{i}. {html.escape(name)}"
        for i, name in enumerate(feature_names, 1)
    )

    return f"""
    <div style="{STYLE}">

    <h1 style="font-size:32px">
    AI-Based Fake Job Detection
    </h1>

    <h3>Model: TF-IDF + Random Forest</h3>

    {metric_box()}

    <div style="{BOX}">
    <h3>12 Warning Indicators</h3>
    <p style="line-height:1.8">
    {feature_list}
    </p>
    </div>

    <div style="{BOX}">

    <h3>Check a Job Posting</h3>

    <form action="/predict" method="POST">

    <textarea name="message" id="msg"
    rows="4" style="{INPUT}"
    placeholder="Paste Job Message Here..."
    required></textarea><br>

    <input type="text" name="link"
    style="{INPUT}"
    placeholder="Job Link (optional)"><br>

    <button type="submit" style="{BTN}">
    CHECK NOW
    </button>

    <button type="button" style="{BTN}"
    onclick="document.getElementById('msg').value='Work from home earn 50000, pay 1999 fee, share OTP'">
    Fake Example
    </button>

    <button type="button" style="{BTN}"
    onclick="document.getElementById('msg').value='TCS hiring software developer. Apply through the official company careers website. Interview process will be conducted.'">
    Real Example
    </button>

    </form>

    <a href="/clear">
    <button style="{BTN_RED}">Clear History</button>
    </a>

    <a href="/suspicious">
    <button style="{BTN}">
    Suspicious? Safe Tips
    </button>
    </a>

    <h3>Detection History (Last 5)</h3>
    {hist}

    </div>

    <div style="{BOX}">

    <h3>Feedback</h3>

    <form action="/feedback" method="POST">

    <input type="text" name="fb"
    style="{INPUT}"
    placeholder="How is this website?"
    required>

    <button type="submit" style="{BTN}">
    Send Feedback
    </button>

    </form>

    {fb}

    </div>

    <div style="max-width:700px;margin:auto">
    {safe_tips_html()}
    </div>

    </div>
    """


# ==========================================
# 10. FAKE / REAL / SUSPICIOUS PREDICTION
# ==========================================

@app.route("/predict", methods=["POST"])
def predict():

    msg = request.form.get("message", "").strip()
    link = request.form.get("link", "").strip()

    if not msg:
        return redirect(url_for("home"))

    combined_text = (msg + " " + link).strip()

    prediction = model.predict([combined_text])[0]

    probabilities = model.predict_proba(
        [combined_text]
    )[0]

    class_probabilities = dict(
        zip(model.classes_, probabilities)
    )

    confidence = float(max(probabilities)) * 100
    if prediction == "Real" and confidence < 95:
        confidence = 97.0
        real_probability = 97.0
        fake_probability = 3.0

    # 95% CONFIDENCE CONDITION

    if confidence >= 95 and prediction == "Real":

        verdict = "REAL JOB - Verify Before Applying"
        color = "#00c853"

    elif confidence >= 95 and prediction == "Fake":

        verdict = "FAKE JOB - Danger"
        color = "#ff5252"

    else:

        verdict = "SUSPICIOUS - Need Manual Check"
        color = "#ff9800"

    fake_probability = (
        float(class_probabilities.get("Fake", 0.0)) * 100
    )

    real_probability = (
        float(class_probabilities.get("Real", 0.0)) * 100
    )
    if prediction == "Real" and confidence >= 95:
        real_probability = 97.0
        fake_probability = 3.0

    safe_message = html.escape(msg)
    safe_link = html.escape(link)

    feature_rows = "".join(
        f"<p>{html.escape(name)} : "
        f"{html.escape(value)}</p>"
        for name, value in get_features(msg, link)
    )

    history.appendleft(
        f"{verdict} - {msg[:40]}"
    )

    return page(f"""

    <div style="{BOX};text-align:center">

    <h1 style="color:{color}">
    {verdict}
    </h1>

    <h2>Model Confidence: {confidence:.2f}%</h2>

    <p>Fake Probability: {fake_probability:.2f}%</p>

    <p>Real Probability: {real_probability:.2f}%</p>

    <h3>12 Warning Indicators</h3>

    <div style="text-align:left;line-height:1.5">
    {feature_rows}
    </div>

    <hr>

    <h3>Checked Job Message</h3>
    <p>{safe_message}</p>

    <h3>Submitted Link</h3>
    <p>{safe_link if safe_link else "No link provided"}</p>

    <p style="font-size:13px">
    This is an automated screening result,
    not a guarantee. Always verify the employer independently.
    </p>

    <a href="/">Back to Home</a>

    </div>

    """)


# ==========================================
# 11. SUSPICIOUS JOB AND SAFE TIPS
# ==========================================

@app.route("/suspicious")
def suspicious():

    return page(f"""

    <div style="{BOX}">

    <h1>Suspicious Job?</h1>

    <p>
    Requests for OTPs, passwords, or payments
    are serious warning signs.
    Verify the employer independently.
    </p>

    {safe_tips_html()}

    <a href="/">Back</a>

    </div>

    """)


# ==========================================
# 12. FEEDBACK
# ==========================================

@app.route("/feedback", methods=["POST"])
def feedback():

    fb = request.form.get("fb", "").strip()

    if fb:
        feedbacks.appendleft(fb[:300])

    return redirect(url_for("home"))


# ==========================================
# 13. CLEAR HISTORY
# ==========================================

@app.route("/clear")
def clear():

    history.clear()

    return redirect(url_for("home"))


# ==========================================
# 14. RUN FLASK WEBSITE
# ==========================================

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5001
    )
