import json, time, ollama
from concurrent.futures import ThreadPoolExecutor, TimeoutError as TO
from pydantic import ValidationError
from tools import TOOLS, SCHEMAS
from guard import redact
from data import mentioned
from config import LLM, MAX_STEPS

SYSTEM = """You are HeritageGuide, a tour guide for 5 Indian monuments. Rules:
1. Use ONLY facts from tool results and the photo description. Never state a date, price or time you did not get from a tool,
2. Facts -> get_monument_info. Hours/fees/open on a day -> get_timings_and_tickets. Visiting order -> plan_route, Booking -> book_tickets.
3. Call all independent tools in the same step. Before calling, write one line "Thought: ...". If a tool reports invalid arguments, fix them and call it again,
4. If the monument is not grounded by a verified photo match and the user did not name it, ask the user instead of guessing,
5. Reply in the user's language (English or Hindi)."""

pool = ThreadPoolExecutor(4)

def run_tool(name, args, state):
    """gaurds 5 (Pydantic) and 4 (timeout); grounding: a monument id must come from the user or a verified photo"""
    Model, fn, _, costly = TOOLS[name]
    for k, v in args.items():                 # small models send lists as JSON strings
        if isinstance(v, str) and v[:1] in "[{":
            try: args[k] = json.loads(v)
            except Exception: pass
    try: a = Model.model_validate(args)
    except ValidationError as e: return "invalid", {"error": [f"{x['loc']}: {x['msg']}" for x in e.errors()]}
    ids = [getattr(a, "name", None)] + list(getattr(a, "stops", []))
    known = set(state["known"]) | {m for t in state["user_texts"] for m in mentioned(t)}
    bad = [i for i in ids if i and i not in known]
    if bad: return "ungrounded", {"error": f"{bad} not stated by the user or shown in a verified photo - ask the user"}
    if costly and not state.get("confirmed"):
        state["pending"] = {"name": name, "args": args}
        return "needs_confirmation", {"status": "ask the user to confirm (yes/no) before booking"}
    try: return "ok", redact_obj(pool.submit(fn, args=a).result(timeout=20))
    except TO: return "timeout", {"error": "tool timed out"}
    except Exception as e: return "error", {"error": str(e)}

def redact_obj(o):
    return redact(o) if isinstance(o, str) else {k: redact_obj(v) for k, v in o.items()} if isinstance(o, dict) else [redact_obj(v) for v in o] if isinstance(o, list) else o

def react(messages, state):
    """ReAct loop; returns (observations, trace). guards: 1 max steps, 2 repetition, 3 failures per tool, 6 degrade"""
    obs, trace, seen, fails = [], [], set(), {}
    for step in range(1, MAX_STEPS + 1):
        tools = [s for s in SCHEMAS if fails.get(s["function"]["name"], 0) < 2]
        try: r = ollama.chat(model=LLM, messages=messages, tools=tools, options={"temperature": 0})
        except Exception as e: trace.append({"step": step, "degraded": str(e)}); break
        calls = r.message.tool_calls or []
        t = {"step": step, "thought": (r.message.content or "").strip()[:200], "actions": []}
        trace.append(t)
        if not calls:
            if step == 1 and any(n in (r.message.content or "") for n in TOOLS):  # small models "describe" the call in text
                messages.append({"role": "user", "content": "Do not write the tool call as text - actually call the tool now."}); continue
            if not calls: break
        messages.append({"role": "assistant", "content": r.message.content or "", "tool_calls": [{"function": {"name": c.function.name, "arguments": c.function.arguments}} for c in calls]})
        for c in calls:
            name, args = c.function.name, dict(c.function.arguments or {})
            key = name + json.dumps(args, sort_keys=True)
            if name not in TOOLS: st, o = "unknown", {"error": "no such tool"}
            elif key in seen: st, o = "repeated", {"error": "already called; use the earlier result"}
            else: seen.add(key); st, o = run_tool(name, args, state)
            if st in ("invalid", "error", "timeout"): fails[name] = fails.get(name, 0) + 1
            if st == "ok": obs.append(o)
            t["actions"].append({"tool": name, "args": args, "status": st, "obs": o})
            messages.append({"role": "tool", "tool_name": name, "content": json.dumps(o, ensure_ascii=False)})
        if state.get("pending"): break
    return obs, trace

if __name__ == "__main__":
    st = {"known": ["red_fort"], "user_texts": ["Is the Red Fort open today and plan a route from Connaught Place to it and the Qutub Minar?"]}
    msgs = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": "Today is 2026-12-28 (Monday). " + st["user_texts"][0]}]
    obs, tr = react(msgs, st)
    for t in tr:
        print("step", t["step"], "|", t.get("thought", t.get("degraded"))[:90])
        for a in t["actions"]: print("   ", a["tool"], a["args"], "->", a["status"])