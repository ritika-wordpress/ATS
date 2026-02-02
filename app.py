import streamlit as st
import pdfplumber
import docx
import re
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from ravendb_service import save_or_update_candidate
from email_sender import send_resume


# ==================== Load Model (Offline) ====================
@st.cache_resource(show_spinner="Loading embedding model (offline)...")
def load_model():
    return SentenceTransformer(
        "./models/all-MiniLM-L6-v2",
        local_files_only=True
    )

model = load_model()


# ==================== Text Extraction ====================
def extract_text_from_pdf(file):
    try:
        with pdfplumber.open(file) as pdf:
            return " ".join(page.extract_text() or "" for page in pdf.pages)
    except Exception:
        return ""


def extract_text_from_docx(file):
    try:
        doc = docx.Document(file)
        return "\n".join(p.text for p in doc.paragraphs)
    except Exception:
        return ""


def extract_text(file):
    name = file.name.lower()
    if name.endswith(".pdf"):
        return extract_text_from_pdf(file)
    if name.endswith(".docx"):
        return extract_text_from_docx(file)
    return ""


# ==================== Email Extraction ====================
def extract_email(text):
    pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    matches = re.findall(pattern, text)
    return matches[0].lower() if matches else None


# ==================== Streamlit UI ====================
st.set_page_config(page_title="ATS Resume Matcher", layout="wide")
st.title("📄 ATS Resume Matcher")

st.subheader("Upload Job Descriptions (PDF)")
jd_files = st.file_uploader(
    "Upload JD PDFs",
    type="pdf",
    accept_multiple_files=True
)

st.subheader("Upload Resumes (PDF / DOCX)")
resume_files = st.file_uploader(
    "Upload Resumes",
    type=["pdf", "docx"],
    accept_multiple_files=True
)

threshold = st.slider(
    "Email trigger similarity threshold",
    min_value=0.0,
    max_value=1.0,
    value=0.6,
    step=0.05
)

submit = st.button("🚀 Process Resumes")


# ==================== Matching Logic ====================
if submit:
    if not jd_files or not resume_files:
        st.error("Please upload both Job Descriptions and Resumes.")
        st.stop()

    # ---------- Process Job Descriptions ----------
    jd_texts = []
    jd_emails = []

    for jd in jd_files:
        text = extract_text(jd)
        jd_texts.append(text)
        jd_emails.append(extract_email(text))

    jd_embeddings = model.encode(jd_texts)

    results = []

    # ---------- Process Resumes ----------
    for resume_file in resume_files:
        resume_text = extract_text(resume_file)
        email = extract_email(resume_text)

        if not email:
            st.warning(f"No email found in {resume_file.name}. Skipping.")
            continue

        resume_embedding = model.encode(resume_text)

        scores = cosine_similarity(
            [resume_embedding],
            jd_embeddings
        )[0]

        best_jd_idx = int(scores.argmax())   # 🔥 FIX
        best_score = float(scores[best_jd_idx])


        # ---------- Save to RavenDB ----------
        save_or_update_candidate(
            email=email,
            resume_text=resume_text,
            best_jd_idx=best_jd_idx,
            resume_file=resume_file
        )

        results.append(
            (
                resume_file.name,
                email,
                best_score,
                jd_emails[best_jd_idx]
            )
        )

        # ---------- Email Trigger ----------
        if best_score >= threshold and jd_emails[best_jd_idx]:
            send_resume(jd_emails[best_jd_idx], resume_file)

    # ==================== Results ====================
    st.subheader("📊 Matching Results")

    if not results:
        st.info("No valid resumes processed.")
    else:
        for name, email, score, jd_email in results:
            st.markdown(
                f"""
                **📄 Resume:** {name}  
                **📧 Candidate Email:** {email}  
                **🎯 Match Score:** {round(score * 100, 2)}%  
                **📩 JD Contact:** {jd_email or 'Not found'}
                ---
                """
            )
