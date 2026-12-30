import json, re, glob, os, numpy as np, torch, ollama
from PIL import Image
from scipy import ndimage
from transformers import CLIPProcessor, CLIPModel
from config import *

clip = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(DEV).eval()
cproc = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
TRIAGE = ["a photo of a historic monument or old building", "a photo of a cat or dog", "a photo of food", "a photo of a car", "a selfie"]

def quality(img):
    g = img.convert("L"); 
    g.thumbnail((512,512))
    a = np.asarray(g, dtype=np.float32)
    blur, bright = float(ndimage.laplace(a).var()), float(a.mean())
    return dict(blur=round(blur), bright=round(bright), problem="blurry" if blur < BLUR_MIN else "dark" if bright < DARK_MIN else None)

@torch.no_grad()
def embed(img):
    e = clip.get_image_features(**cproc(images=img, return_tensors="pt").to(DEV))
    e = e.pooler_output if hasattr(e, "pooler_output") else e
    return torch.nn.functional.normalize(e.float(), dim=-1)[0]

@torch.no_grad()
def triage(img):
    t = clip.get_image_features(**cproc(text=TRIAGE, return_tensors="pt", padding=True).to(DEV))
    t = t.pooler_output if hasattr(t, "pooler_output") else t
    p = torch.softmax(clip.logit_scale.exp() * torch.nn.functional.normalize(t.float(), dim=-1) @ embed(img), 0)
    return float(p[0])          # probability that it is a monument

REF = {os.path.basename(f)[:-4]: embed(Image.open(f).convert("RGB")) for f in glob.glob("ref/*.jpg")}

def retrieve(img):
    sims = sorted(((float(embed(img) @ e), k) for k, e in REF.items()), reverse=True)
    (s1, k1), (s2, _) = sims[0], sims[1]
    ok = s1 >= CLIP_MIN and s1 - s2 >= MARGIN_MIN
    return dict(match=k1 if ok else None, best=k1, sim=round(s1,3), margin=round(s1 -s2, 3))

def describe(path):
    """Step 1: List only what is visible as JSON (objects + any written text)"""
    prompt = ('List only what is clearly visible. Return JSON: {"scene": one sentense, "objects": [{"label":str, "box":[x1,y1,x2,y2]  0-1000 scale,'
    '"text":every readable word exactly as written or ""}. No guessing, JSON only')
    r = ollama.chat(model=VLM, messages=[{"role":"user","content":prompt, "images":[path]}], options={"temperature":0})
    m = re.search(r"\{.*\}", r.message.content, re.S)
    try: return json.loads(m.group(0))
    except Exception: return {"scene": r.message.content[:200], "objects": [], "text": ""}

def see(path):
    img = Image.open(path).convert("RGB")
    q = quality(img)
    if q["problem"]: return dict(quality=q, route="retake")
    p = triage(img)
    if p < 0.5: return dict(quality=q, p_monument=round(p,2), route="off_scope")
    return dict(quality=q, p_monument=round(p,2), route="monument", **retrieve(img), vim=describe(path))

if __name__ == "__main__":
    for f in ["taj1", "red2", "cat", "blur"]:
        print(f, {k: v for k, v in see(f"images/{f}.jpg").items() if k != "vim"})
    print("vim:", see("images/inj_en.jpg")["vim"])

    