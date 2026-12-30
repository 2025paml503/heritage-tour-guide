"""Draw the HeritageGuide Tour Bot architecture as a cascaded pipeline (matplotlib).

Each box is one of the 10 source files; every arrow is labelled with what flows
(audio, transcript+confidence, image, CLIP match, VLM JSON, tool call, tool result,
evidence ids, speech). Writes diagram/architecture.png and .pdf.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "diagram"); os.makedirs(OUT, exist_ok=True)

fig, ax = plt.subplots(figsize=(20, 10))
ax.set_xlim(0, 200); ax.set_ylim(0, 100); ax.axis("off")

PIPE, MODEL, GUARD, SUP = "#dbeafe", "#dcfce7", "#fee2e2", "#f1f5f9"

def box(cx, cy, w, h, text, fc=PIPE, fs=9.5, ec="#334155"):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
        boxstyle="round,pad=0.5,rounding_size=1.6", fc=fc, ec=ec, lw=1.4))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs)

def arrow(p, q, label="", rad=0.0, color="#0f172a", ls="-", dy=2.0, fs=8.5):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=15, lw=1.5,
        color=color, linestyle=ls, connectionstyle=f"arc3,rad={rad}"))
    if label:
        ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + dy, label, ha="center", va="bottom",
                fontsize=fs, color=color)

ax.text(100, 96, "HeritageGuide Tour Bot — architecture (pipeline style: CASCADED)",
        ha="center", fontsize=17, fontweight="bold")
ax.text(100, 91, "boxes = the 10 source files · every arrow labelled with what flows · 3 repair loops (R1–R3) · all models run locally",
        ha="center", fontsize=9, color="#475569")

r1, r2, w, h = 66, 24, 34, 22
c = [20, 60, 100, 140, 180]

box(c[0], r1, w, h, "turn.py — run_turn\nINPUT: audio / image / text", PIPE)
box(c[1], r1, w, h, "hear.py\nSilero VAD 2 MB\n+ Whisper-small 244 M\n(language detected HERE)", MODEL)
box(c[2], r1, w, h, "guard.py — input_rail\nregex + small-LLM judge\n(rail BEFORE the LLM)", GUARD)
box(c[3], r1, w, h, "see.py\nCLIP ViT-B/32 151 M (triage+retrieval)\n+ Qwen2.5-VL-3B (describe JSON)", MODEL)
box(c[4], r1, w, h, "agent.py — ReAct loop (<=5 steps)\nLlama-3.2-3B via Ollama\ntools.py: 4 Pydantic tool fns", MODEL)

box(c[4], r2, w, h, "turn.py — GROUND\nevidence ids\n(facts from tool results)", PIPE)
box(c[3], r2, w, h, "guard.py — output_ok\n(drop ungrounded numbers)", GUARD)
box(c[2], r2, w, h, "speak.py\nMMS-TTS 36 M x2\n(speech produced HERE)", MODEL)
box(c[1], r2, w, h, "Reply: speech + screen points\n(marked image, evidence table)", SUP)

arrow((c[0] + w/2, r1), (c[1] - w/2, r1), "audio")
arrow((c[1] + w/2, r1), (c[2] - w/2, r1), "transcript + confidence")
arrow((c[2] + w/2, r1), (c[3] - w/2, r1), "text")
arrow((c[3] + w/2, r1), (c[4] - w/2, r1), "CLIP match / VLM JSON")
arrow((c[4], r1 - h/2), (c[4], r2 + h/2), "tool call / tool result")
arrow((c[4] - w/2, r2), (c[3] + w/2, r2), "evidence ids")
arrow((c[3] - w/2, r2), (c[2] + w/2, r2), "grounded speech")
arrow((c[2] - w/2, r2), (c[1] + w/2, r2), "speech")

arrow((c[1], r1 - h/2 - 2), (c[0], r1 - h/2 - 2), "R1: ASR conf < 0.60 -> confirm / buttons", rad=0.35, color="#b91c1c", ls="--", dy=-1)
arrow((c[3], r1 - h/2 - 6), (c[0], r1 - h/2 - 6), "R2: blur < 60 or brightness < 45 -> retake", rad=0.16, color="#b91c1c", ls="--", dy=-1)
arrow((c[4], r1 - h/2 - 9), (c[0], r1 - h/2 - 9), "R3: CLIP sim < 0.80 or margin < 0.03 -> ask", rad=0.10, color="#b91c1c", ls="--", dy=-1)

ax.add_patch(FancyBboxPatch((4, 3), 192, 11, boxstyle="round,pad=0.5,rounding_size=1.2", fc="#fff7ed", ec="#b45309", lw=1.2))
ax.text(100, 11.6, "guard.py — PII redaction (3 points):  (1) transcript  (2) VLM / tool output  (3) log line",
        ha="center", fontsize=9)
ax.text(100, 6.8, "config.py thresholds: ASR_MIN 0.60 · BLUR_MIN 60 · DARK_MIN 45 · CLIP_MIN 0.80 · MARGIN_MIN 0.03 · MAX_STEPS 5    |    data.py: 5 monuments + 2 start places",
        ha="center", fontsize=8.5)

fig.savefig(os.path.join(OUT, "architecture.png"), dpi=150, bbox_inches="tight", facecolor="white")
fig.savefig(os.path.join(OUT, "architecture.pdf"), bbox_inches="tight", facecolor="white")
print("wrote", os.path.join(OUT, "architecture.png"))
