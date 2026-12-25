"""Paired statistics, failure taxonomy and cost table for D11 auxiliary runs.

NEW file. Read-only: it only reads the frozen main log and the auxiliary log.

# Auxiliary analysis (descriptive)

- Paired F1 B3 - B0: +0.000 (95% bootstrap CI [-0.0833, 0.0832])
- McNemar exact on conflict-flag discordance: p = 1.0
- Auxiliary API cost: 72 calls, ¥0.1199 (¥4/M input, ¥6/M output)

## Failure taxonomy (conflict gold = true but not reported)

| condition | not_visible | visible_not_reported |
|---|---:|---:|
| B0 | 0 | 2 |
| B0+ | 0 | 0 |
| B1 | 6 | 1 |
| B2 | 18 | 0 |
| B3 | 0 | 2 |

Wrote D:\..研究生\year1_1\课程\自然语言处理\project\NLP_提交与展示\D11project\runs\output\analysis.json
"""
from __future__ import annotations

import argparse
import json
import math
import random
from pathlib import Path

from d11 import load_jsonl
from study import ROOT, freeze_digest, load_study
from score_v2 import mark
from aux_score import load_marks

IN_YUAN_PER_M = {"prompt": 4.0, "completion": 6.0}  # SiliconFlow DeepSeek-V3.2, CNY / 1M tokens


def assert_frozen():
    lock = json.loads((ROOT / "runs/freeze_v2.json").read_text(encoding="utf-8"))
    if lock["sha256"] != freeze_digest():
        raise SystemExit("Frozen files changed. Restore the backup before analysing.")


def f1_from(rows):
    tp = sum(r["conflict"] and r["reported"] for r in rows)
    fp = sum((not r["conflict"]) and r["reported"] for r in rows)
    fn = sum(r["conflict"] and (not r["reported"]) for r in rows)
    den = 2 * tp + fp + fn
    return (2 * tp / den if den else 0.0), tp, fp, fn


def by_question(marks, condition):
    return {(r, q): m for (r, c, q), m in marks.items() if c == condition}


def bootstrap_diff(a, b, n_boot=5000, seed=29):
    """95% CI for paired F1(a) - F1(b), resampling (repeat, question) pairs."""
    keys = sorted(set(a) & set(b))
    if not keys:
        return {"error": "no paired observations"}
    contrib = []
    for k in keys:
        contrib.append((
            int(a[k]["conflict"] and a[k]["reported"]),
            int((not a[k]["conflict"]) and a[k]["reported"]),
            int(a[k]["conflict"] and (not a[k]["reported"])),
            int(b[k]["conflict"] and b[k]["reported"]),
            int((not b[k]["conflict"]) and b[k]["reported"]),
            int(b[k]["conflict"] and (not b[k]["reported"])),
        ))
    rng = random.Random(seed)
    diffs = []
    for _ in range(n_boot):
        sample = [contrib[rng.randrange(len(contrib))] for _ in contrib]
        atp, afp, afn = sum(x[0] for x in sample), sum(x[1] for x in sample), sum(x[2] for x in sample)
        btp, bfp, bfn = sum(x[3] for x in sample), sum(x[4] for x in sample), sum(x[5] for x in sample)
        fa = 2 * atp / (2 * atp + afp + afn) if (2 * atp + afp + afn) else 0.0
        fb = 2 * btp / (2 * btp + bfp + bfn) if (2 * btp + bfp + bfn) else 0.0
        diffs.append(fa - fb)
    diffs.sort()
    lo = diffs[int(0.025 * len(diffs))]
    hi = diffs[int(0.975 * len(diffs)) - 1]
    point_a, *_ = f1_from([a[k] for k in keys])
    point_b, *_ = f1_from([b[k] for k in keys])
    return {"n_pairs": len(keys), "f1_a": round(point_a, 4), "f1_b": round(point_b, 4),
            "delta": round(point_a - point_b, 4), "ci95": [round(lo, 4), round(hi, 4)],
            "n_boot": n_boot, "seed": seed}


