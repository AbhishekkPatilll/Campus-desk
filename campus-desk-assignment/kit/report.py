"""Builds results/evaluation.xlsx and results/RESULTS.md from your two runs.
Review the sheet, change any wrong 0/1 verdict, then run: python report.py --keep-verdicts"""
import json, sys
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = Path("results/evaluation.xlsx")
runs = {m: json.loads(Path(f"results/{m}.json").read_text()) for m in ("bm25", "hybrid")}

if "--keep-verdicts" in sys.argv:              # take your hand-corrected 0/1 values
    old = load_workbook(OUT)
    for m, run in runs.items():
        for i, row in enumerate(run["rows"], start=2):
            row["correct"] = int(old[m].cell(i, 8).value)
            row["made_up"] = int(old[m].cell(i, 9).value)

wb = Workbook()
summary = wb.active
summary.title = "Summary"
summary.append(["Metric", "Before (bm25)", "After (hybrid)"])
heads = ["ID", "Type", "Question", "Expected", "Section", "Model answer", "Pages retrieved",
         "Correct (1/0)", "Made up (1/0)", "Seconds"]
for m, run in runs.items():
    ws = wb.create_sheet(m)
    ws.append(heads)
    for r in run["rows"]:
        ws.append([r["id"], r["type"], r["question"], r["expected"], r["section"], r["answer"],
                   ", ".join(map(str, r["pages"])), r["correct"], r["made_up"], r["seconds"]])
    for col, w in zip("ABCDEFGHIJ", [6, 11, 46, 30, 16, 60, 15, 13, 13, 9]):
        ws.column_dimensions[col].width = w

metrics = [("Accuracy (all 25)", "=SUM({s}!H2:H26)/25", "0%"),
           ("Easy correct (of 10)", "=SUM({s}!H2:H11)", "0"),
           ("Hard correct (of 10)", "=SUM({s}!H12:H21)", "0"),
           ("Refused correctly (of 5)", "=SUM({s}!H22:H26)", "0"),
           ("Made-up rate", "=SUM({s}!I2:I26)/25", "0%"),
           ("Average response (s)", "=AVERAGE({s}!J2:J26)", "0.0")]
for i, (name, formula, fmt) in enumerate(metrics, start=2):
    summary.append([name, formula.format(s="bm25"), formula.format(s="hybrid")])
    summary[f"B{i}"].number_format = summary[f"C{i}"].number_format = fmt
for label, key in [("Peak RAM, Ollama + script (MB)", "peak_mb"), ("Loaded model size (MB)", "model_mb")]:
    summary.append([label, runs["bm25"]["meta"][key], runs["hybrid"]["meta"][key]])
summary.append(["Model", runs["bm25"]["meta"]["model"], runs["hybrid"]["meta"]["model"]])
summary.append(["Machine", runs["bm25"]["meta"]["machine"], runs["hybrid"]["meta"]["machine"]])
for col, w in zip("ABC", [34, 30, 30]):
    summary.column_dimensions[col].width = w
for ws in wb:
    ws.freeze_panes = "A2"
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name="Arial", bold=c.row == 1, color="FFFFFF" if c.row == 1 else "000000")
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.row == 1:
                c.fill = PatternFill("solid", fgColor="1F3864")
wb.save(OUT)


def stats(rows):
    return (f"{sum(r['correct'] for r in rows) / 25:.0%}",
            f"{sum(r['made_up'] for r in rows) / 25:.0%}",
            f"{sum(r['seconds'] for r in rows) / 25:.1f} s")


b, h = runs["bm25"], runs["hybrid"]
lines = ["# Evaluation results", "", f"Model: {b['meta']['model']} on {b['meta']['machine']}", "",
         "| Metric | Before: BM25 | After: hybrid |", "|---|---|---|"]
for name, x, y in zip(["Accuracy", "Made-up rate", "Avg response"], stats(b["rows"]), stats(h["rows"])):
    lines.append(f"| {name} | {x} | {y} |")
lines.append(f"| Peak RAM (MB) | {b['meta']['peak_mb']} | {h['meta']['peak_mb']} |")
lines += ["", "## Three worst failures (after)", ""]
bad = sorted([r for r in h["rows"] if not r["correct"]], key=lambda r: (-r["made_up"], r["type"] != "not_in_doc"))
for r in bad[:3]:
    lines += [f"**{r['id']}: {r['question']}**", f"- Expected: {r['expected']} (section {r['section']})",
              f"- Got: {r['answer']}", f"- Pages retrieved: {r['pages']}",
              "- Cause (you fill in: wrong page retrieved, table text jumbled, or model misread?):",
              "- Fix:", ""]
if len(bad) < 3:
    lines.append(f"Only {len(bad)} failure(s). Add the weakest passes (slow or vague answers) by hand.")
Path("results/RESULTS.md").write_text("\n".join(lines), encoding="utf-8")
print("Wrote", OUT, "and results/RESULTS.md")
