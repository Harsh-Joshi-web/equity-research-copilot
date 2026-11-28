
from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 32


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:

    print("Loading embedding model...")

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    print("Embedding model loaded successfully")

    return model


def get_token_count(text: str) -> int:

    model = get_embedding_model()

    tokens = model.tokenizer.encode(
        text,
        add_special_tokens=True,
        truncation=False
    )

    return len(tokens)


def generate_embeddings(texts: list[str]) -> np.ndarray:

    if not texts:
        raise ValueError("No texts provided for embedding")

    model = get_embedding_model()

    # Validate token limits before generating embeddings
    for index, text in enumerate(texts):

        if not text.strip():
            raise ValueError(
                f"Text at index {index} is empty"
            )

        token_count = get_token_count(text)

        if token_count > model.max_seq_length:
            raise ValueError(
                f"Text at index {index} contains "
                f"{token_count} tokens, exceeding the "
                f"model limit of {model.max_seq_length}"
            )

    # Generate embeddings in batches
    embeddings = model.encode(
        texts,
        batch_size=BATCH_SIZE,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings.astype(np.float32, copy=False)
