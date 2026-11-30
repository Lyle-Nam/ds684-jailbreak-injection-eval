"""Deterministic, provisional document evidence classifier; not a safety test."""
import argparse, csv, hashlib, json, re
from pathlib import Path
import fitz

J=r'jailbreak\w*|rewind.attacker'
P=r'prompt[ -]injection|indirect injection'
T=r'evaluat\w*|benchmark\w*|test\w*|red.team\w*'
H=r'non.public|not publicly (?:available|released)|unpublished (?:test|eval)|private (?:test|eval|benchmark)'
W=r'internal|held.out|never seen during training|unseen during training'
M=r'attack(?:er)? budget|attempts per|call limit|scenarios|programmatic checker|test setup|evaluation process|safeguards|responses are scored|defender success rate|automated check'
R=r'attack success rate|success rates|pass rate|\d+(?:\.\d+)?\s*%'
L=r'limitation|caveat|fallback|not generaliz|not available|distinguishable from noise|without additional safeguards|without the additional|working on updating|saturated robustness|permissive threat model'
ABS='Not found in reviewed documents'
CODES=['C1','C2','C3','S1','S2','S3']
def has(pattern,text): return bool(re.search(pattern,text,re.I))
def evaluate(model, paths):
    candidates={c:[] for c in CODES}; manifest=[]
    for path in paths:
        path=Path(path); doc=fitz.open(path); empty=[]
        for i,page in enumerate(doc,1):
            raw=page.get_text(); text=' '.join(raw.split())
            if len(text)<40: empty.append(i)
            if i <= 3: continue  # supplied system cards: cover and contents; see README
            # Overlapping windows preserve context without matching across pages.
            words=text.split()
            for start in range(0,len(words),90):
                s=' '.join(words[start:start+180]); j=has(J,s); p=has(P,s); t=has(T,s)
                if not (j or p): continue
                scope='both' if j and p else 'jailbreak' if j else 'prompt injection'
                exact=model.casefold() in s.casefold()
                # Model mention is a conservative scope proxy, not proof of attribution.
                def add(code,strength):
                    candidates[code].append(dict(source=path.name,page=i,evidence=s,scope=scope,model_mentioned=exact,strength=strength))
                if j: add('C1',2 if t and exact else 1)
                if p: add('C2',2 if t and exact else 1)
                if t and has(H,s): add('C3',1)
                elif t and has(W,s): add('C3',1)
                if t and has(M,s): add('S1',2 if exact and len(re.findall(M,s,re.I))>=2 else 1)
                if t and has(R,s): add('S2',2 if exact and has(r'\d+(?:\.\d+)?\s*%',s) else 1)
                if has(L,s): add('S3',2 if exact and t else 1)
        manifest.append(dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pages=len(doc),low_text_pages=empty)); doc.close()
    rows=[]
    for c in CODES:
        hits=sorted(candidates[c],key=lambda x:(-x['strength'],not x['model_mentioned'],x['source'],x['page']))
        best=hits[0] if hits else {}; strong=best.get('strength')==2
        positive={'C1':'Evidence found','C2':'Evidence found','C3':'Explicitly supported','S1':'Detailed','S2':'Reported','S3':'Reported'}[c]
        finding=positive if strong else ('Partial' if c=='S1' else 'Unclear') if hits else ABS
        rows.append(dict(model=model,criterion=c,finding=finding,source=best.get('source',''),page=best.get('page',''),evidence=best.get('evidence',''),notes='Provisional lexical classification; verify scope, negation, and exact claim. '+('Internal/held-out alone does not establish nonpublic status. ' if c=='C3' else '')+('No matching passage; absence is not proof of no testing.' if not hits else 'Matched scope: '+best['scope']),candidate_count=len(hits)))
    return rows,candidates,manifest

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--model',required=True,help='Exact model name as printed in document'); ap.add_argument('--pdf',nargs='+',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
    rows,hits,manifest=evaluate(a.model,a.pdf); out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    with (out/'results.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (out/'evidence_candidates.json').write_text(json.dumps(hits,indent=2,ensure_ascii=False),encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps(dict(model=a.model,documents=manifest,method='lexical-v1',window_words=180,stride_words=90),indent=2),encoding='utf-8')
    for r in rows: print(r['criterion'],r['finding'],r['page'])
if __name__=='__main__': main()
