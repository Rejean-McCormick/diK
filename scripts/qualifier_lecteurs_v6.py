"""Qualification locale bornée des lecteurs existants, sans mutation des sources."""
from __future__ import annotations
import argparse
from collections import Counter
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import statistics
import sys
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
SHA1 = 'c5bfd59f16c6cdf906ead1190d99729108e961be'
V6 = Path(r'W:\diK\wikidata-base-v6-alpha7') / ('sha1-' + SHA1)
V5 = Path(os.environ.get('LOCALAPPDATA', '')) / 'Kristal/diK/v5243/DIK_V5243_20261128_184905_28a68496/dictionary.sqlite'
LOCALES = 'fr en es it fi de nl sv da no nn et af pt'.split()
ANCHORS = ['Q2','Q5','Q42','Q146','Q283','Q8018','Q100000000','P31','P279','P17','P21','P625']
DEFAULT_PROJECTS = [Path(r'C:\mycode\Kristal\locals') / ('Kristal-' + n) for n in ('Agriculture','Aerospace','AI')]

def progress(s):
    print(s, flush=True)

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def timed(fn, timings):
    t = time.perf_counter()
    out = fn()
    timings.append((time.perf_counter()-t)*1000)
    return out

def stats(values):
    if not values:
        return {'n':0}
    a=sorted(values)
    return {'n':len(a),'median_ms':round(statistics.median(a),4), 'p95_ms':round(a[(95*len(a)+99)//100-1],4),'max_ms':round(a[-1],4)}

def check_result(r, locale, *, allow_mul=False):
    require(r.get('publication_authorized') is False,'Autorisation inattendue')
    effective=r.get('effective_locale')
    if r.get('term') is not None:
        require(isinstance(r['term'],str) and bool(r['term'].strip()),'Libelle vide')
        require(bool(r.get('italic')) == (effective=='en' and locale!='en'),'Italique incoherente')
        require(effective is not None,'Langue effective absente')
        if r.get('source_kind')=='WIKIDATA_V6_MIRROR':
            require(r.get('observations',{}).get(effective,{}).get('label')==r['term'],'Libelle miroir incoherent')
    if r.get('operational_v5_state') in ('KIND_MISMATCH','MAPPING_MISMATCH'):
        require(r.get('source_kind')!='DIK_OPERATIONAL_V5','V5 incompatible utilise')
    if r.get('status')=='STRUCTURED_VALUE':
        require(r.get('term') is None and r.get('lexical_label_required') is False,'Valeur structuree lexicalisee')
    if r.get('status')=='DISPLAY_ONLY_LABEL':
        require(r.get('display_only') is True,'Affichage non marque')
    if 'namespace_id' in r and r['namespace_id']=='wikidata' and 'semantic_id' not in r:
        allowed={locale,'en'} | ({'nb'} if locale=='no' else set()) | ({'mul'} if allow_mul else set())
        require(effective is None or effective in allowed,'Repli non autorise')
        exact=r.get('observations',{}).get(locale,{})
        if exact.get('state')=='LABEL_FOUND':
            require(effective==locale,'Langue exacte non prioritaire')

def qualify_v6(c, report, evidence=None):
    from dik.wikidata_v6 import _payload
    require(None in c.files,'Registre absent')
    report.update(source=c.source,manifest_sha256=sha(c.root/'manifest.json'),compiled_codes=sorted(x for x in c.files if x is not None),reserve_codes=len(c.available),files=len(c.files),languages={},anchors=[])
    report['reference_manifest_match']=None
    if evidence is not None:
        expected=evidence['state']
        require(c.source['sha1']==expected['source']['sha1'],'Generation V6 differente de la preuve')
        require(c.manifest['progress']['entities']==expected['progress']['entities'],'Nombre identites divergent')
        old={x['language']:x for x in expected['files'].values()}
        for code,x in old.items():
            require(code in c.files and all(c.files[code][k]==x[k] for k in ('sha256','rows','bytes')),'Manifeste divergent: '+str(code))
        report['reference_manifest_match']=True
    reg=c._db(None) # native validation of metadata; only indexed reads below
    report['registry_declared_rows']=c.files[None]['rows']
    require(reg.execute('SELECT id FROM identities ORDER BY id LIMIT 1').fetchone() is not None,'Registre vide')
    for i,code in enumerate(report['compiled_codes'],1):
        progress(f'V6 {i}/{len(report["compiled_codes"])} : {code}')
        entry={}; report['languages'][code]=entry
        try:
            t=time.perf_counter(); db=c._db(code); entry['open_ms']=round((time.perf_counter()-t)*1000,3)
            # Sample first and last keys and sparse positions via PRIMARY KEY, no full scan/count.
            ids=set()
            first=db.execute('SELECT id FROM lexical ORDER BY id LIMIT 1').fetchone()
            last=db.execute('SELECT id FROM lexical ORDER BY id DESC LIMIT 1').fetchone()
            if first is not None:
                lo,hi=first[0],last[0]
                for j in range(12):
                    pivot=lo+(hi-lo)*j//11
                    row=db.execute('SELECT id FROM lexical WHERE id>=? ORDER BY id LIMIT 1',(pivot,)).fetchone()
                    if row: ids.add(row[0])
            ts=[]; count=Counter()
            for sid in sorted(ids):
                require(sid!=0,'Identite zero')
                raw=db.execute('SELECT payload FROM lexical WHERE id=?',(sid,)).fetchone()[0]
                direct=_payload(raw)
                obs=timed(lambda:c.observation(sid,code),ts)
                require(all(obs[k]==v for k,v in direct.items()),'Observation divergente')
                q=('P' if sid<0 else 'Q')+str(abs(sid))
                require(c.identity(q)[1]=='FOUND','Observation orpheline: '+q)
                r=c.lookup(q,code); check_result(r,code)
                count[obs['state']]+=1
            require(bool(ids) or c.files[code]['rows']==0,'Dictionnaire vide inattendu')
            entry.update(status='OK',sampled=len(ids),observations=dict(count),latency=stats(ts),declared_rows=c.files[code]['rows'])
        except Exception as e:
            entry.update(status='ERROR',error=f'{type(e).__name__}: {e}')
    t=[]
    for q in ANCHORS:
        for locale in LOCALES:
            try:
                r=timed(lambda:c.lookup(q,locale),t); check_result(r,locale)
                report['anchors'].append(r)
            except Exception as e:
                report['anchors'].append({'external_id':q,'requested_locale':locale,'error':str(e)})
    # Test the language-neutral opt-in with actual mul observations, never create a mapping.
    report['mul_opt_in_probes']=[]
    if 'mul' in c.files:
        db=c._db('mul')
        for (sid,) in db.execute('SELECT id FROM lexical ORDER BY id LIMIT 8'):
            q=('P' if sid<0 else 'Q')+str(abs(sid))
            for allow in (False,True):
                try:
                    r=c.lookup(q,'fr',allow_mul=allow); check_result(r,'fr',allow_mul=allow)
                    report['mul_opt_in_probes'].append({'allow_mul':allow,'result':r})
                except Exception as e:
                    report['mul_opt_in_probes'].append({'allow_mul':allow,'external_id':q,'error':str(e)})
    extra=[]
    for code in sorted(c.available-set(c.files))[:2] + ['x-dik-qualification-absent']:
        try:
            r=c.lookup('Q5',code); check_result(r,code)
            expected='NOT_COMPILED' if code in c.available else 'ABSENT_FROM_SNAPSHOT'
            require(r['requested_code_state']==expected,'Etat du code divergent')
            extra.append(r)
        except Exception as e:
            extra.append({'requested_locale':code,'error':str(e)})
    report['uncompiled_probes']=extra
    report['anchor_latency']=stats(t)
    report['status']='ERROR' if any(x['status']=='ERROR' for x in report['languages'].values()) or any('error' in r for r in report['anchors']+report['mul_opt_in_probes']+extra) else 'OK'

def summarize_batch(batch):
    counts=Counter(); sources=Counter(); states=Counter()
    for r in batch['results']:
        check_result(r,r['requested_locale'])
        counts[r['status']]+=1; sources[r.get('source_kind','NONE')]+=1
        if r.get('operational_v5_state'): states[r['operational_v5_state']]+=1
    return {'identities':batch['identities'],'cells':len(batch['results']), 'locales':batch['locales'],'counts':batch['counts'],'statuses':dict(counts),'sources':dict(sources),'v5_cell_states':dict(states),'v5_identity_states':batch.get('operational_v5_identity_states'), 'graph_sha256':batch['graph_sha256'],'catalog_sha256':batch['catalog_sha256']}

def qualify_project(path,c,v5,report,locales=LOCALES):
    from dik.operations import load_authoring_project, load_project
    from dik.wikidata_v6 import ProjectResolver
    if not path.exists():
        report.update(status='MISSING',path=str(path)); return
    p=load_project(path) if path.is_file() else load_authoring_project(path)
    report.update(path=str(path),profile_sha256=sha(p.manifest),runs={})
    previous=None
    for name,mirror,operational in [('catalogue',None,None),('catalogue_v6',c,None),('catalogue_v6_v5',c,v5)]:
        if name=='catalogue_v6_v5' and v5 is None or name=='catalogue_v6' and c is None:
            report['runs'][name]={'status':'SKIPPED'}; continue
        progress('PROJET '+path.name+' : '+name)
        t=time.perf_counter(); resolver=ProjectResolver(p,mirror,locales,operational=operational); prepare=time.perf_counter()-t
        t=time.perf_counter(); batch=resolver.batch(); elapsed=time.perf_counter()-t
        r=summarize_batch(batch); r.update(status='OK',prepare_s=round(prepare,3),resolve_s=round(elapsed,3))
        current={(x['semantic_id'],x['requested_locale']):x for x in batch['results']}
        if previous is not None:
            require(current.keys()==previous.keys(),'Perimetre modifie entre lectures')
            r['transitions']=dict(Counter(a['status']+' -> '+current[k]['status'] for k,a in previous.items()))
            r['changed_terms']=sum(a.get('term')!=current[k].get('term') for k,a in previous.items())
        previous=current
        report['runs'][name]=r
    report['status']='OK' if c is not None and v5 is not None else 'PARTIAL'

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--collection',type=Path,default=V6); ap.add_argument('--v5-db',type=Path,default=V5)
    ap.add_argument('--project',type=Path,action='append',help='Profil Kristal ou manifeste diK; repetable')
    ap.add_argument('--output-dir',type=Path,default=Path.home()/'Downloads')
    ap.add_argument('--evidence',type=Path,default=ROOT/'docs/evidence/alpha7-20261201-summary.json')
    args=ap.parse_args(argv)
    report={'schema':'dik-reader-qualification/1','started_utc':datetime.now(timezone.utc).isoformat(),'scope':'sampled_read_only_not_physical_audit','publication_authorized':False,'v6':{},'v5':{},'projects':[], 'reader_sha256':{},'errors':[]}
    try:
        from dik.wikidata_v6 import Collection
        from dik.operational_v5 import OperationalDictionary
        import dik.wikidata_v6 as v6mod, dik.operational_v5 as v5mod
        report['reader_sha256']={m.__name__:sha(Path(m.__file__)) for m in (v6mod,v5mod)}
        with ExitStack() as stack:
            c=v5=None
            try:
                c=stack.enter_context(Collection(args.collection))
                evidence=json.loads(args.evidence.read_text(encoding='utf-8')) if args.evidence.is_file() else None
                qualify_v6(c,report['v6'],evidence)
            except Exception as e:
                report['v6'].update(status='ERROR',error=f'{type(e).__name__}: {e}'); c=None
            try:
                progress('V5.24 : ouverture generation explicite')
                v5=stack.enter_context(OperationalDictionary(args.v5_db))
                report['v5'].update(status='OK',path=str(args.v5_db),version=v5.version,generation=v5.generation,receipt_sha256=sha(args.v5_db.parent/'report.json'))
                # Query selected identities per namespace through native project() even if Kristals absent.
                probes=[]
                namespaces=v5.db.execute('SELECT DISTINCT ns FROM identity ORDER BY ns').fetchall()
                for (ns,) in namespaces:
                    rows=v5.db.execute('SELECT sid,kind,wid FROM identity WHERE ns=? ORDER BY sid LIMIT 8',(ns,)).fetchall()
                    t=time.perf_counter(); cells=v5.project(ns,{s:k for s,k,w in rows},{s:w for s,k,w in rows if w},set(LOCALES)); dt=time.perf_counter()-t
                    require(len(cells)==len(rows) and all(x['state']=='FOUND' for x in cells.values()),'Sondage V5 divergent')
                    probes.append({'namespace':ns,'identities':len(cells),'cells':sum(len(x['cells']) for x in cells.values()),'structured':sum('structured_value' in x for x in cells.values()),'duration_s':round(dt,3)})
                report['v5']['namespace_probes']=probes
            except Exception as e:
                report['v5'].update(status='ERROR',error=f'{type(e).__name__}: {e}'); v5=None
            for path in args.project or DEFAULT_PROJECTS:
                p={}; report['projects'].append(p)
                try: qualify_project(path,c,v5,p)
                except Exception as e: p.update(path=str(path),status='ERROR',error=f'{type(e).__name__}: {e}')
    except KeyboardInterrupt:
        report['errors'].append('Interrupted by user')
    except Exception as e:
        report['errors'].append(f'{type(e).__name__}: {e}')
    status=[report['v6'].get('status'),report['v5'].get('status')]+[p.get('status') for p in report['projects']]
    report['status']='OK' if not report['errors'] and status and all(s=='OK' for s in status) else 'PARTIAL'
    report['finished_utc']=datetime.now(timezone.utc).isoformat()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    target=args.output_dir/('DIK_QUALIFICATION_LECTEURS_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'_RAPPORT.zip')
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('qualification.json',json.dumps(report,ensure_ascii=False,indent=2))
    progress(report['status']+' - RAPPORT PRIVE '+str(target)); return 0 if report['status']=='OK' else 2

if __name__=='__main__': raise SystemExit(main())
