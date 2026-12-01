from flask import Flask, render_template, request
from pypdf import PdfReader
from docx import Document
from werkzeug.utils import secure_filename
import re

app = Flask(__name__)

SKILLS = [
    "Python", "Java", "C++", "HTML", "CSS", "JavaScript",
    "React", "Flask", "Django", "SQL", "MySQL", "MongoDB",
    "Machine Learning", "Deep Learning", "Artificial Intelligence",
    "Data Analysis", "Pandas", "NumPy", "Excel", "Power BI",
    "Git", "GitHub", "Communication", "Teamwork",
    "Problem Solving", "OOP", "Data Structures",
    "Cloud Computing", "AWS"
]

JOBS = {
    "Python Developer": ["Python", "Flask", "Django", "SQL", "Git"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React", "SQL"],
    "Java Developer": ["Java", "OOP", "SQL", "Data Structures", "Git"],
    "Data Analyst": ["Python", "SQL", "Excel", "Pandas", "Power BI"],
    "AI/ML Engineer": [
        "Python", "Machine Learning", "Deep Learning",
        "Artificial Intelligence", "NumPy"
    ]
}

ROADMAP = {
    "Python": "Learn Python basics and practice coding.",
    "Java": "Learn Java programming and OOP concepts.",
    "HTML": "Learn webpage structure using HTML.",
    "CSS": "Practice webpage styling using CSS.",
    "JavaScript": "Learn JavaScript fundamentals.",
    "React": "Learn React components and hooks.",
    "Flask": "Build web applications using Flask.",
    "Django": "Learn Django framework basics.",
    "SQL": "Practice SQL queries and databases.",
    "Machine Learning": "Study machine learning algorithms.",
    "Deep Learning": "Learn neural networks.",
    "Artificial Intelligence": "Study AI concepts and applications.",
    "Data Analysis": "Practice data cleaning and analysis.",
    "Pandas": "Learn data handling using Pandas.",
    "NumPy": "Practice numerical computing.",
    "Excel": "Learn formulas, charts and data analysis.",
    "Power BI": "Create dashboards using Power BI.",
    "Git": "Practice Git and version control.",
    "GitHub": "Learn to manage projects on GitHub.",
    "OOP": "Study classes, objects and inheritance.",
    "Data Structures": "Practice arrays, stacks, queues and trees.",
    "MySQL": "Learn database design and queries.",
    "MongoDB": "Learn NoSQL database operations.",
    "AWS": "Study cloud services and deployment.",
    "Cloud Computing": "Learn cloud computing basics.",
    "Communication": "Practice speaking and presentation skills.",
    "Teamwork": "Work on group projects.",
    "Problem Solving": "Practice coding problems regularly."
}


def extract_text(file):
    filename = file.filename.lower()

    if filename.endswith(".pdf"):
        reader = PdfReader(file)
        return " ".join(
            page.extract_text() or "" for page in reader.pages
        )

    if filename.endswith(".docx"):
        document = Document(file)
        return " ".join(
            paragraph.text for paragraph in document.paragraphs
        )

    return ""


def analyze_resume(text):
    detected = []

    for skill in SKILLS:
        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(skill)
            + r"(?![a-zA-Z0-9])"
        )

        if re.search(pattern, text, re.IGNORECASE):
            detected.append(skill)

    recommendations = []

    for role, required_skills in JOBS.items():

        matched = [
            skill for skill in required_skills
            if skill in detected
        ]

        missing = [
            skill for skill in required_skills
            if skill not in detected
        ]

        percentage = round(
            len(matched) / len(required_skills) * 100
        )

        recommendations.append({
            "role": role,
            "match": percentage,
            "matched_skills": matched,
            "missing_skills": missing
        })

    recommendations.sort(
        key=lambda item: item["match"],
        reverse=True
    )

    return detected, recommendations


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("resume")

    if not file or not file.filename:
        return render_template(
            "index.html",
            error="Please upload your resume."
        )

    filename = secure_filename(file.filename)

    if not filename.lower().endswith((".pdf", ".docx")):
        return render_template(
            "index.html",
            error="Please upload a PDF or DOCX file."
        )

    try:
        text = extract_text(file)

        if not text.strip():
            return render_template(
                "index.html",
                error="No readable text found in this resume."
            )

        skills, recommendations = analyze_resume(text)

        best_job = recommendations[0] if recommendations else None

        roadmap_skills = []

        for job in recommendations[:3]:
            for skill in job["missing_skills"]:
                if skill not in roadmap_skills:
                    roadmap_skills.append(skill)

        roadmap = [
            {
                "skill": skill,
                "description": ROADMAP.get(
                    skill, "Practice this skill through projects."
                )
            }
            for skill in roadmap_skills
        ]

        return render_template(
            "index.html",
            filename=filename,
            skills=skills,
            recommendations=recommendations,
            best_job=best_job,
            total_skills=len(skills),
            roadmap=roadmap
        )

    except Exception:
        return render_template(
            "index.html",
            error="Unable to read this resume. Please try another file."
        )


if __name__ == "__main__":
    app.run(debug=True)