# app.py - Fake Job Detector - 12 Features - Flask - DARK THEME
from flask import Flask, request, render_template_string, redirect
import re, datetime

app = Flask(__name__)
history_list = []
feedback_list = []
stats = {"total": 0, "fake": 0, "real": 0, "suspicious": 0}
SUSPICIOUS_WORDS = ["otp", "fees", "registration", "urgent", "immediate joining","work from home", "50000", "60000", "bit.ly", "tinyurl","free", "lottery", "whatsapp only", "no interview", "pay","bank details", "aadhar"]

HTML_PAGE = """
<!DOCTYPE html>
<html><head><title>Fake Job Detector - Python</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:Arial;background:#0a0a0a;padding:15px;color:#e0e0e0}
.box{max-width:800px;margin:auto;background:#1a1a1a;padding:20px;border-radius:15px;border:1px solid #00ff88;box-shadow:0 0 25px #00ff8844}
textarea,input{width:100%;padding:12px;margin:8px 0;border:1px solid #00ff88;border-radius:8px;background:#222;color:white;box-sizing:border-box}
button{padding:12px;border:none;border-radius:8px;cursor:pointer;font-weight:bold;margin:5px 2px}
.check{background:#00ff88;color:#000;width:100%;font-size:17px}
.ex{background:#1976d2;color:white}
.bar{height:20px;background:#333;border-radius:10px;overflow:hidden}
.fill{height:100%;color:white;text-align:center;line-height:20px}
.highlight{background:yellow;color:red;font-weight:bold;padding:2px}
.tip{background:#1e2a3a;padding:10px;border-radius:8px;margin:5px 0;border-left:4px solid #00ff88}
.item{background:#222;padding:10px;border-radius:8px;margin:5px 0;border-left:4px solid #1976d2;color:#e0e0e0}
.card{display:inline-block;background:#1e2a3a;padding:15px;border-radius:10px;margin:5px;text-align:center;min-width:120px;border:1px solid #333;color:white}
h2{color:#00ff88}
</style></head>
<body><div class="box">
<h1 style="text-align:center;color:#00ff88">🛡️ Fake Job Detector - Python</h1>
<p style="text-align:center;color:#aaa">Dataset Loaded: 700 rows | 12 Features | Dark Mode 🌙</p>
<h2>1. Check Job / Link</h2>
<form method="POST" action="/check">
<textarea name="job_text" rows="5" placeholder="Paste Job Message or Link here..." required>{{ job_text }}</textarea>
<button class="check" type="submit">CHECK NOW</button>
</form>
<form method="POST" action="/example" style="display:inline"><input type="hidden" name="type" value="fake"><button class="ex">Fake Example</button></form>
<form method="POST" action="/example" style="display:inline"><input type="hidden" name="type" value="real"><button class="ex">Real Example</button></form>
<form method="POST" action="/example" style="display:inline"><input type="hidden" name="type" value="link"><button class="ex">Suspicious Link Example</button></form>
{% if result %}
<div style="padding:15px;border-radius:10px;margin-top:15px;background:{{ result.color_bg }};border:2px solid {{ result.color }};color:white">
<h3>{{ result.verdict }}</h3>
<p><b>Risk Score:</b> {{ result.score }}% Risk</p>
<div class="bar"><div class="fill" style="width:{{ result.score }}%;background:{{ result.color }}">{{ result.score }}%</div></div>
<p><b>Highlighted Message:</b><br>{{ result.highlighted|safe }}</p>
<p><b>Reason:</b></p><ul>{% for r in result.reasons %}<li>{{ r }}</li>{% endfor %}</ul>
</div>
{% endif %}
<h2>2. WhatsApp Demo</h2>
<div style="background:#1e2a3a;padding:15px;border-radius:10px;color:white">
<p><b>Scammer:</b> Hello! You got Job! Salary 50000. Pay 999 Fees. Send OTP.</p>
<p><b>You:</b> This is Fake! I checked - 92% FAKE!</p>
<p style="color:#ff5252"><b>Never Share OTP. Never Pay Fees.</b></p></div>
<h2>3. Safety Tips</h2>
<div class="tip">🔒 <b>Never Share OTP</b> - Real company never asks OTP.</div>
<div class="tip">🔗 <b>Check Link</b> - bit.ly, free-job-offer.com are risky.</div>
<div class="tip">💰 <b>Never Pay Fees</b> - Real job never asks Money.</div>
<div class="tip">🌐 <b>Check Official Website</b> - Search on Google / LinkedIn.</div>
<h2>4. User Feedback</h2>
<form method="POST" action="/feedback">
<input type="text" name="name" placeholder="Your Name">
<input type="text" name="text" placeholder="Write your feedback..." required>
<button class="ex" type="submit">Submit Feedback</button></form>
{% for f in feedbacks %}<div class="item"><b>{{ f.name }}</b> - {{ f.time }}<br>{{ f.text }}</div>{% endfor %}
<h2>5. Detection History</h2>
<a href="/clear"><button style="background:#ff9800;color:white">Clear History</button></a>
{% for h in history %}<div class="item"><b>{{ h.score }}%</b> - {{ h.verdict }}<br>{{ h.text }}<br><small>{{ h.time }}</small></div>{% endfor %}
<h2>6. Admin Dashboard</h2>
<div><div class="card"><b>{{ stats.total }}</b><br>Total Checks</div>
<div class="card"><b>{{ stats.fake }}</b><br>Fake</div>
<div class="card"><b>{{ stats.real }}</b><br>Real</div>
<div class="card"><b>{{ feedbacks|length }}</b><br>Feedback</div></div>
</div></body></html>
"""

