# When Game Guides Go Stale · CSC5051 D11

Can a retrieval policy answer for the requested game version and still expose conflicting rules? Across 18 held-out questions and two repeats, all three main conditions scored 36/36 on answers and 32/32 on evidence version. B1 skipped 8/8 unnecessary searches. B2 surfaced only 8/26 conflicting evidence pairs and its corpus-level conflict F1 was .471 versus .960 for B0. Auxiliary mechanism checks then confirmed the cause: reserving one rival-version slot at the same budget restored visibility to 26/26 (F1 .960, $\Delta F_1=+.489$, $p=3\times10^{-5}$), a one-sentence enumeration instruction raised B0 to F1 1.000, and an independent blind re-annotation of the 18 held-out conflict labels reached $\kappa=1.000$.

Open a terminal at the repository root (the `repro` folder in the delivery bundle). All scripts use the Python 3.10+ standard library; no `pip` packages or GPU are required. The recorded experiment and validation used Python 3.12.10 on Windows.

---

## 1. Quick start (offline)

```powershell
python -B src/study.py validate
python -B src/score_v2.py
```

The validator reads 24 corpus records, five development questions and 18 held-out questions. The scorer checks the frozen hashes and recomputes the main results from 108 unique observations. Open `replay.html` in a browser to inspect saved responses and the evidence shown to the model. Validation, scoring and replay all run offline.

The freeze manifest is `runs/freeze_v2.json`. The split was assembled on December 6 after a 12-question pilot. Five development and 18 held-out questions use disjoint mechanism families, and the frozen hashes were checked before the hosted test calls. Development traces are in `runs/probe_v2.jsonl`, held-out traces in `runs/test_v2.jsonl`, and the main table in `runs/summary_v2.json`.

On December 6, 2026, the SiliconFlow API served `deepseek-ai/DeepSeek-V3.2` at temperature 0 with a 160-token output cap and thinking disabled. Two repeats used client seeds 29 and 71 to order requests, and four workers completed all 108 calls with valid schemas on the first attempt.

---

## 2. Main experiment

The benchmark entry point is `src/study.py`. It reuses BM25 and JSONL loading from `src/d11.py` and passes B1 only information available before retrieval. The three conditions share the same generator, prompt, output schema, token cap and evidence budget, and differ in exactly one switch:

| Condition | Change | Conflict F1 | Both versions visible |
|---|---|---:|---:|
| B0 | Always retrieve (BM25, up to 3 passages) | .960 | 26/26 |
| B1 | Skip search when initial evidence matches subject and target version | .844 | 20/26 |
| B2 | Rank target-version passages first | .471 | 8/26 |

Answer accuracy (36/36) and correct-version rate (32/32 on answerable observations) are identical across all conditions. B1 avoided all eight unnecessary searches and missed none of the 28 required searches, reducing retrieval frequency by 22.2%. B2's high visible-conflict F1 (1.000) alongside its low corpus-level F1 (.471) shows that version-first ranking preserved the answer while hiding competing evidence under a small context budget.

To run the hosted experiment again, set `D11_API_KEY` in your local shell to your SiliconFlow API key. The commands below save the new traces and scores to separate files, leaving the frozen main results untouched.

```powershell
python -B src/study.py test --out runs/practice_v2.jsonl
python -B src/score_v2.py --log runs/practice_v2.jsonl --out runs/practice_summary_v2.json
```

The frozen `src/d11.py` also contains code from the earlier pilot. See the [data card](docs/data-card-v2.md) and [source verification](docs/source-verification-v2.md) for all ten pre-release sources, the project's upload scope and source rights.

---

## 3. Auxiliary mechanism checks (non-destructive)

A set of auxiliary scripts tests *why* B2's conflict detection falls, without modifying any frozen file or result. All auxiliary conditions use the same frozen holdout, model, prompt, output schema and scorer as the main comparison, and change only one switch. Their outputs are explicitly auxiliary, **not part of the frozen main comparison** in `runs/summary_v2.json`.

| Condition | Change | Conflict F1 | Visible/26 | $\Delta F_1$ | $p$ |
|---|---|---:|---:|---:|---:|
| B0 (main) | Always retrieve | .960 | 26/26 | -- | -- |
| B2 (main) | Target-version first | .471 | 8/26 | -- | -- |
| B0+ | B0 + one enumeration instruction | **1.000** | 26/26 | +.040 vs B0 | 0.5 |
| B3 | B2 + one reserved rival-version slot | .960 | **26/26** | +.489 vs B2 | 3e-5 |
| B2k4 | Version-first budget $k=4$ | .700 | 14/26 | +.229 vs B2 | -- |
| B2k5 | Version-first budget $k=5$ | .981 | 26/26 | +.510 vs B2 | <0.001 |

