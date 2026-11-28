
import hashlib
import json
from pathlib import Path

import faiss
import numpy as np

from embeddings import MODEL_NAME


VECTOR_STORE_DIR = (
    Path(__file__).resolve().parent
    / "data"
    / "vector_store"
)

INDEX_PATH = VECTOR_STORE_DIR / "index.faiss"
METADATA_PATH = VECTOR_STORE_DIR / "metadata.json"


def validate_embeddings(
    embeddings: np.ndarray
) -> np.ndarray:

    if embeddings.ndim != 2:
        raise ValueError("Embeddings must be a 2D array")

    if embeddings.shape[0] == 0 or embeddings.shape[1] == 0:
        raise ValueError("No valid embeddings provided")

    embeddings = np.ascontiguousarray(
        embeddings,
        dtype=np.float32
    )

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain invalid values")

    if not np.allclose(
        np.linalg.norm(embeddings, axis=1),
        1.0,
        atol=1e-5
    ):
        raise ValueError("Embeddings must be normalized")

    return embeddings


def create_index(
    embeddings: np.ndarray
) -> faiss.IndexFlatIP:

    embeddings = validate_embeddings(embeddings)

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def calculate_file_hash(file_path: Path) -> str:

    hasher = hashlib.sha256()

    with file_path.open("rb") as file:

        for block in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):
            hasher.update(block)

    return hasher.hexdigest()


def save_vector_store(
    index: faiss.IndexFlatIP,
    chunks: list[dict]
) -> None:

    if index.ntotal != len(chunks):
        raise ValueError("Index and metadata count mismatch")

    VECTOR_STORE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_index_path = INDEX_PATH.with_suffix(".faiss.tmp")

    temp_metadata_path = METADATA_PATH.with_suffix(
        ".json.tmp"
    )

    try:

        # Save FAISS index to a temporary file
        faiss.write_index(
            index,
            str(temp_index_path)
        )

        # Prepare metadata
        metadata = {
            "schema_version": 1,
            "embedding_model": MODEL_NAME,
            "embedding_dimension": index.d,
            "normalized_embeddings": True,
            "index_type": "IndexFlatIP",
            "total_chunks": len(chunks),
            "index_sha256": calculate_file_hash(
                temp_index_path
            ),
            "chunks": chunks
        }

        # Save metadata to a temporary file
        with temp_metadata_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                metadata,
                file,
                indent=2,
                ensure_ascii=False
            )

        # Replace existing files
        temp_index_path.replace(INDEX_PATH)
        temp_metadata_path.replace(METADATA_PATH)

    finally:

        temp_index_path.unlink(missing_ok=True)
        temp_metadata_path.unlink(missing_ok=True)

    print("Vector store saved successfully")


def load_vector_store() -> tuple[
    faiss.IndexFlatIP | None,
    list[dict]
]:

    index_exists = INDEX_PATH.exists()
    metadata_exists = METADATA_PATH.exists()

    # First execution: no existing vector store
    if not index_exists and not metadata_exists:
        return None, []

    # Detect incomplete storage
    if not index_exists or not metadata_exists:
        raise ValueError(
            "Vector store is incomplete"
        )

    # Load metadata
    with METADATA_PATH.open(
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    # Validate stored configuration
    if metadata["schema_version"] != 1:
        raise ValueError(
            "Unsupported metadata schema version"
        )

    if metadata["embedding_model"] != MODEL_NAME:
        raise ValueError(
            "Embedding model mismatch"
        )

    if metadata["index_type"] != "IndexFlatIP":
        raise ValueError(
            "Unsupported FAISS index type"
        )

    if metadata["normalized_embeddings"] is not True:
        raise ValueError(
            "Stored embeddings must be normalized"
        )

    # Verify index file integrity
    actual_hash = calculate_file_hash(INDEX_PATH)

    if actual_hash != metadata["index_sha256"]:
        raise ValueError(
            "FAISS index integrity check failed"
        )

    # Load FAISS index
    index = faiss.read_index(str(INDEX_PATH))

    if not isinstance(index, faiss.IndexFlatIP):
        raise ValueError("Invalid FAISS index type")

    chunks = metadata["chunks"]

    if not isinstance(chunks, list):
        raise ValueError("Invalid chunk metadata")

    # Validate dimensions
    if index.d != metadata["embedding_dimension"]:
        raise ValueError(
            "Embedding dimension mismatch"
        )

    # Validate vector and metadata counts
    if index.ntotal != len(chunks):
        raise ValueError(
            "Index and metadata count mismatch"
        )

    if metadata["total_chunks"] != len(chunks):
        raise ValueError(
            "Invalid metadata chunk count"
        )

    print("Vector store loaded successfully")

    return index, chunks


def add_to_vector_store(
    embeddings: np.ndarray,
    new_chunks: list[dict]
) -> tuple[faiss.IndexFlatIP, list[dict]]:

    embeddings = validate_embeddings(embeddings)

    if len(embeddings) != len(new_chunks):
        raise ValueError(
            "Embedding and chunk count mismatch"
        )

    # Load previously stored data
    index, existing_chunks = load_vector_store()

    # Prevent indexing the same chunk ID twice
    existing_ids = {
        chunk["chunk_id"]
        for chunk in existing_chunks
    }

    new_ids = [
        chunk["chunk_id"]
        for chunk in new_chunks
    ]

    if len(set(new_ids)) != len(new_ids):
        raise ValueError(
            "Duplicate chunk IDs in new document"
        )

    if existing_ids.intersection(new_ids):
        raise ValueError(
            "One or more chunks are already indexed"
        )

    if index is None:

        # First document
        index = create_index(embeddings)

    else:

        # Subsequent documents
        if index.d != embeddings.shape[1]:
            raise ValueError(
                "Embedding dimension mismatch"
            )

        index.add(embeddings)

    # Preserve vector and metadata ordering
    all_chunks = existing_chunks + new_chunks

    save_vector_store(
        index=index,
        chunks=all_chunks
    )

    return index, all_chunks


def search_index(
    index: faiss.IndexFlatIP,
    query_embedding: np.ndarray,
    chunks: list[dict],
    top_k: int = 3
) -> list[dict]:

    if top_k <= 0:
        raise ValueError(
            "top_k must be greater than zero"
        )

    if index.ntotal != len(chunks):
        raise ValueError(
            "Index and metadata count mismatch"
        )

    if index.ntotal == 0:
        return []

    query_embedding = validate_embeddings(
        query_embedding
    )

    if query_embedding.shape != (1, index.d):
        raise ValueError(
            "Invalid query embedding shape"
        )

    top_k = min(top_k, index.ntotal)

    scores, indices = index.search(
        query_embedding,
        top_k
    )

    results = []

    for score, vector_index in zip(
        scores[0],
        indices[0]
    ):

        if vector_index == -1:
            continue

        chunk = chunks[int(vector_index)]

        results.append({
            **chunk,
            "similarity_score": float(score)
        })

    return results
