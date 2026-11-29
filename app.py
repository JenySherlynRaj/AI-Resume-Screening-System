
import csv
import io
import os
import re
import sqlite3
import uuid

from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError
from flask import Flask, render_template, request, Response
from werkzeug.utils import secure_filename


app = Flask(__name__)

# Get the project folder location
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Database and upload folder paths
DATABASE_PATH = os.path.join(BASE_DIR, "resumes.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Limit uploaded files to 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


# Create database and table
def init_db():

    conn = sqlite3.connect(DATABASE_PATH)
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

        candidate_name = request.form.get(
            "candidate_name", ""
        ).strip()

        job_description = request.form.get(
            "job_description", ""
        ).strip()

        resume = request.files.get("resume")

        # Validate candidate name
        if not candidate_name:
            message = "Please enter the candidate name."

        # Validate job description
        elif not job_description:
            message = "Please enter a job description."

        # Validate uploaded file
        elif not resume or not resume.filename:
            message = "Please upload a PDF resume."

        else:

            filename = secure_filename(resume.filename)

            # Check file extension
            if not filename.lower().endswith(".pdf"):
                message = "Only PDF files are allowed."

            else:

                try:

                    # Read uploaded file into memory
                    file_bytes = resume.read()

                    # Check whether the file is empty
                    if not file_bytes:
                        message = "The uploaded file is empty."

                    # Check PDF file signature
                    elif not file_bytes.startswith(b"%PDF-"):
                        message = "The uploaded file is not a valid PDF."

                    else:

                        # Extract text from PDF
                        reader = PdfReader(io.BytesIO(file_bytes))

                        # Check encrypted PDF
                        if reader.is_encrypted:
                            message = (
                                "Password-protected PDFs are not supported."
                            )

                        else:

                            for page in reader.pages:
                                resume_text += page.extract_text() or ""

                            # Check whether the PDF contains readable text
                            if not resume_text.strip():
                                message = (
                                    "No readable text found in the PDF. "
                                    "Please upload a text-based PDF."
                                )

                            else:

                                # Convert text to lowercase
                                resume_lower = resume_text.lower()
                                job_lower = job_description.lower()

                                # Extract email address
                                email_match = re.search(
                                    r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
                                    resume_text
                                )

                                candidate_email = (
                                    email_match.group()
                                    if email_match else "Not found"
                                )

                                # Extract phone number
                                phone_match = re.search(
                                    r'(?<!\w)(?:\+\d{1,3}[\s.-]?)?'
                                    r'(?:\d[\s.-]?){10}(?!\w)',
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
                                        r"(?<!\w)" +
                                        re.escape(skill) +
                                        r"(?!\w)",
                                        job_lower
                                    )
                                ]

                                # Find skills present in resume
                                matched_skills = [
                                    skill for skill in required_skills
                                    if re.search(
                                        r"(?<!\w)" +
                                        re.escape(skill) +
                                        r"(?!\w)",
                                        resume_lower
                                    )
                                ]

                                # Find missing skills
                                missing_skills = [
                                    skill for skill in required_skills
                                    if skill not in matched_skills
                                ]

                                # Calculate matching percentage
                                if not required_skills:

                                    message = (
                                        "No recognized skills found "
                                        "in the job description."
                                    )

                                else:

                                    match_percentage = round(
                                        (
                                            len(matched_skills) /
                                            len(required_skills)
                                        ) * 100,
                                        2
                                    )

                                    # Connect to database
                                    conn = sqlite3.connect(DATABASE_PATH)
                                    cursor = conn.cursor()

                                    # Check for duplicate candidate and filename
                                    cursor.execute("""
                                        SELECT id FROM screening_results
                                        WHERE LOWER(candidate_name) = LOWER(?)
                                        AND resume_filename = ?
                                    """, (candidate_name, filename))

                                    existing_record = cursor.fetchone()

                                    if existing_record:

                                        message = (
                                            "This candidate's resume "
                                            "has already been screened."
                                        )

                                    else:

                                        # Generate a unique stored filename
                                        stored_filename = (
                                            uuid.uuid4().hex + "_" + filename
                                        )

                                        file_path = os.path.join(
                                            app.config["UPLOAD_FOLDER"],
                                            stored_filename
                                        )

                                        # Save uploaded PDF
                                        with open(file_path, "wb") as file:
                                            file.write(file_bytes)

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

                                        message = (
                                            "Resume screened successfully!"
                                        )

                                    conn.close()

                except PdfReadError:
                    message = (
                        "Unable to read this PDF. "
                        "Please upload a valid PDF resume."
                    )

                except (ValueError, OSError):
                    message = (
                        "There was a problem processing the file. "
                        "Please try another PDF."
                    )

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

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Get candidate statistics
    cursor.execute("""
        SELECT COUNT(*), AVG(match_percentage),
               MAX(match_percentage)
        FROM screening_results
    """)

    total, average, highest = cursor.fetchone()

    # Get top five candidates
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

    conn = sqlite3.connect(DATABASE_PATH)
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

    conn = sqlite3.connect(DATABASE_PATH)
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


# Handle files larger than the allowed size
@app.errorhandler(413)
def file_too_large(error):

    return (
        "File too large. Please upload a PDF smaller than 10 MB.",
        413
    )


# Start the application
if __name__ == "__main__":

    init_db()

    # Debug mode is intended for local development only
    app.run(debug=True)
