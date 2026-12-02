"""Local-first, explicit network acquisition. No authority or source mutation."""
from __future__ import annotations
from contextlib import closing
from datetime import datetime, timezone
import hashlib, json, re, subprocess, sys, time, unicodedata
from pathlib import Path
from urllib.request import Request, build_opener
from urllib.parse import urlencode
from . import local_federation_r1 as r
from .wikidata_probe import API, _safe_api_url, _SafeApiRedirect
from .redirect_sources import extract_api_redirects
from .wikidata_v6 import Collection, QP

PROFILE = 'dik.consultation-pivot/1.0-observations'
MAX = 32 * 1024 * 1024

def now(): return datetime.now(timezone.utc).isoformat()
def write_json(path, value):
    with Path(path).open('x', encoding='utf-8') as f: json.dump(value, f, ensure_ascii=False, indent=2, default=str)
def validate_ids(ids):
    ids = list(dict.fromkeys(ids))
    if not 1 <= len(ids) <= 25 or any(not QP.fullmatch(q) for q in ids): raise ValueError('1 à 25 identités Q/P exactes requises')
    return ids

def find_local(path, term, limit=20):
    if not 1 <= limit <= 50: raise ValueError('Limite 1..50')
    key = unicodedata.normalize('NFKD',term.strip()[:120]); key = ''.join(c for c in key if not unicodedata.combining(c)); key = ' '.join(re.sub(r'[^\w]+',' ',key.casefold()).split())
    if not key: return []
    with closing(r.b.ro(r.safe(path))) as db:
        meta = dict(db.execute('SELECT key,value FROM meta'))
        if meta.get('complete')!='1' or meta.get('schema_version')!='encyklopedia-wikidata-compact-index/v1': raise ValueError('Index compact incompatible')
        ids=[]; seen=set(); cap=max(100,limit*12)
        for sql,args in [('SELECT entity_id FROM name INDEXED BY idx_name_norm WHERE norm=? LIMIT ?', (key,cap)),('SELECT entity_id FROM name INDEXED BY idx_name_norm WHERE norm>=? AND norm<? LIMIT ?', (key,key+'\uffff',cap))]:
            for row in r.indexed(db,sql,args):
                n=row['entity_id']
                if n not in seen: seen.add(n);ids.append(n)
                if len(ids)>=limit: break
            if len(ids)>=limit: break
        return [row for n in ids for row in r.indexed(db,'SELECT wid,kind,label_fr,label_en,label_mul,description_fr,description_en FROM entity WHERE id=?',(n,))]

def acquire(params, directory, name, user_agent, opener=None):
    if not 12 <= len(user_agent) <= 256 or any(ord(c)<32 or ord(c)>126 for c in user_agent): raise ValueError('User-Agent ASCII identifiable requis')
    if params.get('action') not in ('query','wbgetentities','wbsearchentities'): raise ValueError('Action interdite')
    url=API+'?'+urlencode({**params,'format':'json','formatversion':'2','maxlag':'5'})
    _safe_api_url(url)
    op=opener or build_opener(_SafeApiRedirect())
    request=Request(url,headers={'User-Agent':user_agent,'Accept':'application/json','Accept-Encoding':'identity'})
    with op.open(request,timeout=30) as response:
        _safe_api_url(response.geturl())
        if response.status!=200: raise ValueError('HTTP '+str(response.status))
        raw=response.read(MAX+1)
    if len(raw)>MAX: raise ValueError('Réponse API trop grande')
    target=directory/(name+'.json')
    with target.open('xb') as f: f.write(raw)
    metadata={'url':url,'observed_at_utc':now(),'file':target.name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'not_snapshot':True,'publication_authorized':False}
    write_json(directory/(name+'.meta.json'),metadata)
    obj=json.loads(raw)
    if not isinstance(obj,dict) or 'error' in obj or 'continue' in obj: raise ValueError('API error or incomplete response; raw response retained')
    return obj,metadata,target

def redirects(paths, ids, directory, ua, opener=None):
    ids=validate_ids(ids)
    obj,meta,raw=acquire({'action':'query','redirects':'1','titles':'|'.join('Property:'+q if q.startswith('P') else q for q in ids)},directory,'api-redirects',ua,opener)
    eventsfile=directory/'redirect-events.jsonl'
    extract_api_redirects(source=raw,output=eventsfile,snapshot='pivot-live',max_records=100)
    events=[json.loads(x) for x in eventsfile.read_text(encoding='utf-8').splitlines() if x]
    edges={e['source_id']:e['targets'][0] for e in events}
    results=[]; traversed=set()
    for q in ids:
        seen=set();target=q
        while target in edges:
            if target in seen: raise ValueError('Cycle de redirection')
            seen.add(target);traversed.add(target);target=edges[target]
        state='REDIRECT_OBSERVED' if target!=q else 'NO_REDIRECT_OBSERVED_NOT_PROOF_OF_DELETION'
        results.append({'requested':q,'terminal':target,'state':state,'approval':'REVIEW_REQUIRED'})
    if set(edges)-traversed: raise ValueError('Redirection hors périmètre')
    pages=obj['query'].get('pages',[])
    if not isinstance(pages,list): raise ValueError('Pages API invalides (formatversion 2 attendu)')
    page_map={x.get('title'):x for x in pages if isinstance(x,dict)}
    for x in results:
        q=x['terminal']
        title='Property:'+q if q.startswith('P') else q
        page=page_map.get(title)
        x['api_page_state']='NOT_RETURNED' if page is None else ('MISSING_REPORTED' if page.get('missing') is True else 'PAGE_RETURNED')
        def check():
            with Collection(r.safe(paths['alpha7'])) as c: return c.identity(q)[1]
        x['v6']=r.capture(check);x['compact']=r.capture(r.compact,paths['compact'],q)
    return {'evidence':meta,'observations':results,'publication_authorized':False}

