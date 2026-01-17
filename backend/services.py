import os
import base64
import requests
import torch
import open_clip
import chromadb
from dotenv import load_dotenv
from fastapi import HTTPException
import io
from huggingface_hub import InferenceClient
from PIL import Image

# Load environment variables
load_dotenv()

# --- Hugging Face API Setup ---
HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL_NAME = "stabilityai/stable-diffusion-xl-base-1.0"

def generate_image_service(prompt: str):
    """
    Generates an image using both text and image RAG for inspiration.
    Uses the text RAG for contextual info and image RAG for stylistic grounding.
    """
    if not HF_API_KEY:
        raise HTTPException(status_code=500, detail="Missing HF_API_KEY in environment variables.")

    try:
        # --- Step 1: Image-based retrieval (existing)
        retrieved_images = retrieve_images_service(prompt)
        crafts = {r["craft"].lower() for r in retrieved_images["results"]}
        known_crafts = {"gond", "kalamkari", "kasuti"}

        # Determine which known crafts were mentioned or retrieved
        mentioned_crafts = [c for c in known_crafts if c in prompt.lower()]
        relevant_crafts = mentioned_crafts or list(crafts)

        # --- Step 2: Text-based retrieval (new)
        text_contexts = []
        try:
            text_collection = client.get_collection("textiles")
            for craft in relevant_crafts:
                text_result = text_collection.query(
                    query_texts=[craft],
                    n_results=1
                )
                if text_result["documents"] and len(text_result["documents"][0]) > 0:
                    snippet = text_result["documents"][0][0]
                    text_contexts.append(snippet)
        except Exception as e:
            print(f"⚠️ Text RAG retrieval failed: {e}")

        context_text = " ".join(text_contexts).strip()

        # --- Step 3: Combine prompt dynamically
        if relevant_crafts and context_text:
            combined_prompt = (
                f"{prompt}. Inspired by {', '.join(relevant_crafts)} textile crafts. "
                f"Context: {context_text}"
            )
        elif relevant_crafts:
            combined_prompt = f"{prompt}. Inspired by {', '.join(relevant_crafts)} textile crafts."
        else:
            combined_prompt = prompt

        print("🧵 Final prompt:", combined_prompt)

        # --- Step 4: Generate image via Hugging Face
        client_hf = InferenceClient(api_key=HF_API_KEY)
        image: Image.Image = client_hf.text_to_image(
            combined_prompt,
            model=HF_MODEL_NAME,
        )

        # Convert image to bytes
        img_bytes = io.BytesIO()
        image.save(img_bytes, format="PNG")
        img_bytes = img_bytes.getvalue()

        return img_bytes

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation failed: {e}")



# --- Chroma + CLIP Setup for Retrieval ---
CHROMA_PATH = "textile_db"
COLLECTION_NAME = "textile_images"
MODEL_NAME = "ViT-B-32"
PRETRAINED = "laion2B-s34B-b79K"

client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_collection(COLLECTION_NAME)

device = "cuda" if torch.cuda.is_available() else "cpu"
model, _, preprocess = open_clip.create_model_and_transforms(MODEL_NAME, pretrained=PRETRAINED)
model = model.to(device)
model.eval()

def retrieve_images_service(query: str):
    """
    Retrieves most similar images from ChromaDB given a text query.
    """
    tokens = open_clip.tokenize([query]).to(device)
    with torch.no_grad():
        text_features = model.encode_text(tokens)
        text_features = text_features / text_features.norm(dim=-1, keepdim=True)
    embedding = text_features.cpu().to(torch.float32).numpy()

    results = collection.query(query_embeddings=embedding.tolist(), n_results=5)

    output = []
    for id_, meta in zip(results["ids"][0], results["metadatas"][0]):
        output.append({
            "id": id_,
            "craft": meta.get("craft", "unknown"),
            "path": meta.get("path", ""),
        })
    return {"results": output}
