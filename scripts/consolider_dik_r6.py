"""Construire et consulter la consolidation lexicale R6, sans recompilation."""
from pathlib import Path
import argparse,json,os,sys,uuid,zipfile
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from dik import consolidation_r6 as f,qualification_r5 as r5,capitalisation_r4 as r4,local_federation_r1 as r1
LOCAL=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'
DEFAULT=LOCAL/'federation-r4'/('r4-'+r4.LEXEME_SHA[:16]+'-'+r4.R2_SHA[:16])

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--r4-index',type=Path,default=DEFAULT);ap.add_argument('--r5-index',type=Path);ap.add_argument('--output-root',type=Path,default=LOCAL/'federation-r6');ap.add_argument('--index',type=Path)
    ap.add_argument('--config',type=Path);ap.add_argument('--lang',nargs='+',default=['fr']);ap.add_argument('--term');ap.add_argument('--namespace');ap.add_argument('--context',action='store_true');ap.add_argument('--allow-mul',action='store_true')
    modes=ap.add_mutually_exclusive_group();modes.add_argument('--qid',nargs='+');modes.add_argument('--review-batch',action='store_true');modes.add_argument('--verify',action='store_true');modes.add_argument('--requests',type=Path)
    ap.add_argument('--limit',type=int);ap.add_argument('--after',default='');ap.add_argument('--priority',default='NATIVE_ATTESTATION_AVAILABLE');ap.add_argument('--export',action='store_true')
    x=ap.parse_args();base=r4.verify(x.r4_index);src5=x.r5_index or LOCAL/'federation-r5'/('r5-'+base['index_sha256'][:24]);r5report=r5.verify(src5,x.r4_index)
    dest=x.index or x.output_root/('r6-'+r5report['index_sha256'][:24]);export=x.export
    if x.qid or x.requests:
        cfg=json.loads(x.config.read_text(encoding='utf-8-sig')) if x.config else {}
        if not isinstance(cfg,dict) or any(not isinstance(v,str) or not Path(v).is_absolute() for v in cfg.values()):ap.error('Absolute resource paths required')
        paths=r1.paths(cfg)
        if x.requests:
            if x.requests.stat().st_size>1024*1024:ap.error('Requests file too large')
            req=json.loads(x.requests.read_text(encoding='utf-8-sig'))
            if not isinstance(req,list) or any(not isinstance(v,dict) or set(v)-{'qid','locale','term','namespace'} or not {'qid','locale'}<=set(v) or any(not isinstance(w,str) for w in v.values()) for v in req):ap.error('Expected list of {qid,locale,term?,namespace?}')
        else:req=[{'qid':q,'locale':l} for q in dict.fromkeys(x.qid) for l in dict.fromkeys(x.lang)]
        if not 1<=len(req)<=100:ap.error('1..100 explicit concept/locale requests per consultation')
        result={'profile':f.PROFILE,**f.FLAGS,'queries':[]}
        for v in req:
            print('Consultation :',v['qid'],v['locale'],flush=True)
            result['queries'].append(f.consult(dest,x.r4_index,src5,paths,v['qid'],v['locale'],term=v.get('term',x.term),namespace=v.get('namespace',x.namespace),context=x.context,allow_mul=x.allow_mul,limit=x.limit or 30))
    elif x.review_batch:
        result={'profile':f.PROFILE,**f.FLAGS,'batches':[f.review_batch(dest,x.r4_index,src5,l,x.priority,x.limit or 100,x.after) for l in dict.fromkeys(x.lang)]};export=True
    elif x.verify:result=f.verify(dest,x.r4_index,src5,full=True);print('Empreintes R4/R5/R6 verifiees.',flush=True)
    else:
        if x.index:ap.error('--index seulement en consultation')
        print('Consolidation R6 : verification R4/R5, sans reconstruction.',flush=True)
        result,dest=f.build(x.r4_index,src5,x.output_root);print('Index :',dest,flush=True);export=True
    if export:
        stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
        downloads=Path.home()/'Downloads';downloads.mkdir(exist_ok=True);target=downloads/('DIK_CONSOLIDATION_R6_'+stamp+'_RAPPORT.zip')
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('report.json',json.dumps(result,ensure_ascii=False,indent=2));z.write(dest/'manifest.json','r6-manifest.json');z.write(src5/'manifest.json','r5-manifest.json');z.write(x.r4_index/'manifest.json','r4-manifest.json')
        print('Archive :',target,flush=True)
    else:print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0
if __name__=='__main__':raise SystemExit(main())
