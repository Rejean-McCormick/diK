"""diK R1: inventory, prepare candidate generation, query local sources. No network."""
from pathlib import Path
import argparse, json, sys, uuid, zipfile, traceback
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from dik import local_federation_r1 as r
from dik.wikidata_v6 import Collection, QP
from dik import cygnet_bridge as b
from dik.federated_registry import query as registry_query

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--config',type=Path,help='JSON resource key -> absolute path overrides')
    p.add_argument('--qid');p.add_argument('--ili');p.add_argument('--term');p.add_argument('--lang',default='fr');p.add_argument('--allow-mul',action='store_true');p.add_argument('--excerpt',action='store_true');p.add_argument('--inventory',action='store_true')
    p.add_argument('--generation',type=Path,help='Optional previous R1 report.json, extra candidates for consultation')
    p.add_argument('--redirect-response',type=Path,help='Explicit saved official Action API JSON; no network')
    p.add_argument('--registry',type=Path,help='Existing V5.9 registry directory, optional')
    p.add_argument('--namespace');p.add_argument('--semantic-id');p.add_argument('--limit',type=int,default=20)
    a=p.parse_args()
    if a.qid and not QP.fullmatch(a.qid):p.error('Explicit Q/P required')
    if a.ili and not b.ILI.fullmatch(a.ili):p.error('Explicit ILI required')
    if not 1<=a.limit<=50 or not a.lang or len(a.lang)>40 or (a.term is not None and not 1<=len(a.term)<=200):p.error('Query bounds')
    if bool(a.namespace)!=bool(a.semantic_id) or (a.namespace and not a.registry):p.error('Full namespace+KQ/KP and --registry required')
    if a.qid and a.namespace:p.error('Choose Q/P or local identity')
    if a.excerpt and not a.qid:p.error('--excerpt needs --qid')
    if a.redirect_response and any([a.qid,a.ili,a.term,a.namespace,a.inventory]):p.error('Redirect import is a separate explicit action')
    cfg=json.loads(a.config.read_text(encoding='utf-8-sig')) if a.config else {}
    if not isinstance(cfg,dict) or any(not isinstance(v,str) or not Path(v).is_absolute() for v in cfg.values()):p.error('Absolute paths required')
    paths=r.paths(cfg); ref=r.load_reference(ROOT/'docs/evidence/CYGNET_PONT_20261201_RAPPORT.zip')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
    directory=r.safe(ROOT/'reports'/'federation-r1'/stamp);directory.mkdir(parents=True,exist_ok=False)
    rc=0
    try:
        if a.generation:
            gen=json.loads(a.generation.read_text(encoding='utf-8'))
            if gen.get('profile')!=r.PROFILE or gen.get('source_sha1')!=ref['source_sha1'] or gen.get('oewn_commit')!=ref['oewn_commit']:raise ValueError('Generation mismatch')
            extra=gen.get('exceptions',{}).get('result',{}).get('additional_explicit_candidates',[])
            for row in extra:
                if not b.QID.fullmatch(row['qid']) or not b.ILI.fullmatch(row['ili']) or row['status']!='BLOCKED_FOR_REVIEW' or row['publication_authorized'] is not False:raise ValueError('Invalid candidate row')
            ref={**ref,'links':ref['links']+extra}
        if a.redirect_response:
            print('NORMALISATION DES REDIRECTIONS',flush=True)
            raw=directory/'redirect-response.json'; data=a.redirect_response.read_bytes()
            if len(data)>8*1024*1024:raise ValueError('Response too large')
            raw.write_bytes(data)
            with Collection(paths['alpha7']) as c:
                if c.source['sha1']!=ref['source_sha1']:raise ValueError('Wrong source generation')
                report={'profile':r.PROFILE,'status':'REDIRECT_EVIDENCE_ONLY','publication_authorized':False,'redirect_candidates':r.redirect_candidates(raw,directory/'redirect-events.jsonl',c)}
        elif a.inventory:report=r.inventory(paths)
        elif a.qid or a.ili or a.term or a.namespace:
            report=r.query(paths,ref,q=a.qid,ili=a.ili,term=a.term,lang=a.lang,allow_mul=a.allow_mul,limit=a.limit)
            if a.registry:
                report['sources']['registry_v59']=r.capture(registry_query,directory=a.registry,namespace=a.namespace,semantic_id=a.semantic_id,wikidata_id=a.qid,limit=a.limit)
            if a.excerpt:
                wiki=report['sources'].get('wikipedia',{}).get('result',{})
                report['sources']['wikipedia_excerpts']=[r.capture(r.article_excerpt,paths,page,wiki.get('direct_source_signature')) for page in wiki.get('pages',[]) if not page['redirect']]
            report['status']='QUERY_OBSERVATIONS'
        else:
            print('INVENTAIRE CIBLE + EXCEPTIONS OEWN (COMMIT EPINGLE) + CONTROLE V6/ENCYK',flush=True)
            report=r.prepare_generation(paths,ref)
    except Exception as e:
        report={'profile':r.PROFILE,'status':'FAILED','error':str(e),'traceback':traceback.format_exc(),'publication_authorized':False};rc=1
    (directory/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print('Rapport local :',directory/'report.json',flush=True)
    # Only automatic export for inventory/qualification/redirect, not private user queries.
    if not any([a.qid,a.ili,a.term,a.namespace]):
        dest=Path.home()/'Downloads';dest.mkdir(exist_ok=True)
        z=dest/('DIK_FEDERATION_R1_'+stamp+'_RAPPORT.zip')
        with zipfile.ZipFile(z,'x',compression=zipfile.ZIP_DEFLATED) as f:
            for file in directory.iterdir():f.write(file,file.name)
        print(report.get('status','INVENTORY'),z,flush=True)
    else:print(json.dumps(report,ensure_ascii=False,indent=2,default=str))
    return rc
if __name__=='__main__':raise SystemExit(main())