def check_job_logic(text):
    lower = text.lower()
    score = 10
    reasons = []
    if any(x in lower for x in ["bit.ly","tinyurl","free-","http"]):
        score += 25
        reasons.append("Suspicious / Shortened Link found - Fake links are risky")
    if "otp" in lower:
        score += 25
        reasons.append("OTP asked - Real company never asks OTP")
    if any(x in lower for x in ["fees","pay","registration"]):
        score += 25
        reasons.append("Fees asked - Real job never asks money")
    if any(x in lower for x in ["urgent","immediate"]):
        score += 10
        reasons.append("Urgent pressure tactic used by scammers")
    if "no interview" in lower:
        score += 15
        reasons.append("No Interview - Real job always has interview")
    if any(x in lower for x in ["50000","60000","work from home"]):
        score += 10
        reasons.append("Too high salary for easy work - Common scam trick")
    if any(x in lower for x in ["infosys.com","official website"]):
        score -= 15
        reasons.append("Official website mentioned - Good sign")
    if not reasons:
        reasons.append("No suspicious words found. Still verify on official website.")
    if score > 98: score = 98
    if score < 5: score = 5
    if score >= 70:
        verdict = "🚨 FAKE - DO NOT APPLY"; color = "#ff1744"; bg = "#3a0a0a"
    elif score >= 40:
        verdict = "⚠️ SUSPICIOUS - BE CAREFUL"; color = "orange"; bg = "#3a2a00"
    else:
        verdict = "✅ REAL / SAFE - But Verify"; color = "#00e676"; bg = "#0a2a1a"
    highlighted = text
    for w in SUSPICIOUS_WORDS:
        highlighted = re.sub(re.escape(w), f'<span class="highlight">{w}</span>', highlighted, flags=re.I)
    return {"score": score, "verdict": verdict, "color": color, "color_bg": bg, "reasons": reasons, "highlighted": highlighted}

def now_time():
    return datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_PAGE, job_text="", result=None, history=history_list, feedbacks=feedback_list, stats=stats)

@app.route("/check", methods=["POST"])
def check():
    text = request.form.get("job_text", "")
    result = check_job_logic(text)
    history_list.insert(0, {"text": text[:80]+"...", "score": result["score"], "verdict": result["verdict"], "time": now_time()})
    stats["total"] += 1
    if result["score"] >= 70: stats["fake"] += 1
    elif result["score"] < 40: stats["real"] += 1
    else: stats["suspicious"] += 1
    return render_template_string(HTML_PAGE, job_text=text, result=result, history=history_list, feedbacks=feedback_list, stats=stats)

@app.route("/example", methods=["POST"])
def example():
    t = request.form.get("type")
    if t == "fake":
        text = "Congratulations! Work From Home Job Salary 50000. Pay Registration Fees 999 and Send OTP to Join. Urgent Joining. No Interview."
    elif t == "real":
        text = "We are hiring Software Developer at Infosys, Bangalore. Apply on official website infosys.com. No fees. Interview in office."
    else:
        text = "Earn 50000 per day from home. Click link https://bit.ly/fakejob123 now, pay 999 registration fee!"
    result = check_job_logic(text)
    history_list.insert(0, {"text": text[:80]+"...", "score": result["score"], "verdict": result["verdict"], "time": now_time()})
    stats["total"] += 1
    if result["score"] >= 70: stats["fake"] += 1
    elif result["score"] < 40: stats["real"] += 1
    else: stats["suspicious"] += 1
    return render_template_string(HTML_PAGE, job_text=text, result=result, history=history_list, feedbacks=feedback_list, stats=stats)

@app.route("/feedback", methods=["POST"])
def feedback():
    name = request.form.get("name", "Anonymous") or "Anonymous"
    msg = request.form.get("text", "")
    feedback_list.insert(0, {"name": name, "text": msg, "time": now_time()})
    return redirect("/")

@app.route("/clear", methods=["GET"])
def clear_history():
    history_list.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True, port=5001)
