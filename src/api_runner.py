"""Run the frozen D11 comparison against an OpenAI-compatible chat API.

No key is read from files. Configure D11_API_KEY in the process environment.
The default endpoint/model target DeepSeek's API, but both are configurable.
"""
from __future__ import annotations
import argparse, json, os, re, time, urllib.error, urllib.request
from pathlib import Path

from d11 import load_jsonl, BM25, retrieve, should_retrieve

SYSTEM = """You are the answerer in a version-aware retrieval evaluation. Return ONLY valid JSON with keys:
answer (string or null), answerable (boolean), target_version (string), evidence_ids (array of strings),
conflict_detected (boolean), refusal_reason (string or null).
Use only the supplied evidence and initial context. Do not invent facts. If evidence is insufficient,
set answerable=false and answer=null. Evidence IDs must be copied exactly from the evidence list.
If multiple versions state incompatible values for the same mechanism, set conflict_detected=true and
choose the evidence whose applicable version matches the target. Keep answer concise. For numeric or short
categorical questions, answer with the requested value followed by at most one short clarification sentence.
"""

def api_call(url, key, model, messages, timeout, max_tokens, temperature):
    body = json.dumps({"model": model, "messages": messages, "temperature": temperature,
                       "max_tokens": max_tokens, "response_format": {"type": "json_object"}}).encode()
    req = urllib.request.Request(url.rstrip('/') + '/chat/completions', data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, method='POST')
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode('utf-8'))

def parse_json_content(content):
    content = content.strip()
    try: return json.loads(content)
    except json.JSONDecodeError:
        m = re.search(r'\{.*\}', content, flags=re.S)
        if not m: raise
        return json.loads(m.group(0))

def build_prompt(q, evidence, condition):
    ev = [{k: d.get(k) for k in ('doc_id','game_version','valid_from','valid_to','source_type','text')} for d in evidence]
    return json.dumps({"condition": condition, "question": q["question"],
        "initial_context": q.get("initial_context", ""), "target_version": q["target_version"],
        "evidence": ev}, ensure_ascii=False)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--corpus',default='data/corpus.jsonl')
    ap.add_argument('--questions',default='data/test.jsonl'); ap.add_argument('--out',default='runs/practice_api.jsonl')
    ap.add_argument('--conditions',nargs='+',default=['B0','B1','B2']); ap.add_argument('--base-url',default=os.getenv('D11_BASE_URL','https://api.deepseek.com'))
    ap.add_argument('--model',default=os.getenv('D11_MODEL','deepseek-chat')); ap.add_argument('--timeout',type=int,default=60)
    ap.add_argument('--max-tokens',type=int,default=180); ap.add_argument('--temperature',type=float,default=0.0); ap.add_argument('--retries',type=int,default=2)
    a=ap.parse_args(); key=os.getenv('D11_API_KEY')
    if not key: raise SystemExit('D11_API_KEY is unset; configure it in the process environment, never in a file.')
    corpus=load_jsonl(a.corpus); questions=load_jsonl(a.questions); bm=BM25(corpus); rows=[]
    for condition in a.conditions:
        for q in questions:
            t0=time.perf_counter(); do_retrieve=(condition!='B1' or should_retrieve(q))
            idx=retrieve(q,corpus,bm,condition) if do_retrieve else []
            evidence=[corpus[i] for i in idx]
            messages=[{"role":"system","content":SYSTEM},{"role":"user","content":build_prompt(q,evidence,condition)}]
            status='ok'; err=None; payload=None; usage={}
            for attempt in range(a.retries+1):
                try:
                    payload=api_call(a.base_url,key,a.model,messages,a.timeout,a.max_tokens,a.temperature)
                    content=payload['choices'][0]['message']['content']; parsed=parse_json_content(content); usage=payload.get('usage') or {}; break
                except Exception as ex:
                    err=type(ex).__name__+': '+str(ex); status='error'; time.sleep(min(2**attempt,4))
            if payload is None: parsed={"answer":None,"answerable":False,"target_version":q['target_version'],"evidence_ids":[],"conflict_detected":False,"refusal_reason":err}
            allowed=set(q.get('allowed_evidence',[])); pred_ids=[x for x in parsed.get('evidence_ids',[]) if isinstance(x,str)]
            rows.append({"question_id":q['question_id'],"condition":condition,"model":a.model,"base_url":a.base_url,
                "answer":parsed.get('answer'),"gold_answer":q.get('answer'),"answer_correct":parsed.get('answer')==q.get('answer'),
                "answerable_pred":parsed.get('answerable'),"gold_answerable":q.get('answerable'),"retrieved":do_retrieve,
                "evidence_ids":pred_ids,"evidence_ids_valid":bool(set(pred_ids)<=allowed) if q.get('answerable') else True,
                "conflict_pred":bool(parsed.get('conflict_detected')),"conflict_gold":q.get('conflict'),
                "latency_ms":round((time.perf_counter()-t0)*1000,2),"prompt_tokens":usage.get('prompt_tokens'),
                "completion_tokens":usage.get('completion_tokens'),"total_tokens":usage.get('total_tokens'),"status":status,"error":err})
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    with open(a.out,'w',encoding='utf-8') as f:
        for row in rows: f.write(json.dumps(row,ensure_ascii=False)+'\n')
    print(json.dumps({"rows":len(rows),"conditions":a.conditions,"model":a.model,"out":a.out},ensure_ascii=False))

if __name__=='__main__': main()
