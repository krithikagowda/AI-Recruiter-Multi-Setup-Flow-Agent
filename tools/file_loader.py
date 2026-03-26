from pathlib import Path

import pdfplumber


def load_resume(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()

    if ext == ".txt":
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    if ext == ".pdf":
        parts: list[str] = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                chunk = page.extract_text()
                if chunk:
                    parts.append(chunk.strip())
        return "\n\n".join(parts).strip()

    if ext == ".docx":
        from docx import Document

        doc = Document(file_path)
        return "\n".join(p.text for p in doc.paragraphs if p.text).strip()

    return ""
