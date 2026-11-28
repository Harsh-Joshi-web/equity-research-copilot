
from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading embedding model...")

model = SentenceTransformer(
    MODEL_NAME,
    device="cpu"
)

print("Model loaded successfully")

sentences = [
    "The company's revenue increased by 15%.",
    "The business reported 15% sales growth.",
    "The weather is pleasant today."
]

embeddings = model.encode(
    sentences,
    convert_to_numpy=True,
    normalize_embeddings=True
)

print("\nEmbedding shape:", embeddings.shape)

print(
    "Embedding dimension:",
    model.get_sentence_embedding_dimension()
)

print(
    "Maximum sequence length:",
    model.max_seq_length
)

print("\nFirst 10 values of the first embedding:")
print(embeddings[0][:10])

print("\nSimilarity scores:")

similarity_scores = embeddings @ embeddings.T

print(similarity_scores)

question = "How much did the company's sales increase?"

question_embedding = model.encode(
    [question],
    convert_to_numpy=True,
    normalize_embeddings=True
)

scores = question_embedding @ embeddings.T

print("\nQuestion:", question)

for index, score in enumerate(scores[0]):
    print(f"\nSentence: {sentences[index]}")
    print(f"Similarity: {score:.4f}")

best_index = scores[0].argmax()

print("\nMost relevant sentence:")
print(sentences[best_index])