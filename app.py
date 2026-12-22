from flask import Flask, render_template, request, jsonify
from analyzer import analyze_resume, extract_text, allowed_file
from werkzeug.utils import secure_filename
import os
import tempfile

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/analyze")
def analyze():
    job_description = request.form.get("job_description", "").strip()
    resume_file = request.files.get("resume")

    if not job_description:
        return jsonify({"error": "Please paste a job description."}), 400
    if not resume_file or not resume_file.filename:
        return jsonify({"error": "Please upload a resume file."}), 400
    if not allowed_file(resume_file.filename):
        return jsonify({"error": "Unsupported file type. Upload PDF, DOCX, or TXT."}), 400

    filename = secure_filename(resume_file.filename)
    suffix = os.path.splitext(filename)[1].lower()
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
            resume_file.save(temp)
            temp_path = temp.name
        resume_text = extract_text(temp_path, suffix)
        if len(resume_text.strip()) < 40:
            return jsonify({"error": "Not enough readable text was found. Try a text-based PDF, DOCX, or TXT file."}), 422
        result = analyze_resume(resume_text, job_description)
        result["filename"] = filename
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 422
    except Exception:
        app.logger.exception("Resume analysis failed")
        return jsonify({"error": "The file could not be processed. Please try another file."}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "File is too large. Maximum upload size is 8 MB."}), 413

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
