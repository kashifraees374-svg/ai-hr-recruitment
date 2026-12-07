from sentence_transformers import SentenceTransformer
import numpy as np

MODEL_NAME = "all-MiniLM-L6-v2"

model = None


def load_model():
    """Model ko sirf ek baar load karta hai, phir reuse karta hai."""
    global model
    if model is None:
        model = SentenceTransformer(MODEL_NAME)
    return model


def get_embedding(text: str):
    """Text ko ek number-vector (embedding) mein convert karta hai."""
    current_model = load_model()
    embedding = current_model.encode(text, normalize_embeddings=True)
    return embedding


def calculate_similarity(embedding_1, embedding_2) -> float:
    """Do embeddings ke beech similarity nikalta hai (0 se 1 ke beech)."""
    similarity = np.dot(embedding_1, embedding_2)
    return float(similarity)