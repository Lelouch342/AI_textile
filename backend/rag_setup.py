import chromadb
from chromadb.utils import embedding_functions
import os

client = chromadb.PersistentClient(path="textile_db")

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="textiles",
    embedding_function=embedding_function
)

# 🧹 Clear old records
try:
    all_items = collection.get()
    if all_items and "ids" in all_items and len(all_items["ids"]) > 0:
        collection.delete(ids=all_items["ids"])
        print(f"🧹 Cleared {len(all_items['ids'])} old records.")
except Exception as e:
    print("⚠️ Skipping cleanup:", e)

data_dir = "textile_data"
texts, ids, metadatas = [], [], []

# ✅ Walk through all subfolders recursively
for root, _, files in os.walk(data_dir):
    for filename in files:
        if filename.endswith(".txt"):
            file_path = os.path.join(root, filename)
            craft_name = os.path.basename(root)  # e.g., "gond" or "kalamkari"
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read().strip()
                texts.append(text)
                ids.append(file_path)
                metadatas.append({"filename": filename, "craft": craft_name})

# ➕ Add to collection
collection.add(documents=texts, ids=ids, metadatas=metadatas)

print(f"✅ Loaded {len(texts)} craft descriptions into ChromaDB (including nested ones).")
