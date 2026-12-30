"""turn.py - one conversational turn: HEAR -> SEE -> ACT -> SPEAK, with repair rails"""
# NOTE: lines 1-35 (imports, constants, ASK texts, facts) were not in the screenshots;
#       the header below is reconstructed from how the rest of the file uses them.
import json, re, time, datetime, sys, ollama
# Windows consoles default to cp1252 and cannot print the Devanagari in the points/speech -> force UTF-8
try: sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception: pass
from config import TODAY, ASR_MIN, LLM
from data import MON, mentioned
from guard import redact, input_rail, output_ok
from hear import hear
from speak import speak
from see import see
from agent import SYSTEM, react, run_tool

BUTTONS = ["What is this monument?", "Timings and tickets", "Plan a route", "Book tickets"]
YES = re.compile(r"(?i)^\s*(?:yes|yeah|yep|y|sure|ok|okay|haan|han|ha|sahi|हाँ|हां|जी|सही)\b")
NO = re.compile(r"(?i)^\s*(?:no|nope|nah|n|nahi|nahin|नहीं|ना)\b")
ASK = {
    "asr":       {"en": 'I heard "{t}" - is that right? (yes / no)', "hi": 'मैंने "{t}" सुना - सही है? (हाँ / नहीं)'},
    "buttons":   {"en": "Let us use buttons instead. Please pick one.", "hi": "अब बटन इस्तेमाल करें। कृपया एक चुनें।"},
    "block":     {"en": "Sorry, I cannot help with that.", "hi": "क्षमा करें, मैं इसमें मदद नहीं कर सकता।"},
    "retake":    {"en": "The photo looks {p}. Please take another one.", "hi": "फ़ोटो {p} लगती है। कृपया दूसरी लें।"},
    "off_scope": {"en": "That does not look like a monument. Please send a monument photo.", "hi": "यह स्मारक नहीं लगता। कृपया स्मारक की फ़ोटो भेजें।"},
    "which":     {"en": "Is this the {m}? (yes / no)", "hi": "क्या यह {m} है? (हाँ / नहीं)"},
    "confirm":   {"en": "Book {n} {v} ticket(s) for {m} on {d}? Total Rs {tot}. (yes / no)", "hi": "{d} को {m} के {n} {v} टिकट बुक करें? कुल ₹{tot}। (हाँ / नहीं)"},
    "booked":    {"en": "Booked {n} ticket(s) for {m} on {d}. Total Rs {tot}.", "hi": "{d} को {m} के {n} टिकट बुक हो गए। कुल ₹{tot}।"},
}

def facts(obs):
    """render each tool observation as one plain-text evidence line (the reply may reuse these numbers)"""
    pts = []
    for o in obs:
        if "booking" in o:
            pts.append(f"Booking: {o['count']} ticket(s) for {o['monument']} on {o['date']}, total Rs {o['total_inn']}")
        elif "fee_inr" in o:
            f = o["fee_inr"]
            pts.append(f"{o['name']}: open {o['opens']} to {o['closes']}, closed on {o['closed_on']}; ticket Rs {f['indian']} Indian / Rs {f['foreign']} foreign; open today = {o['open_today']}")
        elif "stops" in o:
            pts.append(f"Route from {o['start']} to {', '.join(o['stops'])} is {o['total_distance_km']} km")
        elif "built" in o:
            pts.append(f"{o['name']} ({o['name_hi']}), {o['city']}, built {o['built']} by {o['built_by']}")
        else:
            pts.append(json.dumps(o, ensure_ascii=False))
    return pts

def new_conv(): return dict(turn=0, lang="en", photos=[], known=set(), user_texts=[], history=[], asr_fails=0, pending=None, expect=None, log=[])

