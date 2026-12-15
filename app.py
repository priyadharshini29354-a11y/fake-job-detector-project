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

DATASET_FILE = "dataset.csv"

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
df["text"] = (df["message"] + " " + df["link"]).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.title()

if set(df["label"].unique()) != {"Fake", "Real"}:
    raise ValueError("Label column must contain both Fake and Real.")

if len(df) < 10:
    raise ValueError("Dataset must contain at least 10 rows.")

# ==========================================
# 2. TRAIN TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    df["text"], df["label"],
    test_size=0.20, random_state=42, stratify=df["label"]
)

# ==========================================
# 3. TF-IDF + RANDOM FOREST MODEL
# ==========================================

model = Pipeline([
    ("tfidf", TfidfVectorizer(max_features=1000, stop_words="english")),
    ("classifier", RandomForestClassifier(n_estimators=150, random_state=42, class_weight="balanced"))
])

model.fit(X_train, y_train)
test_predictions = model.predict(X_test)

# ==========================================
# 4. MODEL EVALUATION
# ==========================================

accuracy = accuracy_score(y_test, test_predictions) * 100
precision = precision_score(y_test, test_predictions, pos_label="Fake", zero_division=0) * 100
recall = recall_score(y_test, test_predictions, pos_label="Fake", zero_division=0) * 100
f1 = f1_score(y_test, test_predictions, pos_label="Fake", zero_division=0) * 100
cm = confusion_matrix(y_test, test_predictions, labels=["Fake", "Real"])
tn_fake, fp_fake = int(cm[0][0]), int(cm[0][1])
fn_real, tp_real = int(cm[1][0]), int(cm[1][1])

history = deque(maxlen=20)
feedbacks = deque(maxlen=20)

# ==========================================
# 5. MALICIOUS LINK CHECKER - RULE BASED
# ==========================================

def check_link(link):
    link = link.strip().lower()
    reasons = []
    score = 0

    if not link:
        return "No Link", 0, ["No link provided"]

    if not link.startswith("https://"):
        score += 2
        reasons.append("No HTTPS - http only, not secure")

    if re.search(r"\d+\.\d+\.\d+\.\d+", link):
        score += 3
        reasons.append("IP address in link - Very Suspicious")

    if "@" in link:
        score += 2
        reasons.append("@ symbol in link - Fake redirect trick")

    if any(x in link for x in ["free", "offer", "win", "prize", "lottery", "verify", "login", "urgent", "bonus"]):
        score += 2
        reasons.append("Suspicious
