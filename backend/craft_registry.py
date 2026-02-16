import os

TEXTILE_DB_PATH = "textile_data"

def load_craft_registry():
    image_crafts = {
        d.lower()
        for d in os.listdir(TEXTILE_DB_PATH)
        if os.path.isdir(os.path.join(TEXTILE_DB_PATH, d))
    }

    text_crafts = {
        os.path.splitext(f)[0].lower()
        for f in os.listdir(TEXTILE_DB_PATH)
        if f.endswith(".txt")
    }

    # Detect description files inside image folders
    for craft in image_crafts:
        desc_path = os.path.join(TEXTILE_DB_PATH, craft, f"{craft}_description.txt")
        if os.path.exists(desc_path):
            text_crafts.add(craft)

    text_crafts = text_crafts.intersection(image_crafts)

    return image_crafts, text_crafts
