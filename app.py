import streamlit as st
from pypdf import PdfReader
from docx import Document
import re

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# --------------------------------
# SKILLS DATABASE
# --------------------------------

skills = [
    "Python", "Java", "C++", "C", "HTML", "CSS",
    "JavaScript", "SQL", "React", "Machine Learning",
    "Deep Learning", "Artificial Intelligence",
    "Data Structures", "Problem Solving", "Git",
    "GitHub", "Django", "Flask", "Excel",
    "OOP", "Data Analysis", "Cloud Computing",
    "Cybersecurity", "Networking", "Communication",
    "Teamwork", "MongoDB", "MySQL", "Pandas",
    "NumPy"
]

# --------------------------------
# JOB ROLE DATABASE
# --------------------------------

job_roles = {
    "Python Developer": [
        "Python", "SQL", "Git", "OOP", "Problem Solving"
    ],
    "Web Developer": [
        "HTML", "CSS", "JavaScript", "React", "Git"
    ],
    "Java Developer": [
        "Java", "OOP", "SQL", "Data Structures", "Git"
    ],
    "Data Analyst": [
        "Python", "SQL", "Excel", "Data Analysis", "Pandas"
    ],
    "AI/ML Engineer": [
        "Python", "Machine Learning",
        "Deep Learning", "Artificial Intelligence", "NumPy"
    ]
}

# --------------------------------
# LEARNING ROADMAP
# --------------------------------

roadmaps = {
    "Python Developer": [
        "Learn Python basics and functions",
        "Practice Object-Oriented Programming",
        "Learn SQL and databases",
        "Study Data Structures",
        "Build a Python project"
    ],
    "Web Developer": [
        "Learn HTML fundamentals",
        "Learn CSS and webpage design",
        "Learn JavaScript",
        "Study React basics",
        "Build a portfolio website"
    ],
    "Java Developer": [
        "Learn Java programming",
        "Practice Object-Oriented Programming",
        "Study Data Structures",
        "Learn SQL",
        "Build a Java application"
    ],
    "Data Analyst": [
        "Learn Python basics",
        "Practice SQL queries",
        "Learn Excel",
        "Study Pandas and data analysis",
        "Build a data analysis project"
    ],
    "AI/ML Engineer": [
        "Learn Python programming",
        "Study basic mathematics and statistics",
        "Learn NumPy and Pandas",
        "Understand Machine Learning",
        "Build a simple ML project"
    ]
}

# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("📄 AI Resume Analyzer")

st.sidebar.write(
    "Your simple career guidance assistant"
)

st.sidebar.divider()

st.sidebar.write("Features:")
st.sidebar.write("✓ Resume Analysis")
st.sidebar.write("✓ Skill Detection")
st.sidebar.write("✓ Job Recommendations")
st.sidebar.write("✓ Match Percentage")
st.sidebar.write("✓ Missing Skills")
st.sidebar.write("✓ Learning Roadmap")

# --------------------------------
# MAIN PAGE
# --------------------------------

st.title("📄 AI Resume Analyzer")

st.write(
    "Upload your resume to discover your skills "
    "and suitable career opportunities."
)

st.divider()

# --------------------------------
# RESUME UPLOAD
# --------------------------------

resume = st.file_uploader(
    "Upload your Resume (PDF or DOCX)",
    type=["pdf", "docx"]
)

