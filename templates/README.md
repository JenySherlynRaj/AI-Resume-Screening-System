# AI-Based Resume Screening System

## Project Overview
A Flask-based web application that screens PDF resumes against a given job description and calculates a skill-matching percentage.

## Features
- Upload PDF resumes
- Enter candidate name
- Extract text from PDF resumes
- Identify required skills
- Display matched and missing skills
- Calculate resume matching percentage
- Store screening results in SQLite
- View previously screened candidates

## Technologies Used
- Python
- Flask
- SQLite
- PyPDF2
- HTML
- Regular Expressions

## How to Run

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install the required libraries.
4. Run the Flask application.

```bash
pip install -r requirements.txt
python app.py