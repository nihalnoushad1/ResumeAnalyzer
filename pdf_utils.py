import re
import pdfplumber
from config import MIN_TEXT_LENGTH


def extract_text(pdf_file):
    try:
        with pdfplumber.open(pdf_file) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        text = re.sub(r'\s+', ' ', "\n".join(pages)).strip()
        return text if len(text) > MIN_TEXT_LENGTH else None
    except Exception:
        return None
