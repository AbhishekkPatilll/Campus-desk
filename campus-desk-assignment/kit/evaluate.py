"""Usage: python evaluate.py bm25   (before)   |   python evaluate.py hybrid   (after)"""
import json, platform, re, sys, threading, time
from pathlib import Path
import psutil
import rag
from eval.questions import QUESTIONS

method = sys.argv[1] if len(sys.argv) > 1 else "bm25"
peak = 0


def watch_memory():
    """Peak RAM of the Ollama processes plus this script, sampled twice a second."""
    global peak
    while True:
        total = psutil.Process().memory_info().rss
        for p in psutil.process_iter(["name", "memory_info"]):
            name = (p.info["name"] or "").lower()
            if ("ollama" in name or "llama" in name) and p.info["memory_info"]:
                total += p.info["memory_info"].rss
        peak = max(peak, total)
        time.sleep(0.5)


def grade(kind, reply, groups):
    refused = rag.REFUSAL in reply
    if kind == "not_in_doc":
        return int(refused), int(not refused)          # (correct, made_up)
    text = re.sub(r"\[p\.\s*\d+\]", "", reply)         # page numbers must not count
    ok = not refused and all(any(re.search(x, text, re.I) for x in g) for g in groups)
    return int(ok), int(not ok and not refused)        # made_up here is a flag to review


index = rag.Index(method)
index.answer("warm up")                                # load the model before timing
threading.Thread(target=watch_memory, daemon=True).start()
rows = []
for qid, kind, q, expected, groups, section in QUESTIONS:
    r = index.answer(q)
    correct, made_up = grade(kind, r["answer"], groups)
    rows.append(dict(id=qid, type=kind, question=q, expected=expected, section=section,
                     answer=r["answer"], pages=[p["page"] for p in r["passages"]],
                     seconds=round(r["seconds"], 2), correct=correct, made_up=made_up))
    print(f"{qid:4} {'PASS' if correct else 'FAIL'} {r['seconds']:5.1f}s  {r['answer'][:80]}")

try:
    loaded = rag.requests.get(rag.OLLAMA + "/api/ps", timeout=10).json().get("models", [])
    model_mb = round(sum(m.get("size", 0) for m in loaded) / 1e6)
except Exception:
    model_mb = None
meta = dict(method=method, model=rag.LLM, peak_mb=round(peak / 1e6), model_mb=model_mb,
            machine=f"{platform.system()} {platform.machine()}, "
                    f"{psutil.virtual_memory().total / 1e9:.0f} GB RAM")
Path("results").mkdir(exist_ok=True)
Path(f"results/{method}.json").write_text(json.dumps(dict(meta=meta, rows=rows), indent=2))
print(f"\nAccuracy {sum(r['correct'] for r in rows)}/{len(rows)}. Saved results/{method}.json")
