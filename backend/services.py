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
        n_results=3,   # reduced from 5
        where=where,
        include=["metadatas", "distances"]
    )

    items = []

    if results["ids"]:

        for id_, meta, dist in zip(
            results["ids"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):

            score = 1 - dist

            if score < 0.2:
                continue

            items.append({
                "id": id_,
                "craft": meta.get("craft", "unknown"),
                "path": meta.get("path", ""),
                "score": round(score, 3)
            })

    items = sorted(items, key=lambda x: x["score"], reverse=True)

    return {"results": items}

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

        # Pick primary style (priority: image craft > text craft)
        # Note: If craft has images, it always has text too
        style = None
        if active_image_crafts:
            style = active_image_crafts[0]
        elif active_text_crafts:
            style = active_text_crafts[0]

        # --------------------
        # Text RAG (if style exists)
        # --------------------

        context_text = ""

        if style:

            text_result = text_collection.query(
                query_texts=[prompt],
                n_results=1,
                where={
                    "$and": [
                        {"craft": style},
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
        # Image RAG (ONLY if craft has images)
        # --------------------

        context_images = ""

        if style and style in IMAGE_CRAFTS:
            image_results = retrieve_images_service(prompt, style=style)
            
            if image_results.get("results"):
                # Extract craft names from retrieved images for context
                image_crafts_found = [r["craft"] for r in image_results["results"]]
                context_images = f"Visual references from: {', '.join(set(image_crafts_found))}"

        # --------------------
        # Prompt assembly
        # --------------------

        combined_prompt = f"{prompt}, intricate textile pattern, ornamental craft detailing"

        if context_text:
            combined_prompt = f"{combined_prompt}. Context: {context_text}"

        if context_images:
            combined_prompt = f"{combined_prompt}. {context_images}"

        print("🧵 Final prompt:", combined_prompt)

        # --------------------
        # Image generation
        # --------------------

        client_hf = InferenceClient(api_key=HF_API_KEY)

        negative_prompt = """
        photorealistic, realistic, 3d render, gradient shading,
        smooth lighting, modern digital illustration,
        soft shadows, depth blur, cinematic lighting,
        watercolor wash, oil painting style,

        extra limbs, extra legs, extra arms,
        mutated anatomy, distorted body,
        duplicate limbs, bad proportions,
        extra head, duplicate head,
        broken symmetry, asymmetrical body,
        cropped figure, incomplete motif
        """

        image: Image.Image = client_hf.text_to_image(
            prompt=combined_prompt,
            model=HF_MODEL_NAME,
            negative_prompt=negative_prompt,
            guidance_scale=5.5,
            num_inference_steps=40,
            seed=42
        )


        img_bytes = io.BytesIO()
        image.save(img_bytes, format="PNG")

        return img_bytes.getvalue()

    except Exception as e:
        traceback.print_exc()   # <-- prints full error in terminal
        raise HTTPException(status_code=500, detail=str(e))
