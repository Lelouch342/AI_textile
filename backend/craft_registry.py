import os

TEXTILE_DB_PATH = "textile_data"

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


def load_craft_registry():
    
    image_crafts = set()
    text_crafts = set()

    for item in os.listdir(TEXTILE_DB_PATH):

        item_path = os.path.join(TEXTILE_DB_PATH, item)

        # --- Case 1: craft folder (may contain images + txt) ---
        if os.path.isdir(item_path):

            craft = item.lower()

            files = os.listdir(item_path)

            # detect images
            if any(f.lower().endswith(IMAGE_EXTENSIONS) for f in files):
                image_crafts.add(craft)

            # detect text description
            if any(f.lower().endswith(".txt") for f in files):
                text_crafts.add(craft)

        # --- Case 2: standalone text craft ---
        elif item.lower().endswith(".txt"):

            craft = os.path.splitext(item)[0].lower()
            text_crafts.add(craft)

    return image_crafts, text_crafts