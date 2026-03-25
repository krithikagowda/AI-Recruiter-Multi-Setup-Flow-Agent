import pdfplumber
from docx import Document

def load_resume(file_path):

    if file_path.endswith(".txt"):
        with open(file_path, "r") as f:
            return f.read()

    elif file_path.endswith(".pdf"):
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text

    elif file_path.endswith(".docx"):
        doc = Document(file_path)
        return "\n".join([p.text for p in doc.paragraphs])

    else:
        return ""