"""Build an immutable R2 generation or consult it using the existing pivot."""
from pathlib import Path
import argparse, json, shutil, sys, tempfile, zipfile, uuid
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from dik import canonical_alignment_r2 as a, local_federation_r1 as r, consultation_pivot as p

EVIDENCE='docs/evidence/PIVOT_20261202_002511_69bf81e3_REPORT.json'
REF='docs/evidence/CYGNET_PONT_20261201_RAPPORT.zip'
GEN='docs/pivot-generation-r1.zip'
HASHES={EVIDENCE:'cc87fcbfd41425e6b2ffddfbfe3c7a8be939e9770cf79e198fd41a439fc2e65e',REF:'8d197eae089e0e0d67046c590c9d0da236bbd98f4b91836f30a55b27b32ada3f',GEN:'aefa4266301be9e6a6cec7bf0919229d6ff281ec59d845d27d78ff24d6695697'}
DEFAULT=ROOT/'reports/federation-r2/20261202_002511_69bf81e3'
RAW=ROOT/'reports/consultation-pivot/20261202_002511_69bf81e3/api-redirects.json'

def write(path,obj):
    with path.open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')

def build(paths,raw,dest):
    for rel,h in HASHES.items():
        if a.sha(r.safe(ROOT/rel))!=h: raise ValueError('Preuve source modifiee : '+rel)
    ref=r.load_reference(ROOT/REF)
    with zipfile.ZipFile(ROOT/GEN) as z: gen=json.loads(z.read('report.json'))
    report=json.loads((ROOT/EVIDENCE).read_text(encoding='utf-8-sig'))
    mapping,evidence=a.observations(report)
    if len(mapping)!=16: raise ValueError('Expected 16 redirects')
    g=a.build(ref,gen,mapping,evidence)
    if g['counts']['source_observations']!=13887 or g['counts']['canonical_pairs']!=13875 or g['counts']['corrected_observations']!=16: raise ValueError('Unexpected generation counts')
    dest=r.safe(dest);dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        previous=a.read_generation(dest)
        if previous!=g: raise ValueError('Existing generation differs; no overwrite')
        local=a.verify_local(paths,previous)
        if local['status']!='VERIFIED': raise ValueError('Existing generation does not match local indexes')
        print('Generation deja existante, empreintes et identites reverifiees.',flush=True)
        return dest
    tmp=Path(tempfile.mkdtemp(prefix='.alignment-',dir=dest.parent))
    try:
        if not raw.is_file(): raise FileNotFoundError('Reponse API originale absente : '+str(raw)+' ; --raw-api CHEMIN permet de fournir le fichier exact de la consultation precedente.')
        # Copy and verify same bytes, not just a report-derived mapping.
        raw=r.safe(raw)
        if raw.stat().st_size!=evidence['bytes']: raise ValueError('API size differs')
        shutil.copyfile(raw,tmp/'api-redirects.json')
        a.verify_raw(tmp/'api-redirects.json',tmp/'redirect-events.jsonl',mapping,evidence)
        print('Preuves API verifiees. Verification des identites canoniques.',flush=True)
        local=a.verify_local(paths,g)
        if local['status']!='VERIFIED':
            print(json.dumps(local,ensure_ascii=False),flush=True);raise ValueError('Discrepancies in local indices; generation not committed')
        write(tmp/'generation.json',g)
        receipt={'profile':a.PROFILE,'status':'VERIFIED_CANDIDATE_GENERATION','counts':g['counts'],'local_checks':local,'source_sha1':g['source_sha1'],'oewn_commit':g['oewn_commit'],'api_evidence':evidence,'source_files_sha256':HASHES,'corrections':g['corrections'],'publication_authorized':False,'canonical_mutation':False,'semantic_equivalence_approved':False,'migration_plan_status':'PROPOSED_ONLY_NO_DOWNSTREAM_WRITES','source_originals_modified':False}
        write(tmp/'report.json',receipt)
        write(tmp/'manifest.json',{'profile':a.PROFILE,'status':receipt['status'],'files':{x.name:a.sha(x) for x in tmp.iterdir()},'publication_authorized':False})
        if dest.exists(): raise FileExistsError(str(dest))
        tmp.rename(dest)
    finally:
        if tmp.exists():shutil.rmtree(tmp)
    return dest

def export(dest):
    downloads=Path.home()/'Downloads';downloads.mkdir(exist_ok=True)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
    target=downloads/('DIK_ALIGNEMENT_R2_'+stamp+'_RAPPORT.zip')
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name in ('manifest.json','report.json','api-redirects.json','redirect-events.jsonl','generation.json'):z.write(dest/name,name)
    print('Archive :',target,flush=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config',type=Path);ap.add_argument('--raw-api',type=Path,default=RAW);ap.add_argument('--qid',nargs='+',default=[]);ap.add_argument('--ili');ap.add_argument('--term');ap.add_argument('--lang',default='fr');ap.add_argument('--excerpt',action='store_true');ap.add_argument('--online',action='store_true');ap.add_argument('--online-entities',action='store_true');ap.add_argument('--online-search',action='store_true');ap.add_argument('--full',action='store_true');ap.add_argument('--export',action='store_true');ap.add_argument('--limit',type=int,default=20)
    x=ap.parse_args(); cfg=json.loads(x.config.read_text(encoding='utf-8-sig')) if x.config else {}
    if not isinstance(cfg,dict) or any(not isinstance(v,str) or not Path(v).is_absolute() for v in cfg.values()):ap.error('Absolute resource paths required')
    paths=r.paths(cfg)
    if x.qid or x.ili or x.term:
        g=a.read_generation(DEFAULT)
        with CollectionCheck(paths,g): pass
        historical={c['old_qid']:c['canonical_qid'] for c in g['corrections']}
        old=[q for q in x.qid if q in historical]
        if old:
            print(json.dumps({'status':'HISTORICAL_REFERENCE','correction_proposals':{q:historical[q] for q in old},'instruction':'Requetez directement les QID canoniques. Aucune redirection implicite.'},ensure_ascii=False,indent=2));return 2
        directory=r.safe(ROOT/'reports'/'consultation-pivot-r2'/uuid.uuid4().hex);directory.mkdir(parents=True,exist_ok=False)
        result=p.consult(paths,g,directory,ids=x.qid,ili=x.ili,term=x.term,lang=x.lang,limit=x.limit,excerpt=x.excerpt,full=x.full,online=x.online,online_entities=x.online_entities,online_search=x.online_search)
        result['alignment_generation_sha256']=a.sha(DEFAULT/'generation.json');write(directory/'report.json',result);print('Rapport :',directory/'report.json')
        if x.export:
            downloads=Path.home()/'Downloads';downloads.mkdir(exist_ok=True); target=downloads/('DIK_PIVOT_R2_'+directory.name+'_RAPPORT.zip')
            with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
                for f in directory.iterdir():z.write(f,f.name)
            print('Archive :',target)
        else: print(json.dumps(result,ensure_ascii=False,indent=2))
    else:
        if x.online or x.online_entities or x.online_search or x.full or x.excerpt:ap.error('Acquisition requires explicit query')
        dest=build(paths,x.raw_api,DEFAULT);print((dest/'report.json').read_text(encoding='utf-8'));export(dest)
    return 0

class CollectionCheck:
    def __init__(self,paths,g):self.paths=paths;self.g=g
    def __enter__(self):
        with a.Collection(r.safe(self.paths['alpha7'])) as c:
            if c.source['sha1']!=self.g['source_sha1']:raise ValueError('Snapshot mismatch')
    def __exit__(self,*args):pass

if __name__=='__main__':raise SystemExit(main())
