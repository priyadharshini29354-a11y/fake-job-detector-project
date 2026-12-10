import streamlit as st
import re
import pandas as pd
import os

st.set_page_config(page_title="Fake Job Detector", page_icon="🛡️")
st.title("🛡️ Fake Job Detector")
st.write("A safe application to detect Fake Jobs and Fake Links.")

# DATASET LOAD - 700 rows dataset
# dataset.csv la - message,link,label nu irukum pa
dataset_count = 0
try:
    if os.path.exists("dataset.csv"):
        df = pd.read_csv("dataset.csv")
        dataset_count = len(df)
        st.success(f"📊 Dataset Loaded: {dataset_count} rows - message + link + label")
    else:
        st.warning("📊 Dataset not found - dataset.csv add pannunga")
except:
    st.warning("Dataset load aagala")

# 6. EXAMPLE BUTTONS
st.subheader("👆 Try an Example")
col1, col2 = st.columns(2)
with col1:
    if st.button("🔴 Fake Example"):
        st.session_state['text'] = "Work from home, earn 50000 per day, no experience needed, pay 5000 registration fee, send OTP, apply here http://bit.ly/job-offer-2024"
with col2:
    if st.button("🟢 Real Example"):
        st.session_state['text'] = "We are hiring Software Developer, 3 years experience required, interview at Chennai office, salary as per company norms, apply at www.company.com/careers"

# INPUT BOX
text = st.text_area("Paste Job Message / Link here:", height=120, key="text")

# 5. WHATSAPP DEMO BUTTON
if st.button("💬 View WhatsApp Demo"):
    st.info("**Scammer:** Hello, work from home job is available, salary 50000")
    st.info("**Scammer:** Pay 5000 for registration and send OTP")
    st.error("**You:** Never share OTP! This is Fake!")

# MAIN CHECK BUTTON
if st.button("✅ Check Now", type="primary"):
    if not text:
        st.warning("Please paste a message to check!")
    else:
        score = 0
        reasons = []
        low = text.lower()

        # 1. FAKE JOB CHECK + 2. LINK CHECK - FIXED SCORING PA!
        # Link check - periya mark pa!
        if "bit.ly" in low or "tinyurl" in low or "t.me" in low or ".xyz" in low:
            score += 40
            reasons.append("Suspicious / Short Link found (bit.ly) - Do not click the link")
        elif "http" in low or "www." in low:
            score += 10
            reasons.append("Link found - Check official website only")

        # Work from home
        if "work from home" in low:
            score += 20
            reasons.append("Work from home offer - Scammers use this a lot")

        # High salary
        if "50000" in text or "per day" in low or "no experience" in low or "earn" in low:
            score += 25
            reasons.append("Salary is unusually high")

        # Fees
        if "fee" in low or "registration" in low or "pay" in low:
            score += 25
            reasons.append("Asking for Fees / Money - Real companies never ask for money")

        # OTP
        if "otp" in low:
            score += 25
            reasons.append("Asking for OTP - Never share OTP with anyone")

        # Click here / urgent
        if "click here" in low or "apply" in low or "urgent" in low:
            score += 10
            reasons.append("Asking to click urgently - Be careful")

        if "whatsapp" in low or "telegram" in low:
            score += 10
            reasons.append("Contact is only through WhatsApp / Telegram")

        if score > 95:
            score = 95

        # 3. PERCENTAGE SCORE + 8. THREE LEVEL RESULT
        st.subheader(f"Result: {score}% Fake")
        st.progress(score / 100)

        if score >= 70:
            st.error(f"❌ FAKE - {score}% chance Fake!")
        elif score >= 30:
            st.warning(f"⚠️ DOUBT - {score}% chance Doubtful! Please be careful!")
        else:
            st.success(f"✅ REAL - Only {score}% Fake, This looks safe!")

        # 4. REASON
        st.subheader("Reasons:")
        if reasons:
            for r in reasons:
                st.write(f"- {r}")
        else:
            st.write("- No issues found, this looks safe")

# 7. SAFE TIPS
st.divider()
st.subheader("🛡️ Safety Tips")
st.write("1. Never share OTP with anyone")
st.write("2. Do not click unknown links")
st.write("3. If a job asks for fees, it is 100% Fake")
st.write("4. Apply only on official websites")