import random
import pandas as pd

roles = [
    "Software Engineer", "Data Analyst", "Web Developer",
    "Accountant", "Marketing Executive", "HR Manager"
]

skills = ["Python", "SQL", "Java", "Excel", "React", "Machine Learning"]

companies = ["TechCorp", "DataSolutions", "Innovate Ltd", "NextGen Systems"]

real_templates = [
    "We are hiring a {role} with {exp} years experience in {skill}. Competitive salary and benefits.",
    "Looking for a {role} skilled in {skill}. Minimum {exp}+ years experience required.",
    "Join {company} as a {role}. Work on real projects using {skill}.",
    "Hiring {role} for full-time position. Experience in {skill} required."
]

fake_templates = [
    "Earn ₹{money} per week from home. No experience required. Pay ₹{fee} registration fee now.",
    "Work from home and earn ₹{money} monthly. Limited seats available. Pay now.",
    "Earn money instantly. No interview required. WhatsApp only contact.",
    "Guaranteed job after payment of ₹{fee}. No experience needed.",
    "Online job offer. Earn ₹{money} daily. No skills required."
]

data = []

# Generate REAL jobs (500)
for _ in range(500):
    text = random.choice(real_templates).format(
        role=random.choice(roles),
        skill=random.choice(skills),
        exp=random.randint(1,5),
        company=random.choice(companies)
    )
    data.append([text, 0])

# Generate FAKE jobs (500)
for _ in range(500):
    text = random.choice(fake_templates).format(
        money=random.randint(20000,100000),
        fee=random.randint(500,5000)
    )
    data.append([text, 1])

# Convert to DataFrame
df = pd.DataFrame(data, columns=["text", "fraudulent"])

# Save dataset
df.to_csv("dataset.csv", index=False)

print("✅ dataset.csv created with 1000 rows!")