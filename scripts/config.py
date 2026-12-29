import os, datetime, torch, transformers
transformers.logging.set_verbosity_error()
LLM = os.environ.get("LLM", "llama3.2") # tool-calling model (Ollama)
VLM = os.environ.get("VLM", "qwen2.5vl:3b")  # vision model (Ollama)
DEV = "cude" if torch.cuda.is_available() else "cpu"
SR=16000
ASR_MIN = 0.60 # Whisper confidence below this -> "did you say...?"
BLUR_MIN = 60 # Laplacian variance below this -> blurry photo
DARK_MIN = 45 # mean brightness below this -> dark photo
CLIP_MIN, MARGIN_MIN = 0.80, 0.03  # accept a monument match only above these
MAX_STEPS = 5 # ReAct guard 1
TODAY = datetime.date(2026, 12, 28) # fixed day so results repeat (a Monday)