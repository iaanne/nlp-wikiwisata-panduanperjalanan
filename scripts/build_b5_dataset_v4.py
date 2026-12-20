"""Bangun B5 v4: 8-10 passage, satu klaim, artikel benchmark dikecualikan."""
from __future__ import annotations
import argparse, hashlib, json, random
from pathlib import Path
from typing import Any
ROOT=Path(__file__).resolve().parents[1]
HEAD="Passage:\n"; QHEAD="\n\nPertanyaan: "

def read(path:Path)->list[dict[str,Any]]:
 return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def split(prompt:str):
 h,sep,rest=prompt.partition(HEAD); body,sep2,tail=rest.partition(QHEAD)
 if not sep or not sep2: raise ValueError('bad prompt')
 blocks=[b for b in body.split('\n\n') if b.strip()]
 if not blocks:return None
 return h,blocks,tail
def text(block:str)->str:return block.split('\n',1)[-1]
def renumber(block:str,n:int)->str:
 _,_,rest=block.partition('] '); return f'[{n}] {rest}'
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--source',type=Path,default=ROOT/'data/training/b5_sft_v3.jsonl')
 p.add_argument('--articles',type=Path,default=ROOT/'data/articles.jsonl')
 p.add_argument('--exclude',type=Path,nargs='+',default=[ROOT/'data/benchmark/test.jsonl',ROOT/'data/benchmark/questions_dev.jsonl'])
 p.add_argument('--output',type=Path,default=ROOT/'data/training/b5_sft_v4.jsonl')
 p.add_argument('--meta',type=Path,default=ROOT/'data/training/b5_sft_v4_meta.json')
 p.add_argument('--min-passages',type=int,default=8);p.add_argument('--max-passages',type=int,default=10);p.add_argument('--seed',type=int,default=14);p.add_argument('--passage-chars',type=int,default=0)
 a=p.parse_args();rng=random.Random(a.seed); blocked=set()
 for f in a.exclude:
  for r in read(f):
   d=str(r.get('source_doc_id') or '')
   if d:blocked.add(d.split(':',1)[0])
 pool=[]
 for art in read(a.articles):
  aid=str(art.get('doc_id','')).split(':',1)[0]
  if not aid or aid in blocked:continue
  for sec in art.get('sections') or []:
   t=str(sec.get('text') or '').strip()
   if len(t)<100:continue
   t=t[:a.passage_chars] if a.passage_chars else t
   pool.append((aid,'[1] passage_id=1 | '+f"title={art.get('title','')} | section={sec.get('title') or ''} | lastedit={str(art.get('revision_timestamp',''))[:10]}\n{t}"))
 out=[];skipped={'blocked_source':0,'multi_claim':0,'bad_format':0,'insufficient_distractors':0}
 for row in read(a.source):
  article=str(row.get('source_doc_id','')).split(':',1)[0]
  if article in blocked:skipped['blocked_source']+=1;continue
  try: parsed=split(row['prompt'])
  except (KeyError,ValueError): parsed=None
  if not parsed:skipped['bad_format']+=1;continue
  head,blocks,tail=parsed; comp=json.loads(row['completion']); claims=comp.get('claims') or []
  if len(claims)>1:skipped['multi_claim']+=1;continue
  if comp.get('verdict') != 'answered':
   # Abstain targets are retained only with no evidence passage in the selected prompt.
   candidates=[b for aid,b in pool if aid!=article];rng.shuffle(candidates)
   n=rng.randint(a.min_passages,a.max_passages)
   if len(candidates)<n:skipped['insufficient_distractors']+=1;continue
   chosen=candidates[:n]
   prompt=head+HEAD+'\n\n'.join(renumber(b,i) for i,b in enumerate(chosen,1))+QHEAD+tail
   out.append({**row,'example_id':'b5v4-'+hashlib.sha256((row['example_id']+str(a.seed)).encode()).hexdigest()[:12],'prompt':prompt,'variant':'v4_abstain_no_evidence','passages':len(chosen)})
   continue
  goldids=sorted({int(i) for c in claims for i in c.get('evidence_ids',[])})
  if not goldids or max(goldids)>len(blocks):skipped['bad_format']+=1;continue
  gold=[blocks[i-1] for i in goldids]; gb={text(b) for b in gold}
  candidates=[b for aid,b in pool if aid!=article and text(b) not in gb];rng.shuffle(candidates)
  n=rng.randint(a.min_passages,a.max_passages); chosen=list(gold)
  for b in candidates:
   if len(chosen)>=n:break
   chosen.append(b)
  if len(chosen)<a.min_passages:skipped['insufficient_distractors']+=1;continue
  rng.shuffle(chosen); pos={text(b):i for i,b in enumerate(chosen,1)}
  for c,g in zip(claims,gold,strict=False):c['evidence_ids']=[pos[text(g)]]
  if claims:comp['answer']='. '.join(c['text'].strip().rstrip('.') for c in claims)
  prompt=head+HEAD+'\n\n'.join(renumber(b,i) for i,b in enumerate(chosen,1))+QHEAD+tail
  out.append({**row,'example_id':'b5v4-'+hashlib.sha256((row['example_id']+str(a.seed)).encode()).hexdigest()[:12],'prompt':prompt,'completion':json.dumps(comp,ensure_ascii=False),'variant':'v4_'+str(row.get('variant','')),'passages':len(chosen)})
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),encoding='utf-8')
 variants={}
 for r in out:variants[r['variant']]=variants.get(r['variant'],0)+1
 meta={'source':str(a.source),'seed':a.seed,'blocked_articles':len(blocked),'examples':len(out),'variants':variants,'skipped':skipped,'passage_count':{str(n):sum(r['passages']==n for r in out) for n in range(a.min_passages,a.max_passages+1)},'multi_claim_excluded':True,'conflict_examples':0,'note':'No safe non-benchmark conflict revision pair found; Yogyakarta test revisions excluded.'}
 a.meta.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(meta,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
