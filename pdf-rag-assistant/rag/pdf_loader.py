from pypdf import PdfReader
import re


def clean_text(text: str) -> str:
    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def load_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        page_text = clean_text(page_text)
        if page_text:
            text_parts.append(page_text)

    return "\n\n".join(text_parts)
