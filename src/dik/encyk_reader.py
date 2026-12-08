"""Bounded bridge to EncyK's existing local indexed reader. No acquisition."""
from __future__ import annotations
import argparse, gzip, hashlib, json, pickle, re, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace

QID=re.compile(r'Q[1-9][0-9]{0,15}\Z')
FORMAT='kristal.wikidata-indexed-reader/1.0'
WORKER='encyk_v9/reader/wikidata_reader_worker.py'
FASTIO='vendor/wikidata_skope/fastio.py'

def safe(p):
    p=Path(p).absolute()
    if any(x.is_symlink() or getattr(x,'is_junction',lambda:False)() for x in (p,*p.parents)):
        raise ValueError('Link or junction refused: '+str(p))
    return p.resolve(strict=True)

def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def ids_checked(ids):
    ids=list(dict.fromkeys(ids))
    if not 1<=len(ids)<=25 or any(not isinstance(q,str) or not QID.fullmatch(q) for q in ids):raise ValueError('1..25 exact Q required')
    return ids

class RestrictedOffsets(pickle.Unpickler):
    def find_class(self,module,name):raise pickle.UnpicklingError('Global object prohibited in compression offsets')
    def persistent_load(self,pid):raise pickle.UnpicklingError('Persistent object prohibited')

def load_offsets(f):
    # EncyK fastio exports indexed_bzip2 block_offsets(), a mapping of integers.
    obj=RestrictedOffsets(f).load()
    if type(obj) is not dict or not obj or any(type(k) is not int or type(v) is not int or k<0 or v<0 for k,v in obj.items()):
        raise ValueError('Unsupported compression offsets format')
    return obj

def local_signature(p):
    s=Path(p).stat();return {'path':str(p),'bytes':s.st_size,'mtime_ns':s.st_mtime_ns}

def indexed_backend(info):
    # EncyK backend_capabilities returns a structured descriptor, not a string.
    return (isinstance(info,dict) and info.get('backend')=='indexed_bzip2'
            and info.get('compression')=='bzip2' and info.get('random_access') is True)

def worker_entry(worker,root,source,request,out):
    worker=safe(worker);root=safe(root);source=safe(source)
    if not source.is_relative_to(root/'10_sources'):raise ValueError('Dump outside EncyK source root')
    if source.suffix.lower()!='.bz2':raise ValueError('KU4-A expects existing BZIP2 dump')
    sys.path.insert(0,str(worker.parent))
    from vendor.wikidata_skope import scope_common, fastio
    import wikidata_reader_worker as native
    if Path(native.__file__).resolve()!=worker:raise ValueError('Wrong worker module')
    ok,info=scope_common.fast_access_status(root,source)
    if not ok or info.get('complete') is not True or info.get('random_access_ready') is not True or not indexed_backend(info.get('runtime_backend')):
        raise ValueError('Existing indexed BZIP2 access not ready: '+str(info)[:1500])
    locator=safe(info['locator_path']);compression=safe(info['compression_index_path'])
    for p in (locator,compression):
        if not p.is_file() or not p.is_relative_to(root/'30_working'):raise ValueError('Invalid index location')
    if locator.name!='qid-locator.bin' or locator.stat().st_size<16 or locator.stat().st_size%16 or compression.name!='compression.bz2blocks.pkl':raise ValueError('Invalid local index shape')
    # No arbitrary pickle globals in this isolated worker process. No index build.
    fastio.pickle=SimpleNamespace(load=load_offsets)
    before=[local_signature(p) for p in (source,locator,compression)]
    native.run(source,locator,request,out)
    after=[local_signature(p) for p in (source,locator,compression)]
    if before!=after:raise ValueError('Source or index changed during read')
    proof={'source_signatures':before,'worker_sha256':digest(worker),'fastio_sha256':digest(safe(worker.parent/FASTIO)),
           'scope_common_sha256':digest(safe(scope_common.__file__)),'runtime_backend':info['runtime_backend'],'restricted_offsets':True}
    out.with_suffix(out.suffix+'.bridge.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')

def validate_output(out,ids):
    out=Path(out);ids=set(ids_checked(ids))
    meta=json.loads(out.with_suffix(out.suffix+'.reader.json').read_text(encoding='utf-8'))
    proof=json.loads(out.with_suffix(out.suffix+'.bridge.json').read_text(encoding='utf-8'))
    if meta.get('format')!=FORMAT or meta.get('source_modified') is not False or meta.get('scan_entire_dump') is not False or not indexed_backend(meta.get('backend')) or not indexed_backend(proof.get('runtime_backend')) or meta['backend']!=proof['runtime_backend'] or proof.get('restricted_offsets') is not True:raise ValueError('Reader contract mismatch')
    if digest(out)!=meta.get('sha256'):raise ValueError('Extraction digest mismatch')
    found=set()
    with gzip.open(out,'rb') as f:
        while raw:=f.readline(32*1024*1024):
            if len(raw)>=32*1024*1024:raise ValueError('Entity record above cap')
            obj=json.loads(raw);q=obj.get('id')
            if q not in ids or q in found:raise ValueError('Out-of-scope or duplicate entity')
            found.add(q)
    missing=meta['unlocated_qids']; rejected=[r['qid'] for r in meta['rejected']]
    combined=list(found)+missing+rejected
    if set(combined)!=ids or len(combined)!=len(ids) or meta['requested']!=len(ids) or meta['found']!=len(found) or meta['located']!=len(found)+len(rejected):raise ValueError('Reader cardinality mismatch')
    return {**meta,'bridge':proof,'publication_authorized':False,'semantic_equivalence_approved':False,'unlocated_is_not_absence_proof':True}

def extract(paths,ids,directory,python=None,timeout=120):
    ids=ids_checked(ids);directory=safe(directory)
    worker=safe(Path(paths['encyk_repo'])/WORKER);root=safe(paths['encyk']);source=safe(paths['dump'])
    request=directory/'full-request.json';out=directory/'full-entities.jsonl.gz'
    for p in (request,out,out.with_suffix(out.suffix+'.reader.json'),out.with_suffix(out.suffix+'.bridge.json'),directory/'full-worker-log.json'):
        if p.exists():raise ValueError('Existing extraction output refused')
    if directory.is_relative_to(root) or directory.is_relative_to(Path(paths['encyk_repo']).resolve()):raise ValueError('Output inside source refused')
    with request.open('x',encoding='utf-8') as f:json.dump({'qids':ids},f)
    start=time.monotonic()
    cmd=[str(python or sys.executable),'-I','-B',str(Path(__file__).resolve()),'--worker',str(worker),'--root',str(root),'--source',str(source),'--request',str(request),'--out',str(out)]
    try:
        result=subprocess.run(cmd,cwd=worker.parent,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        log={'exit_code':result.returncode,'stdout':result.stdout[-10000:],'stderr':result.stderr[-10000:],'seconds':round(time.monotonic()-start,3)}
    except subprocess.TimeoutExpired:
        log={'exit_code':-1,'error':'TIMEOUT','seconds':round(time.monotonic()-start,3)}
    with (directory/'full-worker-log.json').open('x',encoding='utf-8') as f:json.dump(log,f,ensure_ascii=False,indent=2)
    if log['exit_code']:raise ValueError('Local indexed worker unavailable: '+str(log.get('error') or log.get('stderr',''))[-1500:])
    return validate_output(out,ids)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('worker','root','source','request','out'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();worker_entry(a.worker,a.root,a.source,a.request,a.out)
