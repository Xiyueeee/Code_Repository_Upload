"""Refresh the offline replay from the locked study traces and summary."""
import json
from pathlib import Path
import re

from d11 import load_jsonl
from score_v2 import mark
from study import ROOT, load_study

def main():
    _, _, questions, documents = load_study()
    by_question = {q["question_id"]:q for q in questions}
    rows = load_jsonl(ROOT / "runs/test_v2.jsonl")
    assert len(rows) == 108
    for row in rows:
        row["score"] = mark(row, by_question[row["question_id"]], documents)
    payload = json.dumps({"questions":questions, "documents":list(documents.values()), "rows":rows,
        "summary":json.loads((ROOT / "runs/summary_v2.json").read_text(encoding="utf-8"))},ensure_ascii=False)
    target = ROOT.parent / "交互演示.html"
    original = target.read_text(encoding="utf-8")
    output, count = re.subn(r'(<script id="run-data" type="application/json">).*?(</script>)',
        lambda m:m[1]+payload.replace("<","\\u003c")+m[2],original,flags=re.S)
    assert count == 1
    target.write_text(output,encoding="utf-8")

if __name__ == "__main__":
    main()
