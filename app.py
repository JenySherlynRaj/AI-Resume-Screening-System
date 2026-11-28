

import os
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

@app.route("/", methods=["GET", "POST"])
def home():

    message = ""

    if request.method == "POST":

        resume = request.files["resume"]
        job_description = request.form["job_description"]

        if resume and resume.filename.endswith(".pdf"):

            filename = secure_filename(resume.filename)
            resume.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

            message = "Resume uploaded successfully!"

        else:
            message = "Please upload a PDF resume."

    return render_template("index.html", message=message)

if __name__ == "__main__":
    app.run(debug=True)
