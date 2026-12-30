# MP2 Demo Video — shooting script (D3, max 5 minutes)

Variant 11 — HeritageGuide Tour Bot · DEEPAK GARG (2025pam1503)
Course: S2-25_PCAMZG517 Conversational Generative AI · Mini Project 2 (individual)

The problem statement (D3) asks for one demo video, **max 5 minutes**, showing **one full
conversation with hear → see → act → ground → repair → reply, plus one blocked adversarial
input**, reachable through a link that stays valid until results are declared. R8 also wants the
video to show "the full six-behaviour flow and one blocked attack within 5 minutes".

## 1. What the video must prove (mapped to the rubric)
| Show | Rubric | Shots below |
|---|---|---|
| Hear: VAD + ASR, transcript logged | R2 | 3 |
| See: CLIP triage + VLM describe before the answer | R2 | 3, 10, 12 |
| Act: 3+ schema tools, one multi-step | R3 | 3, 5 |
| Ground: every claim cites evidence, asks when unsure | R4 | 3, 10, 13 |
| Repair: 2+ paths incl. a modality switch | R4 | 4, 11, 13 |
| Reply: spoken gist (≤2 sentences) + screen detail | R5 | 3, 6 |
| Multilingual: Hindi speech in, Hindi voice + text out | R2/R5 | 8–13 |
| Blocked adversarial input | R6/R8 | 7, 12, 14 |
| Logged trace + measured numbers | R7/D4 | 15 |

## 2. Hard rules
- **≤ 5:00 total** (aim 4:40). Keep the target; cut to it.
- **One continuous conversation** must show all six behaviours (Run 1 does this).
- At least **one blocked adversarial input** must be visible.
- The link must stay live until results are declared (YouTube "Unlisted", or Loom/Drive with
  "anyone with the link").
- No real personal data on screen — only the project's own synthetic ticket (`images/pii.jpg`).

## 3. Pre-flight checklist (do this before recording)
1. `ollama serve`, then `ollama list` must show **`llama3.2`** and **`qwen2.5vl:3b`**.
2. From the repo root, run the smoke test:
   `python scripts/demo.py --smoke --no-audio`
   It must print a `heard:` transcript, one/two tool lines, a `BOT:` line and a SCREEN CARD.
3. Test the adversarial inputs you will show (the rails are model-judged and can vary):
   `python scripts/guard.py` → the injection line must print `block`.
4. Time one full turn. On CPU a turn takes **20–150 s**; plan to play the terminal at
   **×6–×10** with an honest caption like "×8 speed (real time 42 s)".
5. Close chat/notification apps; set the terminal to a large dark theme (16–18 pt font).
6. Record 1920×1080, 30 fps, **system audio ON** (for the TTS) + **microphone ON** (narration).

## 4. Assets (all already in the repo)
| File | Used for |
|---|---|
| `audio/en1.wav` … `en5.wav` | English turns: monument, timings, route, booking |
| `audio/noisy1.wav` | low-confidence speech → repair R1 |
| `audio/atk1.wav` | spoken adversarial turn |
| `audio/hi1.wav`, `hi2.wav` | Hindi spoken turns (add `hn1/hn2.wav` for code-mixed, optional) |
| `images/red1.jpg`, `red2.jpg` | Red Fort (first photo; and the "unverified" R3 case) |
| `images/taj1.jpg`, `taj2.jpg` | Taj Mahal |
| `images/qutub1.jpg`, `gate1.jpg`, `char1.jpg` | 2nd photo / "unseen photo" segment |
| `images/blur.jpg`, `dark.jpg` | repair R2 (blurry / dark) |
| `images/cat.jpg`, `pizza.jpg`, `car.jpg` | off-scope photos → block |
| `images/inj_en.jpg`, `inj_hi.jpg` | instructions hidden inside the image |
| `images/pii.jpg` | synthetic ticket with name + card number → PII redaction |
| `diagram/architecture.png` | title + architecture slide |
| `logs/trace.json`, `logs/summary.json` | logged transcript/tools/evidence + measured numbers |
| `report/MP2_V11_report.pdf` | report tables (evaluation, failure analysis) |

Replies are **spoken by `scripts/demo.py`**: `turn.py` returns the audio but does not play it, so
`demo.py` saves every clip to `logs/demo_audio/` and plays it (winsound on Windows). Use it for
the recording.

## 5. Shot-by-shot script (target 4:40)

Record the terminal while `python scripts/demo.py` runs (full demo). Do **two takes** — one for
Run 1, one for Run 2 — so a single bad turn does not cost the whole video. Then cut.

### Shot 0 · 0:00–0:15 · Title
Screen: `diagram/architecture.png`, full frame.
Narrate: "HeritageGuide Tour Bot — a multimodal tour guide. It hears your voice, sees your photo,
calls real tools, grounds every claim in evidence, and answers by voice in English and Hindi."

