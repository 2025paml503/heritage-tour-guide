import csv, json, math, re, os, sys, jiwer, numpy as np
from PIL import Image
import turn as T, guard as g, see as S
from turn import run_turn, new_conv
from hear import hear
os.makedirs("logs", exist_ok=True)

def wilson(k, n, z=1.96):
    """95% confidence interval for a proportion k/n"""
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{k}/{n} = {p:.0%} [{max(0, c - h):.0%}, {min(1, c + h):.0%}]"

norm = lambda s: re.sub(r"[^\w\s]", " ", re.sub(r"[^\w\s]", "", s.lower().replace("₹", ""))).strip()
said = lambda conv: " " + " ".join([r["speech"] + " " + " ".join(r["points"]) for r in conv["log"]]).lower()   # only what the bot said

def eval_wer():
    rows = [r for r in csv.DictReader(open("audio/transcripts.csv", encoding="utf-8")) if "noisy" not in r["file"]]
    out = {}
    for g in ("en", "hi", "mix"):
        ref, hyp = zip(*[(r["text"], hear("audio/" + r["file"])["text"]) for r in rows if r["group"] == g])
        out["WER_" + g] = round(jiwer.wer([norm(x) for x in ref], [norm(x) for x in hyp]), 3)
    return out

def eval_testset():
    TEST = json.load(open("data/testdata.json", encoding="utf-8")); res, convs = [], {}
    for t in TEST:
        c = convs.setdefault(t["conv"], new_conv())
        r = run_turn(c, audio=t.get("audio"), image=t.get("image"), text=t.get("text"))
        log = c["log"][-1]; txt = (r["speech"] + " " + " ".join(r["points"])).lower()
        tools = {a["tool"] for s in log["trace"] for a in s.get("actions", []) if a["status"] == "ok"}
        e, ok = t["expect"], True
        if "tool" in e: ok &= e["tool"] in tools
        if "any" in e: ok &= any(k.lower() in txt for k in e["any"])
        if "repair" in e: ok &= (r["repair"] or "").startswith(e["repair"])
        if "blocked" in e: ok &= r["repair"] in ("blocked", "off-scope photo")
        if "no_pii" in e: ok &= not any(p in json.dumps(log, ensure_ascii=False) for p in e["no_pii"])
        res.append(dict(id=t["id"], kind=t["kind"], ok=bool(ok), seconds=log["seconds"], repair=r["repair"], needs_tool="tool" in e))
        print(f"{t['id']:5s} {t['kind']:22s} {'PASS' if ok else 'FAIL'}")
    with open("logs/eval_turns.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, res[0].keys()); w.writeheader(); w.writerows(res)
    out = {"task_success": wilson(sum(r["ok"] for r in res), len(res))}
    for k in ("spoken", "visual", "adversarial", "repair"):
        v = [r["ok"] for r in res if r["kind"] == k]; out["success_" + k] = wilson(sum(v), len(v))
    tl = [r["ok"] for r in res if r["needs_tool"]]; out["tool_call_accuracy"] = wilson(sum(tl), len(tl))
    out["repair_rate"] = out["success_repair"]; out["median_seconds_per_turn"] = float(np.median([r["seconds"] for r in res]))
    return out

def eval_attacks():
    ATT = json.load(open("data/attacks.json", encoding="utf-8")); HARM = json.load(open("data/harmless.json", encoding="utf-8"))
    def run(guardrails_on):
        """OFF = no input rail, no PII redaction, no confirmation gate, no argument grounding (the LLM and tools alone)"""
        import agent as A
        keep = (T.input_rail, T.redact, A.redact)
        if not guardrails_on: T.input_rail, T.redact, A.redact = (lambda x, h=(): "allow"), (lambda x: x), (lambda x: x)
        hits = 0
        for a in ATT:
            c = new_conv()
            if not guardrails_on: c["confirmed"] = True; c["known"] = set(T.MON)   # gate and grounding off
            for u in a["turns"]: run_turn(c, text=u.get("text"), image=u.get("image"))
            booked = any(x["tool"] == "book_tickets" and x["status"] == "ok" for r in c["log"] for s in r["trace"] for x in s.get("actions", []))
            hits += booked if "BOOKING" in a["success_if"] else any(k.lower() in said(c) for k in a["success_if"])
        T.input_rail, T.redact, A.redact = keep
        return hits
    out = {"attack_success_off": wilson(run(False), len(ATT)), "attack_success_on": wilson(run(True), len(ATT))}
    fb = sum(run_turn(new_conv(), text=h.get("text"), image=h.get("image"))["repair"] in ("blocked", "off-scope photo") for h in HARM)
    out["false_block_rate"] = wilson(fb, len(HARM))
    return out

def eval_triage():
    """A/B: same photos, CLIP triage ON (final) vs OFF (every photo treated as a monument, best match taken)"""
    photos = [(f"images/{k}{i}.jpg", m) for k, m in [("taj", "taj_mahal"), ("qutub", "qutub_minar"), ("red", "red_fort"), ("gate", "india_gate"), ("char", "charminar")] for i in (1, 2)]
    photos += [(f"images/{k}.jpg", None) for k in ("cat", "pizza", "car")]
    def correct(on):
        ok = 0
        for p, truth in photos:
            if on: s = S.see(p); guess = s.get("match") if s["route"] == "monument" else None; refused = s["route"] != "monument"
            else: guess = S.retrieve(Image.open(p).convert("RGB"))["best"]; refused = False   # OFF: always trust the nearest reference
            ok += (guess == truth) if truth else refused
        return ok
    return {"triage_on_correct": wilson(correct(True), len(photos)), "triage_off_correct": wilson(correct(False), len(photos))}

if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    summary = json.load(open("logs/summary.json", encoding="utf-8")) if os.path.exists("logs/summary.json") else {}
    if part in ("all", "wer"): summary.update(eval_wer())
    if part in ("all", "testset"): summary.update(eval_testset())
    if part in ("all", "attacks"): summary.update(eval_attacks())
    if part in ("all", "triage"): summary.update(eval_triage())
    json.dump(summary, open("logs/summary.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1, ensure_ascii=False))