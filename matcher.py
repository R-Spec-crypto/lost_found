from difflib import SequenceMatcher

# ---------- AI model (loaded once, with fallback) ----------
_model = None
_model_failed = False


def get_model():
    global _model, _model_failed
    if _model is None and not _model_failed:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception as e:
            print("AI model load failed, using simple matcher:", e)
            _model_failed = True
    return _model


def ai_similarity(a, b):
    """Meaning-based similarity (0 to 1) using embeddings."""
    model = get_model()
    a = (a or "").strip()
    b = (b or "").strip()
    if model is None or not a or not b:
        return None
    from sentence_transformers import util
    emb = model.encode([a, b], convert_to_tensor=True)
    sim = float(util.cos_sim(emb[0], emb[1]))
    return max(0.0, min(1.0, sim))


# ---------- Simple fallback ----------
def text_similarity(a, b):
    a = (a or "").lower().strip()
    b = (b or "").lower().strip()
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()


def word_overlap(a, b):
    wa = set((a or "").lower().split())
    wb = set((b or "").lower().split())
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def simple_sim(a, b):
    return (text_similarity(a, b) + word_overlap(a, b)) / 2


def sim(a, b):
    s = ai_similarity(a, b)
    return s if s is not None else simple_sim(a, b)

# ---------- Image similarity (CLIP) ----------
_clip = None
_clip_failed = False


def get_clip():
    global _clip, _clip_failed
    if _clip is None and not _clip_failed:
        try:
            from sentence_transformers import SentenceTransformer
            _clip = SentenceTransformer("clip-ViT-B-32")
        except Exception as e:
            print("CLIP load failed, image matching disabled:", e)
            _clip_failed = True
    return _clip


def image_similarity(path_a, path_b):
    """Visual similarity (0 to 1). Returns None if not possible."""
    import os
    if not (path_a and path_b and os.path.exists(path_a) and os.path.exists(path_b)):
        return None
    model = get_clip()
    if model is None:
        return None
    try:
        from PIL import Image
        from sentence_transformers import util
        imgs = [Image.open(path_a).convert("RGB"), Image.open(path_b).convert("RGB")]
        emb = model.encode(imgs, convert_to_tensor=True)
        sim_val = float(util.cos_sim(emb[0], emb[1]))
        return max(0.0, min(1.0, sim_val))
    except Exception as e:
        print("Image similarity failed:", e)
        return None

# ---------- Final score ----------
def match_score(lost, found):
    # item = (id, user_id, type, title, description, category, location, image_path, status, created_at)
    title_s = sim(lost[3], found[3])
    desc_s = sim(lost[4], found[4])
    loc_s = sim(lost[6], found[6])
    cat_s = 1.0 if lost[5] == found[5] else 0.0
    img_s = image_similarity(lost[7], found[7])

    text_score = 0.35 * title_s + 0.30 * desc_s + 0.20 * cat_s + 0.15 * loc_s
    if img_s is not None:
        score = 0.6 * text_score + 0.4 * img_s   # text 60% + image 40%
    else:
        score = text_score                        # no images: text only
    return round(score * 100, 1)


def find_matches(lost_items, found_items, threshold=40):
    results = []
    for l in lost_items:
        for f in found_items:
            s = match_score(l, f)
            if s >= threshold:
                results.append((l, f, s))
    results.sort(key=lambda x: x[2], reverse=True)
    return results