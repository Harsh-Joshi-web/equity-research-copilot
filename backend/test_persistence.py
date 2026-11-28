
from pathlib import Path

from document_loader import extract_pdf_text
from chunker import create_chunks
from embeddings import generate_embeddings

from vector_store import (
    add_to_vector_store,
    load_vector_store,
    search_index,
    INDEX_PATH,
    METADATA_PATH
)


UPLOAD_DIR = (
    Path(__file__).resolve().parent
    / "data"
    / "uploads"
)


def index_document():

    pdf_files = sorted(
        UPLOAD_DIR.glob("*.pdf")
    )

    if not pdf_files:
        print("No uploaded PDFs found")
        return

    print("\nAvailable PDFs:")

    for number, file_path in enumerate(
        pdf_files,
        start=1
    ):
        print(f"{number}. {file_path.name}")

    selection = int(
        input("\nSelect PDF number: ")
    )

    if not 1 <= selection <= len(pdf_files):
        raise ValueError("Invalid PDF selection")

    file_path = pdf_files[selection - 1]

    # Check whether this document is already indexed
    _, existing_chunks = load_vector_store()

    if any(
        chunk["document_id"] == file_path.stem
        for chunk in existing_chunks
    ):
        print("This document is already indexed")
        return

    company = input("Company name: ").strip()

    fiscal_year = int(
        input("Fiscal year: ")
    )

    filename = input(
        "Original filename: "
    ).strip()

    if not company or not filename:
        raise ValueError(
            "Company and filename are required"
        )

    if not 1900 <= fiscal_year <= 2100:
        raise ValueError("Invalid fiscal year")

    # Extract PDF text
    pages = extract_pdf_text(file_path)

    print(f"\nExtracted pages: {len(pages)}")

    # Generate chunks
    chunks = create_chunks(
        pages=pages,
        document_id=file_path.stem,
        company=company,
        fiscal_year=fiscal_year,
        filename=filename
    )

    print(f"New chunks: {len(chunks)}")

    # Generate document embeddings
    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(texts)

    print(f"Embedding shape: {embeddings.shape}")

    # Add to persistent vector store
    index, all_chunks = add_to_vector_store(
        embeddings=embeddings,
        new_chunks=chunks
    )

    print("\nDocument indexed successfully")

    print(f"New vectors: {len(embeddings)}")
    print(f"Total vectors: {index.ntotal}")
    print(f"Total metadata records: {len(all_chunks)}")

    print(f"\nIndex saved at: {INDEX_PATH}")
    print(f"Metadata saved at: {METADATA_PATH}")


def inspect_vector_store():

    index, chunks = load_vector_store()

    if index is None:
        print("No existing vector store found")
        return

    document_ids = {
        chunk["document_id"]
        for chunk in chunks
    }

    print("\nVector store details:")

    print(f"Index dimensions: {index.d}")
    print(f"Total vectors: {index.ntotal}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Total documents: {len(document_ids)}")

    print("\nIndexed documents:")

    documents = {}

    for chunk in chunks:

        document_id = chunk["document_id"]

        if document_id not in documents:

            documents[document_id] = {
                "company": chunk["company"],
                "fiscal_year": chunk["fiscal_year"],
                "filename": chunk["filename"],
                "total_chunks": 0
            }

        documents[document_id]["total_chunks"] += 1

    for document_id, document in documents.items():

        print("\n" + "-" * 50)

        print(f"Document ID: {document_id}")

        for key, value in document.items():
            print(f"{key}: {value}")

    print("\nStorage size:")

    print(
        f"FAISS index: "
        f"{INDEX_PATH.stat().st_size / 1024:.2f} KB"
    )

    print(
        f"Metadata: "
        f"{METADATA_PATH.stat().st_size / 1024:.2f} KB"
    )


def search_documents():

    index, chunks = load_vector_store()

    if index is None:
        print("No existing vector store found")
        return

    while True:

        question = input(
            "\nEnter your question (or exit): "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        # Only generate the query embedding
        query_embedding = generate_embeddings(
            [question]
        )

        results = search_index(
            index=index,
            query_embedding=query_embedding,
            chunks=chunks,
            top_k=3
        )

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

            print(f"Company: {result['company']}")
            print(f"Fiscal year: {result['fiscal_year']}")
            print(f"Page: {result['page_number']}")
            print(f"Chunk ID: {result['chunk_id']}")

            print("-" * 60)

            print(result["text"])


def main():

    print("\nPersistent Vector Store Test")

    print("1. Index a PDF")
    print("2. Inspect existing vector store")
    print("3. Search existing documents")
    print("4. Exit")

    while True:

        choice = input(
            "\nSelect an option: "
        ).strip()

        try:

            if choice == "1":
                index_document()

            elif choice == "2":
                inspect_vector_store()

            elif choice == "3":
                search_documents()

            elif choice == "4":
                break

            else:
                print("Invalid option")

        except (ValueError, OSError, RuntimeError, KeyError) as error:
            print(f"Operation failed: {error}")


if __name__ == "__main__":
    main()
