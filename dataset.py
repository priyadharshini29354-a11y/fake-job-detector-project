import csv
import random

fake_msgs = [
    "Work from home earn 50000 per day no experience needed",
    "Pay 5000 registration fee and send OTP for job",
    "Click link to apply for part time job earn daily",
    "Urgent hiring work from home pay fees to join",
    "Send OTP and Aadhaar to get high salary job"
]
fake_links = [
    "bit.ly/job-offer-2024",
    "t.me/job-offer-fast",
    "tinyurl.com/earn-50000",
    "job-apply-xyz.com",
    "bit.ly/work-home-job"
]

real_msgs = [
    "Hiring Software Developer 3 years experience required",
    "Interview at Chennai office salary as per company norms",
    "We are hiring Accountant apply with resume",
    "Walk-in interview for Customer Support in Salem office",
    "Hiring for HR Executive experience required"
]
real_links = [
    "www.tcs.com/careers",
    "www.infosys.com/careers",
    "www.company.com/jobs",
    "www.wipro.com/careers",
    "www.zoho.com/careers"
]

with open("dataset.csv", "w", newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["message", "link", "label"])

    for i in range(350):
        writer.writerow([f"{random.choice(fake_msgs)} {i}", random.choice(fake_links), "Fake"])

    for i in range(350):
        writer.writerow([f"{random.choice(real_msgs)} {i}", random.choice(real_links), "Real"])

print("700 Done! message + link + label")