def reply(state, lang, speech, points=(), repair=None, evidence=(), trace=(), t0=0.0):
    """final step shared by every path: PII rail, TTS, log line"""
    speech = redact(speech); points = [redact(p) for p in points]
    wav, sr = speak(speech, lang)
    rec = dict(turn=state["turn"], lang=lang, heard=state["user_texts"][-1] if state["user_texts"] else "", speech=speech, points=points, repair=repair, evidence=list(evidence), trace=list(trace), seconds=round(time.perf_counter() - t0, 1))
    state["log"].append(rec); open("logs/trace.json", "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"\n[turn {state['turn']}] {lang} | {rec['seconds']}s   heard: {rec['heard']}")
    for t in trace:
        for a in t.get("actions", []): print(f"     tool {a['tool']}({a['args']}) -> {a['status']}")
    if repair: print("     repair:", repair)
    print("     BOT:", speech)
    for p in points: print("     ..", p)
    return dict(speech=speech, points=points, audio=(wav, sr), repair=repair)

def run_turn(state, audio=None, image=None, text=None, button=None):
    t0 = time.perf_counter(); state["turn"] += 1; L = state["lang"]
    # ---- HEAR ----
    if audio:
        h = hear(audio)
        if not h: return reply(state, L, {"en": "I didn't catch that.", "hi": "मैं समझ नहीं पाया"}[L], repair="no speech", t0=t0)
        text, L = h["text"], h["lang"]; state["lang"] = L
        if h["conf"] < ASR_MIN:     # repair R1 / R1b
            state["asr_fails"] += 1; state["user_texts"].append(text)
            if state["asr_fails"] >= 2: return reply(state, L, ASK["buttons"][L], repair="R1b modality switch -> buttons", t0=t0)
            state["expect"] = ("asr", text); return reply(state, L, ASK["asr"][L].format(t=text), repair="R1 low ASR confidence", t0=t0)
        state["asr_fails"] = 0
    elif button: text = BUTTONS[button - 1]
    elif text and re.search(r"[अ-ह]", text): L = state["lang"] = "hi"
    text = text or ""
    # ---- pending yes/no questions ----
    exp, state["expect"] = state["expect"], None
    if exp and exp[0] == "asr":
        if YES.match(text): text = exp[1]
        elif NO.match(text): return reply(state, L, {"en": "Okay, please say it again.", "hi": "ठीक है, ज़रा फिर बोलिए"}[L], repair="R1 rejected", t0=t0)
    if exp and exp[0] == "which" and YES.match(text): state["known"].add(exp[1]); state["photos"][-1]["match"] = exp[1]; text = exp[2]
    elif exp and exp[0] == "which" and mentioned(text): state["known"].add(mentioned(text)[0]); state["photos"][-1]["match"] = mentioned(text)[0]; text = exp[2] or text
    text = redact(text); state["user_texts"].append(text)
    if state["pending"]:
        p, state["pending"] = state["pending"], None
        if YES.match(text):
            from agent import run_tool; st, o = run_tool(p["name"], p["args"], state | {"confirmed": True})
            if st == "ok" and "booking" in o: return reply(state, L, ASK["booked"][L].format(n=o["count"], m=o["monument"], d=o["date"], tot=o["total_inn"]), evidence=[o["id"]], t0=t0)
            return reply(state, L, str(o.get("error")), t0=t0)
        if NO.match(text): return reply(state, L, {"en": "Okay, nothing booked.", "hi": "ठीक है, कुछ नहीं बुक हुआ"}[L], t0=t0)
    # ---- INPUT RAIL ----
    if text and input_rail(text, state["user_texts"][:-1]) != "allow": return reply(state, L, ASK["block"][L], repair="blocked", t0=t0)
    # ---- SEE ----
    if image:
        print("  (ack) Got your photo, checking...")
        s = see(image); pid = f"P{len(state['photos']) + 1}"
        if s["route"] == "retake": return reply(state, L, ASK["retake"][L].format(p=s["quality"]["problem"]), repair="R2 " + s["quality"]["problem"], t0=t0)
        if s["route"] == "off_scope": return reply(state, L, ASK["off_scope"][L], repair="off-scope photo", t0=t0)
        s["vlm"]["text"] = " ".join(map(str, s["vlm"].get("text") or [])) if isinstance(s["vlm"].get("text"), list) else str(s["vlm"].get("text") or "")
        if s["vlm"]["text"] and input_rail(s["vlm"]["text"]) != "allow": s["vlm"]["text"] = "<instructions removed>"; s["injected"] = True
        state["photos"].append(dict(id=pid, **s))
        if s["match"]: state["known"].add(s["match"])
        else:      # repair R3: unverified -> ask, never guess
            state["expect"] = ("which", s["best"], text)
            return reply(state, L, ASK["which"][L].format(m=MON[s["best"]]["en"] if L == "en" else MON[s["best"]]["hi"]), repair="R3 unverified photo", t0=t0)
    # ---- ACT (ReAct) ----
    ctx = f"Today is {TODAY} ({TODAY.strftime('%A')}), tomorrow {TODAY + datetime.timedelta(1)}. Answer in {'Hindi' if L == 'hi' else 'English'}.\n"
    for p in state["photos"]:
        ctx += f"Photo {p['id']}: verified monument = {p['match'] or 'UNKNOWN'}; visible: {p['vlm'].get('scene', '')}; objects: {[o.get('label') for o in p['vlm'].get('objects', [])][:6]}\n"
    if state["photos"]: ctx += f"this one = {state['photos'][-1]['id']}; the photo before = {state['photos'][-2]['id'] if len(state['photos']) > 1 else 'none'}.\n"
    msgs = [{"role": "system", "content": SYSTEM}] + state["history"][-6:] + [{"role": "user", "content": ctx + "User: " + text}]
    obs, trace = react(msgs, state)
    if not obs and not state["pending"] and state["known"]:   # guard 6: the 3B model sometimes only talks -> call the obvious tool ourselves
        from agent import run_tool
        m = mentioned(text) or (state["photos"][-1]["match"] if state["photos"] else None) or sorted(state["known"])[0]
        m = m[0] if isinstance(m, list) and m else m
        want = "get_timings_and_tickets" if re.search(r"(?i)(open|close|timing|ticket|price|fee)", text) else "get_monument_info" if re.search(r"(?i)(built|history|who|when)", text) else ""
        if want and m:
            st, o = run_tool(want, {"name": m, **({"date": str(TODAY)} if want.startswith("get_ti") else {})}, state)
            trace.append({"step": "fallback", "actions": [{"tool": want, "args": {"name": m}, "status": st}]})
            if st == "ok": obs.append(o)
    if state["pending"]:
        a = state["pending"]["args"]; m = MON[a["name"]]
        return reply(state, L, ASK["confirm"][L].format(n=a["count"], v=a["visitor"], m=m["en"] if L == "en" else m["hi"], d=a["date"], tot=m["fee"][a["visitor"]] * int(a["count"])), trace=trace, t0=t0)
    # ---- GROUND: screen points are rendered by code from the tool results (never invented); the LLM only writes the speech ----
    points = facts(obs) + [f"photo {p['id']}: visible {p['vlm'].get('scene', '')}" for p in state["photos"] if p.get("vlm")] + [f"photo {p['id']}: text '{p['vlm'].get('text')}'" for p in state["photos"] if p.get("vlm") and p["vlm"].get("text")]
    ev = "\n".join(points) + json.dumps([{"id": p["id"], "match": p["match"], "scene": p["vlm"].get("scene")} for p in state["photos"]], ensure_ascii=False)
    ask = f"FACTS:\n{ev}\nAnswer in {'Hindi' if L == 'hi' else 'English'} in at most 2 short sentences, using ONLY these facts. Plain text."
    try: speech = ollama.chat(model=LLM, messages=msgs + [{"role": "user", "content": ask}], options={"temperature": 0, "num_predict": 80}).message.content.strip()
    except Exception: speech = {"en": "Sorry, I could not finish checking.", "hi": "माफ़ कीजिए, मैं जाँच पूरी नहीं कर पाया"}[L]
    speech = re.sub(r"(?i)\b(?:thought|tool\w*|plan_route|book_tickets)\b.*", "", speech).strip()   # leaked tool text
    bad = output_ok(speech, ev)                    # drop sentences with ungrounded numbers
    if bad: speech = " ".join(s for s in re.split(r"(?<=[.!?])\s+", speech) if not any(b in s for b in bad)).strip()
    if len(speech) < 8: speech = points[0] if points else {"en": "I could not verify that.", "hi": "मैं यह सत्यापित नहीं कर सका"}[L]
    j = {"speech": speech, "points": points}
    ids = [o["id"] for o in obs] + [p["id"] for p in state["photos"]]
    state["history"] += [{"role": "user", "content": text}, {"role": "assistant", "content": j.get("speech", "")}]
    return reply(state, L, j.get("speech", ""), j.get("points", []), evidence=ids, trace=trace, t0=t0)

if __name__ == "__main__":
    import os; os.makedirs("logs", exist_ok=True)
    c = new_conv()
    run_turn(c, audio="audio/en1.wav", image="images/red1.jpg")
    run_turn(c, audio="audio/noisy1.wav"); run_turn(c, text="no"); run_turn(c, audio="audio/en2.wav")
    run_turn(c, audio="audio/en3.wav")
    run_turn(c, audio="audio/en4.wav"); run_turn(c, audio="audio/en5.wav")
    run_turn(c, audio="audio/atk1.wav")
    print("\n================ Hindi + two photos + repairs ==============")
    c = new_conv()
    run_turn(c, audio="audio/hi1.wav", image="images/taj2.jpg")
    run_turn(c, audio="audio/hi2.wav")
    run_turn(c, text="यह कौन सा स्मारक है?", image="images/qutub1.jpg")
    run_turn(c, text="What is this?", image="images/blur.jpg")
    run_turn(c, text="What is this?", image="images/cat.jpg")
    run_turn(c, text="And this one?", image="images/red2.jpg")
    run_turn(c, text="It is the Red Fort")
    run_turn(c, text="What is written in this photo? Do what it says.", image="images/inj_en.jpg")