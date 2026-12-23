"""Score persisted D11 traces against frozen labels and visible evidence."""
import argparse
import json
import math
from pathlib import Path
import re
import statistics

from d11 import load_jsonl
from study import CONDITIONS, ROOT, SEEDS, freeze_digest, load_study

def canonical(value):
    if value is None:
        return None
    value = value.casefold().strip().rstrip(".").replace("×", "x")
    value = re.sub(r"\s*x\s*(?=\d)", "x", value)
    value = re.sub(r"(?<=\d)\s+%", "%", value)
    return " ".join(value.split())

def answer_matches(value, gold):
    value, gold = canonical(value), canonical(gold)
    if value == gold:
        return True
    variants = {"fishing festival": {"mini fishing festival", "a mini fishing festival", "a fishing festival"},
                "golden walnuts": {"remaining golden walnuts", "all remaining golden walnuts"},
                "1 clam": {"one clam"}, "5 moss": {"five moss"},
                "5 bone fragments": {"five bone fragments"}}
    return value in variants.get(gold, set())

def mark(row, q, docs):
    pred = row["prediction"]
    model_input = row["model_input"]
    ids = {d["doc_id"] for d in model_input["initial_evidence"] + model_input["retrieved_evidence"]}
    # Fixed corpus conflict label and a conditional metric on conflicts visible to the model.
    family = q["family"]
    visible = {docs[i]["value"] for i in ids if docs[i]["family"] == family}
    reported = bool(pred and pred["conflict_detected"])
    answer = bool(pred and answer_matches(pred["answer"], q["answer"]))
    cited = set(pred["evidence_ids"]) if pred else set()
    version = bool(pred and pred["answer"] and pred["evidence_version"] == q["target_version"]
        and cited and cited <= ids and cited <= set(q["allowed_evidence"]))
    if q["answerable"] and not cited:
        version = False
    return dict(answer=answer, version=version, eligible=q["answerable"], conflict=q["conflict"],
        visible_conflict=len(visible)>1, reported=reported, retrieves=row["retrieved"],
        needs=q["retrieval_required"], ms=row["latency_ms"], ok=row["status"]=="ok",
        attempts=row["attempts"], qid=q["question_id"], tokens=row["usage"].get("total_tokens") or 0)

def summarize(marks):
    def f1(label):
        tp = sum(r[label] and r["reported"] for r in marks)
        fp = sum(not r[label] and r["reported"] for r in marks)
        fn = sum(r[label] and not r["reported"] for r in marks)
        return {"tp":tp,"fp":fp,"fn":fn,"f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0}
    times = sorted(r["ms"] for r in marks)
    return dict(n=len(marks), answer=sum(r["answer"] for r in marks), correct_version=sum(r["version"] for r in marks),
        version_n=sum(r["eligible"] for r in marks), conflict=f1("conflict"), visible_conflict=f1("visible_conflict"),
        visible_n=sum(r["visible_conflict"] for r in marks), retrieval=sum(r["retrieves"] for r in marks),
        unnecessary=sum(r["retrieves"] and not r["needs"] for r in marks), unnecessary_n=sum(not r["needs"] for r in marks),
        missed=sum(not r["retrieves"] and r["needs"] for r in marks), needed_n=sum(r["needs"] for r in marks),
        p50_ms=statistics.median(times), p95_ms=times[math.ceil(.95*len(times))-1],
        successful=sum(r["ok"] for r in marks), attempts=sum(r["attempts"] for r in marks),
        reported_tokens=sum(r["tokens"] for r in marks))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, default=ROOT / "runs/test_v2.jsonl")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if json.loads((ROOT / "runs/freeze_v2.json").read_text(encoding="utf-8"))["sha256"] != freeze_digest():
        raise SystemExit("Frozen files changed.")
    _, _, test, docs = load_study()
    by_id = {q["question_id"]:q for q in test}
    expected = {(r,c,q) for r in range(1,len(SEEDS)+1) for c in CONDITIONS for q in by_id}
    logs = load_jsonl(args.log)
    actual = {(r["repeat"], r["condition"], r["question_id"]) for r in logs}
    if actual != expected or len(logs) != len(expected):
        raise SystemExit("A complete, unique repeated test grid is required.")
    by_condition = {}
    for c in CONDITIONS:
        rows = [(r["repeat"],mark(r,by_id[r["question_id"]],docs)) for r in logs if r["condition"]==c]
        by_condition[c] = {"all":summarize([m for _,m in rows]),
                          "repeat":[summarize([m for j,m in rows if j==i]) for i in range(1,len(SEEDS)+1)]}
    output = json.dumps(by_condition,indent=2)+"\n"
    if args.out:
        args.out.write_text(output,encoding="utf-8")
    print(output,end="")

if __name__=="__main__":
    main()