if resume is not None:

    try:

        # --------------------------------
        # EXTRACT TEXT
        # --------------------------------

        if resume.name.lower().endswith(".pdf"):

            reader = PdfReader(resume)

            resume_text = ""

            for page in reader.pages:
                resume_text += page.extract_text() or ""

        else:

            document = Document(resume)

            resume_text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        if not resume_text.strip():

            st.error(
                "No readable text found. Please upload another resume."
            )

            st.stop()

        st.success("Resume uploaded and analyzed successfully!")

        # --------------------------------
        # DETECT SKILLS
        # --------------------------------

        found_skills = []

        for skill in skills:

            pattern = (
                r"(?<![a-zA-Z0-9])"
                + re.escape(skill)
                + r"(?![a-zA-Z0-9])"
            )

            if re.search(pattern, resume_text, re.IGNORECASE):

                found_skills.append(skill)

        # --------------------------------
        # CALCULATE JOB MATCHES
        # --------------------------------

        results = []

        for role, required_skills in job_roles.items():

            matched = [
                skill for skill in required_skills
                if skill in found_skills
            ]

            missing = [
                skill for skill in required_skills
                if skill not in found_skills
            ]

            percentage = (
                len(matched) / len(required_skills)
            ) * 100

            results.append({
                "role": role,
                "percentage": percentage,
                "matched": matched,
                "missing": missing
            })

        results.sort(
            key=lambda item: item["percentage"],
            reverse=True
        )

        # --------------------------------
        # DASHBOARD
        # --------------------------------

        st.header("📊 Resume Dashboard")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Skills Detected",
            len(found_skills)
        )

        col2.metric(
            "Job Roles Checked",
            len(job_roles)
        )

        col3.metric(
            "Top Job Match",
            f"{results[0]['percentage']:.0f}%"
        )

        st.divider()

        # --------------------------------
        # TABS
        # --------------------------------

        tab1, tab2, tab3 = st.tabs([
            "📃 Resume Details",
            "💼 Job Recommendations",
            "🗺️ Learning Roadmap"
        ])

        # --------------------------------
        # TAB 1: RESUME DETAILS
        # --------------------------------

        with tab1:

            st.subheader("Extracted Resume Text")

            st.text_area(
                "Resume Content",
                resume_text,
                height=200
            )

            st.subheader("🎯 Skills Detected")

            if found_skills:

                for skill in found_skills:

                    st.success("✓ " + skill)

            else:

                st.warning("No matching skills found.")

            st.write(
                "Total Skills Found: "
                + str(len(found_skills))
            )

        # --------------------------------
        # TAB 2: JOB RECOMMENDATIONS
        # --------------------------------

        with tab2:

            st.subheader("Top 3 Recommended Job Roles")

            for result in results[:3]:

                st.write("### " + result["role"])

                st.progress(
                    int(result["percentage"])
                )

                st.write(
                    f"Resume Match: {result['percentage']:.1f}%"
                )

                st.write(
                    "Matched Skills: "
                    + (
                        ", ".join(result["matched"])
                        or "None"
                    )
                )

            st.divider()

            st.subheader("📌 Missing Skills Analysis")

            selected_role = st.selectbox(
                "Choose a job role",
                list(job_roles.keys())
            )

            selected_result = next(
                item for item in results
                if item["role"] == selected_role
            )

            st.write(
                "Match Percentage: "
                + f"{selected_result['percentage']:.1f}%"
            )

            if selected_result["missing"]:

                st.warning("Skills to improve:")

                for skill in selected_result["missing"]:

                    st.write("• " + skill)

            else:

                st.success(
                    "All listed skills are present in your resume!"
                )

        # --------------------------------
        # TAB 3: LEARNING ROADMAP
        # --------------------------------

        with tab3:

            st.subheader("🗺️ Personalized Learning Roadmap")

            roadmap_role = st.selectbox(
                "Choose your career goal",
                list(roadmaps.keys())
            )

            st.write(
                "Your suggested learning steps for "
                + roadmap_role
            )

            for number, step in enumerate(
                roadmaps[roadmap_role],
                start=1
            ):

                st.write(
                    str(number) + ". " + step
                )

        # --------------------------------
        # DISCLAIMER
        # --------------------------------

        st.divider()

        st.caption(
            "Note: Job matching percentages are based on "
            "keyword comparison. They are estimates and "
            "not actual hiring predictions."
        )

    except Exception as error:

        st.error(
            "Unable to analyze this resume. "
            "Please check the file and try again."
        )

        st.caption(str(error))

else:

    st.info(
        "Please upload your resume to start the analysis."
    )

# --------------------------------
# FOOTER
# --------------------------------

st.divider()

st.caption(
    "AI Resume Analyzer | Student Project"
)