def full_local(paths, ids, directory, python=None):
    ids=validate_ids(ids)
    if any(q.startswith('P') for q in ids): raise ValueError('Lecteur original EncyK actuellement Q seulement')
    worker=r.safe(paths['encyk_repo']/'ecosystem/Kristal_UNESCO_Factory/wikidata_reader_worker.py')
    if not worker.is_file(): raise ValueError('Lecteur EncyK introuvable')
    request=directory/'full-request.json';out=directory/'full-entities.jsonl.gz'
    write_json(request,{'qids':ids})
    result=subprocess.run([python or sys.executable,'-B',str(worker),'--dump',str(r.safe(paths['dump'])),'--index',str(r.safe(paths['compact'])),'--request',str(request),'--out',str(out)],cwd=worker.parent,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=120,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    write_json(directory/'full-worker-log.json',{'exit_code':result.returncode,'stdout':result.stdout[-10000:],'stderr':result.stderr[-10000:]})
    if result.returncode: raise ValueError('Lecteur original indisponible; voir full-worker-log.json')
    meta=json.loads(out.with_suffix(out.suffix+'.reader.json').read_text(encoding='utf-8'))
    if meta.get('scan_entire_dump') is not False or meta.get('source_modified') is not False: raise ValueError('Contrat lecteur original non conforme')
    with out.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    if digest!=meta.get('sha256'): raise ValueError('Empreinte extraction divergente')
    return meta

def live_entities(ids, directory, ua):
    obj,meta,_=acquire({'action':'wbgetentities','ids':'|'.join(ids),'props':'info|labels|descriptions|aliases|claims|sitelinks','redirects':'yes'},directory,'api-entities',ua)
    entities=obj.get('entities')
    if not isinstance(entities,dict): raise ValueError('Réponse entities invalide')
    return {'evidence':meta,'entities':[{ 'key':k,'id':v.get('id'),'missing': 'missing' in v,'lastrevid':v.get('lastrevid'),'labels':v.get('labels',{}),'property_count':len(v.get('claims',{}))} for k,v in entities.items() if isinstance(v,dict)]}

def live_search(term, lang, limit, directory, ua):
    obj,meta,_=acquire({'action':'wbsearchentities','search':term,'language':lang,'uselang':lang,'limit':min(20,limit)},directory,'api-search',ua)
    if not isinstance(obj.get('search'),list): raise ValueError('Réponse search invalide')
    return {'evidence':meta,'candidates':obj['search'],'search_continue':obj.get('search-continue'),'approval':'REVIEW_REQUIRED'}

def consult(paths, ref, directory, *, ids=(), ili=None, term=None, lang='fr', excerpt=False, full=False, online=False, online_search=False, online_entities=False, user_agent='diK-kOA/6.0 (local interactive consultation)', limit=20, reader_python=None):
    ids=validate_ids(ids) if ids else []
    if (full or online or online_entities) and not ids: raise ValueError('Q/P requis pour ces acquisitions')
    if online_search and not term: raise ValueError('Terme requis pour la recherche distante')
    if not (ids or ili or term): raise ValueError('Requête vide')
    if not 1<=limit<=50 or len(lang)>100 or not lang or (term and len(term)>200) or (ili and not r.b.ILI.fullmatch(ili)): raise ValueError('Paramètres de consultation invalides')
    report={'profile':PROFILE,'observed_at_utc':now(),'publication_authorized':False,'canonical_mutation':False,'snapshot_sha1':ref['source_sha1'],'queries':[], 'sources':{}}
    for q in ids:
        print('Consultation locale : '+q,flush=True)
        result=r.query(paths,ref,q=q,lang=lang,limit=limit)
        if excerpt:
            wiki=result['sources'].get('wikipedia',{}).get('result',{})
            result['sources']['wikipedia_excerpts']=[r.capture(r.article_excerpt,paths,page,wiki.get('direct_source_signature')) for page in wiki.get('pages',[]) if not page['redirect']]
        report['queries'].append(result)
    if term or ili:
        report['queries'].append(r.query(paths,ref,term=term,ili=ili,lang=lang,limit=limit))
    if term: report['sources']['compact_search_candidates']=r.capture(find_local,paths['compact'],term,limit)
    if full: report['sources']['original_local']=r.capture(full_local,paths,ids,directory,reader_python)
    if online: report['sources']['live_redirects']=r.capture(redirects,paths,ids,directory,user_agent)
    if online_entities:
        if online: time.sleep(1)
        report['sources']['live_entities']=r.capture(live_entities,ids,directory,user_agent)
    if online_search:
        if online or online_entities: time.sleep(1)
        report['sources']['live_search_candidates']=r.capture(live_search,term,lang,limit,directory,user_agent)
    report['status']='OBSERVATIONS_ONLY'
    return report
