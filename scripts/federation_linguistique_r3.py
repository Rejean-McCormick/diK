"""Extend the R2 consultation pivot without changing its production readers."""
from pathlib import Path
import argparse, json, sys, uuid, zipfile
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from dik import linguistic_federation_r3 as f, local_federation_r1 as r, canonical_alignment_r2 as a, consultation_pivot as p
from dik.wikidata_v6 import Collection
DEFAULT=ROOT/'reports/federation-r2/20261202_002511_69bf81e3'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config',type=Path);ap.add_argument('--generation',type=Path,default=DEFAULT)
    ap.add_argument('--qid',nargs='+',default=[]);ap.add_argument('--ili');ap.add_argument('--term');ap.add_argument('--lang',default='fr');ap.add_argument('--limit',type=int,default=20)
    ap.add_argument('--lexeme',nargs='+',default=[]);ap.add_argument('--lexeme-from-term',action='store_true',help='explicit targeted streaming pass over local L/S/F dump, at most 2 L IDs')
    for x in ('excerpt','full','online','online-entities','online-search','export','review-all'):
        ap.add_argument('--'+x,action='store_true')
    x=ap.parse_args();cfg=json.loads(x.config.read_text(encoding='utf-8-sig')) if x.config else {}
    if not isinstance(cfg,dict) or any(not isinstance(v,str) or not Path(v).is_absolute() for v in cfg.values()):ap.error('Absolute resource paths required')
    if not 1<=x.limit<=50 or not f.lsf.LOCALE.fullmatch(x.lang):ap.error('Invalid locale or limit')
    if x.ili and not f.ILI.fullmatch(x.ili):ap.error('Invalid ILI')
    if x.lexeme and (len(x.lexeme)>10 or any(not f.LS_ID.fullmatch(z) for z in x.lexeme)):ap.error('1..10 valid L/S/F IDs')
    default=not any((x.qid,x.ili,x.term,x.lexeme))
    if default:
        if x.online or x.online_entities or x.online_search or x.full or x.excerpt:ap.error('Explicit query required for acquisition')
        x.qid=['Q1373245'];x.term='pomme';x.review_all=True;x.export=True
    if x.lexeme_from_term and not x.term:ap.error('Term required')
    if (x.online or x.online_entities or x.full) and not x.qid:ap.error('Q/P required')
    if x.online_search and not x.term:ap.error('Term required')
    paths=r.paths(cfg);g=a.read_generation(x.generation)
    with Collection(r.safe(paths['alpha7'])) as c:
        if c.source['sha1']!=g['source_sha1']:raise ValueError('Snapshot mismatch')
    old={c['old_qid']:c['canonical_qid'] for c in g['corrections']}
    if any(q in old for q in x.qid):ap.error('Historical QID: '+str({q:old[q] for q in x.qid if q in old}))
    if x.qid:p.validate_ids(x.qid)
    run=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
    dest=r.safe(ROOT/'reports'/'federation-r3'/run);dest.mkdir(parents=True,exist_ok=False)
    out={'profile':f.PROFILE,'observed_at_utc':p.now(),'r2_generation_sha256':a.sha(x.generation/'generation.json'),'source_sha1':g['source_sha1'],'query':{'qid':x.qid,'ili':x.ili,'term':x.term,'lang':x.lang,'lexeme':x.lexeme},'sources':{},**f.FLAGS,'canonical_mutation':False}
    s=out['sources'];print('Lecture des tables CILI et preparation des correspondances.',flush=True)
    try:
        commit,hashes,maps=f.cili_tables(r.safe(paths['cili']))
        cls=f.classify(g,maps);out['cili_source']={'commit':commit,'sha256':hashes};out['review_counts']={k:len(v) if isinstance(v,list) else v for k,v in cls.items()}
        if x.review_all:
            p.write_json(dest/'review-candidates.json',cls)
            print('Contexte des correspondances multiples.',flush=True)
            s['review_context']=r.capture(f.review_context,paths['compact'],cls)
            print('Glosses et references OEWN de la revision R2.',flush=True)
            s['oewn_context']=r.capture(f.oewn_context,paths['english-wordnet'],g,cls)
    except Exception as e:
        maps=None;s['cili_tables']={'status':'UNAVAILABLE_OR_INCOMPATIBLE','error':type(e).__name__+': '+str(e)}
    if x.qid or x.ili or x.term:
        print('Consultation pivot R2.',flush=True)
        s['pivot']=r.capture(p.consult,paths,g,dest,ids=x.qid,ili=x.ili,term=x.term,lang=x.lang,limit=x.limit,excerpt=x.excerpt,full=x.full,online=x.online,online_entities=x.online_entities,online_search=x.online_search)
    ilis=sorted({l['ili'] for l in g['links'] if l['qid'] in x.qid}|({x.ili} if x.ili else set()))
    if ilis and maps is not None:
        print('Consultation OMW et GF WordNet.',flush=True)
        s['omw']=r.capture(f.omw,paths['omw-data-Windows'],ilis,x.lang,maps,x.limit)
        s['gf']=r.capture(f.gf,paths['gf-wordnet'],ilis,x.lang,maps,x.limit)
    ids=list(x.lexeme)
    if x.term:
        print('Consultation index lexical EncyK / UniMorph / Wikidata L.',flush=True)
        s['harvester']=r.capture(f.harvester,paths['lexical'],x.term,x.lang,x.limit)
        if x.lexeme_from_term and s['harvester']['status']=='OBSERVED':
            rows=s['harvester']['result']['sources']['wikidata']['rows']
            ids+=list(dict.fromkeys(z['external_id'] for z in rows if z['external_id'] and f.lsf.LID.fullmatch(z['external_id']) and z['source_status']=='complete'))[:2]
    if ids:
        print('Lecture ciblee du dump Lexemes L/S/F (pas du dump Q/P).',flush=True)
        s['lexemes']=r.capture(f.lexemes,paths['lexeme_dump'],ids)
    if x.lexeme_from_term and not ids:s['lexemes']={'status':'NO_INDEXED_LEXEME_CANDIDATE'}
    out['status']='OBSERVATIONS_ONLY';out['source_statuses']={k:v['status'] for k,v in s.items()};p.write_json(dest/'report.json',out)
    p.write_json(dest/'manifest.json',{'profile':f.PROFILE,'files':{z.name:a.sha(z) for z in dest.iterdir() if z.is_file()},**f.FLAGS})
    print('Rapport :',dest/'report.json',flush=True)
    if x.export:
        downloads=Path.home()/'Downloads';downloads.mkdir(exist_ok=True);target=downloads/('DIK_FEDERATION_R3_'+run+'_RAPPORT.zip')
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
            for file in dest.iterdir():
                if file.is_file():z.write(file,file.name)
        print('Archive :',target,flush=True)
    else:print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0
if __name__=='__main__':raise SystemExit(main())
