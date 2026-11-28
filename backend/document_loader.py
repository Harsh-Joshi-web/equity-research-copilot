
from pathlib import Path

import pymupdf

def extract_pdf_text(file_path: str | Path) -> list[dict]:
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"PDF file not found: {file_path}"
        )

    pages = []

    try:
        with pymupdf.open(file_path) as document:

            if not document.is_pdf:
                raise ValueError("Invalid PDF document")

            if document.needs_pass:
                raise ValueError("Password-protected PDFs are not supported")

            for page_number, page in enumerate(document, start=1):

                text = page.get_text("text", sort=True).strip()

                if text:
                    pages.append({
                        "page_number": page_number,
                        "text": text
                    })

    except pymupdf.FileDataError as error:
        raise ValueError("Unable to read PDF document") from error

    if not pages:
        raise ValueError("No extractable text found in PDF")

    return pages