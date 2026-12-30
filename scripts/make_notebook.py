# builds MP2.ipynb (D1) from the .py files: each file = one code cell, with a short markdown cell before it
import os, nbformat as nbf
BASE = os.path.dirname(os.path.abspath(__file__))   # the .py sources live next to this script
CELLS = [
("# HeritageGuide Tour Bot (MP2, Variant 11)\n\n**DEEPAK GARG - 2025pam1503** - English + Hindi\n\nRun all cells top to bottom. Needs Ollama running with `llama3.2` and `qwen2.5vl:3b`.", None),
("# 1. Setup\nPinned models and thresholds. Change `LLM` / `VLM` with environment variables if needed.", "config.py"),
("# 2. Tool data\n5 monuments (illustrative hours and fees) and 2 start places.", "data.py"),
("# 3. Hear - Silero VAD + Whisper-small\nConfidence = geometric mean of token probabilities; a vocabulary prompt helps proper nouns; a repetition loop sets confidence to 0.", "hear.py"),
("# 4. See - image quality, CLIP triage + retrieval, VLM describe-then-answer (step 1)\nBlur = variance of Laplacian; brightness = mean grey. CLIP compares the photo with one reference photo per monument.", "see.py"),
("# 5. Tools with Pydantic schemas\n4 real Python functions; `book_tickets` is costly and needs confirmation.", "tools.py"),
("# 6. Guardrails\nPII redaction (regex), input rail (regex + small LLM judge), output check (every number must be in the evidence).", "guard.py"),
("# 7. Speak - number/currency normalisation + MMS-TTS (en, hi).", "speak.py"),
("# 8. React loop with six guards\n1 step limit, 2 repetition, 3 per-tool failures, 4 timeout, 5 Pydantic validation + argument grounding, 6 graceful degradation.", "agent.py"),
("# 9. One conversational turn\nhear -> rail -> see -> ReAct -> ground answer (facts rendered from tool results, LLM writes the 2-sentence gist) -> TTS + screen. Repairs: R1 low ASR confidence (-> buttons), R1b switch to buttons, R2 bad photo, R3 unverified photo.", "turn.py"),
("# 10. Demo conversation\nhear -> see -> act -> ground -> repair -> reply, booking with confirmation, one blocked attack; then Hindi with two photos.", "DEMO"),
("# 11. Evaluation\nWER per language, 30-turn test set, 15 attacks (guardrails off/on), 15 harmless inputs, CLIP triage ON vs OFF with 95% Wilson intervals.", "evaluate.py"),
]
nb = nbf.v4.new_notebook(); nb.cells.append(nbf.v4.new_markdown_cell(CELLS[0][0]))
nb.cells.append(nbf.v4.new_code_cell("import os, sys\nos.makedirs('logs', exist_ok=True)\nsys.path.insert(0, os.path.abspath('scripts'))   # the helper modules live in scripts/\nfrom IPython.display import Audio, display\nfrom PIL import Image"))
for md, f in CELLS[1:]:
    nb.cells.append(nbf.v4.new_markdown_cell(md))
    if f == "DEMO":
        src = open(os.path.join(BASE, "turn.py"), encoding="utf-8").read().split('if __name__ == "__main__":')[1]
        src = "\n".join(l[4:] for l in src.splitlines()[1:]) + "\nfor rec in c['log'][-3:]:\n    print(rec['speech'])\n"
        nb.cells.append(nbf.v4.new_code_cell(src.replace("import os; os.makedirs('logs', exist_ok=True)\n", "")))
    else:
        src = open(os.path.join(BASE, f), encoding="utf-8").read().split('if __name__ == "__main__":')[0]
        nb.cells.append(nbf.v4.new_code_cell(src.rstrip()))
nbf.write(nb, "MP2.ipynb"); print("MP2.ipynb:", len(nb.cells), "cells")
