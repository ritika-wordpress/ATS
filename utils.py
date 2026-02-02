import re

EMAIL_REGEX = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
def extract_email(text):
    emails = re.findall(EMAIL_REGEX, text)
    return emails[0] if emails else None