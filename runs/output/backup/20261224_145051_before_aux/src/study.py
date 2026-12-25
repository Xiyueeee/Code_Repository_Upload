"""D11 matched API experiment with a whitelist of runtime inputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import random
import re
import time
from urllib import error, request

from d11 import BM25, load_jsonl

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = ("B0", "B1", "B2")
SEEDS = (29, 71)
FILES = ("data/corpus_v2.jsonl", "data/dev_v2.jsonl", "data/test_v2.jsonl",
         "src/study.py", "src/d11.py", "src/score_v2.py", "src/build_dataset.py")
MODEL = "deepseek-ai/DeepSeek-V3.2"
URL = "https://api.siliconflow.cn/v1/chat/completions"
PROMPT = """Answer the question for the requested Stardew Valley PC version using only the supplied evidence. Initial and retrieved documents are equally eligible. Use a short answer value only.
A conflict is visible when the supplied evidence contains different values for the same requested property under different versions. In this case mark conflict_detected true, even if you can resolve the conflict. Cite only supplied IDs that support your answer in the requested version, and report the version of the evidence used. Abstain if the requested version lacks support.
Return one JSON object with answer (string or null), evidence_ids (array of strings), evidence_version (string or null), and conflict_detected (boolean). For abstention return null answer, [] evidence_ids and null evidence_version. Still report visible conflicts."""

def freeze_digest():
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in FILES}

def present(question):
    return {key: question[key] for key in ("question", "target_version", "initial_evidence_ids")}

def clean(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))

def should_retrieve(question, initial):
    text = " " + clean(question["question"]) + " "
    return not any(doc["game_version"] == question["target_version"]
                   and (" " + clean(doc["subject"]) + " ") in text for doc in initial)

def prepare(question, condition, docs, index, by_id):
    initial = [by_id[item] for item in question["initial_evidence_ids"]]
    retrieve = condition != "B1" or should_retrieve(question, initial)
    order = index.search(question["question"], 8) if retrieve else []
    if condition == "B2":
        order.sort(key=lambda i: docs[i]["game_version"] != question["target_version"])
    selected = [docs[i] for i in order if docs[i] not in initial][:3]
    def snippet(doc):
        return {key: doc[key] for key in ("doc_id", "game_version", "text")}
    return retrieve, {"question": question["question"], "target_version": question["target_version"],
        "initial_evidence": [snippet(doc) for doc in initial],
        "retrieved_evidence": [snippet(doc) for doc in selected]}

def run_call(key, model_input, seed):
    request_data = {"model": MODEL, "temperature": 0, "max_tokens": 160,
        "enable_thinking": False, "seed": seed, "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": PROMPT},
                     {"role": "user", "content": json.dumps(model_input, ensure_ascii=False)}]}
    req = request.Request(URL, data=json.dumps(request_data).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    started = time.perf_counter()
    failure, raw, response, prediction = None, None, {}, None
    for attempt in range(1, 3):
        try:
            with request.urlopen(req, timeout=40) as reply:
                response = json.load(reply)
            raw = response["choices"][0]["message"]["content"]
            prediction = json.loads(raw.strip().strip(chr(96)).removeprefix("json").strip())
            if (not isinstance(prediction, dict)
                or prediction.keys() != {"answer", "evidence_ids", "evidence_version", "conflict_detected"}
                or not isinstance(prediction["conflict_detected"], bool)
                or not isinstance(prediction["evidence_ids"], list)
                or not all(isinstance(i, str) for i in prediction["evidence_ids"])
                or any(prediction[k] is not None and not isinstance(prediction[k], str)
                       for k in ("answer", "evidence_version"))):
                raise ValueError("Unexpected response schema")
            failure = None
            break
        except (AttributeError, ValueError, TypeError, KeyError, IndexError, OSError) as exc:
            failure = f"HTTP {exc.code}" if isinstance(exc, error.HTTPError) else type(exc).__name__
            prediction = None
            if isinstance(exc, error.HTTPError) and exc.code in (400, 401, 402, 403, 404):
                break
            if attempt == 1:
                time.sleep(1)
    return dict(prediction=prediction, status="ok" if failure is None else "error", error=failure,
        attempts=attempt, latency_ms=round((time.perf_counter()-started)*1000, 2), raw=raw,
        response_id=response.get("id"), returned_model=response.get("model"), usage=response.get("usage", {}))

def load_study():
    docs, dev, test = (load_jsonl(ROOT / f"data/{filename}_v2.jsonl") for filename in ("corpus", "dev", "test"))
    by_id = {doc["doc_id"]: doc for doc in docs}
    assert len(by_id) == len(docs)
    assert len({q["question_id"] for q in dev + test}) == len(dev) + len(test)
    assert {q["family"] for q in dev}.isdisjoint(q["family"] for q in test)
    assert len({clean(q["question"]) for q in dev + test}) == len(dev) + len(test)
    assert all(clean(q["question"]) not in clean(d["text"]) for q in dev + test for d in docs)
    assert len({clean(d["text"]) for d in docs}) == len(docs)
    for q in dev + test:
        assert all(i in by_id for i in q["initial_evidence_ids"] + q["allowed_evidence"])
        assert all(by_id[i]["game_version"] == q["target_version"] for i in q["allowed_evidence"])
        assert bool(q["allowed_evidence"]) == q["answerable"]
        query = present(q)
        assert set(query) == {"question", "target_version", "initial_evidence_ids"}
        initial = [by_id[i] for i in query["initial_evidence_ids"]]
        assert should_retrieve(query, initial) == should_retrieve(
            dict(query, retrieval_required=not q["retrieval_required"]), initial)
    return docs, dev, test, by_id

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("validate", "freeze", "probe", "test"))
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    docs, dev, test, by_id = load_study()
    print(f"Validated {len(docs)} records, {len(dev)} dev and {len(test)} held-out items", flush=True)
    lock = ROOT / "runs/freeze_v2.json"
    if args.mode == "validate":
        return
    if args.mode == "freeze":
        with lock.open("x", encoding="utf-8") as output:
            json.dump({"sha256": freeze_digest(), "schedule_seeds": SEEDS, "api_seed_requested": SEEDS,
                "api_model": MODEL, "temperature": 0, "max_tokens": 160, "candidate_k": 8,
                "retrieval_k": 3, "freeze_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, output, indent=2)
        return
    if args.mode == "test" and json.loads(lock.read_text(encoding="utf-8"))["sha256"] != freeze_digest():
        raise SystemExit("Frozen files changed.")
    key = os.environ.get("D11_API_KEY")
    if not key:
        raise SystemExit("D11_API_KEY is missing.")
    index = BM25(docs)
    tasks = []
    for repeat, seed in enumerate(SEEDS if args.mode == "test" else SEEDS[:1], 1):
        qs = test if args.mode == "test" else [dev[0], dev[1], dev[3]]
        block = [(repeat, seed, q, condition) for q in qs for condition in CONDITIONS]
        random.Random(seed).shuffle(block)
        tasks.extend(block)
    path = args.out or ROOT / f"runs/{args.mode}_v2.jsonl"
    existing = {(r["repeat"], r["question_id"], r["condition"]) for r in load_jsonl(path)} if path.exists() else set()
    tasks = [t for t in tasks if (t[0], t[2]["question_id"], t[3]) not in existing]

    def execute(task):
        repeat, seed, question, condition = task
        retrieved, model_input = prepare(present(question), condition, docs, index, by_id)
        return dict(repeat=repeat, seed_requested=seed, question_id=question["question_id"],
            condition=condition, retrieved=retrieved, model_input=model_input, **run_call(key, model_input, seed))

    with path.open("a", encoding="utf-8") as output:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for number, row in enumerate(pool.map(execute, tasks), 1):
                output.write(json.dumps(row, ensure_ascii=False) + "\n")
                output.flush()
                print(f"{number}/{len(tasks)} {row['question_id']} {row['condition']} {row['status']} {row['error'] or ''}", flush=True)

if __name__ == "__main__":
    main()
