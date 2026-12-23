"""Post-process JSONL logs without calling a model or reading credentials."""
import argparse,json,math
import re
from collections import defaultdict
from pathlib import Path
def answer_match(pred, gold):
 if pred is None or gold is None: return pred == gold
 p=' '.join(str(pred).lower().replace(',','').split()); g=' '.join(str(gold).lower().replace(',','').split())
 if p == g or g in p: return True
 if g == 'yes but it does not spread': return ('survive' in p or 'survive' in p.replace('survives','survive')) and 'spread' in p and ('not' in p or "won't" in p)
 return False
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('log'); ap.add_argument('--out'); a=ap.parse_args()
 rows=[json.loads(x) for x in Path(a.log).read_text(encoding='utf-8').splitlines() if x.strip()]; groups=defaultdict(list)
 for r in rows: groups[r['condition']].append(r)
 result=[]
 for c,rs in sorted(groups.items()):
  tp=sum(r['conflict_pred'] and r['conflict_gold'] for r in rs); fp=sum(r['conflict_pred'] and not r['conflict_gold'] for r in rs); fn=sum(not r['conflict_pred'] and r['conflict_gold'] for r in rs)
  p=tp/(tp+fp) if tp+fp else 0; rec=tp/(tp+fn) if tp+fn else 0
  result.append({'condition':c,'n':len(rs),'answer_accuracy':sum(answer_match(r.get('answer'),r.get('gold_answer')) for r in rs)/len(rs),'conflict_precision':p,'conflict_recall':rec,'conflict_f1':2*p*rec/(p+rec) if p+rec else 0,'retrieval_rate':sum(r['retrieved'] for r in rs)/len(rs),'latency_p50_ms':sorted(r['latency_ms'] for r in rs)[len(rs)//2],'latency_p95_ms':sorted(r['latency_ms'] for r in rs)[max(0,math.ceil(.95*len(rs))-1)]})
 data=json.dumps(result,ensure_ascii=False,indent=2)
 print(data)
 if a.out: Path(a.out).write_text(data+'\n',encoding='utf-8')
if __name__=='__main__': main()
