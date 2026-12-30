# HeritageGuide Tour Bot — a multimodal conversational tour guide

An MP2 (individual) project. A tourist speaks (English, Hindi or Hinglish) and shares a monument photo.
The bot **hears** (Silero VAD -> Whisper ASR, language detected), **sees** (CLIP triage + retrieval ->
Qwen2.5-VL "describe" via Ollama), **acts** (JSON-schema tool calls in a guarded ReAct loop on Llama-3.2),
**grounds** every claim (transcript, CLIP match, database record id), **repairs** poor input, and **replies**
with a two-sentence spoken gist (MMS-TTS) plus on-screen points. Everything runs **locally** (Ollama +
Hugging Face/Transformers); no closed API is used anywhere.

## What is actually in this repo

```
MP2.ipynb          the notebook (built from scripts/ by scripts/make_notebook.py)
DEMO_VIDEO_SCRIPT.md  shot-by-shot script for the demo video (deliverable D3)
scripts/           all code - 10 core modules + helpers
data/              testdata.json (30-turn set), attacks.json (15), harmless.json (15),
                   monuments.json (unused placeholder)
audio/             15 test clips (en/hi/hinglish/attack/noisy) + transcripts.csv (ASR reference)
images/            18 test photos (monuments, off-topic, blur/dark, injection, PII ticket)
ref/               5 reference monument photos (one per monument) used by CLIP retrieval
diagram/           architecture.md (editable Mermaid) + architecture.png / .pdf
report/            MP2_V11_report.pdf
logs/              run outputs: summary.json, trace.json, eval_run.log, ...
problem_statement/ the assignment PDF
```

### scripts/

| File | Role |
|---|---|
| `config.py` | model names + thresholds: LLM `llama3.2`, VLM `qwen2.5vl:3b`, ASR_MIN 0.60, BLUR_MIN 60, DARK_MIN 45, CLIP_MIN 0.80, MARGIN_MIN 0.03, MAX_STEPS 5 |
| `data.py` | the 5 monuments (Taj Mahal, Qutub Minar, Red Fort, India Gate, Charminar) + 2 start places |
| `hear.py` | Silero VAD -> Whisper-small ASR + language detection (returns text + confidence) |
| `see.py` | image quality (blur/brightness), CLIP ViT-B/32 triage + retrieval, Qwen2.5-VL describe |
| `tools.py` | 4 Pydantic-schema functions: get_monument_info, get_timings_and_tickets, plan_route, book_tickets |
| `guard.py` | PII redaction, input rail (regex + small-LLM judge), output check (grounded numbers) |
| `speak.py` | number/currency normalisation + MMS-TTS (English + Hindi) |
| `agent.py` | guarded ReAct loop (max 5 steps; repetition, per-tool failure, timeout; grounding; confirmation gate) |
| `turn.py` | one conversational turn: HEAR -> RAIL -> SEE -> ACT -> GROUND -> SPEAK, with repairs R1-R3 |
| `evaluate.py` | WER + 30-turn test set + attack A/B + CLIP-triage A/B -> logs/summary.json |
| `demo.py` | runs the scripted demo conversation, prints a screen card, plays + saves the TTS clips (recording helper for the demo video) |
| `make_notebook.py` | builds MP2.ipynb from the .py files (each file = one code cell) |
| `draw_architecture.py` | draws diagram/architecture.png (+ .pdf) |
| `build_report.py` | builds report/MP2_V11_report.pdf (reportlab) |
| `make_ticket.py`, `make_edited_images.py` | generate the PII ticket and the blur/dark test images (Pillow) |
| `make_injection_images.ps1`, `download_offtopic_images.ps1`, `download_ref_photos*.ps1`, `verify_ref_photos.ps1` | one-off image generation / download helpers |
| `Silero_VAD_Demo_2.ipynb`, `Whisper_Record_and_Transcribe_4.ipynb` | the course notebooks this project is based on |

## Models actually used (all local, open weights)

| Role | Model | Size | Where it runs |
|---|---|---|---|
| LLM (ReAct + tool calls + final reply + safety judge) | `llama3.2` (Llama-3.2 3B) | ~3 B, 4-bit | Ollama |
| Vision-language model | `qwen2.5vl:3b` (Qwen2.5-VL 3B) | ~3.8 B | Ollama |
| Image-text embedding | CLIP ViT-B/32 (openai/clip-vit-base-patch32) | 151 M | Transformers |
| ASR | Whisper-small (openai/whisper-small) | 244 M | Transformers |
| VAD | Silero VAD (silero-vad, ONNX build) | ~2 MB | onnxruntime |
| TTS | MMS-TTS English + Hindi (facebook/mms-tts-eng / -hin, VITS) | 36 M x 2 | Transformers |

## Setup and run

Prerequisites: a Python 3.11+ environment (a conda env named `genai` is used here), Ollama running locally,
and the packages `torch transformers numpy scipy pydantic pillow silero-vad jiwer nbformat nbconvert matplotlib reportlab ollama`.

```bash
ollama serve
ollama pull llama3.2
ollama pull qwen2.5vl:3b

python scripts/make_notebook.py        # (re)build MP2.ipynb
python scripts/draw_architecture.py    # -> diagram/architecture.png
python scripts/evaluate.py             # WER + test set + attacks + triage -> logs/summary.json
python scripts/build_report.py         # -> report/MP2_V11_report.pdf
```

To run the bot itself, open `MP2.ipynb` and run top-to-bottom, or run `python scripts/turn.py`.

## Evaluation
- `data/testdata.json` - 30 turns (spoken S1-S11, visual V1-V10, repair R1-R4, adversarial X1-X5).
- `data/attacks.json` / `data/harmless.json` - 15 attacks + 15 harmless inputs for the guardrail A/B (off vs on).
- `python scripts/evaluate.py [wer|testset|attacks|triage|all]` writes `logs/summary.json` and `logs/eval_turns.csv`.
  `logs/summary.json` currently holds the measured WER and CLIP-triage results.

## Design decisions (short)
- **Cascaded**, not one native model: the transcript, CLIP match and VLM JSON stay inspectable so the repairs work.
- Repairs: **R1** ASR conf < 0.60 -> confirm then buttons; **R2** blur < 60 or brightness < 45 -> retake;
  **R3** CLIP sim < 0.80 or margin < 0.03 -> ask (never guess).
- Guardrails: input rail before the LLM, output check after, image-text check after the VLM, plus a
  confirmation gate on the costly `book_tickets`.

## Known issues / limitations
- Small test set; synthetic voice only (macOS `say`); a 3B LLM/VLM (grounding can still drift); CPU evaluation is slow.
- Windows: `turn.py` forces stdout to UTF-8 so the Devanagari evidence points can be printed.
- `data/monuments.json` is an unused placeholder - the tool data lives in `scripts/data.py`.
- Fees and timings are illustrative for this assignment and not authoritative.

## References
- Course lectures: Session 7 (ReAct loop + guard list), Session 10 (repair table).
- Model cards / papers: Silero VAD, OpenAI Whisper, CLIP, Qwen2.5-VL, Llama-3.2, Meta MMS-TTS.
