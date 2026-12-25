"""Generate blind annotation sheets and score inter-annotator agreement.

NEW file; reads only data/test_v2.jsonl and data/corpus_v2.jsonl.

Usage (from repro/):
  python -B src/aux_annotation.py make
  # give runs/output/annotation_blank.csv to annotators, collect as filled_A.csv ...
  python -B src/aux_annotation.py compare --filled runs/output/filled_A.csv
  python -B src/aux_annotation.py compare --filled runs/output/filled_A.csv \
      runs/output/filled_B.csv runs/output/filled_C.csv

make:
{"blank": "D:\\..研究生\\year1_1\\课程\\自然语言处理\\project\\NLP_提交与展示\\D11project\\runs\\output\\annotation_blank.csv", "key_do_not_share": "D:\\..研究生\\year1_1\\课程\\自然语言处理\\project\\NLP_提交与展示\\D11project\\runs\\output\\annotation_key.csv", "items": 18}
compare:
{
  "n_items": 18,
  "annotators": {
    "filled_A": {
      "answer_match_rate": 0.9444,
      "version_match_rate": 0.8889,
      "conflict_match_rate": 1.0,
      "conflict_kappa_vs_gold": 1.0,
      "disagreements": [
        "h04"
      ]
    }
  },
  "pairwise": {}
} 
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

from study import ROOT, freeze_digest


def assert_frozen():
    lock = json.loads((ROOT / "runs/freeze_v2.json").read_text(encoding="utf-8"))
    if lock["sha256"] != freeze_digest():
        raise SystemExit("Frozen files changed. Restore the backup before annotating.")


def load_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def norm(v):
    if v is None:
        return ""
    v = str(v).strip().casefold().rstrip(".").replace("×", "x")
    return re.sub(r"\s+", " ", v)


def make_sheets():
    test = load_jsonl(ROOT / "data/test_v2.jsonl")
    aux = ROOT / "runs" / "output"
    aux.mkdir(parents=True, exist_ok=True)

    blank = aux / "annotation_blank.csv"
    with blank.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["question_id", "question", "target_version", "annotator",
                    "your_answer", "your_version", "conflict_exists",
                    "supporting_doc_ids", "notes"])
        for q in test:
            w.writerow([q["question_id"], q["question"], q["target_version"], "",
                        "", "", "", "", ""])

    key = aux / "annotation_key.csv"
    with key.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["question_id", "question", "target_version",
                    "gold_answer", "gold_version", "gold_conflict",
                    "allowed_evidence", "family"])
        for q in test:
            w.writerow([q["question_id"], q["question"], q["target_version"],
                        q["answer"], q["target_version"], "yes" if q["conflict"] else "no",
                        "|".join(q["allowed_evidence"]), q["family"]])
    print(json.dumps({"blank": str(blank), "key_do_not_share": str(key), "items": len(test)},
                     ensure_ascii=False))


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def kappa(a, b):
    n = len(a)
    if n == 0:
        return 0.0
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = {}, {}
    for x in a:
        ca[x] = ca.get(x, 0) + 1
    for y in b:
        cb[y] = cb.get(y, 0) + 1
    pe = sum((ca.get(c, 0) / n) * (cb.get(c, 0) / n) for c in set(ca) | set(cb))
    if pe >= 1:
        return 1.0 if po == 1 else 0.0
    return (po - pe) / (1 - pe)


def compare(paths):
    key = {r["question_id"]: r for r in read_csv(ROOT / "runs/output/annotation_key.csv")}
    sheets = {Path(p).stem: {r["question_id"]: r for r in read_csv(p)} for p in paths}
    ids = sorted(key)
    for name, rows in sheets.items():
        missing = set(ids) - set(rows)
        if missing:
            raise SystemExit(f"{name} is missing question ids: {sorted(missing)}")

    out = {"n_items": len(ids), "annotators": {}, "pairwise": {}}
    for name, rows in sheets.items():
        ans = [norm(rows[i]["your_answer"]) == norm(key[i]["gold_answer"]) for i in ids]
        ver = [norm(rows[i]["your_version"]) == norm(key[i]["gold_version"]) for i in ids]
        conf_pred = [norm(rows[i]["conflict_exists"]) or "unset" for i in ids]
        conf_gold = [key[i]["gold_conflict"] for i in ids]
        out["annotators"][name] = {
            "answer_match_rate": round(sum(ans) / len(ids), 4),
            "version_match_rate": round(sum(ver) / len(ids), 4),
            "conflict_match_rate": round(sum(x == y for x, y in zip(conf_pred, conf_gold)) / len(ids), 4),
            "conflict_kappa_vs_gold": round(kappa(conf_pred, conf_gold), 4),
            "disagreements": [i for i in ids if not (norm(rows[i]["your_answer"]) == norm(key[i]["gold_answer"]))],
        }

    names = list(sheets)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            ra, rb = sheets[a], sheets[b]
            out["pairwise"][f"{a}_vs_{b}"] = {
                "answer_agreement": round(sum(norm(ra[q]["your_answer"]) == norm(rb[q]["your_answer"]) for q in ids) / len(ids), 4),
                "version_kappa": round(kappa([norm(ra[q]["your_version"]) for q in ids],
                                             [norm(rb[q]["your_version"]) for q in ids]), 4),
                "conflict_kappa": round(kappa([norm(ra[q]["conflict_exists"]) for q in ids],
                                              [norm(rb[q]["conflict_exists"]) for q in ids]), 4),
            }

    dest = ROOT / "runs/output/annotation_report.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"\nWrote {dest}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("make")
    pc = sub.add_parser("compare")
    pc.add_argument("--filled", nargs="+", required=True)
    args = ap.parse_args()
    assert_frozen()
    if args.cmd == "make":
        make_sheets()
    else:
        compare(args.filled)


if __name__ == "__main__":
    main()
