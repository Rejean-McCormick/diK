from pathlib import Path
import argparse, json, sys, uuid, zipfile, traceback
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from dik import consultation_pivot as p
from dik import local_federation_r1 as r

def main():
    a=argparse.ArgumentParser(description='diK — consultation pivot locale et acquisition explicite Wikidata')
    a.add_argument('--qid',nargs='+',default=[]);a.add_argument('--ili');a.add_argument('--term');a.add_argument('--lang',default='fr');a.add_argument('--limit',type=int,default=20)
    a.add_argument('--anomalies-r1',action='store_true');a.add_argument('--inventory',action='store_true');a.add_argument('--excerpt',action='store_true');a.add_argument('--full',action='store_true');a.add_argument('--online',action='store_true',help='Acquisition explicite des redirections');a.add_argument('--online-entities',action='store_true');a.add_argument('--online-search',action='store_true');a.add_argument('--export',action='store_true');a.add_argument('--config',type=Path);a.add_argument('--generation',type=Path);a.add_argument('--reader-python');a.add_argument('--user-agent',default='diK-kOA/6.0 (local interactive consultation)')
    x=a.parse_args();cfg=json.loads(x.config.read_text(encoding='utf-8')) if x.config else {}
    if not isinstance(cfg,dict) or any(not isinstance(v,str) or not Path(v).is_absolute() for v in cfg.values()):a.error('Chemins absolus requis')
    paths=r.paths(cfg);ref=r.load_reference(ROOT/'docs/evidence/CYGNET_PONT_20261201_RAPPORT.zip')
    if x.generation:
        g=json.loads(x.generation.read_text(encoding='utf-8'))
    else:
        with zipfile.ZipFile(ROOT/'docs/pivot-generation-r1.zip') as z:
            g=json.loads(z.read('report.json'))
    if g:
        if g.get('profile')!=r.PROFILE or g.get('source_sha1')!=ref['source_sha1'] or g.get('oewn_commit')!=ref['oewn_commit']:a.error('Génération R1 incompatible')
        extra=g['exceptions']['result']['additional_explicit_candidates']
        if any(not r.b.QID.fullmatch(z['qid']) or not r.b.ILI.fullmatch(z['ili']) or z['status']!='BLOCKED_FOR_REVIEW' or z['publication_authorized'] is not False for z in extra):a.error('Candidats invalides')
        ref={**ref,'links':ref['links']+extra}
    ids=x.qid
    if x.anomalies_r1: ids=ids+json.loads((ROOT/'docs/pivot-anomalies-r1.json').read_text(encoding='utf-8'))['qids']
    if x.inventory and (ids or x.term or x.ili or x.online or x.online_entities or x.online_search or x.full):a.error('Inventaire séparé')
    if not x.inventory and not (ids or x.term or x.ili):a.error('Préciser --qid, --term, --ili ou --anomalies-r1')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
    directory=r.safe(ROOT/'reports'/'consultation-pivot'/stamp);directory.mkdir(parents=True,exist_ok=False)
    rc=0
    try:
        report=r.inventory(paths) if x.inventory else p.consult(paths,ref,directory,ids=ids,ili=x.ili,term=x.term,lang=x.lang,excerpt=x.excerpt,full=x.full,online=x.online,online_entities=x.online_entities,online_search=x.online_search,user_agent=x.user_agent,limit=x.limit,reader_python=x.reader_python)
    except Exception as e:
        report={'profile':p.PROFILE,'status':'FAILED','error':str(e),'traceback':traceback.format_exc(),'publication_authorized':False};rc=1
    p.write_json(directory/'report.json',report);print('Rapport : '+str(directory/'report.json'),flush=True)
    if x.export:
        dest=Path.home()/'Downloads';dest.mkdir(exist_ok=True);archive=dest/('DIK_PIVOT_'+stamp+'_RAPPORT.zip')
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as z:
            for f in directory.iterdir():z.write(f,f.name)
        print('Archive : '+str(archive),flush=True)
    else: print(json.dumps(report,ensure_ascii=False,indent=2,default=str))
    return rc
if __name__=='__main__':raise SystemExit(main())
