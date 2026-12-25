"""Auxiliary evidence selectors for the D11 mechanism checks.

DESIGN CONTRACT
---------------
* NEW file. It never writes to, and never modifies, any frozen file:
  data/*_v2.jsonl, src/study.py, src/d11.py, src/score_v2.py,
  src/build_dataset.py, runs/freeze_v2.json, runs/test_v2.jsonl.
* It re-uses only the *pure* helpers of the frozen modules (clean,
  should_retrieve, BM25).
* Gold fields (family, answer, conflict, allowed_evidence,
  retrieval_required) are NEVER used to choose evidence. Rival detection
  uses only the question text and the document's own subject/version,
  both of which are visible to the generator.
"""
from __future__ import annotations

from study import clean, should_retrieve

AUX_CONDITIONS = ("B3", "B0+", "B2k1", "B2k2", "B2k4", "B2k5")
BUDGETS = (1, 2, 4, 5)


def subject_in_question(doc, question):
    """Subject match, identical in spirit to study.should_retrieve."""
    qtext = " " + clean(question["question"]) + " "
    return (" " + clean(doc["subject"]) + " ") in qtext


def parse_aux_condition(cond):
    """Return (internal_name, retrieval_k, prompt_kind)."""
    if cond == "B3":
        return "B3", 3, "base"
    if cond == "B0+":
        return "B0", 3, "reason"
    if cond.startswith("B2k"):
        try:
            k = int(cond[3:])
        except ValueError as exc:
            raise ValueError(f"Bad budget condition: {cond}") from exc
        if k not in BUDGETS:
            raise ValueError(f"Budget {k} not in {BUDGETS}")
        return "B2k", k, "base"
    raise ValueError(f"Unknown auxiliary condition: {cond}")


def _reserve_rival(order, docs, question, initial_ids, k):
    """Keep one credible rival-version passage inside the same top-k budget."""
    target = question["target_version"]

    def eligible(i):
        return docs[i]["doc_id"] not in initial_ids

    # Slot 1: strongest target-version candidate.
    tgt = next((i for i in order
                if docs[i]["game_version"] == target and eligible(i)), None)
    # Slot 2: strongest rival-version candidate for the SAME subject that the
    # question actually mentions. No gold field is consulted.
    riv = next((i for i in order
                if docs[i]["game_version"] != target and eligible(i)
                and subject_in_question(docs[i], question)), None)

    picked = []
    for i in (tgt, riv):
        if i is not None and i not in picked:
            picked.append(i)
    for i in order:
        if len(picked) >= k:
            break
        if i not in picked and eligible(i):
            picked.append(i)
    return picked


def prepare_aux(question, condition, docs, index, by_id, retrieval_k=3):
    """Mirror study.prepare, with three extra auxiliary switches.

    Returns (retrieved_flag, model_input). The model_input schema is exactly
    the same as the frozen experiment, so the frozen scorer can be reused.
    """
    initial_ids = set(question["initial_evidence_ids"])
    initial = [by_id[i] for i in question["initial_evidence_ids"]]

    retrieve = condition != "B1" or should_retrieve(question, initial)
    order = index.search(question["question"], 8) if retrieve else []

    if condition in ("B2", "B3", "B2k"):
        # Stable version-first ordering, byte-for-byte the same key as study.py.
        order.sort(key=lambda i: docs[i]["game_version"] != question["target_version"])

    if condition == "B3":
        order = _reserve_rival(order, docs, question, initial_ids, retrieval_k)

    selected = [docs[i] for i in order
                if docs[i]["doc_id"] not in initial_ids][:retrieval_k]

    def snippet(doc):
        return {key: doc[key] for key in ("doc_id", "game_version", "text")}

    return retrieve, {
        "question": question["question"],
        "target_version": question["target_version"],
        "initial_evidence": [snippet(doc) for doc in initial],
        "retrieved_evidence": [snippet(doc) for doc in selected],
    }
