import json,sys
from pathlib import Path

REQUIRED_DOC={'doc_id','game_version','valid_from','valid_to','source_url','retrieved_at','evidence_location','text','source_type'}
REQUIRED_Q={'question_id','family','question','initial_context','target_version','answer','answerable','allowed_evidence','conflict','retrieval_required','split'}
def check(path, required):
    errs=[]; seen=set(); rows=[]
    for n,line in enumerate(Path(path).read_text(encoding='utf-8').splitlines(),1):
        try: x=json.loads(line)
        except Exception as e: errs.append(f'{path}:{n}: invalid JSON: {e}'); continue
        miss=required-set(x); errs += [f'{path}:{n}: missing {k}' for k in sorted(miss)]
        key=x.get('doc_id',x.get('question_id')); 
        if key in seen: errs.append(f'{path}:{n}: duplicate id {key}')
        seen.add(key); rows.append(x)
    return rows,errs
def main():
    root=Path(__file__).parents[1]; docs,errs=check(root/'data/corpus.jsonl',REQUIRED_DOC); qs,e=check(root/'data/test.jsonl',REQUIRED_Q); errs+=e
    ids={d['doc_id'] for d in docs}
    for q in qs:
        if not set(q.get('allowed_evidence',[]))<=ids: errs.append(f"{q['question_id']}: unknown allowed_evidence")
        if q['answerable'] and q['answer'] is None: errs.append(f"{q['question_id']}: answerable but answer is null")
    if errs:
        print('\n'.join(errs)); return 1
    print(f'OK docs={len(docs)} questions={len(qs)}'); return 0
if __name__=='__main__': sys.exit(main())
