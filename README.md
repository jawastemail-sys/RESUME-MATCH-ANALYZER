# Resume Match Analyzer

A privacy-conscious resume-to-job-description comparison app with a modern, responsive interface. Upload a PDF, DOCX, or TXT resume, paste a job description, and get an estimated match score, skill overlap, missing skills, and practical tailoring suggestions.

## Features

- Responsive modern UI with drag-and-drop resume upload.
- Supports PDF, DOCX, and TXT files.
- Match score blends keyword text similarity with detected skill coverage.
- Displays matched skills, skills mentioned in the job description but not detected in the resume, and improvement suggestions.
- No external AI API key required.
- Uploaded file is stored temporarily during analysis and deleted after the request.
- 8 MB upload limit.

## Tech stack

- Python + Flask
- HTML, CSS, vanilla JavaScript
- pypdf for PDF text extraction
- python-docx for Word document text extraction

## Requirements

- Python 3.10+
- pip

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/resume-match-analyzer.git
cd resume-match-analyzer
```

### 2. Create and activate a virtual environment

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the app

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

Stop the development server with `Ctrl+C`.

## Project structure

```text
resume-match-analyzer/
├── app.py
├── analyzer.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── app.js
    └── style.css
```

## How the score works

The score is a lightweight heuristic, not an ATS simulator or a hiring prediction.

- **Text similarity (55%)**: cosine similarity between filtered word-frequency vectors from the resume and job description.
- **Skill coverage (45%)**: percentage of skills detected in the job description that are also detected in the resume.
- If no supported skills are detected in the job description, the text similarity score is used by itself.

The skill vocabulary and aliases are defined in `analyzer.py` and can be extended for your target industries.

## Limitations

- Image-only/scanned PDFs do not contain extractable text and are not OCR-processed.
- Skill detection uses a finite built-in vocabulary; it may miss synonyms, context, or skills outside that list.
- A high score does not guarantee an interview, and a low score does not mean you are unqualified.
- The app provides writing guidance only. Never add a skill or experience that you cannot substantiate.

## Privacy and security notes

- The uploaded file is written to a temporary file while the request is processed and deleted in a `finally` block.
- The app does not save resumes or job descriptions to a database.
- For public deployment, use a production WSGI server, set a strong `SECRET_KEY`, configure HTTPS, and add rate limiting and appropriate privacy disclosures.
- Do not use Flask's development server for production.

## Customization

- Add or edit skill aliases in `SKILL_ALIASES` in `analyzer.py`.
- Change score weighting in `analyze_resume()` in `analyzer.py`.
- Update the visual design in `static/style.css`.

## License

Distributed under the MIT License. See `LICENSE`.
