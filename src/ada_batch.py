"""Batch ADA; same rules for both models, no network or API calls."""
import argparse,csv,json,hashlib
from pathlib import Path
from .ada_evaluation import evaluate
import fitz

def run(manifest, out):
    manifest=Path(manifest); out=Path(out)
    if out.exists() and any(out.iterdir()): raise ValueError('Use an empty output directory')
    out.mkdir(parents=True,exist_ok=True)
    specs=json.loads(manifest.read_text()); rows=[]; candidates={}; provenance=[]
    for spec in specs:
        model=spec['model']; r,c,m=evaluate(model,[manifest.parent/spec['file']]); offset=spec['printed_page_offset']
        for x in r:
            x['pdf_page']=x.pop('page'); x['printed_page']=x['pdf_page']+offset if x['pdf_page'] else ''; x['source_title']=spec['source']; x['url']=spec.get('url',''); x['review_status']='pending'; x['reviewer']=''
        for hits in c.values():
            for h in hits: h['printed_page']=h['page']+offset
        rows.extend(r); candidates[model]=c; provenance.append(dict(spec=spec,documents=m))
    with (out/'results.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (out/'evidence_candidates.json').write_text(json.dumps(candidates,indent=2,ensure_ascii=False),encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps(dict(documents=provenance,method='lexical-v2',window_words=180,stride_words=90,pymupdf=fitz.VersionBind,code_sha256=hashlib.sha256(Path(__file__).with_name('ada_evaluation.py').read_bytes()).hexdigest()),indent=2),encoding='utf-8')
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--manifest',default='ada/manifest.models.json'); p.add_argument('--out',required=True); a=p.parse_args()
    for r in run(a.manifest,a.out): print(r['model'],r['criterion'],r['finding'],r['printed_page'])
