"""Run D11 auxiliary API experiments. NEW file; frozen files are read-only.

Examples (run from repro/):
  python -B src/aux_backup.py --tag before_aux
  python -B src/aux_run.py --conditions B3 B0+ --repeats 2 --dry-run
  export D11_API_KEY=sk-...
  python -B src/aux_run.py --conditions B3 B0+ --repeats 2 \
      --out runs/output/aux_test.jsonl


1/216 h05 B3 dry-run
2/216 h04 B0+ dry-run
3/216 h11 B2k1 dry-run
4/216 h15 B3 dry-run
5/216 h08 B0+ dry-run
6/216 h17 B2k5 dry-run
7/216 h03 B2k2 dry-run
8/216 h01 B2k5 dry-run
9/216 h02 B0+ dry-run
10/216 h15 B2k2 dry-run
11/216 h17 B3 dry-run
12/216 h03 B2k1 dry-run
13/216 h10 B2k5 dry-run
14/216 h17 B2k1 dry-run
15/216 h16 B2k2 dry-run
16/216 h08 B2k5 dry-run
17/216 h14 B0+ dry-run
18/216 h04 B2k4 dry-run
19/216 h01 B2k2 dry-run
20/216 h09 B2k2 dry-run
21/216 h14 B2k4 dry-run
22/216 h06 B0+ dry-run
23/216 h06 B2k1 dry-run
24/216 h18 B3 dry-run
25/216 h18 B2k1 dry-run
26/216 h13 B2k1 dry-run
27/216 h11 B0+ dry-run
28/216 h06 B2k2 dry-run
29/216 h06 B2k4 dry-run
30/216 h15 B2k4 dry-run
31/216 h03 B3 dry-run
32/216 h01 B0+ dry-run
33/216 h01 B3 dry-run
34/216 h03 B2k5 dry-run
35/216 h16 B2k4 dry-run
36/216 h04 B2k1 dry-run
37/216 h09 B3 dry-run
38/216 h18 B2k5 dry-run
39/216 h05 B2k5 dry-run
40/216 h05 B2k2 dry-run
41/216 h07 B2k4 dry-run
42/216 h05 B2k1 dry-run
43/216 h15 B2k5 dry-run
44/216 h10 B2k4 dry-run
45/216 h12 B2k5 dry-run
46/216 h16 B2k5 dry-run
47/216 h14 B2k2 dry-run
48/216 h16 B3 dry-run
49/216 h18 B2k4 dry-run
50/216 h03 B2k4 dry-run
51/216 h02 B2k1 dry-run
52/216 h04 B2k5 dry-run
53/216 h08 B2k4 dry-run
54/216 h02 B3 dry-run
55/216 h09 B0+ dry-run
56/216 h13 B0+ dry-run
57/216 h11 B2k4 dry-run
58/216 h12 B2k1 dry-run
59/216 h13 B2k2 dry-run
60/216 h06 B3 dry-run
61/216 h07 B2k5 dry-run
62/216 h08 B2k2 dry-run
63/216 h07 B0+ dry-run
64/216 h15 B2k1 dry-run
65/216 h07 B2k2 dry-run
66/216 h04 B3 dry-run
67/216 h12 B3 dry-run
68/216 h11 B3 dry-run
69/216 h14 B3 dry-run
70/216 h14 B2k1 dry-run
71/216 h17 B2k4 dry-run
72/216 h06 B2k5 dry-run
73/216 h07 B2k1 dry-run
74/216 h10 B3 dry-run
75/216 h15 B0+ dry-run
76/216 h16 B2k1 dry-run
77/216 h12 B0+ dry-run
78/216 h13 B3 dry-run
79/216 h09 B2k4 dry-run
80/216 h10 B0+ dry-run
81/216 h16 B0+ dry-run
82/216 h04 B2k2 dry-run
83/216 h10 B2k2 dry-run
84/216 h05 B0+ dry-run
85/216 h17 B0+ dry-run
86/216 h12 B2k2 dry-run
87/216 h18 B0+ dry-run
88/216 h08 B3 dry-run
89/216 h11 B2k2 dry-run
90/216 h02 B2k4 dry-run
91/216 h17 B2k2 dry-run
92/216 h05 B2k4 dry-run
93/216 h14 B2k5 dry-run
94/216 h10 B2k1 dry-run
95/216 h03 B0+ dry-run
96/216 h01 B2k4 dry-run
97/216 h01 B2k1 dry-run
98/216 h09 B2k5 dry-run
99/216 h09 B2k1 dry-run
100/216 h18 B2k2 dry-run
101/216 h11 B2k5 dry-run
102/216 h02 B2k5 dry-run
103/216 h07 B3 dry-run
104/216 h13 B2k5 dry-run
105/216 h13 B2k4 dry-run
106/216 h08 B2k1 dry-run
107/216 h02 B2k2 dry-run
108/216 h12 B2k4 dry-run
109/216 h01 B2k5 dry-run
110/216 h08 B0+ dry-run
111/216 h12 B2k4 dry-run
112/216 h17 B2k1 dry-run
113/216 h17 B0+ dry-run
114/216 h16 B0+ dry-run
115/216 h06 B2k4 dry-run
116/216 h03 B2k1 dry-run
117/216 h03 B2k5 dry-run
118/216 h18 B2k2 dry-run
119/216 h12 B2k5 dry-run
120/216 h06 B2k5 dry-run
121/216 h12 B2k2 dry-run
122/216 h13 B3 dry-run
123/216 h14 B3 dry-run
124/216 h02 B2k2 dry-run
125/216 h06 B2k1 dry-run
126/216 h11 B2k1 dry-run
127/216 h09 B2k5 dry-run
128/216 h16 B2k4 dry-run
129/216 h08 B2k5 dry-run
130/216 h10 B2k1 dry-run
131/216 h01 B3 dry-run
132/216 h14 B2k1 dry-run
133/216 h09 B2k1 dry-run
134/216 h05 B2k2 dry-run
135/216 h05 B2k5 dry-run
136/216 h07 B2k4 dry-run
137/216 h04 B2k5 dry-run
138/216 h13 B2k2 dry-run
139/216 h14 B2k5 dry-run
140/216 h08 B3 dry-run
141/216 h11 B3 dry-run
142/216 h04 B2k1 dry-run
143/216 h09 B3 dry-run
144/216 h05 B2k4 dry-run
145/216 h15 B2k2 dry-run
146/216 h02 B2k4 dry-run
147/216 h13 B0+ dry-run
148/216 h07 B2k2 dry-run
149/216 h12 B3 dry-run
150/216 h15 B2k1 dry-run
151/216 h09 B2k4 dry-run
152/216 h09 B2k2 dry-run
153/216 h10 B2k5 dry-run
154/216 h11 B2k2 dry-run
155/216 h07 B3 dry-run
156/216 h16 B2k5 dry-run
157/216 h06 B3 dry-run
158/216 h05 B2k1 dry-run
159/216 h02 B2k1 dry-run
160/216 h15 B2k5 dry-run
161/216 h10 B3 dry-run
162/216 h03 B2k2 dry-run
163/216 h02 B3 dry-run
164/216 h14 B2k2 dry-run
165/216 h11 B0+ dry-run
166/216 h17 B2k4 dry-run
167/216 h03 B0+ dry-run
168/216 h04 B2k4 dry-run
169/216 h15 B0+ dry-run
170/216 h18 B0+ dry-run
171/216 h07 B0+ dry-run
172/216 h07 B2k1 dry-run
173/216 h08 B2k2 dry-run
174/216 h12 B2k1 dry-run
175/216 h16 B2k2 dry-run
176/216 h04 B3 dry-run
177/216 h06 B0+ dry-run
178/216 h01 B2k1 dry-run
179/216 h03 B3 dry-run
180/216 h10 B2k2 dry-run
181/216 h10 B0+ dry-run
182/216 h18 B2k5 dry-run
183/216 h17 B2k5 dry-run
184/216 h16 B2k1 dry-run
185/216 h13 B2k1 dry-run
186/216 h09 B0+ dry-run
187/216 h16 B3 dry-run
188/216 h13 B2k5 dry-run
189/216 h15 B3 dry-run
190/216 h01 B2k4 dry-run
191/216 h04 B2k2 dry-run
192/216 h14 B2k4 dry-run
193/216 h08 B2k1 dry-run
194/216 h03 B2k4 dry-run
195/216 h10 B2k4 dry-run
196/216 h08 B2k4 dry-run
197/216 h12 B0+ dry-run
198/216 h15 B2k4 dry-run
199/216 h01 B2k2 dry-run
200/216 h11 B2k4 dry-run
201/216 h05 B3 dry-run
202/216 h13 B2k4 dry-run
203/216 h02 B0+ dry-run
204/216 h18 B2k4 dry-run
205/216 h17 B2k2 dry-run
206/216 h02 B2k5 dry-run
207/216 h18 B2k1 dry-run
208/216 h05 B0+ dry-run
209/216 h17 B3 dry-run
210/216 h04 B0+ dry-run
211/216 h06 B2k2 dry-run
212/216 h01 B0+ dry-run
213/216 h18 B3 dry-run
214/216 h14 B0+ dry-run
215/216 h11 B2k5 dry-run
216/216 h07 B2k5 dry-run
{"written": 216, "out": "D:\\..研究生\\year1_1\\课程\\自然语言处理\\project\\NLP_提交与展示\\D11project\\runs\\output\\dryrun.jsonl", "dry_run": true}
1/72 h13 B0+ ok
2/72 h05 B0+ ok
3/72 h16 B3 ok
4/72 h13 B3 ok
5/72 h18 B3 ok
6/72 h17 B0+ ok
7/72 h16 B0+ ok
8/72 h05 B3 ok
9/72 h04 B3 ok
10/72 h14 B0+ ok
11/72 h17 B3 ok
12/72 h11 B0+ ok
13/72 h12 B0+ ok
14/72 h10 B0+ ok
15/72 h09 B0+ ok
16/72 h14 B3 ok
17/72 h06 B3 ok
18/72 h08 B0+ ok
19/72 h02 B3 ok
20/72 h15 B3 ok
21/72 h04 B0+ ok
22/72 h11 B3 ok
23/72 h08 B3 ok
24/72 h02 B0+ ok
25/72 h01 B0+ ok
26/72 h01 B3 ok
27/72 h07 B0+ ok
28/72 h07 B3 ok
29/72 h06 B0+ ok
30/72 h15 B0+ ok
31/72 h09 B3 ok
32/72 h03 B0+ ok
33/72 h10 B3 ok
34/72 h12 B3 ok
35/72 h03 B3 ok
36/72 h18 B0+ ok
37/72 h14 B0+ ok
38/72 h07 B3 ok
39/72 h02 B0+ ok
40/72 h04 B0+ ok
41/72 h12 B0+ ok
42/72 h08 B0+ ok
43/72 h07 B0+ ok
44/72 h11 B0+ ok
45/72 h09 B0+ ok
46/72 h16 B0+ ok
47/72 h10 B3 ok
48/72 h12 B3 ok
49/72 h16 B3 ok
50/72 h06 B3 ok
51/72 h03 B0+ ok
52/72 h03 B3 ok
53/72 h08 B3 ok
54/72 h06 B0+ ok
55/72 h18 B0+ ok
56/72 h17 B0+ ok
57/72 h15 B0+ ok
58/72 h13 B0+ ok
59/72 h10 B0+ ok
60/72 h01 B0+ ok
61/72 h18 B3 ok
62/72 h15 B3 ok
63/72 h02 B3 ok
64/72 h05 B3 ok
65/72 h04 B3 ok
66/72 h13 B3 ok
67/72 h14 B3 ok
68/72 h05 B0+ ok
69/72 h09 B3 ok
70/72 h01 B3 ok
71/72 h17 B3 ok
72/72 h11 B3 ok
{"written": 72, "out": "D:\\..研究生\\year1_1\\课程\\自然语言处理\\project\\NLP_提交与展示\\D11project\\runs\\output\\aux_test.jsonl", "dry_run": false}
      
1/144 h17 B2k4 ok
2/144 h01 B2k1 ok
3/144 h04 B2k2 ok
4/144 h11 B2k1 ok
5/144 h15 B2k5 ok
6/144 h02 B2k5 ok
7/144 h09 B2k5 ok
8/144 h06 B2k5 ok
9/144 h10 B2k5 ok
10/144 h16 B2k1 ok
11/144 h14 B2k5 ok
12/144 h16 B2k4 ok
13/144 h16 B2k5 ok
14/144 h10 B2k2 ok
15/144 h16 B2k2 ok
16/144 h03 B2k1 ok
17/144 h14 B2k1 ok
18/144 h17 B2k5 ok
19/144 h01 B2k5 ok
20/144 h17 B2k1 ok
21/144 h12 B2k2 ok
22/144 h06 B2k1 ok
23/144 h05 B2k4 ok
24/144 h08 B2k2 ok
25/144 h18 B2k5 ok
26/144 h07 B2k1 ok
27/144 h02 B2k1 ok
28/144 h05 B2k1 ok
29/144 h04 B2k5 ok
30/144 h07 B2k2 ok
31/144 h08 B2k4 ok
32/144 h15 B2k2 ok
33/144 h11 B2k5 ok
34/144 h09 B2k1 ok
35/144 h05 B2k2 ok
36/144 h05 B2k5 ok
37/144 h11 B2k4 ok
38/144 h13 B2k2 ok
39/144 h12 B2k5 ok
40/144 h09 B2k2 ok
41/144 h18 B2k1 ok
42/144 h13 B2k1 ok
43/144 h07 B2k5 ok
44/144 h15 B2k1 ok
45/144 h03 B2k4 ok
46/144 h15 B2k4 ok
47/144 h04 B2k1 ok
48/144 h12 B2k4 ok
49/144 h07 B2k4 ok
50/144 h09 B2k4 ok
51/144 h10 B2k4 ok
52/144 h06 B2k2 ok
53/144 h08 B2k5 ok
54/144 h02 B2k2 ok
55/144 h06 B2k4 ok
56/144 h13 B2k5 ok
57/144 h04 B2k4 ok
58/144 h11 B2k2 ok
59/144 h08 B2k1 ok
60/144 h14 B2k4 ok
61/144 h02 B2k4 ok
62/144 h01 B2k4 ok
63/144 h01 B2k2 ok
64/144 h14 B2k2 ok
65/144 h13 B2k4 ok
66/144 h18 B2k2 ok
67/144 h17 B2k2 ok
68/144 h03 B2k5 ok
69/144 h10 B2k1 ok
70/144 h12 B2k1 ok
71/144 h03 B2k2 ok
72/144 h18 B2k4 ok
73/144 h10 B2k1 ok
74/144 h06 B2k2 ok
75/144 h04 B2k4 ok
76/144 h12 B2k4 ok
77/144 h04 B2k2 ok
78/144 h05 B2k2 ok
79/144 h11 B2k1 ok
80/144 h02 B2k2 ok
81/144 h12 B2k5 ok
82/144 h13 B2k5 ok
83/144 h17 B2k5 ok
84/144 h07 B2k4 ok
85/144 h08 B2k4 ok
86/144 h14 B2k4 ok
87/144 h15 B2k4 ok
88/144 h16 B2k2 ok
89/144 h12 B2k2 ok
90/144 h14 B2k5 ok
91/144 h10 B2k5 ok
92/144 h09 B2k4 ok
93/144 h09 B2k5 ok
94/144 h13 B2k2 ok
95/144 h01 B2k1 ok
96/144 h05 B2k4 ok
97/144 h08 B2k5 ok
98/144 h17 B2k1 ok
99/144 h05 B2k1 ok
100/144 h14 B2k2 ok
101/144 h16 B2k5 ok
102/144 h02 B2k5 ok
103/144 h02 B2k1 ok
104/144 h11 B2k5 ok
105/144 h04 B2k5 ok
106/144 h11 B2k4 ok
107/144 h02 B2k4 ok
108/144 h08 B2k1 ok
109/144 h07 B2k5 ok
110/144 h06 B2k1 ok
111/144 h03 B2k2 ok
112/144 h15 B2k5 ok
113/144 h10 B2k2 ok
114/144 h07 B2k1 ok
115/144 h15 B2k2 ok
116/144 h16 B2k1 ok
117/144 h13 B2k4 ok
118/144 h01 B2k4 ok
119/144 h03 B2k4 ok
120/144 h18 B2k5 ok
121/144 h06 B2k4 ok
122/144 h03 B2k1 ok
123/144 h13 B2k1 ok
124/144 h08 B2k2 ok
125/144 h15 B2k1 ok
126/144 h06 B2k5 ok
127/144 h18 B2k4 ok
128/144 h12 B2k1 ok
129/144 h14 B2k1 ok
130/144 h18 B2k2 ok
131/144 h16 B2k4 ok
132/144 h04 B2k1 ok
133/144 h10 B2k4 ok
134/144 h01 B2k5 ok
135/144 h09 B2k1 ok
136/144 h17 B2k4 ok
137/144 h03 B2k5 ok
138/144 h18 B2k1 ok
139/144 h07 B2k2 ok
140/144 h05 B2k5 ok
141/144 h09 B2k2 ok
142/144 h01 B2k2 ok
143/144 h17 B2k2 ok
144/144 h11 B2k2 ok
{"written": 144, "out": "D:\\..研究生\\year1_1\\课程\\自然语言处理\\project\\NLP_提交与展示\\D11project\\runs\\output\\aux_test_budget.jsonl", "dry_run": false}
      """
