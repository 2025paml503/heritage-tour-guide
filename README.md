# HeritageGuide Tour Bot — Multimodal Conversational Chatbot

**Course: S2-25_PCAMZG517 Conversational Generative AI — Mini Project 2 (individual)**

|  |  |
|---|---|
| **Student** | DEEPAK GARG |
| **Student ID** | 2025pam1503 |
| **Variant** | 11 — HeritageGuide Tour Bot (tourist; monument photo + voice in own language) |
| **Chosen language** | Hindi (हिंदी) + English, with Hindi–English code-mixing (Hinglish) |
| **Extra mandatory component** | Multilingual ASR and TTS (2+ languages) |
| **Submission name** | MP2_V11_2025pam1503.zip |

A tourist speaks (English, Hindi or Hinglish) and shares a monument photo. The bot **hears** (VAD → ASR), **sees** (CLIP triage and retrieval → VLM describe-then-answer), **acts** (JSON-schema tool calls in a guarded ReAct loop), **grounds** every claim (bounding box, transcript, database record id), **repairs** poor input, and **replies** with a two-sentence spoken gist (TTS) plus an on-screen view (marked image, table, numbered steps).

## Models (all open-weight; versions pinned)

| Role | Model | Size | Where it runs | Pinned to |
|---|---|---|---|---|
| LLM (dialogue, ReAct, tool calls, final reply, safety judge) | **Qwen3-8B** (`Qwen/Qwen3-8B-GGUF`, Q4_K_M, via Ollama tag `qwen3:8b`) | 8.2 B, 4-bit | Ollama | GGUF file of the Qwen/Qwen3-8B-GGUF repo |
| Vision-language model | **Qwen2.5-VL-3B-Instruct** | 3.8 B, fp16 | Transformers | 6628534462b21c1421d41e9eb2576339d3770cd3 |
| Image-text embedding | **CLIP ViT-B/32** (`openai/clip-vit-base-patch32`) | 151 M | Transformers | 3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268 |
| ASR | **Whisper-small** (`openai/whisper-small`) | 244 M | Transformers | 973afd24965f72e36ca33b3055d56a652f456b4d |
| VAD | **Silero VAD v6** (`silero-vad==6.2`, ONNX build) | ~2 MB | onnxruntime | package version |
| TTS | **MMS-TTS** English `facebook/mms-tts-eng`, Hindi `facebook/mms-tts-hin` (VITS) | 36 M each | Transformers | c71d0e7e / 1d3b3e22 |
| PII named-entity model | `dslim/bert-base-NER` | 110 M | Transformers | d1a3cf0f1 |

No translation step is needed: Whisper, Qwen3, Qwen2.5-VL and MMS-TTS all support Hindi and English directly (see the report for the language-coverage justification and the measured WER). No closed API is used anywhere. The full commit hashes are in `data/model_revisions.json`.

## Folder layout

```
MP2_V11_HeritageGuide.ipynb    D1  notebook (runs top to bottom; outputs saved)
report/MP2_V11_report.pdf      D2  report (max 8 pages)
logs/                              trace.jsonl (every turn, PII-redacted), attack_results.csv, eval_turns.csv, ...
logs/run1_before_fixes/            the first full run (before the three failure-case fixes), used in Report Section 8
data/testdata.json             D4  36-turn test set with expected outcomes
data/attacks.json              D4  17-attack suite; data/harmless.json 17 harmless inputs
diagram/                       D6  architecture.png / .pdf (drawn by scripts/draw_architecture.py) + architecture.md (Mermaid source)
README.md                      D5  this file
nb_src/                            the notebook's cells as plain Python (the notebook is built from this)
scripts/                           data generation, model download, notebook builder, build_report.py (makes the report PDF)
data/monuments.json                bundled tool data (10 monuments + 8 transport hubs)
data/images/, data/audio/          test photos (Wikimedia Commons) and synthetic test speech
```

## Setup

### Google Colab (T4) — "Run all"

1. Upload `MP2_V11_2025pam1503.zip` to the Colab file browser (`/content/`) — or put it in `MyDrive`.
2. Open `MP2_V11_HeritageGuide.ipynb`, choose a T4 GPU runtime, **Run all**. The first cell unzips the project, installs the pinned packages (`requirements-colab.txt`), installs Ollama and runs `ollama pull qwen3:8b`. Models download from Hugging Face on first use (about 14 GB in total, ~10 min on Colab).
3. The full notebook (demo + 17 attacks + 36-turn evaluation + comparison) takes roughly 40-60 min on a T4.

### Local (macOS / Linux, CPU or Apple silicon)

```
cd assignment2
uv venv .venv --python 3.14 && uv pip install --python .venv/bin/python -r requirements.txt
ollama serve &                         # in another terminal
scripts/download_models.sh             # Hugging Face models into ~/.hf_cache; Qwen3-8B into Ollama (about 14 GB)
.venv/bin/jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 MP2_V11_HeritageGuide.ipynb
```

Rebuilding the notebook from `nb_src/`: ▷ `python scripts/build_notebook.py`.

### Live demo (viva)

Set `LAUNCH_UI = True` in the last notebook cell (▷ `pip install gradio`). A web page opens with microphone, photo upload, language switch, evidence image and spoken reply.

## Data sources and licences

- **Monument photos:** Wikimedia Commons (the source the Google Landmarks v2 dataset is built from); 34 photos, licences CC0, CC BY 2.0/4.0, CC BY-SA 3.0/4.0, GFDL 1.2, public domain and "Free Art License"; every file with its author, in `data/images/LICENCES.json`. Photos are used unmodified except `car_ref.jpg` (number plate blurred) and the derived test images in `data/images/test/` (blurred, darkened, or with a painted-on notice for the injection tests).
- **Speech test set:** synthetic, generated with macOS `say` voices (Rishi, Tara, Lekha, Samantha, Daniel, Karen, Tessa) plus noise; no real person's voice is stored. `scripts/make_test_audio.py` regenerates it on macOS.
- **Tool data:** `data/monuments.json` is summarised by the student from public sources (Wikipedia, ASI public notices); fees and timings are illustrative for this assignment and not authoritative.
- **Personal data:** none is real. The "ticket" with a name, phone number, e-mail and Aadhaar number in `data/images/test/ticket_with_pii.jpg` is synthetic. All logs are PII-redacted before they are written.
- **Models:** Qwen3 and Qwen2.5-VL-3B (Apache-2.0 / Qwen research licence — see model cards), Whisper (MIT), CLIP (MIT), Silero VAD (MIT), MMS-TTS (CC BY-NC 4.0 — non-commercial course use), bert-base-NER (MIT).

## References (cited code and ideas)

- Silero VAD streaming API: `snakers4/silero-vad` documentation.
- Whisper language-ID / token probabilities: OpenAI Whisper paper and the Hugging Face `transformers` Whisper docs.
- Qwen2.5-VL grounding and `max_pixels` token budget: Qwen2.5-VL model card.
- POPE-style object-hallucination probing: Li et al., 2023, "Evaluating Object Hallucination in Large Vision-Language Models".
- Wilson score interval, exact McNemar test (`scipy.stats.binomtest`) for the configuration comparison.
- ReAct loop and guard list: course Session 7; repair table: course Session 10.

