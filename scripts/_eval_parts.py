import sys, json
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "scripts")
import evaluate as E

out = {}
out.update(E.eval_wer());    print("after wer:   ", json.dumps(out, ensure_ascii=False), flush=True)
out.update(E.eval_triage()); print("after triage:", json.dumps(out, ensure_ascii=False), flush=True)
print("DONE_PARTS")
