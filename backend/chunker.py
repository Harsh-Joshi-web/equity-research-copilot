from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

def create_chunks(
    pages: list[dict],
    document_id: str,
    company: str,
    fiscal_year: int,
    filename: str
) -> list[dict]:

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = []

    for page in pages:

        page_number = page["page_number"]
        text = page["text"]

        page_chunks = text_splitter.split_text(text)

        for chunk_text in page_chunks:

            chunk_index = len(chunks)

            chunks.append({
                "chunk_id": f"{document_id}_{chunk_index}",
                "document_id": document_id,
                "company": company,
                "fiscal_year": fiscal_year,
                "filename": filename,
                "page_number": page_number,
                "chunk_index": chunk_index,
                "text": chunk_text
            })

    return chunks


if __name__ == "__main__":

    from pathlib import Path
    from document_loader import extract_pdf_text

    upload_dir = (
        Path(__file__).resolve().parent
        / "data"
        / "uploads"
    )

    pdf_files = list(upload_dir.glob("*.pdf"))

    if not pdf_files:
        print("No uploaded PDFs found")

    else:
        file_path = pdf_files[0]

        pages = extract_pdf_text(file_path)

        chunks = create_chunks(
            pages=pages,
            document_id=file_path.stem,
            company="Demo Manufacturing Limited",
            fiscal_year=2025,
            filename="sample_equity_annual_report.pdf"
        )

        print(f"Total extracted pages: {len(pages)}")
        print(f"Total chunks: {len(chunks)}")

        for chunk in chunks:

            print("\n" + "=" * 60)

            print(f"Chunk ID: {chunk['chunk_id']}")
            print(f"Company: {chunk['company']}")
            print(f"Fiscal Year: {chunk['fiscal_year']}")
            print(f"Page Number: {chunk['page_number']}")
            print(f"Chunk Index: {chunk['chunk_index']}")
            print(f"Chunk Length: {len(chunk['text'])}")

            print("-" * 60)
            print(chunk["text"])
