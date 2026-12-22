import re
from collections import Counter
from pathlib import Path

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "into", "is", "it", "its", "of", "on", "or", "that", "the",
    "their", "this", "to", "was", "were", "will", "with", "you", "your", "we",
    "our", "they", "them", "who", "what", "when", "where", "which", "while",
    "using", "use", "work", "working", "ability", "strong", "including",
    "experience", "years", "year", "role", "team", "job", "candidate",
}
SKILL_ALIASES = {
    "javascript": ["javascript", "js"],
    "typescript": ["typescript", "ts"],
    "python": ["python"],
    "java": ["java"],
    "c++": ["c++", "cpp"],
    "c#": ["c#", "c sharp"],
    "sql": ["sql", "mysql", "postgresql", "postgres", "sqlite"],
    "machine learning": ["machine learning", "ml"],
    "deep learning": ["deep learning"],
    "natural language processing": ["natural language processing", "nlp"],
    "data analysis": ["data analysis", "data analytics"],
    "data visualization": ["data visualization", "tableau", "power bi"],
    "excel": ["excel", "spreadsheet"],
    "react": ["react", "react.js"],
    "node.js": ["node.js", "nodejs"],
    "flask": ["flask"],
    "django": ["django"],
    "fastapi": ["fastapi"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "git": ["git", "github", "gitlab"],
    "docker": ["docker", "containerization"],
    "kubernetes": ["kubernetes", "k8s"],
    "aws": ["aws", "amazon web services"],
    "azure": ["azure", "microsoft azure"],
    "gcp": ["gcp", "google cloud"],
    "rest api": ["rest api", "restful", "rest apis"],
    "communication": ["communication", "communicate"],
    "leadership": ["leadership", "team lead", "mentoring"],
    "project management": ["project management", "project planning"],
    "agile": ["agile", "scrum", "kanban"],
    "cybersecurity": ["cybersecurity", "information security"],
    "testing": ["testing", "unit tests", "pytest", "jest"],
    "linux": ["linux", "unix"],
    "statistics": ["statistics", "statistical"],
    "power bi": ["power bi"],
    "tableau": ["tableau"],
}

def _tokens(text):
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]*", text.lower())
    return [w for w in words if w not in STOP_WORDS and len(w) > 1]

def _cosine_similarity(a, b):
    ca, cb = Counter(a), Counter(b)
    if not ca or not cb:
        return 0.0
    dot = sum(value * cb.get(term, 0) for term, value in ca.items())
    norm_a = sum(v * v for v in ca.values()) ** 0.5
    norm_b = sum(v * v for v in cb.values()) ** 0.5
    return dot / (norm_a * norm_b)

def _find_skills(text):
    lower = text.lower()
    found = []
    for skill, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"
            if re.search(pattern, lower):
                found.append(skill)
                break
    return sorted(set(found))

def extract_text(file_path, suffix):
    suffix = suffix.lower()
    if suffix == ".txt":
        return Path(file_path).read_text(encoding="utf-8", errors="ignore")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(file_path)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError("Could not read this PDF. It may be encrypted, damaged, or image-only.") from exc
    if suffix == ".docx":
        try:
            from docx import Document
            doc = Document(file_path)
            paragraphs = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    paragraphs.append(" ".join(cell.text for cell in row.cells))
            return "\n".join(paragraphs)
        except Exception as exc:
            raise ValueError("Could not read this DOCX file. Please check that it is a valid Word document.") from exc
    raise ValueError("Unsupported file type.")

def allowed_file(filename):
    return Path(filename).suffix.lower() in {".pdf", ".docx", ".txt"}

def analyze_resume(resume_text, job_description):
    resume_tokens = _tokens(resume_text)
    job_tokens = _tokens(job_description)
    similarity = _cosine_similarity(resume_tokens, job_tokens)
    score = round(similarity * 100)

    resume_skills = _find_skills(resume_text)
    job_skills = _find_skills(job_description)
    matched = sorted(set(resume_skills) & set(job_skills))
    missing = sorted(set(job_skills) - set(resume_skills))
    coverage = round((len(matched) / len(job_skills)) * 100) if job_skills else 0

    # Blend broad text similarity with explicit skill coverage.
    final_score = round((score * 0.55) + (coverage * 0.45)) if job_skills else score
    job_terms = Counter(job_tokens)
    resume_terms = set(resume_tokens)
    keywords = [
        {"word": word, "count": count}
        for word, count in job_terms.most_common(30)
        if word not in resume_terms and len(word) > 2
    ][:8]

    if final_score >= 80:
        verdict = "Strong match"
        summary = "Your resume aligns well with the language and skills in this job description."
    elif final_score >= 60:
        verdict = "Good starting point"
        summary = "You have some relevant overlap. Tailor a few sections to make the fit clearer."
    elif final_score >= 40:
        verdict = "Partial match"
        summary = "There are some overlaps, but the resume could be more targeted to this role."
    else:
        verdict = "Low overlap"
        summary = "The resume currently shows limited overlap with this job description."

    suggestions = []
    if missing:
        suggestions.append("If you genuinely have them, add evidence for these requested skills: " + ", ".join(missing[:6]) + ".")
    if keywords:
        suggestions.append("Consider naturally reflecting relevant job-description terms such as: " + ", ".join(k["word"] for k in keywords[:5]) + ".")
    suggestions.append("Add measurable outcomes (for example, time saved, revenue influenced, or projects delivered) to your most relevant experience.")
    suggestions.append("Prioritize the most relevant experience and skills near the top; do not add skills you cannot substantiate.")

    return {
        "score": final_score,
        "text_similarity": score,
        "skill_coverage": coverage,
        "verdict": verdict,
        "summary": summary,
        "matched_skills": matched,
        "missing_skills": missing,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "keyword_gaps": [item["word"] for item in keywords],
        "suggestions": suggestions,
    }