def mcnemar_exact(a, b):
    keys = sorted(set(a) & set(b))
    n01 = sum(a[k]["reported"] and (not b[k]["reported"]) for k in keys)
    n10 = sum((not a[k]["reported"]) and b[k]["reported"] for k in keys)
    n = n01 + n10
    if n == 0:
        p = 1.0
    else:
        tail = sum(math.comb(n, i) for i in range(0, min(n01, n10) + 1))
        p = min(1.0, 2 * tail / (2 ** n))
    return {"a_only": n01, "b_only": n10, "n_discordant": n, "p_two_sided": round(p, 5)}


def failure_rows(marks, condition):
    out = []
    for (rep, _c, qid), m in sorted(marks.items()):
        if _c != condition or not m["conflict"] or m["reported"]:
            continue
        kind = "not_visible" if not m["visible_conflict"] else "visible_not_reported"
        out.append({"repeat": rep, "question_id": qid, "failure_type": kind})
    return out


def cost_table(paths):
    prompt = completion = calls = 0
    for p in paths:
        for row in load_jsonl(p):
            if row.get("status") != "ok":
                continue
            calls += 1
            usage = row.get("usage") or {}
            prompt += usage.get("prompt_tokens", 0) or 0
            completion += usage.get("completion_tokens", 0) or 0
    yuan = (prompt * IN_YUAN_PER_M["prompt"] + completion * IN_YUAN_PER_M["completion"]) / 1_000_000
    return {"calls": calls, "prompt_tokens": prompt, "completion_tokens": completion,
            "estimated_cny": round(yuan, 4), "pricing": IN_YUAN_PER_M}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--main-log", default="runs/test_v2.jsonl")
    ap.add_argument("--aux-log", default="runs/output/aux_test.jsonl")
    ap.add_argument("--target", default="B3")
    ap.add_argument("--baseline", default="B0")
    ap.add_argument("--out", default="runs/output/analysis.json")
    args = ap.parse_args()

    assert_frozen()
    main_marks = load_marks(ROOT / args.main_log)
    aux_marks = load_marks(ROOT / args.aux_log)
    all_marks = {**main_marks, **aux_marks}

    a = by_question(all_marks, args.target)
    b = by_question(all_marks, args.baseline)
    if not a or not b:
        raise SystemExit("Missing target or baseline condition in logs.")

    result = {
        "paired_f1_bootstrap": bootstrap_diff(a, b),
        "mcnemar_exact": mcnemar_exact(a, b),
        "failures": {},
        "cost": cost_table([ROOT / args.aux_log]),
        "note": "Bootstrap resamples (repeat, question) pairs from the frozen 18-question holdout; "
                "McNemar uses discordant conflict-flag pairs. Both are descriptive, not a claim of "
                "population-level significance.",
    }
    for cond in sorted({c for _r, c, _q in all_marks}):
        result["failures"][cond] = failure_rows(all_marks, cond)

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    md = [
        "# Auxiliary analysis (descriptive)",
        "",
        f"- Paired F1 {args.target} - {args.baseline}: "
        f"{result['paired_f1_bootstrap']['delta']:+.3f} "
        f"(95% bootstrap CI {result['paired_f1_bootstrap']['ci95']})",
        f"- McNemar exact on conflict-flag discordance: p = {result['mcnemar_exact']['p_two_sided']}",
        f"- Auxiliary API cost: {result['cost']['calls']} calls, "
        f"¥{result['cost']['estimated_cny']} (¥4/M input, ¥6/M output)",
        "",
        "## Failure taxonomy (conflict gold = true but not reported)",
        "",
        "| condition | not_visible | visible_not_reported |",
        "|---|---:|---:|",
    ]
    for cond, rows in result["failures"].items():
        nv = sum(r["failure_type"] == "not_visible" for r in rows)
        vr = sum(r["failure_type"] == "visible_not_reported" for r in rows)
        md.append(f"| {cond} | {nv} | {vr} |")
    (out_path.with_suffix(".md")).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\nWrote {out_path}")


if __name__ == "__main__":
    main()
