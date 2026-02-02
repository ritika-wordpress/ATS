import fitz
from utils import extract_email

def parse_jd(file):
    doc = fitz.open(stream=file.read(), filetype="pdf")
    text = "".join(page.get_text() for page in doc)
    return {"text": text, "email": extract_email(text)}