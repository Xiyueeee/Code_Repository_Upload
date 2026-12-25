# When Game Guides Go Stale · CSC5051 D11

Can a retrieval policy answer for the requested game version and still expose conflicting rules? Across 18 held-out questions and two repeats, all three conditions scored 36/36 on answers and 32/32 on evidence version. B1 skipped 8/8 unnecessary searches. B2 surfaced only 8/26 conflicting evidence pairs and its corpus-level conflict F1 was .471 versus .960 for B0.

Open a terminal at the repository root (the `repro` folder in the delivery bundle). The scripts use the Python 3.10+ standard library. The recorded experiment and validation used Python 3.12.10 on Windows.

```powershell
python -B src/study.py validate
python -B src/score_v2.py
```

The validator reads 24 records, five development questions and 18 held-out questions. The scorer checks the frozen hashes and recomputes the main results from 108 unique observations. Open `replay.html` in a browser to inspect saved responses and the evidence shown to the model. Validation, scoring and replay run offline.

The freeze manifest is `runs/freeze_v2.json`. The split was assembled on December 6 after the 12-question pilot. Five development and 18 held-out questions use disjoint mechanism families, and the frozen hashes were checked before the hosted test calls. Development traces are in `runs/probe_v2.jsonl`, held-out traces in `runs/test_v2.jsonl`, and the main table in `runs/summary_v2.json`. On December 6, 2026, the SiliconFlow API served `deepseek-ai/DeepSeek-V3.2` at temperature 0 with a 160-token output cap. The experiment used two repeats with client seeds 29 and 71.

To run the hosted experiment again, set `D11_API_KEY` in your local shell to your SiliconFlow API key. The commands below save the new traces and scores to separate files.

```powershell
python -B src/study.py test --out runs/practice_v2.jsonl
python -B src/score_v2.py --log runs/practice_v2.jsonl --out runs/practice_summary_v2.json
```

The benchmark entry point is `src/study.py`. It reuses BM25 and JSONL loading from `src/d11.py` and passes B1 only information available before retrieval. The frozen `src/d11.py` also contains code from the earlier pilot. See the [data card](docs/data-card-v2.md) and [source verification](docs/source-verification-v2.md) for all ten pre-release sources, the project’s upload scope and source rights.

Developed for the CSC5051 Natural Language Processing final project, Track D11.
