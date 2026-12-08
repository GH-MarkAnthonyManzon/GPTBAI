import chromadb
import ollama
CHAT_MODEL = "llama3.1:8b"
EMBED_MODEL = "nomic-embed-text"
NUM_CTX = 8192 # Ollama's default context is small; raise it so retrieved chunks fit
_client = chromadb.PersistentClient(path="./chroma_db")
collection = _client.get_or_create_collection(
"docs", metadata={"hnsw:space": "cosine"}
)

def embed(texts: list[str]) -> list[list[float]]:
    return ollama.embed(model=EMBED_MODEL, input=texts)["embeddings"]

# Cosine distance cutoff: chunks farther than this are treated as unrelated.
# Chroma always returns the k nearest chunks, even for off-topic questions,
# so without this the model gets (and cites) irrelevant passages. Tune with
# real questions: on-topic hits should fall below it, off-topic ones above.
MAX_DISTANCE = 0.5

def retrieve(query: str, k: int = 4, max_distance: float | None = MAX_DISTANCE) -> list[dict]:
    res = collection.query(query_embeddings=embed([query]), n_results=k)
    hits = [
        {"text": doc, "source": meta["source"], "chunk": meta["chunk"], "distance": dist}
        for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0])
    ]
    if max_distance is not None:
        hits = [h for h in hits if h["distance"] <= max_distance]
    return hits