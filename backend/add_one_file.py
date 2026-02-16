import chromadb
from chromadb.utils import embedding_functions
import os

# --- Setup ---
client = chromadb.PersistentClient(path="textile_db")

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="textiles",
    embedding_function=embedding_function
)

# --- Path handling (bulletproof) ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(BASE_DIR, "textile_data", "paithani.txt")

# --- Read file ---
with open(file_path, "r", encoding="utf-8") as f:
    text = f.read().strip()

if not text:
    raise ValueError("File is empty")

# --- Prepare record ---
doc_id = "paithani"  # stable ID (important!)
metadata = {
    "style": "paithani",
    "authority": True,
    "filename": "paithani.txt"
}

# --- Prevent duplicates ---
existing = collection.get(ids=[doc_id])
if existing and existing.get("ids"):
    print("⚠️ Paithani already exists. Skipping insert.")
else:
    collection.add(
        documents=[text],
        ids=[doc_id],
        metadatas=[metadata]
    )
    print("✅ Paithani added successfully.")
