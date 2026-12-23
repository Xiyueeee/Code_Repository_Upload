"""A zero-network, beginner-friendly D11 demonstration."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from d11 import load_jsonl, BM25, retrieve, extract_answer
from metrics import answer_match

ROOT = Path(__file__).parents[1]

def show_replay(question, docs):
    """Display historical API output and gold labels for one question."""
    qid = question['question_id']
    log = ROOT / 'runs/formal_api.jsonl'
    if not log.is_file():
        raise SystemExit('Replay requires runs/formal_api.jsonl.')
    rows = [row for row in load_jsonl(log) if row['question_id'] == qid]
    if not rows:
        raise SystemExit(f'No saved results for {qid}.')
    print(f"Saved DeepSeek API replay | {qid} | target: {question['target_version']}")
    print(f"Question: {question['question']}")
    print(f"Initial context: {question['initial_context'] or '(empty)'}")
    print(f"Gold answer: {question['answer'] or '(insufficient evidence)'}")
    print(f"Gold conflict: {question['conflict']}\n")
    for row in rows:
        print(f"[{row['condition']}] Retrieved: {row['retrieved']} | status: {row['status']}")
        print(f"  Answer: {row['answer'] or '(no answer)'}")
        print(f"  Normalized answer match: {answer_match(row['answer'], question['answer'])}")
        for doc_id in row['evidence_ids']:
            document = docs.get(doc_id)
            version = document['game_version'] if document else '(unknown)'
            print(f"  Cited evidence: {doc_id} | corpus version: {version}")
        if not row['evidence_ids']:
            print('  Cited evidence: (none)')
        print(f"  Conflict flag: {row['conflict_pred']} | latency: {row['latency_ms']/1000:.2f} s (at run time)\n")

def show_case(q, docs, bm, condition):
    indices = retrieve(q, docs, bm, condition)
    evidence = [docs[i] for i in indices]
    answer = extract_answer(q, evidence)
    print(f"\n[{condition}] target version: {q['target_version']}")
    print(f"Question: {q['question']}")
    print(f"Initial context: {q.get('initial_context') or '(empty)'}")
    print("Evidence used:")
    for item in evidence[:4]:
        print(f"  - {item['doc_id']} | version={item['game_version']} | {item['text']}")
    print(f"Answer: {answer}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', metavar='QUESTION_ID', help='compare saved API outputs for one question, e.g. q02')
    args = parser.parse_args()
    docs = load_jsonl(ROOT / 'data/corpus.jsonl')
    questions = load_jsonl(ROOT / 'data/test.jsonl')
    if args.replay:
        question = next((row for row in questions if row['question_id'] == args.replay.lower()), None)
        if question is None:
            raise SystemExit('Unknown question ID. Use q01 through q12.')
        show_replay(question, {doc['doc_id']: doc for doc in docs})
        return
    bm = BM25(docs)
    print("D11 demo: version-aware retrieval for Stardew Valley")
    print("This demo is offline. It does not need an API key.\n")
    print("CASE 1: the same mechanism has different answers across versions")
    for qid in ('q01', 'q02'):
        q = next(q for q in questions if q['question_id'] == qid)
        show_case(q, docs, bm, 'B2')
    print("\nCASE 2: compare the three conditions on the fixed test set")
    summary_path = ROOT / 'runs/formal_summary.json'
    if summary_path.exists():
        for row in json.loads(summary_path.read_text(encoding='utf-8')):
            print(f"  {row['condition']}: answer_accuracy={row['answer_accuracy']:.3f}, retrieval_rate={row['retrieval_rate']:.3f}, conflict_f1={row['conflict_f1']:.3f}")
    else:
        print("  Saved API summary is missing. Restore runs/formal_summary.json from the project copy.")
    print("\nCASE 3: the main failure")
    print("The API model often selected the right versioned evidence, but returned conflict_detected=false.")
    print("That is why the formal conflict F1 is 0.000 even when answer accuracy is high.")
    print("\nDemo finished")

if __name__ == '__main__':
    main()
