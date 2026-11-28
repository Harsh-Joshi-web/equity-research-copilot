
from pathlib import Path

from document_loader import extract_pdf_text
from chunker import create_chunks
from embeddings import generate_embeddings
from vector_store import create_index, search_index


def main():

    upload_dir = (
        Path(__file__).resolve().parent
        / "data"
        / "uploads"
    )

    pdf_files = list(upload_dir.glob("*.pdf"))

    if not pdf_files:
        print("No uploaded PDFs found")
        return

    file_path = max(
        pdf_files,
        key=lambda path: path.stat().st_mtime
    )

    print(f"Selected PDF: {file_path.name}")

    # Step 1: Extract PDF text
    pages = extract_pdf_text(file_path)

    print(f"Extracted pages: {len(pages)}")

    # Step 2: Generate chunks
    chunks = create_chunks(
        pages=pages,
        document_id=file_path.stem,
        company="Demo Manufacturing Limited",
        fiscal_year=2025,
        filename="sample_equity_annual_report.pdf"
    )

    print(f"Total chunks: {len(chunks)}")

    # Step 3: Generate embeddings
    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(texts)

    print(f"Embedding shape: {embeddings.shape}")

    # Step 4: Create FAISS index
    index = create_index(embeddings)

    print("\nFAISS index created successfully")

    print(f"Index dimensions: {index.d}")
    print(f"Total indexed vectors: {index.ntotal}")
    print(f"Index trained: {index.is_trained}")

    assert index.ntotal == len(chunks)
    assert index.d == embeddings.shape[1]

    # Step 5: Accept questions
    while True:

        question = input(
            "\nEnter your question (or exit): "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:

            # Generate query embedding
            query_embedding = generate_embeddings(
                [question]
            )

            # Retrieve relevant chunks
            results = search_index(
                index=index,
                query_embedding=query_embedding,
                chunks=chunks,
                top_k=3
            )

            print("\nRetrieved chunks:")

            for rank, result in enumerate(
                results,
                start=1
            ):

                print("\n" + "=" * 60)

                print(f"Rank: {rank}")

                print(
                    f"Similarity: "
                    f"{result['similarity_score']:.4f}"
                )

                print(f"Chunk ID: {result['chunk_id']}")
                print(f"Company: {result['company']}")
                print(f"Fiscal Year: {result['fiscal_year']}")
                print(f"Page Number: {result['page_number']}")

                print("-" * 60)

                print(result["text"])

        except ValueError as error:
            print(f"Search failed: {error}")


if __name__ == "__main__":
    main()