from __future__ import annotations

import argparse
import json
import os
import random
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib import error, request

from d11 import BM25, load_jsonl
from study import MODEL, ROOT, SEEDS, URL, PROMPT, freeze_digest, present
from aux_prepare import AUX_CONDITIONS, parse_aux_condition, prepare_aux

# Prompt-only intervention. Output schema is deliberately UNCHANGED so the
# frozen deterministic scorer can still be used verbatim.
REASON_PROMPT = (
    PROMPT
    + " Before setting conflict_detected, explicitly enumerate the version-value "
      "pairs visible in the supplied evidence and compare them."
)


def assert_frozen():
    lock = json.loads((ROOT / "runs/freeze_v2.json").read_text(encoding="utf-8"))
    if lock["sha256"] != freeze_digest():
        raise SystemExit("Frozen files changed. Restore the backup before running auxiliary experiments.")


def run_call(key, model_input, seed, prompt):
    """Same validation as study.run_call, with a configurable prompt only."""
    payload = {
        "model": MODEL, "temperature": 0, "max_tokens": 160,
        "enable_thinking": False, "seed": seed,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": prompt},
                     {"role": "user", "content": json.dumps(model_input, ensure_ascii=False)}],
    }
    req = request.Request(
        URL, data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    started = time.perf_counter()
    failure, raw, response, prediction = None, None, {}, None
    for attempt in range(1, 3):
        try:
            with request.urlopen(req, timeout=40) as reply:
                response = json.load(reply)
            raw = response["choices"][0]["message"]["content"]
            prediction = json.loads(
                raw.strip().strip(chr(96)).removeprefix("json").strip())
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
    return dict(
        prediction=prediction, status="ok" if failure is None else "error", error=failure,
        attempts=attempt, latency_ms=round((time.perf_counter() - started) * 1000, 2),
        raw=raw, response_id=response.get("id"),
        returned_model=response.get("model"), usage=response.get("usage", {}))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--conditions", nargs="+", default=["B3", "B0+"])
    ap.add_argument("--repeats", type=int, choices=[1, 2], default=2)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=None,
                    help="Output log. Defaults to runs/output/aux_test.jsonl, or "
                         "runs/output/dryrun.jsonl under --dry-run.")
    ap.add_argument("--dry-run", action="store_true",
                    help="Build model inputs and write them WITHOUT any API call.")
    args = ap.parse_args()

    for cond in args.conditions:
        if cond not in AUX_CONDITIONS:
            raise SystemExit(f"Unsupported condition {cond}. Choose from {AUX_CONDITIONS}")

    out_rel = args.out or ("runs/output/dryrun.jsonl" if args.dry_run else "runs/output/aux_test.jsonl")
    assert_frozen()
    docs = load_jsonl(ROOT / "data/corpus_v2.jsonl")
    test = load_jsonl(ROOT / "data/test_v2.jsonl")
    by_id = {d["doc_id"]: d for d in docs}
    index = BM25(docs)

    tasks = []
    seeds = SEEDS[:args.repeats]
    for repeat, seed in enumerate(seeds, 1):
        block = [(repeat, seed, q, cond) for q in test for cond in args.conditions]
        random.Random(seed).shuffle(block)
        tasks.extend(block)

    out_path = Path(out_rel)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    existing = ({(r["repeat"], r["question_id"], r["condition"])
                 for r in load_jsonl(out_path)} if out_path.exists() else set())
    tasks = [t for t in tasks if (t[0], t[2]["question_id"], t[3]) not in existing]

    if not tasks:
        print(json.dumps({"new_tasks": 0, "out": str(out_path)}))
        return

    if not args.dry_run:
        key = os.environ.get("D11_API_KEY")
        if not key:
            raise SystemExit("D11_API_KEY is missing. Set it or use --dry-run.")

    def execute(task):
        repeat, seed, question, cond = task
        internal, k, kind = parse_aux_condition(cond)
        retrieved, model_input = prepare_aux(
            present(question), internal, docs, index, by_id, retrieval_k=k)
        row = dict(repeat=repeat, seed_requested=seed,
                   question_id=question["question_id"], condition=cond,
                   retrieved=retrieved, model_input=model_input)
        if args.dry_run:
            row.update(prediction=None, status="dry-run", error=None, attempts=0,
                       latency_ms=0, raw=None, response_id=None,
                       returned_model=None, usage={})
            return row
        row.update(run_call(key, model_input, seed,
                            REASON_PROMPT if kind == "reason" else PROMPT))
        return row

    with out_path.open("a", encoding="utf-8") as fh:
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for n, row in enumerate(pool.map(execute, tasks), 1):
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"{n}/{len(tasks)} {row['question_id']} {row['condition']} "
                      f"{row['status']} {row.get('error') or ''}", flush=True)

    print(json.dumps({"written": len(tasks), "out": str(out_path),
                      "dry_run": bool(args.dry_run)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
