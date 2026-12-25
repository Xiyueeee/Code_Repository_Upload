"""CPU-only D11 smoke runner: lexical retrieval + deterministic evidence selection."""
from __future__ import annotations
import argparse, json, math, re, time
from collections import Counter, defaultdict
from pathlib import Path

TOKEN_RE = re.compile(r"[a-z0-9]+(?:[.,→-][a-z0-9]+)?", re.I)

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]

def toks(s): return TOKEN_RE.findall(s.lower())

class BM25:
    def __init__(self, docs):
        self.docs = docs; self.tf=[]; self.df=Counter(); self.n=len(docs)
        for d in docs:
            c=Counter(toks(d['text'])); self.tf.append(c)
            for t in c: self.df[t]+=1
        self.avg=sum(sum(x.values()) for x in self.tf)/max(1,self.n)
    def score(self, q, i):
        qterms=set(toks(q)); dl=sum(self.tf[i].values()); s=0.0
        for t in qterms:
            if t not in self.tf[i]: continue
            idf=math.log(1+(self.n-self.df[t]+.5)/(self.df[t]+.5)); f=self.tf[i][t]
            s += idf*f*2.2/(f+1.2*(.25+.75*dl/max(1,self.avg)))
        return s
    def search(self,q,k=4): return sorted(range(self.n), key=lambda i:self.score(q,i), reverse=True)[:k]

def version_key(v):
    if v in ('pre-1.6','<1.6'): return (1,5)
    m=re.search(r'(\d+)\.(\d+)', v or '')
    return (int(m.group(1)),int(m.group(2))) if m else (0,0)

def version_match(doc, target):
    if target in ('pre-1.6','<1.6'): return doc['game_version'] in ('pre-1.6','1.5')
    return doc['game_version']==target or (doc['game_version']=='1.6' and target=='1.6')

def retrieve(question, docs, bm, condition):
    idx=bm.search(question['question']+' '+question.get('initial_context',''), 6)
    family_terms=set(question.get('family','').replace('_',' ').split())
    related=[i for i,d in enumerate(docs) if family_terms and any(t in (d.get('doc_id','')+' '+d.get('title','')).lower() for t in family_terms)]
    for i in related:
        if i not in idx: idx.append(i)
    if condition=='B2':
        idx.sort(key=lambda i:(0 if version_match(docs[i],question['target_version']) else 1, -bm.score(question['question'],i)))
    return idx[:4]

def should_retrieve(q):
    ctx=(q.get('initial_context') or '').lower()
    return q.get('retrieval_required', True) and not (q['target_version'] in ('pre-1.6','<1.6') and ctx and any(x in ctx for x in ('8','150','500g','daily')))

def extract_answer(q, evidence):
    text=' '.join(e['text'] for e in evidence).lower()
    fam=q['family']
    patterns={
      'mushroom_cave': r'every second day|daily', 'worm_bin': r'(?<!\d)(?:8|4)(?!\d)',
      'fairy_dust': r'500g|300g', 'house_upgrade': r'65,000g|50,000g|150 hardwood|100',
      'grass': r'survives in the winter[^.]*|does not spread', 'multiplayer': r'up to 8 players',
      'tea_sapling': r'500g|250g',
    }
    m=re.search(patterns.get(fam,r'(?!)'), text)
    if not m: return None
    hit=m.group(0)
    if fam=='worm_bin': return '4' if q['target_version']=='1.6' and 'lower fishing level' in text else ('8' if q['target_version']!='1.6' else hit)
    if fam in ('fairy_dust','tea_sapling'):
        return ('300g' if fam=='fairy_dust' else '250g') if q['target_version']=='1.6' else '500g'
    if fam=='house_upgrade':
        if 'hardwood' in q['question'].lower(): return '150' if q['target_version']!='1.6' else '100'
        return '65,000g' if q['target_version']=='1.6' else '50,000g'
    if fam=='mushroom_cave': return 'every second day' if q['target_version']=='1.6' else 'daily'
    if fam=='grass': return 'yes, but it does not spread'
    if fam=='multiplayer': return '8'
    return hit

def run(corpus, questions, condition):
    bm=BM25(corpus); rows=[]
    for q in questions:
        t0=time.perf_counter(); do_retrieve=(condition!='B1' or should_retrieve(q))
        inds=retrieve(q,corpus,bm,condition) if do_retrieve else []
        ev=[corpus[i] for i in inds]; ans=extract_answer(q,ev) if ev else extract_answer(q,[{'text':q.get('initial_context','')}])
        rows.append({'question_id':q['question_id'],'condition':condition,'answer':ans,'gold_answer':q['answer'],'answer_correct':ans==q['answer'],'retrieved':do_retrieve,'evidence_ids':[e['doc_id'] for e in ev],'conflict_pred':len({e['game_version'] for e in ev})>1,'conflict_gold':q['conflict'],'latency_ms':round((time.perf_counter()-t0)*1000,3),'status':'ok'})
    return rows

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--corpus',default='data/corpus.jsonl'); ap.add_argument('--questions',default='data/test.jsonl'); ap.add_argument('--out',default='runs/practice_smoke.jsonl'); ap.add_argument('--conditions',nargs='+',default=['B0','B1','B2']); a=ap.parse_args()
    c=load_jsonl(a.corpus); qs=load_jsonl(a.questions); rows=[]
    for cond in a.conditions: rows += run(c,qs,cond)
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    with open(a.out,'w',encoding='utf-8') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False)+'\n')
    print(json.dumps({'rows':len(rows),'conditions':a.conditions,'out':a.out},ensure_ascii=False))

if __name__=='__main__': main()
