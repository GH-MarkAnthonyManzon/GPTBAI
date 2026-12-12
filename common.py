# common.py
import chromadb
import ollama

CHAT_MODEL = "llama3.1:8b"
EMBED_MODEL = "nomic-embed-text"
NUM_CTX = 8192  # Ollama's default context is small; raise it so retrieved chunks fit

_client = chromadb.PersistentClient(path="./chroma_db")
collection = _client.get_or_create_collection(
    "docs", metadata={"hnsw:space": "cosine"}
)

def embed(texts: list[str]) -> list[list[float]]:
    return ollama.embed(model=EMBED_MODEL, input=texts)["embeddings"]

def retrieve(query: str, k: int = 4) -> list[dict]:
    res = collection.query(query_embeddings=embed([query]), n_results=k)
    return [
        {"text": doc, "source": meta["source"], "chunk": meta["chunk"], "distance": dist}
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]
