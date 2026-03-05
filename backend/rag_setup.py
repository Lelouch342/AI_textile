import chromadb
from chromadb.utils import embedding_functions
import os
import re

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

        # 🔑 Determine craft/style
        if root == data_dir:
            style = os.path.splitext(filename)[0].lower()
        else:
            style = os.path.basename(root).lower()

        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read().strip()

        if not text:
            continue

        # -------------------------
        # Chunk by headers (##)
        # -------------------------
        sections = re.split(r"\n##\s+", text)

        for section in sections:
            if not section.strip():
                continue

            lines = section.split("\n", 1)

            header = lines[0].strip().lower().replace(" ", "_")
            content = lines[1].strip() if len(lines) > 1 else ""

            if not content:
                continue

            texts.append(content)

            ids.append(f"text_{style}_{header}_{len(ids)}")

            metadatas.append({
                "craft": style,
                "section": header,
                "type": "text",
                "authority": True
            })


print(f"📄 Found {len(texts)} textile sections")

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