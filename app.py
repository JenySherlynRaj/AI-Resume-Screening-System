
import os
import re
from PyPDF2 import PdfReader
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Skills our system can recognize
skills = [
    "python", "flask", "sql", "html", "css",
    "pandas", "numpy", "matplotlib", "sqlite",
    "git", "github", "java", "javascript",
    "machine learning"
]


@app.route("/", methods=["GET", "POST"])
def home():

    message = ""
    resume_text = ""
    matched_skills = []
    missing_skills = []
    match_percentage = 0

    if request.method == "POST":

        resume = request.files["resume"]
        job_description = request.form["job_description"]

        if resume and resume.filename.lower().endswith(".pdf"):

            filename = secure_filename(resume.filename)
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            resume.save(file_path)

            reader = PdfReader(file_path)

            for page in reader.pages:
                resume_text += page.extract_text() or ""

            # Convert both texts to lowercase
            resume_lower = resume_text.lower()
            job_lower = job_description.lower()

            # Find skills required in the job description
            required_skills = [
                skill for skill in skills
                if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", job_lower)
            ]

            # Find which required skills are present in the resume
            matched_skills = [
                skill for skill in required_skills
                if re.search(r"(?<!\w)" + re.escape(skill) + r"(?!\w)", resume_lower)
            ]

            # Find skills that are missing
            missing_skills = [
                skill for skill in required_skills
                if skill not in matched_skills
            ]

            # Calculate matching percentage
            if required_skills:
                match_percentage = round(
                    (len(matched_skills) / len(required_skills)) * 100, 2
                )
                message = "Resume screened successfully!"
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
        match_percentage=match_percentage
    )


if __name__ == "__main__":
    app.run(debug=True)

