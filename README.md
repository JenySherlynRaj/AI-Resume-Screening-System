# AI-Based Resume Screening System

A Flask-based web application that screens PDF resumes against job descriptions, extracts candidate contact information, identifies matching and missing skills, and calculates a resume matching percentage.

## Project Overview

The AI-Based Resume Screening System is an ATS-style recruitment tool developed using Python and Flask. It helps recruiters evaluate resumes by comparing the skills mentioned in a candidate's resume with the skills required in a job description.

The application extracts text from PDF resumes, identifies recognized skills using regular expressions, calculates a matching score, and stores screening results in an SQLite database.

## Features

- Upload and process PDF resumes.
- Extract candidate email addresses and phone numbers.
- Extract text from PDF documents.
- Identify required skills from job descriptions.
- Display matched and missing skills.
- Calculate resume matching percentages.
- Prevent duplicate screening records for the same candidate and resume filename.
- Store candidate details and screening results in SQLite.
- View candidate screening history.
- Search candidates by name or email.
- Filter candidates based on minimum matching scores.
- Display candidate rankings.
- View dashboard statistics, including total candidates, average score and highest score.
- Compare the top five candidates using visual score bars.
- Export candidate screening reports as CSV files.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Flask | Web application framework |
| SQLite | Database management |
| PyPDF2 | PDF text extraction |
| Regular Expressions | Skill, email and phone extraction |
| HTML | Webpage structure |
| CSS | User interface styling |
| JavaScript | Candidate search and score filtering |
| CSV | Candidate report export |
| Git and GitHub | Version control |

## How the System Works

1. The recruiter enters the candidate's name.
2. The recruiter uploads a PDF resume.
3. The recruiter enters the job description.
4. The application extracts text from the PDF.
5. Email and phone numbers are identified using regular expressions.
6. Required skills are identified from the job description.
7. The system compares the required skills with the resume content.
8. A matching percentage is calculated.
9. Candidate details and screening results are stored in SQLite.
10. The recruiter can view candidate history, dashboard statistics and download a CSV report.

## Project Structure

```text
AI-Resume-Screening-System/
│
├── app.py
├── requirements.txt
├── README.md
├── resumes.db
│
├── uploads/
│
├── templates/
│   ├── index.html
│   ├── dashboard.html
│   └── candidates.html
│
└── static/
    └── style.css
```

Note: The database and uploaded resumes are generated while using the application and are excluded from GitHub through `.gitignore`.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/JenySherlynRaj/AI-Resume-Screening-System.git
```

### 2. Open the project folder

```bash
cd AI-Resume-Screening-System
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install the required libraries

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

Open the application in your browser:

`http://127.0.0.1:5000/`

## Application Pages

| Page | URL | Purpose |
|---|---|---|
| Resume Screening | `/` | Upload and screen resumes |
| Candidate History | `/candidates` | View, search and filter candidates |
| Dashboard | `/dashboard` | View recruitment statistics |
| CSV Export | `/export` | Download candidate screening reports |

## Matching Percentage Calculation

The application calculates the matching percentage using:

```python
match_percentage = (
    len(matched_skills) / len(required_skills)
) * 100
```

For example, if a job description requires 10 recognized skills and a resume contains 8 of them:

```text
Matching Percentage = (8 / 10) × 100
                    = 80%
```

## Current Limitations

- Skill matching is based on predefined keywords and regular expressions.
- The application does not currently use a trained machine learning or natural language processing model.
- Only PDF resumes are supported.
- The matching score measures recognized skill overlap, not a candidate's complete suitability for a job.

## Future Enhancements

- Integrate NLP techniques for improved resume understanding.
- Add machine learning-based candidate ranking.
- Support additional resume formats such as DOCX.
- Improve candidate evaluation using experience and education details.
- Add recruiter authentication and role-based access.
- Develop more advanced analytics and reporting.

## Author

**Jeny Sherlyn Raj M**

GitHub: [JenySherlynRaj](https://github.com/JenySherlynRaj)

Project Repository: [AI-Based Resume Screening System](https://github.com/JenySherlyn