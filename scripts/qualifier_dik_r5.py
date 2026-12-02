"""Qualification structurelle R5, consultations et lots de revision (sans admission)."""
from pathlib import Path
import argparse,json,os,sys,uuid,zipfile
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from dik import qualification_r5 as f, capitalisation_r4 as r4
LOCAL=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'
DEFAULT=LOCAL/'federation-r4'/('r4-'+r4.LEXEME_SHA[:16]+'-'+r4.R2_SHA[:16])

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--r4-index',type=Path,default=DEFAULT);ap.add_argument('--output-root',type=Path,default=LOCAL/'federation-r5');ap.add_argument('--index',type=Path)
    modes=ap.add_mutually_exclusive_group();modes.add_argument('--qid',nargs='+');modes.add_argument('--review-batch',action='store_true');modes.add_argument('--verify',action='store_true');modes.add_argument('--identity-reviews',action='store_true');modes.add_argument('--ili')
    ap.add_argument('--lang',default='fr');ap.add_argument('--limit',type=int);ap.add_argument('--offset',type=int,default=0);ap.add_argument('--priority',default='NATIVE_ATTESTATION_AVAILABLE');ap.add_argument('--export',action='store_true')
    x=ap.parse_args();base=r4.verify(x.r4_index);dest=x.index or x.output_root/('r5-'+base['index_sha256'][:24])
    export=x.export
    if x.qid:
        if len(x.qid)>100:ap.error('Maximum 100 QID par consultation')
        result={'profile':f.PROFILE,**f.FLAGS,'queries':[f.query(dest,x.r4_index,q,x.lang,x.limit or 50) for q in dict.fromkeys(x.qid)]}
    elif x.identity_reviews or x.ili:result=f.identity_reviews(dest,x.r4_index,x.ili);export=True
    elif x.review_batch:result=f.review_batch(dest,x.r4_index,x.lang,x.limit or 100,x.offset,x.priority);export=True
    elif x.verify:result=f.verify(dest,x.r4_index,full=True);print('Empreintes R4/R5 verifiees.',flush=True)
    else:
        if x.index:ap.error('--index seulement en consultation')
        print('Verification de R4 et qualification derivee (aucune reconstruction).',flush=True)
        result,dest=f.build(x.r4_index,x.output_root);print('Index :',dest,flush=True);export=True
    if export:
        stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
        downloads=Path.home()/'Downloads';downloads.mkdir(exist_ok=True)
        target=downloads/('DIK_QUALIFICATION_R5_'+stamp+'_RAPPORT.zip')
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('report.json',json.dumps(result,ensure_ascii=False,indent=2));z.write(dest/'manifest.json','r5-manifest.json');z.write(x.r4_index/'manifest.json','r4-manifest.json')
        print('Archive :',target,flush=True)
    else:print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0
if __name__=='__main__':raise SystemExit(main())
