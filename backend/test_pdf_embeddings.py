
from pathlib import Path

import numpy as np

from document_loader import extract_pdf_text
from chunker import create_chunks
from embeddings import (
    generate_embeddings,
    get_embedding_model,
    get_token_count
)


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

    # Select the most recently modified PDF
    file_path = max(
        pdf_files,
        key=lambda path: path.stat().st_mtime
    )

    print(f"Selected PDF: {file_path.name}")

    # Step 1: Extract text
    pages = extract_pdf_text(file_path)

    print(f"Extracted pages: {len(pages)}")

    # Step 2: Create chunks
    chunks = create_chunks(
        pages=pages,
        document_id=file_path.stem,
        company="Demo Manufacturing Limited",
        fiscal_year=2025,
        filename="sample_equity_annual_report.pdf"
    )

    print(f"Total chunks: {len(chunks)}")

    # Step 3: Extract chunk text
    texts = [chunk["text"] for chunk in chunks]

    # Step 4: Validate token counts
    model = get_embedding_model()

    print("\nToken validation:")

    for index, text in enumerate(texts):

        token_count = get_token_count(text)

        print(
            f"Chunk {index}: "
            f"{len(text)} characters, "
            f"{token_count} tokens"
        )

    print(f"\nModel token limit: {model.max_seq_length}")

    # Step 5: Generate embeddings
    embeddings = generate_embeddings(texts)

    # Step 6: Validate embeddings
    print("\nEmbedding results:")

    print("Embedding shape:", embeddings.shape)
    print("Data type:", embeddings.dtype)
    print("Total vectors:", len(embeddings))

    expected_shape = (
        len(chunks),
        model.get_sentence_embedding_dimension()
    )

    assert embeddings.shape == expected_shape
    assert embeddings.dtype == np.float32
    assert np.isfinite(embeddings).all()

    vector_norms = np.linalg.norm(
        embeddings,
        axis=1
    )

    assert np.allclose(
        vector_norms,
        1.0,
        atol=1e-5
    )

    print("\nAll embedding validations passed")

    # Step 7: Inspect the first chunk and vector
    print("\nFirst chunk metadata:")

    for key, value in chunks[0].items():

        if key != "text":
            print(f"{key}: {value}")

    print("\nFirst chunk text:")
    print(chunks[0]["text"])

    print("\nFirst 10 embedding values:")
    print(embeddings[0][:10])

    print("\nVector magnitudes:")
    print(vector_norms)


if __name__ == "__main__":
    main()
