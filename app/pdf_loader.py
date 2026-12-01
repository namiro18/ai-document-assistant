from pypdf import PdfReader
import re

def extract_text_from_pdf(file_path: str):
    """
    Extract text from a PDF document.
    Returns a list of dictionaries containing page text.
    """

    reader = PdfReader(file_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if text and text.strip():
            pages.append({
                "page": page_number,
                "text": text
            })
    return pages

def clean_text(text: str):
    """
    Clean extracted text.
    """

    text =re.sub(r"[ \t]+", " ", text)
    text =re.sub(r"\n{3,}", "\n\n", text)
    text =text.strip()

    return text