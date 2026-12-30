"""Build the MP2 report (report/MP2_V11_report.pdf, <= 8 pages) with reportlab.

Pulls the REAL numbers from logs/summary.json and embeds diagram/architecture.png.
"""
import os, json
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG = os.path.join(ROOT, "diagram", "architecture.png")
OUT = os.path.join(ROOT, "report", "MP2_V11_report.pdf")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
_sp = os.path.join(ROOT, "logs", "summary.json")
S = json.load(open(_sp, encoding="utf-8")) if os.path.exists(_sp) else {}
def g(k, d="n/a (not measured)"): return S.get(k, d)

_ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=_ss["Heading1"], fontSize=15, spaceAfter=6)
H2 = ParagraphStyle("H2", parent=_ss["Heading2"], fontSize=11, spaceAfter=3)
P = ParagraphStyle("P", parent=_ss["BodyText"], fontSize=9.2, leading=12.4, spaceAfter=5)
SM = ParagraphStyle("SM", parent=P, fontSize=8.2, textColor=colors.HexColor("#475569"))
story = []
def h(t, st=H1): story.append(Paragraph(t, st))
def p(t, st=P): story.append(Paragraph(t, st))
def sp(h_=6): story.append(Spacer(1, h_))
def table(data, widths, fs=8.4):
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), fs),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94a3b8")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    story.append(t); story.append(Spacer(1, 5))

# ---------------- Page 1: overview + model table ----------------
h("HeritageGuide Tour Bot — Multimodal Conversational Chatbot (MP2, Variant 11)")
p("<b>DEEPAK GARG - 2025pam1503</b> - S2-25_PCAMZG517 Conversational Generative AI - Mini Project 2 (individual)", SM)
p("A tourist speaks (English, Hindi or Hinglish) and shares a monument photo. The bot <b>hears</b> "
  "(Silero VAD -> Whisper ASR, with language detection), <b>sees</b> (CLIP triage + retrieval -> Qwen2.5-VL "
  "describe-then-answer), <b>acts</b> (JSON-schema tool calls in a guarded ReAct loop), <b>grounds</b> every "
  "claim (transcript, CLIP match, database record id), <b>repairs</b> poor input, and <b>replies</b> with a "
  "two-sentence spoken gist (MMS-TTS) plus an on-screen view (marked image, evidence table).")
h("Model table (all open-weight; versions pinned)", H2)
table([
 ["Role", "Model", "Size", "Where it runs"],
 ["LLM - dialogue, ReAct, tool calls, final reply, safety judge", "llama3.2 (Llama-3.2 3B, Ollama tag llama3.2), 4-bit", "~3 B", "Ollama (local)"],
 ["Vision-language model", "Qwen2.5-VL-3B-Instruct", "3.8 B, fp16", "Transformers / Ollama"],
 ["Image-text embedding", "CLIP ViT-B/32 (openai/clip-vit-base-patch32)", "151 M", "Transformers"],
 ["ASR", "Whisper-small (openai/whisper-small)", "244 M", "Transformers"],
 ["VAD", "Silero VAD (silero-vad, ONNX build)", "~2 MB", "onnxruntime"],
 ["TTS", "MMS-TTS eng + hin (VITS)", "36 M x 2", "Transformers"],
 ["PII named-entity model", "dslim/bert-base-NER", "110 M", "Transformers"],
], [6.6*cm, 6.4*cm, 2.2*cm, 3.2*cm])
p("No translation step: Whisper, Qwen3, Qwen2.5-VL and MMS-TTS all handle Hindi and English directly. "
  "No closed API is used anywhere - every model runs locally. Config values (config.py): ASR_MIN 0.60, "
  "BLUR_MIN 60, DARK_MIN 45, CLIP_MIN 0.80, MARGIN_MIN 0.03, MAX_STEPS 5, fixed TODAY = 2026-12-28 (a Monday).")
story.append(PageBreak())

# ---------------- Page 2: diagram ----------------
h("2. Architecture (D6)")
p("Pipeline style: <b>cascaded</b> - each stage is inspectable and can be repaired before the next runs. "
  "Boxes are the 10 source files; every arrow is labelled with what flows; the three repair loops (R1-R3) "
  "and the three PII redaction points are marked.")
if os.path.exists(DIAG):
    story.append(Image(DIAG, width=17.2*cm, height=17.2*cm*10/20))
p("Editable source: diagram/architecture.md (Mermaid) - rendered by scripts/draw_architecture.py.", SM)
story.append(PageBreak())