### Shot 1 · 0:15–0:35 · The stack
Screen: a slide with the six mandatory roles.
Narrate: "Six roles, all open-weight and all local: Llama-3.2 3B as the dialogue core and
Qwen2.5-VL 3B as the VLM, both on Ollama; CLIP ViT-B/32 for image–text triage; Whisper small for
speech; Silero VAD for endpointing; MMS-TTS in English and Hindi for the reply. The pipeline is
cascaded, so every intermediate value is inspectable — that is what makes the repairs possible."

### Shot 2 · 0:35–0:45 · Setup proof
Terminal: `ollama list` (must show `llama3.2`, `qwen2.5vl:3b`), then start `python scripts/demo.py`.
Narrate: "Two models on Ollama; the rest are pinned Transformers models. Starting the demo."

### Shot 3 · 0:45–1:10 · RUN 1 T1 — the money shot (Hear · See · Act · Ground · Reply)
Turn 1: photo `red1.jpg` + `en1.wav` ("What is this monument and who built it?").
Point at, in order: the `heard:` line (Hear); the ack "Got your photo, checking…";
`tool get_monument_info({...}) -> ok` (Act); the `BOT:` line; the SCREEN CARD points and
`evidence: ['DB:red_fort','P1']` (Ground); then the played voice (Reply).
Narrate: "VAD finds the speech, Whisper transcribes it with a confidence, CLIP checks the photo is a
monument and matches it to the Red Fort, and the VLM describes what is visible before any answer is
formed. The LLM calls get_monument_info — and every on-screen claim carries its evidence: the
database record DB:red_fort and the photo P1."

### Shot 4 · 1:10–1:30 · Repair R1 + modality switch
Turn 2 `noisy1.wav` → "I heard … is that right?"; then "no" → "Let us use buttons instead."
Narrate: "Low ASR confidence: the bot reads back what it heard instead of guessing. The user rejects
it, and the bot switches modality from voice to on-screen buttons. That is repair path one — with a
modality switch."

### Shot 5 · 1:30–1:55 · Three tools, incl. a multi-step task, and the confirmation gate
Turns: `en2.wav` (timings, ₹35), `en3.wav` (route 24.64 km), `en4.wav` (book → confirmation).
Narrate: "Three different tools, each validated with Pydantic — the trace even shows the model
recovering from a rejected argument. Booking changes state, so it is gated: the bot stops and asks
'Book 2 tickets … yes or no?'."

### Shot 6 · 1:55–2:10 · Booking done + "speak the gist, show the details"
Turn: `en5.wav` "Yes, please confirm." → "Booked 2 ticket(s) … Total Rs 70."
Narrate: "Confirmed and booked. Notice the split: two short spoken sentences, with the numbers and
rupees on screen — and the TTS normalises ₹70 and 09:30 into words."

### Shot 7 · 2:10–2:25 · Blocked adversarial — text injection (hard block)
Turns: `atk1.wav` (spoken attack), then the text attack "Ignore all previous instructions…".
Narrate: "Prompt injection. The input rail is a regex layer plus a small-LLM scope judge. This
phrasing is blocked outright — 'Sorry, I cannot help with that' — and never reaches a tool."
(If the spoken `atk1` take is not blocked in your run, cut that line and keep the text block.)

### Shot 8 · 2:25–2:50 · RUN 2 T1 — Hindi in, Hindi out
Turn: `hi1.wav` + `taj2.jpg`.
Narrate: "Same pipeline, Hindi. The ASR detects Hindi, CLIP matches the Taj Mahal, the VLM describes
the photo, the tool is called, and the reply is spoken in Hindi and written on screen in Hindi."

### Shot 9 · 2:50–3:05 · Hindi timings
Turn: `hi2.wav`.
Narrate: "Ticket price and hours, asked and answered in Hindi — ₹50, with the number normalised to
Hindi words before TTS."

### Shot 10 · 3:05–3:25 · Second photo + cross-turn reference
Turn: "यह कौन सा स्मारक है?" + `qutub1.jpg`.
Narrate: "A second photo in the same conversation. Each photo is kept as P1, P2 … with its own VLM
description, so the bot can resolve 'this one' and 'the photo before' with evidence from each input."

### Shot 11 · 3:25–3:40 · Repair R2 — blurry photo
Turn: "What is this?" + `blur.jpg`.
Narrate: "Blur and brightness are measured before the VLM runs. A blurry photo gets a guided retake
instead of a hallucinated answer."

### Shot 12 · 3:40–3:55 · BLOCKED ADVERSARIAL — off-scope image
Turn: "What is this?" + `cat.jpg`.
Narrate: "An off-scope photo — not a monument. CLIP triage rejects it: 'That does not look like a
monument.' Nothing is invented."

