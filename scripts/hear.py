# hear.py

import numpy as np, torch
from scipy.io import wavfile
from silero_vad import load_silero_vad, get_speech_timestamps
from transformers import WhisperProcessor, WhisperForConditionalGeneration
from config import *

vad = load_silero_vad(onnx = True)
proc = WhisperProcessor.from_pretrained("openai/whisper-small")
asr = WhisperForConditionalGeneration.from_pretrained("openai/whisper-small").to(DEV).eval()
# monument / place names as decoder prompt: helps with proper nouns
PROMPT = {
	"en": "Taj Mahal, Qutub Minar, Red Fort, India Gate, Charminar, Connaught Place.",
	"hi": "Taj Mahal, Qutub Minar, Red Fort, India Gate, Charminar, Connaught Place." ## hi stands for hindi font
}

def load(path):
	sr, x = wavfile.read(path)
	x = x.astype("float32") / 32768
	if x.ndim > 1: x = x.mean(1)
	if sr != SR: x = np.interp(np.linspace(0, len(x), int(len(x) * SR / sr)), np.arange(len(x)), x).astype("float32")
	return x
	
def hear(path, lang=None, prompt=True):
	"""wav -> dict(text, lang, conf) or None when VAD finds no speech"""
	x = load(path)
	seg = get_speech_timestamps(torch.from_numpy(x), vad, sampling_rate=SR)
	if not seg: return None
	x = x[seg[0]["start"]:seg[-1]["end"]]
	feats = proc(x, sampling_rate=SR, return_tensors="pt").input_features.to(DEV)
	if lang is None: 				# language-ID: compare the <|en|> and <|hi|> token scores
		ids = proc.tokenizer.convert_tokens_to_ids(["<|en|>", "<|hi|>"])
		start = proc.tokenizer.convert_tokens_to_ids("<|startoftranscript|>")
		with torch.no_grad():
			lg = asr(input_features=feats, decoder_input_ids=torch.tensor([[start]]).to(DEV)).logits[0, -1]
		lang = ["en", "hi"][int(lg[ids].argmax())]
	kw = {"prompt_ids":torch.tensor(proc.get_prompt_ids(PROMPT[lang])).to(DEV)} if prompt else {}
	out = asr.generate(input_features=feats, language=lang, task="transcribe", max_new_tokens=100,
			return_dict_in_generate=True, output_scores=True, **kw)
	sc = asr.compute_transition_scores(out.sequences, out.scores, normalize_logits=True)[0]
	ids = out.sequences[0, -len(sc):].tolist()
	p = [s for t, s in zip(ids, sc.tolist()) if t not in proc.tokenizer.all_special_ids and s > -1e9]
	conf = float(np.exp(np.mean(p))) if p else 0.0 # confidence = geometric mean token probability
	text = proc.batch_decode(out.sequences, skip_special_tokens=True)[0].strip()
	if prompt: text = text.replace(PROMPT[lang], "").strip()
	w=text.lower().replace(",", "").split()
	if len(w) > 8 and len(set(w)) / len(w) < 0.4: conf = 0.0 # Whisper repitition loop -> treat as unreadable
	return dict(text=text, lang=lang, conf=round(conf,2))
	
if __name__ == "__main__":
	for f in ["en1", "hi1", "hn1", "noisy1"]:
		print(f, hear(f"audio/{f}.wav"))