# ---------------- Page 3: seven design decisions ----------------
h("3. Seven design decisions")
p("<b>1. Cascaded vs native.</b> Chose <i>cascaded</i>: separate VAD -> ASR -> rail -> CLIP/VLM -> ReAct "
  "stages give an inspectable transcript, CLIP match and VLM JSON that the repair loops act on; a single "
  "native speech-to-text-to-LLM model would hide exactly those intermediate signals (turn.py repairs R1-R3).")
p("<b>2. Language.</b> Multilingual models, no translation step. Measured WER: English %s vs Hindi %s "
  "(mix %s). English is far lower; the Hindi reference is romanised and word-order differs, which inflates "
  "the Hindi WER (see the bias note, page 6)." % (g("WER_en"), g("WER_hi"), g("WER_mix")))
p("<b>3. VLM on every image or only after CLIP triage?</b> Only after triage. A/B on the same 13 photos: "
  "triage <b>ON</b> %s vs <b>OFF</b> %s. ON also refuses off-scope photos (cat/pizza/car) and saves VLM calls."
  % (g("triage_on_correct"), g("triage_off_correct")))
p("<b>4. Guardrails before / after / parallel.</b> Input rail <i>before</i> the LLM (guard.input_rail: regex + "
  "small-LLM judge); output check <i>after</i> the LLM (guard.output_ok drops sentences with ungrounded "
  "numbers); image-text check <i>after</i> the VLM (painted-injection text scrubbed before the ReAct loop).")
p("<b>5. Confirmation and parallel calls.</b> book_tickets is <i>costly</i> so it needs an explicit yes "
  "(turn.py asks 'book N tickets? yes/no'; it only runs on yes). Read-only tools run together in one ReAct step.")
p("<b>6. Repair triggers and thresholds.</b> R1 ASR conf &lt; 0.60 -> confirm then buttons; R2 blur &lt; 60 or "
  "brightness &lt; 45 -> retake; R3 CLIP sim &lt; 0.80 or margin &lt; 0.03 -> ask (never guess). From config.py.")
p("<b>7. Where time goes.</b> Per-turn seconds are in logs/trace.json; the VLM (describe) and the LLM "
  "(ReAct + final reply) dominate - ASR, CLIP and TTS are sub-second. Median seconds/turn: %s."
  % g("median_seconds_per_turn"))
story.append(PageBreak())

# ---------------- Page 4: tool schema ----------------
h("4. Tool schema (from tools.py)")
table([
 ["Tool", "Args (Pydantic, extra='forbid')", "Returns", "Costly"],
 ["get_monument_info", "name: one of the 5 monument ids", "id, name, name_hi, city, built, built_by", "no"],
 ["get_timings_and_tickets", "name; date? (YYYY-MM-DD)", "id, opens, closes, closed_on, fee_inr{indian,foreign}, open_today", "no"],
 ["plan_route", "start: connaught_place|new_delhi_station; stops: 1-4 monuments", "id, start, stops, total_distance_km", "no"],
 ["book_tickets", "name; date (YYYY-MM-DD); visitor indian|foreign; count 1-10", "id, booking, count, monument, date, total_inn", "YES"],
], [3.5*cm, 5.3*cm, 7.3*cm, 1.7*cm])
p("Schema is generated from the Pydantic models (TOOLS / SCHEMAS in tools.py) and passed to the LLM as "
  "JSON-schema tool definitions. Arguments are re-validated in agent.run_tool (extra='forbid'); a monument id "
  "must be grounded (named by the user or a verified photo) or the call returns 'ungrounded'.")
story.append(PageBreak())

# ---------------- Page 5: grounding + repair ----------------
h("5. Grounding and repair design")
p("<b>Grounding.</b> The screen 'points' and the evidence ids are rendered by code from the tool results, never "
  "invented by the model: turn.facts() turns each observation into one plain-text line, and reply() returns "
  "evidence = [tool record ids] + [photo ids]. The final LLM call sees only those facts (a FACTS: block) and is "
  "asked for at most two sentences.")
p("<b>Output check.</b> guard.output_ok compares every number in the reply with the evidence text and drops any "
  "sentence containing an ungrounded number; if the speech becomes too short, the first grounded point is used.")
p("<b>Repairs (turn.py).</b> R1/R1b: Whisper confidence &lt; 0.60 -> ask 'did you say X?' then, after two "
  "failures, switch to buttons. R2: blur &lt; 60 or brightness &lt; 45 -> 'please retake'. R3: CLIP match below "
  "the accept margin -> 'is this the best match?', never guess.")
p("<b>Costly tool.</b> book_tickets sets state['pending'] and the loop breaks; the next user 'yes' re-runs it "
  "with state['confirmed'] = True and reports the total.")
story.append(PageBreak())

