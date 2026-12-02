"""Local qualification CLI; no source writes and no network."""
import argparse
import json
import os
from pathlib import Path
import sys
from datetime import datetime, timezone
import zipfile
import uuid
import traceback

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from dik import cygnet_bridge as b
from dik.wikidata_v6 import Collection

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,default=Path(r'D:\EncyKlopedia\10_sources\lexical\cygnet\2026.05.12'))
    p.add_argument('--cache',type=Path,default=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'/'cygnet-cache')
    p.add_argument('--oewn',type=Path,default=Path(r'C:\mycode\_references\diK\english-wordnet'))
    p.add_argument('--cili',type=Path,default=Path(r'C:\mycode\_references\diK\cili'))
    p.add_argument('--collection',type=Path,default=Path(r'W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be'))
    p.add_argument('--out',type=Path,default=Path.home()/'Downloads')
    p.add_argument('--qid',action='append',default=[])
    p.add_argument('--ili',action='append',default=[])
    p.add_argument('--languages',default=','.join(b.LANGUAGES14+['nb']))
    a=p.parse_args(); langs=a.languages.split(',')
    for q in a.qid:
        if not b.QID.fullmatch(q): p.error('QID explicite requis')
    for ili in a.ili:
        if not b.ILI.fullmatch(ili): p.error('ILI explicite requis')
    if len(a.qid)+len(a.ili)>20: p.error('20 requetes maximum')
    a.out.mkdir(parents=True,exist_ok=True)
    if a.out.resolve().is_relative_to(a.source.resolve()) or a.out.resolve().is_relative_to(a.collection.resolve()): p.error('Output must be outside sources')
    if a.cache.resolve().is_relative_to(a.collection.resolve()): p.error('Cache must be outside V6 collection')
    report={'profile':b.PROFILE,'status':'FAILED','publication_authorized':False}; rc=1
    try:
        print('VERIFICATION ARCHIVES CYGNET',flush=True)
        cache=b.prepare(a.source,a.cache)
        print('LECTURE OEWN - COMMIT LOCAL',flush=True)
        links=b.oewn_links(a.oewn)
        with Collection(a.collection) as collection, b.Cygnet(cache/'cygnet.db',cache/'provenance.db') as cygnet:
            print('RACCORDEMENT IDENTITES',flush=True)
            report=b.qualify(links,collection,cygnet)
            b.enrich_cili(report,a.cili)
            b.lexical_gap_survey(report,collection,cygnet)
            report['queries']=[]
            for q in a.qid:
                matches=[r for r in report['links'] if r['qid']==q]
                report['queries'].append({'qid':q,'links':matches,'observations':[cygnet.lookup(i,langs) for i in sorted({r['ili'] for r in matches})]})
            for ili in a.ili:
                report['queries'].append(cygnet.lookup(ili,langs))
        report['cache_receipt']=json.loads((cache/'receipt.json').read_text(encoding='utf-8'))
        report['status']='QUALIFIED_CANDIDATES_NOT_ADMITTED'; rc=0
    except Exception as exc:
        report.update(status='FAILED',error=str(exc),traceback=traceback.format_exc())
    stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:8]
    path=a.out/('DIK_CYGNET_PONT_'+stamp+'_RAPPORT.zip')
    with zipfile.ZipFile(path,'x',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('report.json',json.dumps(report,ensure_ascii=False,indent=2))
    print(report['status'],path,flush=True)
    if rc: print(report.get('error',''),file=sys.stderr)
    return rc

if __name__=='__main__': raise SystemExit(main())