**Findings.** B3 keeps B2's three-passage budget but reserves one slot for a credible rival-version passage: visible conflicts rise from 8/26 to 26/26 and F1 rises from .471 to .960 ($\Delta F_1=+.489$, 95% bootstrap CI $[.305,.712]$, McNemar $p=3\times10^{-5}$), with answer and version accuracy unchanged. A budget sweep over $k\in\{1,2,4,5\}$ (with $k=3$ equal to B2) recovers visible pairs monotonically as 8, 8, 14, 26 and F1 as .471, .471, .700, .981. This confirms that B2's failure is **evidence access** ("not seeing" the rival version), not recognition. Conversely, B0+ appends one instruction to enumerate visible version--value pairs before setting the conflict flag, without changing evidence or budget; B0's two `h07` reporting misses vanish and F1 reaches 1.000 with zero false positives, isolating a **recognition** failure. The two mechanisms trade off: B3 removes access failures but adds two reporting misses on `h12`, so its net F1 equals B0's (.960, $\Delta=0$, $p=1.0$). A blind single-annotator re-annotation of the 18 held-out conflict labels from the corpus agrees 18/18 (Cohen's $\kappa=1.000$; answer 17/18, version 16/18, sole disagreement `h04`), confirming the primary labels are independently reproducible.

### 3.1 API key, model and cost

The auxiliary API checks (B3, B0+, B2k) require a key; the annotation, statistical and offline checks do not.

| Item | Value |
|---|---|
| Model | `deepseek-ai/DeepSeek-V3.2` (identical to the main experiment) |
| Endpoint | SiliconFlow, `https://api.siliconflow.cn/v1/chat/completions` |
| Environment variable | `D11_API_KEY` (same name as `study.py`) |
| How to obtain | https://cloud.siliconflow.cn → sign up / log in → "API 密钥" → create key → copy `sk-…` (shown once). Real-name verification may be required; vouchers are often available. |
| Pricing (CNY) | Input ¥4.00 / M tokens, output ¥6.00 / M tokens (see https://www.siliconflow.cn/pricing) |
| Measured per call | ≈333 input + ≈43 output tokens ≈ ¥0.0016 / call |
| Budget | 216 calls ≈ ¥0.35 (A1 36 + A2 36 + A3 144); A1+A2 only ≈ ¥0.11 |
| Time | 10–20 minutes with 4 worker threads; no GPU |

### 3.2 Safety backup (do this first)

Copy the six `aux_*.py` scripts into `repro/src/`, then:

```bash
cd repro
python -B src/aux_backup.py --tag before_aux
```

This copies 10 key files (7 frozen files + freeze manifest + main log + main summary) into `runs/output/backup/<timestamp>/`, writes a manifest with hashes, and prints `digest_ok: true`. **Not a byte of the original files is changed.** Every auxiliary script re-verifies the SHA-256 of `freeze_v2.json` at runtime and exits immediately if a frozen file changed.

### 3.3 Running the auxiliary experiments

All commands run from `repro/`.

```bash
# 0) Backup + freeze-hash check
python -B src/aux_backup.py --tag before_aux

# 1) Dry run: build model inputs only, NO API call; check the selected evidence first
python -B src/aux_run.py --conditions B3 B0+ B2k1 B2k2 B2k4 B2k5 --repeats 2 --dry-run

# 2) Real calls (requires key)
export D11_API_KEY=sk-...
python -B src/aux_run.py --conditions B3 B0+ --repeats 2 --out runs/output/aux_test.jsonl
python -B src/aux_run.py --conditions B2k1 B2k2 B2k4 B2k5 --repeats 2 --out runs/output/aux_test.jsonl

# 3) Score with the frozen scorer (writes runs/output/aux_summary.json)
python -B src/aux_score.py --log runs/output/aux_test.jsonl --out runs/output/aux_summary.json

# 4) Paired statistics + failure taxonomy + cost table
python -B src/aux_analyze.py --aux-log runs/output/aux_test.jsonl --target B3 --baseline B2
python -B src/aux_analyze.py --aux-log runs/output/aux_test.jsonl --target B0+ --baseline B0

# 5) Blind annotation sheets (offline)
python -B src/aux_annotation.py make
# Send runs/output/annotation_blank.csv to the annotator; collect as filled_A.csv
python -B src/aux_annotation.py compare --filled runs/output/filled_A.csv
```

- If interrupted, simply re-run the same `aux_run.py` command: calls are deduplicated by `(repeat, question_id, condition)` and resume.
- To save budget, add `--repeats 1`.
- If `D11_API_KEY` is unset, the script exits cleanly (`D11_API_KEY is missing`) without leaving a partial log.
- `aux_annotation.py make` generates both the blank sheet (for the annotator) and the gold key sheet (keep private); run it **before** annotation and do not re-run during annotation. Run `compare` **after** annotation.

### 3.4 The six auxiliary scripts

| Script | Purpose | Safety design |
|---|---|---|
| `aux_backup.py` | Back up 7 frozen files + main log/summary; write manifest and hashes | Writes only under `runs/output/backup/` |
| `aux_prepare.py` | Evidence selectors: B3 reserved rival slot, B2k budget sweep; B0+ reuses B0 | Never reads gold fields (`family`, `answer`, `conflict`, `retrieval_required`); rival version detected only from subject + document version |
| `aux_run.py` | Calls the API with a log schema identical to the main experiment | Does not modify `study.py`; prompt appends one sentence; 4-key schema reused by the frozen scorer |
| `aux_score.py` | Calls `score_v2.mark` / `summarize` | Does not call `score_v2.main()`, so it never triggers the main-grid check or writes `summary_v2.json` |
| `aux_analyze.py` | Bootstrap 95% CI, McNemar exact test, failure taxonomy, cost table | Read-only over the logs |
| `aux_annotation.py` | Generates blind annotation CSVs; computes agreement and Cohen's $\kappa$ | Gold key stored separately, never given to the annotator |

---

## 4. Repository layout

Only **new** files are added; all existing files remain frozen and untouched:

```
repro/
├── src/
│   ├── d11.py, study.py, score_v2.py, build_dataset.py ...  ← frozen, unchanged
│   ├── aux_backup.py        ← added
│   ├── aux_prepare.py       ← added
│   ├── aux_run.py           ← added
│   ├── aux_score.py         ← added
│   ├── aux_analyze.py       ← added
│   └── aux_annotation.py    ← added
├── runs/
│   ├── freeze_v2.json, test_v2.jsonl, summary_v2.json  ← frozen, unchanged
│   └── output/                 ← added directory (all auxiliary outputs here)
│       ├── backup/<timestamp>/
│       ├── dryrun.jsonl
│       ├── aux_test.jsonl
│       ├── aux_summary.json
│       ├── analysis.json / analysis.md
│       └── annotation_blank.csv / annotation_key.csv / filled_*.csv / annotation_report.json
├── docs/
│   ├── data-card-v2.md, source-verification-v2.md
│   └── output/AUX_EXPERIMENT.md  ← added (this auxiliary guide)
└── replay.html
```

**Do not** write auxiliary results back into `runs/summary_v2.json`, and **do not** add the new conditions to `study.CONDITIONS` or the `score_v2.main()` grid. This is what keeps the main comparison reproducible. Because `freeze_digest()` hashes only the seven explicitly listed files, adding files under `src/` does not change the digest.

---

## 5. Offline self-test record

- All six auxiliary scripts pass `py_compile`.
- The backup script produces a 10-file manifest with matching frozen hashes.
- `--dry-run` builds 216 model inputs; B3 makes both versions visible on 13/18 questions (same level as B0; B2 only 4 per repeat), and the budget sweep $k=1/2/4/5$ gives 4/4/7/13 visible pairs, matching the expected mechanism.
- A synthetic log re-marked from the main B0 rows runs cleanly through `aux_score → aux_analyze` (headers, bootstrap, McNemar, failure taxonomy, cost ≈ ¥0.35).
- Annotation `make`/`compare` runs cleanly; a perfect annotation yields $\kappa=1.0$. On the real run, a blind single annotator reached 18/18 conflict agreement ($\kappa=1.000$).
- Throughout all tests, the SHA-256 of the **7 frozen files + main log + main summary never changed**.

---

Developed for the CSC5051 Natural Language Processing final project, Track D11. Public repository: https://github.com/Xiyueeee/Code_Repository_Upload