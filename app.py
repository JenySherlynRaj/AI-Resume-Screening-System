import csv
import io
from flask import Response
import sqlite3
import os
import re

from PyPDF2 import PdfReader
from flask import Flask, render_template, request, Response
from werkzeug.utils import secure_filename


app = Flask(__name__)

# Create uploads folder
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# Create database and table
def init_db():

    conn = sqlite3.connect("resumes.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS screening_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT,
            resume_filename TEXT,
            job_description TEXT,
            match_percentage REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Check existing database columns
    cursor.execute("PRAGMA table_info(screening_results)")
    columns = [column[1] for column in cursor.fetchall()]

    # Add email column if it does not exist
    if "candidate_email" not in columns:
        cursor.execute("""
            ALTER TABLE screening_results
            ADD COLUMN candidate_email TEXT
        """)

    # Add phone column if it does not exist
    if "candidate_phone" not in columns:
        cursor.execute("""
            ALTER TABLE screening_results
            ADD COLUMN candidate_phone TEXT
        """)

    conn.commit()
    conn.close()


# Skills our system can recognize
skills = [
    "python", "flask", "sql", "html", "css",
    "pandas", "numpy", "matplotlib", "sqlite",
    "git", "github", "java", "javascript",
    "machine learning"
]


# Homepage and resume screening
@app.route("/", methods=["GET", "POST"])
def home():

    message = ""
    resume_text = ""
    matched_skills = []
    missing_skills = []
    match_percentage = 0
    candidate_email = ""
    candidate_phone = ""

    if request.method == "POST":

        resume = request.files["resume"]
        job_description = request.form["job_description"]
        candidate_name = request.form["candidate_name"].strip()

        if resume and resume.filename.lower().endswith(".pdf"):

            filename = secure_filename(resume.filename)

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            resume.save(file_path)

            # Extract text from PDF
            reader = PdfReader(file_path)

            for page in reader.pages:
                resume_text += page.extract_text() or ""

            # Convert text to lowercase
            resume_lower = resume_text.lower()
            job_lower = job_description.lower()

            # Extract email address
            email_match = re.search(
                r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
                resume_text
            )

            candidate_email = (
                email_match.group() if email_match else "Not found"
            )

            # Extract phone number
            phone_match = re.search(
                r'(?<!\w)(?:\+\d{1,3}[\s.-]?)?(?:\d[\s.-]?){10}(?!\w)',
                resume_text
            )

            candidate_phone = (
                phone_match.group().strip()
                if phone_match else "Not found"
            )

            # Find required skills in job description
            required_skills = [
                skill for skill in skills
                if re.search(
                    r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
                    job_lower
                )
            ]

            # Find skills present in resume
            matched_skills = [
                skill for skill in required_skills
                if re.search(
                    r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
                    resume_lower
                )
            ]

            # Find skills missing from resume
            missing_skills = [
                skill for skill in required_skills
                if skill not in matched_skills
            ]

            # Calculate matching percentage
            if required_skills:

                match_percentage = round(
                    (len(matched_skills) / len(required_skills)) * 100,
                    2
                )

                # Connect to database
                conn = sqlite3.connect("resumes.db")
                cursor = conn.cursor()

                # Check for an existing candidate and resume
                cursor.execute("""
                    SELECT id FROM screening_results
                    WHERE LOWER(candidate_name) = LOWER(?)
                    AND resume_filename = ?
                """, (candidate_name, filename))

                existing_record = cursor.fetchone()

                if existing_record:

                    message = (
                        "This candidate's resume has already been screened."
                    )

                else:

                    # Save candidate details in database
                    cursor.execute("""
                        INSERT INTO screening_results (
                            candidate_name,
                            resume_filename,
                            job_description,
                            match_percentage,
                            matched_skills,
                            missing_skills,
                            candidate_email,
                            candidate_phone
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        candidate_name,
                        filename,
                        job_description,
                        match_percentage,
                        ", ".join(matched_skills),
                        ", ".join(missing_skills),
                        candidate_email,
                        candidate_phone
                    ))

                    conn.commit()

                    message = "Resume screened successfully!"

                conn.close()

            else:
                message = "No recognized skills found in the job description."

        else:
            message = "Please upload a PDF resume."

    return render_template(
        "index.html",
        message=message,
        resume_text=resume_text,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        match_percentage=match_percentage,
        candidate_email=candidate_email,
        candidate_phone=candidate_phone
    )
    
# ATS Dashboard
@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("resumes.db")
    cursor = conn.cursor()

    # Get candidate statistics
    cursor.execute("""
        SELECT COUNT(*), AVG(match_percentage),
               MAX(match_percentage)
        FROM screening_results
    """)

    total, average, highest = cursor.fetchone()

    # Get top 5 candidates
    cursor.execute("""
        SELECT candidate_name, match_percentage,
               candidate_email
        FROM screening_results
        ORDER BY match_percentage DESC
        LIMIT 5
    """)

    top_candidates = cursor.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total=total,
        average=average,
        highest=highest,
        top_candidates=top_candidates
    )

# Download candidate report as CSV
@app.route("/export")
def export_candidates():

    conn = sqlite3.connect("resumes.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT candidate_name,
               candidate_email,
               candidate_phone,
               resume_filename,
               match_percentage,
               matched_skills,
               missing_skills,
               created_at
        FROM screening_results
        ORDER BY match_percentage DESC
    """)

    candidates = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    # Add column headings
    writer.writerow([
        "Candidate Name",
        "Email",
        "Phone",
        "Resume Filename",
        "Match Percentage",
        "Matched Skills",
        "Missing Skills",
        "Date"
    ])

    # Add candidate records
    writer.writerows(candidates)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=candidate_report.csv"
        }
    )


# Display all screened candidates
@app.route("/candidates")
def view_candidates():

    conn = sqlite3.connect("resumes.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, candidate_name, resume_filename,
               match_percentage, matched_skills,
               missing_skills, created_at,
               candidate_email, candidate_phone
        FROM screening_results
        ORDER BY match_percentage DESC, id DESC
    """)

    candidates = cursor.fetchall()

    conn.close()

    return render_template(
        "candidates.html",
        candidates=candidates
    )


# Start the application
if __name__ == "__main__":

    init_db()
    app.run(debug=True)
