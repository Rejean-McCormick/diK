from pathlib import Path
import argparse,json,os,sys,uuid,zipfile,hashlib,re
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from dik import admission_r7 as f, consolidation_r6 as r6,qualification_r5 as r5,capitalisation_r4 as r4,local_federation_r1 as r1
from dik.wikidata_v6 import Collection
LOCAL=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'

def main():
    p=argparse.ArgumentParser(description='Developper le dictionnaire diK, sans modifier les sources')
    p.add_argument('--r4-index',type=Path,default=LOCAL/'federation-r4'/('r4-'+r4.LEXEME_SHA[:16]+'-'+r4.R2_SHA[:16]));p.add_argument('--r5-index',type=Path);p.add_argument('--r6-index',type=Path);p.add_argument('--output-root',type=Path,default=LOCAL/'federation-r7');p.add_argument('--config',type=Path)
    m=p.add_mutually_exclusive_group();m.add_argument('--qid',nargs='+');m.add_argument('--review-batch',action='store_true');m.add_argument('--apply',type=Path)
    p.add_argument('--lang',nargs='+',default=r5.LANG14);p.add_argument('--limit',type=int,default=30);p.add_argument('--after',default='');p.add_argument('--context',action='store_true');p.add_argument('--export',action='store_true');p.add_argument('--allow-mul',action='store_true');x=p.parse_args()
    if not 1<=x.limit<=200:p.error('limit 1..200')
    a=x.r4_index;b=x.r5_index or LOCAL/'federation-r5'/('r5-'+r4.verify(a)['index_sha256'][:24]);c=x.r6_index or LOCAL/'federation-r6'/('r6-'+r5.verify(b,a)['index_sha256'][:24]);report=r6.verify(c,a,b);g=f.gen(report)
    cfg=json.loads(x.config.read_text(encoding='utf-8-sig')) if x.config else {};paths=r1.paths(cfg)
    print('R7 : admission des attestations natives et registre de decisions.',flush=True)
    book=x.output_root/('r7-'+report['index_sha256'][:24])/'dictionary.sqlite'
    if not book.exists():book,_=f.build(a,b,c,x.output_root)
    # First actual ChatGPT decisions from the R3 observation report, bound to this R6 generation.
    seed=json.loads((ROOT/'docs/evidence/R7_DECISIONS_INITIALES.json').read_text(encoding='utf-8'))
    seeded=[]
    if seed['generation']==g:
        with f.open_book(book,g,write=True) as db,db:
            db.execute('BEGIN IMMEDIATE')
            for item in seed['decisions']:
                q,l,v=(item[k] for k in ('qid','locale','value'))
                if db.execute('SELECT 1 FROM latest_decision WHERE qid=? AND locale=? AND value=?',(q,l,v)).fetchone():continue
                packet=f.dossier(a,b,c,q,l,v)
                if {e['ili'] for e in packet['evidence']['external_proofs']}!={item['ili']}:raise ValueError('Seed ILI scope changed')
                # Preserve observed R3 evidence in the immutable decision event.
                packet['evidence']['review_source']=seed['source_evidence'];packet['evidence_hash']=f.digest(packet['evidence'])
                seeded.append(f.apply(db,{**item,'evidence_hash':packet['evidence_hash'],'previous_id':None},packet))
    result={'profile':f.PROFILE,**f.FLAGS,'generation':g,'index':str(book),'seed_decision_ids':seeded}
    if x.apply:
        r6.verify(c,a,b,full=True)
        if x.apply.stat().st_size>32*1024*1024:p.error('decision file too large')
        data=json.loads(x.apply.read_text(encoding='utf-8-sig'))
        if data.get('generation')!=g or not isinstance(data.get('decisions'),list) or not 1<=len(data['decisions'])<=2000:raise ValueError('Wrong generation or decision count')
        with f.open_book(book,g,write=True) as db,db:
            db.execute('BEGIN IMMEDIATE');result['imported_ids']=[f.apply(db,item,f.dossier(a,b,c,item['qid'],item['locale'],item['value'])) for item in data['decisions']]
    if x.qid:
        if len(x.qid)*len(x.lang)>200:p.error('max 200 consultations')
        with f.open_book(book,g) as db,Collection(r1.safe(paths['alpha7'])) as coll:
            if coll.source['sha1']!=g['source_sha1']:raise ValueError('V6 source mismatch')
            result['queries']=[f.resolve(db,coll,q,l,allow_mul=x.allow_mul) for q in dict.fromkeys(x.qid) for l in dict.fromkeys(x.lang)]
            if x.context:
                result['context']=[r6.consult(c,a,b,paths,q,l,context=True) for q in dict.fromkeys(x.qid) for l in dict.fromkeys(x.lang)]
                result['dossiers']=[]
                with r6.open_index(c,a,b) as src:
                    for q in dict.fromkeys(x.qid):
                        for l in dict.fromkeys(x.lang):
                            for row in src.execute('SELECT value FROM surface WHERE qid=? AND locale=? AND external_count>0 ORDER BY value LIMIT 200',(q,l)):
                                packet=f.dossier(a,b,c,q,l,row[0]);prev=db.execute('SELECT id FROM latest_decision WHERE qid=? AND locale=? AND value=?',(q,l,row[0])).fetchone();packet['previous_id']=prev[0] if prev else None;result['dossiers'].append(packet)
    if x.review_batch or not (x.qid or x.apply):
        if not x.review_batch: x.limit=min(x.limit,5)
        # One bounded page per locale, ordered by qid, whole qid groups; only unreviewed external forms.
        result['dossiers']=[];result['next_after_by_locale']={};result['wikidata_context']={}
        with f.open_book(book,g) as db,r6.open_index(c,a,b) as src:
            for l in dict.fromkeys(x.lang):
                f.validate('Q1',l)
                pairs=src.execute("SELECT qid FROM opportunity WHERE locale=? AND priority='EXTERNAL_REVIEW_AVAILABLE' AND qid>? ORDER BY qid LIMIT ?",(l,x.after,x.limit+1)).fetchall()
                for qrow in pairs[:x.limit]:
                    q=qrow[0]
                    if q not in result['wikidata_context']:result['wikidata_context'][q]=r1.capture(r1.compact,paths['compact'],q)
                    rows=src.execute('SELECT value FROM surface WHERE qid=? AND locale=? AND external_count>0 ORDER BY value LIMIT 201',(q,l)).fetchall()
                    if len(rows)>200:result.setdefault('oversized_pairs',[]).append({'qid':q,'locale':l});continue
                    for row in rows:
                        v=row[0]
                        if db.execute('SELECT 1 FROM latest_decision WHERE qid=? AND locale=? AND value=?',(q,l,v)).fetchone():continue
                        result['dossiers'].append(f.dossier(a,b,c,q,l,v))
                    if x.context:result.setdefault('context',[]).append(r6.consult(c,a,b,paths,q,l,context=True))
                result['next_after_by_locale'][l]=pairs[x.limit-1][0] if len(pairs)>x.limit else None
    # Exact committed source glosses, not a search by spelling. One parse per YAML blob.
    if result.get('dossiers'):
        targets={}
        for packet in result['dossiers']:
            for proof in packet['evidence']['external_proofs']:
                link=proof['evidence']
                # R4 stores the complete R2 pair object (including original observations).
                for row in (link.get('evidence',[]) if isinstance(link,dict) else link):
                    original=row.get('original',{});rel=original.get('path','');syn=original.get('oewn_synset','');h=original.get('blob_sha256','')
                    if re.fullmatch(r'src/yaml/[A-Za-z0-9_.-]+\.yaml',rel) and re.fullmatch(r'[0-9]{8}-[nvars]',syn) and re.fullmatch('[0-9a-f]{64}',h):targets.setdefault((rel,h),set()).add(syn)
        result['oewn_context']={}
        for (rel,h),synsets in sorted(targets.items()):
            try:
                import yaml
                raw=r1.b.git(r1.safe(paths['english-wordnet']),'show',seed['oewn_commit']+':'+rel)
                if hashlib.sha256(raw).hexdigest()!=h:raise ValueError('OEWN source differs from R2')
                data=yaml.safe_load(raw)
                result['oewn_context'][rel]={'status':'OBSERVED','sha256':h,'commit':seed['oewn_commit'],'synsets':{syn:{k:data[syn].get(k) for k in ('definition','members','ili','wikidata')} for syn in sorted(synsets)}}
            except Exception as exc:result['oewn_context'][rel]={'status':'UNAVAILABLE','error':str(exc)}
    with f.open_book(book,g) as db:
        result['summary']=f.summary(db,c,a,b)
        result['decision_journal']=[{**dict(row),'evidence':json.loads(row['evidence'])} for row in db.execute('SELECT * FROM decision ORDER BY id')]
    result['r6_summary']=report['consolidation']['priority_totals']
    if x.export or x.review_batch or x.apply or not x.qid:
        downloads=Path.home()/'Downloads';downloads.mkdir(exist_ok=True);target=downloads/('DIK_DICTIONNAIRE_R7_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]+'_RAPPORT.zip')
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:z.writestr('report.json',json.dumps(result,ensure_ascii=False,indent=2));z.write(ROOT/'docs/evidence/R7_DECISIONS_INITIALES.json','decisions-initiales.json')
        print('Dictionnaire :',book,flush=True);print('Archive :',target,flush=True)
    else:print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0
if __name__=='__main__':raise SystemExit(main())
