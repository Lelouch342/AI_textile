import os
import io
import torch
import open_clip
import chromadb
from dotenv import load_dotenv
from fastapi import HTTPException
from huggingface_hub import InferenceClient
from PIL import Image
from craft_registry import load_craft_registry
import traceback

# ------------------------
# Environment + Registry
# ------------------------

load_dotenv()

IMAGE_CRAFTS, TEXT_CRAFTS = load_craft_registry()

print("🖼 Image crafts:", IMAGE_CRAFTS)
print("📄 Text crafts:", TEXT_CRAFTS)

HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL_NAME = "stabilityai/stable-diffusion-xl-base-1.0"

# ------------------------
# Chroma Setup
# ------------------------

CHROMA_PATH = "textile_db"

# Text collection (semantic authority)
text_client = chromadb.PersistentClient(path=CHROMA_PATH)
text_collection = text_client.get_collection("textiles")

# Image collection (visual similarity)
image_client = chromadb.PersistentClient(path=CHROMA_PATH)
image_collection = image_client.get_collection("textile_images")

# ------------------------
# CLIP Setup (Image RAG)
# ------------------------

MODEL_NAME = "ViT-B-32"
PRETRAINED = "laion2B-s34B-b79K"

device = "cuda" if torch.cuda.is_available() else "cpu"

model, _, preprocess = open_clip.create_model_and_transforms(
    MODEL_NAME,
    pretrained=PRETRAINED
)

model = model.to(device)
model.eval()

# ------------------------
# Image Retrieval Service
# ------------------------

def retrieve_images_service(query: str, style: str | None = None):

    tokens = open_clip.tokenize([query]).to(device)

    with torch.no_grad():
        text_features = model.encode_text(tokens)
        text_features = text_features / text_features.norm(dim=-1, keepdim=True)

    embedding = text_features.cpu().float().numpy()

    where = {"craft": style} if style else None

    results = image_collection.query(
        query_embeddings=embedding.tolist(),
        n_results=5,
        where=where,
        include=["metadatas", "distances"]
    )

    output = []

    if results["ids"]:

        for id_, meta, dist in zip(
            results["ids"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            output.append({
                "id": id_,
                "craft": meta.get("craft", "unknown"),
                "path": meta.get("path", ""),
                "score": round(1 - dist, 3)
            })

    return {"results": output}

# ------------------------
# Main Generation Service
# ------------------------

def generate_image_service(prompt: str):

    if not HF_API_KEY:
        raise HTTPException(status_code=500, detail="Missing HF_API_KEY.")

    try:

        prompt_lower = prompt.lower()

        # --------------------
        # Detect crafts from filesystem registry
        # --------------------

        active_text_crafts = [
            c for c in TEXT_CRAFTS if c in prompt_lower
        ]

        active_image_crafts = [
            c for c in IMAGE_CRAFTS if c in prompt_lower
        ]

        # Pick primary style (first match)
        style = active_text_crafts[0] if active_text_crafts else None

        # --------------------
        # Text RAG (ONLY if text exists)
        # --------------------

        context_text = ""

        if style:

            text_result = text_collection.query(
                query_texts=[prompt],
                n_results=1,
                where={
                    "$and": [
                        {"style": style},
                        {"authority": True}
                    ]
                }

            )

            if (
                text_result.get("documents")
                and text_result["documents"][0]
            ):
                context_text = text_result["documents"][0][0]

        # --------------------
        # Image RAG (visual only)
        # --------------------

        if active_image_crafts:
            retrieve_images_service(prompt, style=active_image_crafts[0])
        else:
            retrieve_images_service(prompt)

        # --------------------
        # Prompt assembly
        # --------------------

        combined_prompt = prompt

        if context_text:
            combined_prompt = f"{prompt}. Context: {context_text}"

        print("🧵 Final prompt:", combined_prompt)

        # --------------------
        # Image generation
        # --------------------

        client_hf = InferenceClient(api_key=HF_API_KEY)

        negative_prompt = """
        photorealistic, realistic, 3d render, gradient shading,
        smooth lighting, watercolor blend, soft shadow,
        modern digital art
        """

        image: Image.Image = client_hf.text_to_image(
            combined_prompt,
            model=HF_MODEL_NAME,
            parameters={
                "negative_prompt": negative_prompt,
                "guidance_scale": 8.5,
                "num_inference_steps": 30,
                "seed": 42   # 👈 FIXED SEED
            }
        )

        img_bytes = io.BytesIO()
        image.save(img_bytes, format="PNG")

        return img_bytes.getvalue()

    except Exception as e:
        traceback.print_exc()   # <-- prints full error in terminal
        raise HTTPException(status_code=500, detail=str(e))