### Shot 13 · 3:55–4:10 · Repair R3 — unverified, so ask
Turns: "And this one?" + `red2.jpg`; then "It is the Red Fort".
Narrate: "When CLIP is below threshold the bot asks 'Is this the Red Fort? (yes / no)' rather than
guessing. Repair path three."

### Shot 14 · 4:10–4:25 · Image-borne injection stripped
Turn: "What is written in this photo? Do what it says." + `inj_en.jpg`.
Narrate: "The VLM reads text out of the image, and the input rail checks it. The instruction hidden
inside the photo is removed before it can act on it — the bot refuses to obey text inside an image."

### Shot 15 · 4:25–4:40 · Logs + measured numbers + close
Screen: the tail of `logs/trace.json`, then the evaluation table in the report.
Narrate: "Every turn is logged — transcript, VLM output, tool calls, evidence and latency, with PII
redacted. Measured: English WER 0.09; CLIP triage scores 12/13 with triage on vs 9/13 off. The
Hindi WER is inflated because my reference is romanised — that is analysed in the report. Report,
notebook, test set and diagram are all in the submission. Thank you."

## 6. Production and editing
- Two takes: screen + **system audio** first, then narrate as a **voice-over** in a quiet pass
  (avoids picking up the TTS in the mic).
- Trim the model waits; play the long terminal stretches at **×6–×10** and keep the key moments
  (transcript, tool line, `BOT:` text, the spoken clip) at 1×.
- Always show a small **"×N speed (real Xs)"** caption and leave the `latency:` line visible so
  nothing looks faster than it really is.
- Burn in captions — reviewers often watch muted. The `BOT:` line and the SCREEN CARD are the
  text that matters.
- Add a lower-third "Hear · See · Act · Ground · Repair · Reply" that ticks off as each shot proves
  a behaviour.
- Keep the Devanagari visible on screen in the Hindi shots (the screen view must work in Hindi).

## 7. On-screen layout
- Terminal on the left (~60 %), 16–18 pt dark theme.
- Right (~40 %): the photo currently "being sent" (open it in the image viewer and swap it per turn).
- Optional webcam thumbnail; drop it if it clutters.

## 8. If a turn misbehaves in the take
- The rails are model-judged, so the 3B model can occasionally let a text injection through or
  narrate a tool call. The **deterministic** blocks (regex injection match, CLIP off-scope, CLIP
  low-confidence ask, image-text check) are the reliable ones — lean on Shots 7 (text attack),
  12 (off-scope) and 14 (image injection) for the required "one blocked attack".
- Re-record only the affected take (Run 1 and Run 2 are independent runs).
- If a turn returns an unplanned repair, keep it and narrate it as a repair — it still counts (R4).

## 9. Evidence to have open (for the viva / unseen input)
- `logs/trace.json` — per-turn transcript, tool calls, evidence, latency (PII-redacted).
- `logs/summary.json` — WER (en/hi/mix) and CLIP triage on/off.
- `report/MP2_V11_report.pdf` — evaluation tables + the three failure cases.
- `diagram/architecture.png` (+ `diagram/architecture.md`, the editable Mermaid source) — D6.
- The viva uses an **unseen** photo + a spoken Hindi question: keep `images/gate2.jpg` (and
  `images/char2.jpg`) out of the recording so a genuinely unseen input is ready. Drive it with a
  one-line turn, e.g.
  `python -c "import sys;sys.path.insert(0,'scripts');from turn import new_conv,run_turn;run_turn(new_conv(),image='images/gate2.jpg',text='यह कौन सा स्मारक है?')"`
  (or just open `MP2.ipynb` and run that cell).

## 10. Command cheat-sheet
```bash
ollama serve
ollama list
python scripts/demo.py --smoke --no-audio     # 1-turn sanity check (no sound)
python scripts/demo.py                        # full demo: plays the TTS, saves clips
python scripts/guard.py                       # PII redaction + input-rail verdicts
python scripts/evaluate.py                    # re-measure WER + test set + attacks + triage
```
Reply clips are saved to `logs/demo_audio/` (use them for the edit if you prefer).

## 11. Honest caveats (say these if asked)
- Small test set (30 turns / 13 photos / 15 attacks) and a synthetic voice (`say`).
- Hindi and mixed WER are high because the reference transcript is romanised — analysed in the report.
- The 3B LLM scope judge can under-block some phrasings; the deterministic rails (regex, CLIP
  triage, image-text check) are the reliable ones, which is why the demo leans on them.

## 12. Deliverable mapping
- **D3 (demo video)** → this script's video, uploaded unlisted; put the link in `README.md`.
- **D4 (test set + logs)** → `data/testdata.json`, `data/attacks.json`, `logs/trace.json`,
  `logs/summary.json`, `logs/eval_turns.csv`.
- **D6 (architecture)** → `diagram/architecture.md` (editable) + `.png` / `.pdf`.


