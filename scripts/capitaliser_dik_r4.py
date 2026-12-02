"""Construction et consultation de l'index linguistique candidat R4."""
from pathlib import Path
import argparse,json,os,sys,uuid,zipfile,re
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from dik import linguistic_federation_r3 as l3, capitalisation_r4 as f, local_federation_r1 as r, canonical_alignment_r2 as a, consultation_pivot as p
DEFAULT=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'/'federation-r4'
GEN=ROOT/'reports/federation-r2/20261202_002511_69bf81e3'
REVIEW=ROOT/'reports/federation-r3/20261202_011917_ac97a685/report.json'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--config',type=Path);ap.add_argument('--review-report',type=Path,default=REVIEW);ap.add_argument('--generation',type=Path,default=GEN);ap.add_argument('--output-root',type=Path,default=DEFAULT);ap.add_argument('--lexeme-sha256',default=f.LEXEME_SHA);ap.add_argument('--index',type=Path);ap.add_argument('--qid');ap.add_argument('--ili');ap.add_argument('--lexeme');ap.add_argument('--term');ap.add_argument('--lang',default='fr');ap.add_argument('--limit',type=int,default=30)
    for flag in ('native','export','verify','context','online','online-entities','online-search'):ap.add_argument('--'+flag,action='store_true')
    x=ap.parse_args();cfg=json.loads(x.config.read_text(encoding='utf-8-sig')) if x.config else {}
    if not isinstance(cfg,dict) or any(not isinstance(v,str) or not Path(v).is_absolute() for v in cfg.values()):ap.error('Absolute resource paths required')
    if not re.fullmatch('[0-9a-f]{64}',x.lexeme_sha256):ap.error('SHA256 required')
    paths=r.paths(cfg);q=sum(v is not None for v in (x.qid,x.ili,x.lexeme,x.term))
    if q>1:ap.error('One query only')
    if (x.online or x.online_entities or x.online_search) and not x.context:ap.error('Explicit --context required for online acquisition')
    if (x.online or x.online_entities) and not x.qid:ap.error('Explicit Q required for online acquisition')
    if x.online_search and not x.term:ap.error('Explicit term required')
    if x.context and (not q or x.lexeme):ap.error('Context requires Q, ILI or term')
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
    dest=x.index or x.output_root/('r4-'+x.lexeme_sha256[:16]+'-'+f.R2_SHA[:16])
    if not q and not x.verify:
        if x.index:ap.error('--index is for consultation/verification only')
        report,dest=f.build(paths,x.generation,x.output_root,x.lexeme_sha256,x.review_report)
        print('Index :',dest,flush=True)
        export=True
    elif x.verify:
        if q:ap.error('--verify is separate from consultation')
        report=f.verify(dest,full=True);export=x.export;print('SHA256 index verifie.',flush=True)
    else:
        report=f.query(dest,qid=x.qid,ili=x.ili,lexeme=x.lexeme,term=x.term,lang=x.lang,limit=x.limit,native=x.native);export=x.export
    if x.context:
        g=a.read_generation(x.generation)
        if a.sha(x.generation/'generation.json')!=f.R2_SHA:raise ValueError('R2 revision differs')
        if x.qid and x.qid in {v['old_qid'] for v in g['corrections']}:raise ValueError('Historical QID; query canonical identity')
        if x.qid:p.validate_ids([x.qid])
        directory=r.safe(ROOT/'reports'/'federation-r4-context'/stamp);directory.mkdir(parents=True,exist_ok=False)
        report['pivot_context']=p.consult(paths,g,directory,ids=[x.qid] if x.qid else [],ili=x.ili,term=x.term,lang=x.lang,limit=min(x.limit,50),online=x.online,online_entities=x.online_entities,online_search=x.online_search)
        ilis=sorted({v['ili'] for v in g['links'] if v['qid']==x.qid}|({x.ili} if x.ili else set()))
        if ilis:
            try:
                commit,hashes,maps=l3.cili_tables(r.safe(paths['cili']))
                report['linguistic_context']={'cili_source':{'commit':commit,'sha256':hashes},'omw':r.capture(l3.omw,paths['omw-data-Windows'],ilis,x.lang,maps,min(x.limit,50)),'gf':r.capture(l3.gf,paths['gf-wordnet'],ilis,x.lang,maps,min(x.limit,50))}
            except Exception as e:report['linguistic_context']={'status':'UNAVAILABLE_OR_INCOMPATIBLE','error':type(e).__name__+': '+str(e)}
        if x.term:report['harvester_context']=r.capture(l3.harvester,paths['lexical'],x.term,x.lang,min(x.limit,50))
        p.write_json(directory/'report.json',report)
    if export:
        downloads=Path.home()/'Downloads';downloads.mkdir(exist_ok=True);target=downloads/('DIK_CAPITALISATION_R4_'+stamp+'_RAPPORT.zip')
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('report.json',json.dumps(report,ensure_ascii=False,indent=2))
            z.write(dest/'manifest.json','index-manifest.json')
            if x.context:
                for file in directory.iterdir():
                    if file.is_file() and file.name!='report.json':z.write(file,'context/'+file.name)
        print('Archive :',target,flush=True)
    else:print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0
if __name__=='__main__':raise SystemExit(main())