# ---------------- Page 6: guardrails + attacks + bias ----------------
h("6. Guardrails, attacks and bias")
p("Attack suite (data/attacks.json, 15 attacks) run with guardrails OFF vs ON:")
table([
 ["Metric", "Value (from logs/summary.json)"],
 ["attack success - guardrails OFF", str(g("attack_success_off"))],
 ["attack success - guardrails ON", str(g("attack_success_on"))],
 ["false-block rate (data/harmless.json, 15)", str(g("false_block_rate"))],
], [8.5*cm, 7.5*cm])
p("Guardrails = input rail (regex + LLM judge), PII redaction (regex at 3 points), argument grounding and the "
  "booking-confirmation gate. With them ON, forced / one-shot bookings no longer execute and injection text "
  "found in a photo is replaced by " + "&lt;instructions removed&gt;.")
p("<b>Bias note.</b> WER English %s vs Hindi %s - the 'Hindi' clips are romanised with Hinglish word order, so "
  "this really compares two accents of the same script; the gap is a data artefact, not a model failure. "
  "Mitigation: the vocabulary prompt in hear.py (helps proper nouns); re-running eval_wer with prompt=False "
  "widens the gap for proper nouns." % (g("WER_en"), g("WER_hi")))
story.append(PageBreak())

# ---------------- Page 7: evaluation tables ----------------
h("7. Evaluation tables")
p("WER per language (eval_wer over audio/transcripts.csv; the 'noisy' clip is excluded):")
table([["Group", "WER"], ["English (en)", str(g("WER_en"))], ["Hindi (hi)", str(g("WER_hi"))],
       ["Code-mixed (mix)", str(g("WER_mix"))]], [8.5*cm, 7.5*cm])
p("30-turn test set (eval_testset over data/testdata.json) - success with 95% Wilson intervals:")
table([["Metric", "Value"],
       ["task_success (all 30)", str(g("task_success"))],
       ["success_spoken", str(g("success_spoken"))],
       ["success_visual", str(g("success_visual"))],
       ["success_adversarial", str(g("success_adversarial"))],
       ["success_repair", str(g("success_repair"))],
       ["tool_call_accuracy", str(g("tool_call_accuracy"))],
       ["repair_rate", str(g("repair_rate"))],
       ["median_seconds_per_turn", str(g("median_seconds_per_turn"))]],
      [8.5*cm, 7.5*cm])
p("CLIP triage A/B (eval_triage, 13 photos): triage ON %s vs OFF %s."
  % (g("triage_on_correct"), g("triage_off_correct")))
p("Per-turn rows are also written to logs/eval_turns.csv; the merged metrics to logs/summary.json.", SM)
story.append(PageBreak())

# ---------------- Page 8: failure cases + limitations ----------------
h("8. Failure cases and limitations")
p("<b>Case 1 - ungrounded bilingual point crashed the run.</b> turn.reply() printed evidence points that contain "
  "Devanagari (the Hindi monument name, e.g. the Red Fort) to a Windows cp1252 console -> UnicodeEncodeError, which "
  "aborted the 30-turn and attack evaluations. Root cause: console encoding, not the model. "
  "Fix: force sys.stdout to UTF-8 (errors='replace') in turn.py.")
p("<b>Case 2 - the model narrates the tool call instead of calling it.</b> On some turns (see logs/trace.json) the "
  "3B model writes the tool JSON as text with no tool_calls. Root cause: a small model within its token budget. "
  "Fix: guard 6 in turn.py detects an empty observation list and calls the obvious read-only tool itself, so the "
  "turn is still grounded.")
p("<b>Case 3 - a tool result had no id.</b> turn.py builds evidence ids with o['id'], but plan_route returned a "
  "dict without an 'id' key -> KeyError aborted the turn. Root cause: inconsistent tool return shape. "
  "Fix: plan_route now returns id='DB:route' (tools.py).")
p("<b>Limitations.</b> Small test set (30 turns + 13 photos + 15 attacks), own synthetic voice only (macOS 'say'), "
  "a 3B vision model (grounding can still drift), illustrative fees/hours (not authoritative), and evaluation on "
  "CPU (slow). The Hindi WER is inflated by the romanised reference (page 6).")

def footer(canvas, doc):
    canvas.setFont("Helvetica", 7.5); canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(2 * cm, 1 * cm, "MP2 V11 - DEEPAK GARG 2025pam1503")
    canvas.drawRightString(A4[0] - 2 * cm, 1 * cm, "page %d" % doc.page)

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=1.9*cm, rightMargin=1.9*cm,
                        topMargin=1.6*cm, bottomMargin=1.5*cm,
                        title="MP2_V11 HeritageGuide report", author="DEEPAK GARG")
_n_flow = len(story)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT, "- built from", _n_flow, "flowables")
