import chromadb
from chromadb.utils import embedding_functions
import os

# -------------------------
# Chroma setup (unchanged)
# -------------------------
client = chromadb.PersistentClient(path="textile_db")

embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="textiles",
    embedding_function=embedding_function
)

# -------------------------
# Optional: Clear old data (RUN ONCE)
# -------------------------
try:
    all_items = collection.get()
    if all_items and all_items.get("ids"):
        collection.delete(ids=all_items["ids"])
        print(f"🧹 Cleared {len(all_items['ids'])} old records.")
except Exception as e:
    print("⚠️ Skipping cleanup:", e)

# -------------------------
# Load textile files
# -------------------------
data_dir = "textile_data"

texts, ids, metadatas = [], [], []

for root, _, files in os.walk(data_dir):
    for filename in files:
        if not filename.endswith(".txt"):
            continue

        file_path = os.path.join(root, filename)

        # 🔑 Determine style
        if root == data_dir:
            # Case 1: loose file → paithani.txt → paithani
            style = os.path.splitext(filename)[0].lower()
        else:
            # Case 2: inside folder → textile_data/gond/file.txt → gond
            style = os.path.basename(root).lower()

        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read().strip()

        if not text:
            continue  # skip empty files

        texts.append(text)
        ids.append(f"text_{style}_{filename}")
        metadatas.append({
            "style": style,
            "type": "text",
            "authority": True
        })


print(f"📄 Found {len(texts)} textile descriptions")

if not texts:
    raise RuntimeError("❌ No valid textile files found. Check textile_data directory.")

# -------------------------
# Add to ChromaDB
# -------------------------
collection.add(
    documents=texts,
    ids=ids,
    metadatas=metadatas
)

print("✅ Textile data successfully loaded into ChromaDB")
