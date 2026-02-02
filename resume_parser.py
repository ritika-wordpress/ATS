import fitz, docx
from utils import extract_email

def parse_resume(file):
    text = ""
    if file.name.endswith(".pdf"):
        doc = fitz.open(stream=file.read(), filetype="pdf")
        text = "".join(page.get_text() for page in doc)
    else:
        d = docx.Document(file)
        text = "\n".join(p.text for p in d.paragraphs)
    return {"text": text, "email": extract_email(text)}