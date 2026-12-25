"""Score auxiliary logs with the FROZEN deterministic scorer functions.

NEW file. It imports mark/summarize from score_v2.py but never calls
score_v2.main(), so the frozen main grid and summary_v2.json stay untouched.

cond       ans     ver  confF1  vis/26  unnec    p50    p95     tok
B0+     36/36   32/32    1.000   26/26  8/8    3.76   8.24   14666
B3      36/36   32/32    0.960   26/26  8/8    3.69   8.83   13780
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from d11 import load_jsonl
from study import ROOT, freeze_digest, load_study
from score_v2 import mark, summarize


def assert_frozen():
    lock = json.loads((ROOT / "runs/freeze_v2.json").read_text(encoding="utf-8"))
    if lock["sha256"] != freeze_digest():
        raise SystemExit("Frozen files changed. Restore the backup before scoring.")


def load_marks(log_path):
    """Return {(repeat, condition, qid): mark_dict} for successful rows."""
    # NOTE: score_v2.main binds the 4th return value of load_study() to `docs`
    # (it is actually the doc_id->document dict). Mirror that exactly.
    _docs, _dev, test, by_id = load_study()
    qmap = {q["question_id"]: q for q in test}
    out = {}
    for row in load_jsonl(log_path):
        if row.get("status") != "ok" or not row.get("prediction"):
            continue
        key = (row["repeat"], row["condition"], row["question_id"])
        if key in out:
            raise SystemExit(f"Duplicate auxiliary row: {key}")
        out[key] = mark(row, qmap[row["question_id"]], by_id)
    return out


def summarize_condition(marks, repeats):
    by_repeat = {}
    for r in range(1, repeats + 1):
        vals = [m for (rep, _c, _q), m in marks.items() if rep == r]
        if vals:
            by_repeat[str(r)] = summarize(vals)
    return {"all": summarize(list(marks.values())), "repeat": by_repeat}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--log", default="runs/output/aux_test.jsonl")
    ap.add_argument("--out", default="runs/output/aux_summary.json")
    args = ap.parse_args()

    assert_frozen()
    log_path = Path(args.log)
    if not log_path.is_absolute():
        log_path = ROOT / log_path
    marks = load_marks(log_path)
    if not marks:
        raise SystemExit("No successful rows in the auxiliary log.")

    _, _, test, _ = load_study()
    qids = {q["question_id"] for q in test}
    conditions = sorted({cond for _r, cond, _q in marks})
    per_cond = {}
    for cond in conditions:
        rows = [(r, q) for (r, c, q) in marks if c == cond]
        if {q for _r, q in rows} != qids:
            raise SystemExit(f"Condition {cond} does not cover all 18 held-out questions.")
        cond_marks = {k: m for k, m in marks.items() if k[1] == cond}
        per_cond[cond] = summarize_condition(cond_marks, max(r for r, _q in rows))

    out = {"source_log": str(log_path), "conditions": per_cond}
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    header = f"{'cond':<6} {'ans':>7} {'ver':>7} {'confF1':>7} {'vis/26':>7} {'unnec':>6} {'p50':>6} {'p95':>6} {'tok':>7}"
    print(header)
    for cond, s in per_cond.items():
        a = s["all"]
        n_conflict_gold = a["conflict"]["tp"] + a["conflict"]["fn"]
        print(f"{cond:<6} {a['answer']:>3}/{a['n']:<3} {a['correct_version']:>3}/{a['version_n']:<3} "
              f"{a['conflict']['f1']:>7.3f} {a['visible_n']:>4}/{n_conflict_gold:<2} "
              f"{a['unnecessary']:>2}/{a['unnecessary_n']:<2} "
              f"{a['p50_ms']/1000:>6.2f} {a['p95_ms']/1000:>6.2f} {a['reported_tokens']:>7}")
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
