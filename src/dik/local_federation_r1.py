"""Additive, offline candidate federation; no mutation of sources or production resolution."""
from __future__ import annotations
import hashlib, json, os, re, zipfile
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
from . import cygnet_bridge as b, local_lexical_library as v57, semantic_evidence_bridge as v58
from .wikidata_v6 import Collection, QP
from .redirect_sources import extract_api_redirects

PROFILE='dik.local-federation/r1-candidate'
SHA1='c5bfd59f16c6cdf906ead1190d99729108e961be'
DEFAULTS={
 'alpha7':r'W:\diK\wikidata-base-v6-alpha7\sha1-'+SHA1,
 'encyk':r'D:\EncyKlopedia','v57':r'D:\diK\lexical\collection-v57',
 'refs':r'C:\mycode\_references\diK','gf':r'C:\mycode\Grammatical-Framework',
 'encyk_repo':r'C:\mycode\EncyKlopedia\EncyKlopedia',
 'compiler':r'C:\mycode\diK\Compilateur_Wikidata_V6',
 'mirror':r'W:\diK\wikidata-base-v6-alpha5\sha1-'+SHA1+r'\mirror\source.json.bz2',
 'cache':str(Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'/'cygnet-cache'),
 'operational':str(Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'Kristal'/'diK'/'v5243'/'DIK_V5243_20261128_184905_28a68496'/'dictionary.sqlite'),
 'backup':r'D:\diK\sauvegardes\v600-alpha7'}
ENCYK_PATHS={
 'compact':'30_working/wikidata/wikidata.compact.sqlite',
 'fast_locator':'30_working/wikidata-fast',
 'dump':'10_sources/wikidata/dumps/current/wikidata-20260922-all.json.bz2',
 'wiki_sql':'80_search_indexes/mediatheque-references/wikipedia_en.sqlite',
 'wiki_xml':'30_working/wikipedia_en_uncompressed/enwiki-latest-pages-articles-multistream.xml',
 'wiki_direct':'80_search_indexes/mediatheque-references/wikipedia_en_direct_pages_v21.sqlite',
 'wiki_catalog':'80_search_indexes/EncyKlopedia/catalogue_global_unesco_wikipedia_v25.sqlite',
 'lexical':'30_working/lexical/harvester/index-v1/lexical.sqlite3',
 'reconciliation':'30_working/lexical/harvester/dik-reconciliation-v1/reconciliation.sqlite3',
 'enrichment':'30_working/lexical/harvester/dik-enrichment-v1/enrichment.sqlite3',
 'lexeme_dump':'10_sources/lexical/wikidata/lexemes/dumps/current/latest-lexemes.json.bz2',
 'lexeme_index':'30_working/lexical/wikidata/wikidata.lexemes.fr-en-sq.sqlite',
 'kaikki':'10_sources/lexical/wiktionary/kaikki/raw-editions',
 'unimorph':'10_sources/lexical/unimorph/repos',
 'cygnet':'10_sources/lexical/cygnet/2026.05.12'}
REFS='wikidata-pq wikidata-label-maps-20250820 cygnet cili LiveLanguage panlex-tools panlex-api OMW omw-data-Windows wiktextract gf-wordnet gf-rgl wiktionary-tools english-wordnet'.split()
GF='GF_Lexicons_Archive gf-rgl gf-wikidata_repos_source GF_Wordbench ars-magna-defluens gf-core'.split()

def paths(overrides=None):
    o=overrides or {}; roots={k:Path(o.get(k,v)) for k,v in DEFAULTS.items()}
    result={**roots,**{k:roots['encyk']/v for k,v in ENCYK_PATHS.items()}}
    result.update({('ref_cygnet' if k=='cygnet' else k):roots['refs']/k for k in REFS}); result.update({'gf_'+k:roots['gf']/k for k in GF})
    result.update({'v58':roots['v57']/'semantic-v58','cygnet_main':roots['cache']/b.RELEASE/'cygnet.db','cygnet_prov':roots['cache']/b.RELEASE/'provenance.db'})
    if set(o)-set(result): raise ValueError('Unknown resource key: '+str(set(o)-set(result)))
    result.update({k:Path(v) for k,v in o.items()});return result

def safe(p):
    p=Path(p).absolute()
    if any(x.is_symlink() or getattr(x,'is_junction',lambda:False)() for x in (p,*p.parents)):
        raise ValueError('Symbolic link/junction refused: '+str(p))
    return p

def inventory(p):
    rows={}
    for k,v in p.items():
        try:
            v=safe(v); st=v.stat(); rows[k]={'path':str(v),'state':'PRESENT_METADATA_ONLY','kind':'directory' if v.is_dir() else 'file','bytes':st.st_size if v.is_file() else None,'mtime_ns':st.st_mtime_ns}
        except FileNotFoundError:rows[k]={'path':str(v),'state':'ABSENT'}
        except (OSError,ValueError) as e:rows[k]={'path':str(v),'state':'UNAVAILABLE','error':str(e)}
    return {'profile':PROFILE,'resources':rows,'counts':dict(Counter(x['state'] for x in rows.values())),'source_authority_granted':False}

def indexed(db,sql,args):
    plan=[str(r[3]).upper() for r in db.execute('EXPLAIN QUERY PLAN '+sql,args)]
    if not any('SEARCH' in s for s in plan) or any('SCAN' in s for s in plan):raise ValueError('Unindexed query refused: '+str(plan))
    return [dict(r) for r in db.execute(sql,args)]

def compact(path,q):
    if not QP.fullmatch(q):raise ValueError('Q/P required')
    with closing(b.ro(safe(path))) as db:
        meta=dict(db.execute('SELECT key,value FROM meta'))
        if meta.get('schema_version')!='encyklopedia-wikidata-compact-index/v1' or meta.get('complete')!='1':raise ValueError('Compact index incompatible or incomplete')
        rows=indexed(db,'SELECT id,wid,kind,label_fr,label_en,label_mul,description_fr,description_en FROM entity WHERE wid=?',(q,))
        edges={}
        if rows and q.startswith('Q'):
            for prop in (31,279,361,921):
                edges['P'+str(prop)]=indexed(db,'SELECT target_id,statement_count,best_rank FROM entity_edge WHERE subject_id=? AND property_id=? AND target_id>? ORDER BY target_id LIMIT 51',(int(q[1:]),prop,0))
                edges['P'+str(prop)]={'rows':edges['P'+str(prop)][:50],'truncated':len(edges['P'+str(prop)])>50}
        return {'state':'FOUND' if rows else 'NOT_FOUND','rows':rows,'aggregated_edges':edges,'dump_file':meta.get('dump_file'),'indexed_languages':meta.get('languages'),'statement_original':False}

def wikipedia(p,q):
    if not b.QID.fullmatch(q):raise ValueError('Q required')
    with closing(b.ro(safe(p['wiki_sql']))) as db:
        rows=indexed(db,'SELECT p.page_id,p.title,p.latest_revision,p.redirect,p.ns FROM wiki_qid q JOIN wiki_pages p ON p.page_id=q.page_id WHERE q.qid=? AND p.ns=0 LIMIT 26',(q,))
    out={'pages':rows[:25],'truncated':len(rows)>25,'language':'en','context_only':True}
    try:
        with closing(b.ro(safe(p['wiki_direct']))) as db:
            meta={k:json.loads(v) for k,v in db.execute('SELECT name,value FROM v21_meta')}
            if meta.get('complete') is not True:raise ValueError('V21 incomplete')
            for row in out['pages']:
                row['offset_records']=indexed(db,'SELECT page_id,byte_offset,byte_length,namespace,title,revision_id,is_redirect FROM pages WHERE page_id=?',(row['page_id'],))
            out['direct_source_signature']=meta.get('source_signature');out['offsets_only']=True
    except (OSError,ValueError,KeyError, __import__('sqlite3').Error) as e:out['direct_index_error']=str(e)
    return out

def capture(fn,*args,**kwargs):
    try:return {'status':'OBSERVED','result':fn(*args,**kwargs)}
    except Exception as e:return {'status':'UNAVAILABLE_OR_INCOMPATIBLE','error':type(e).__name__+': '+str(e)}

def parse_fields(q,ili):
    # Accept only explicit full identifiers. A list is multiple assertions, never exact equivalence.
    vals=q if isinstance(q,list) else [q]
    good=list(dict.fromkeys(x for x in vals if isinstance(x,str) and b.QID.fullmatch(x)))
    problems=[]
    if not isinstance(q,str):problems.append('NON_SCALAR_WIKIDATA')
    if not vals or any(not isinstance(x,str) or not b.QID.fullmatch(x) for x in vals):problems.append('UNSUPPORTED_VALUE_RETAINED')
    if not isinstance(ili,str) or not b.ILI.fullmatch(ili):problems.append('NO_VALID_ILI')
    return good,problems

def exceptions(repo,reference):
    import yaml
    class Unique(yaml.SafeLoader):pass
    def mapping(loader,node):
        result={}
        for k,v in node.value:
            key=loader.construct_object(k)
            if key in result:raise ValueError('Duplicate YAML key')
            result[key]=loader.construct_object(v)
        return result
    Unique.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)
    commit=reference['oewn_commit']; rows=[]; extra=[]; counts=Counter()
    if not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('Invalid pinned commit')
    for path,h in sorted(reference['source_files'].items()):
        if not path.startswith('src/yaml/') or '..' in Path(path).parts:raise ValueError('Unsafe YAML path')
        raw=b.git(safe(repo),'show',commit+':'+path)
        if hashlib.sha256(raw).hexdigest()!=h:raise ValueError('OEWN blob differs from report')
        data=yaml.load(raw,Loader=Unique)
        for syn,props in data.items():
            if 'wikidata' not in props:continue
            q,ili=props['wikidata'],props.get('ili'); good,problems=parse_fields(q,ili)
            if not problems:continue
            old_reason='INVALID_OR_UNSUPPORTED_WIKIDATA_FIELD' if not isinstance(q,str) or not b.QID.fullmatch(q) else 'NO_VALID_ILI'
            counts[old_reason]+=1
            row={'path':path,'blob_sha256':h,'oewn_synset':syn,'wikidata_raw':q,'ili_raw':ili,'explicit_qids':good,'issues':problems,'original_rejection':old_reason}
            rows.append(row)
            if isinstance(ili,str) and b.ILI.fullmatch(ili):
                for ident in good:extra.append({'qid':ident,'ili':ili,'oewn_synset':syn,'path':path,'blob_sha256':h,'status':'BLOCKED_FOR_REVIEW','issues':problems,'publication_authorized':False})
    if dict(counts)!=reference['parse_issues']:raise ValueError('Original rejection counts differ from pinned report')
    return {'rows':rows,'counts':dict(counts),'additional_explicit_candidates':extra,'missing_ili_policy':'No OEWN/PWN offset inferred without explicit versioned mapping'}

def load_reference(path):
    with zipfile.ZipFile(path) as z:
        info=z.getinfo('report.json')
        if info.file_size>20_000_000:raise ValueError('Reference report too large')
        r=json.loads(z.read(info))
    if r['profile']!=b.PROFILE or r['source_sha1']!=SHA1 or r['approved_matches']!=0 or r['publication_authorized'] is not False:raise ValueError('Wrong reference generation')
    return r

def query(p,reference,q=None,ili=None,term=None,lang='fr',allow_mul=False,limit=20):
    out={'profile':PROFILE,'publication_authorized':False,'query':{'qid':q,'ili':ili,'term':term,'lang':lang},'sources':{}}
    s=out['sources']; links=[r for r in reference['links'] if (q and r['qid']==q) or (ili and r['ili']==ili)];s['oewn_cili_links']=links
    if q:
        def v6():
            with Collection(safe(p['alpha7'])) as c:
                if c.source['sha1']!=reference['source_sha1']:raise ValueError('Different Wikidata generation')
                return c.lookup(q,lang,allow_mul=allow_mul)
        s['v6']=capture(v6);s['compact']=capture(compact,p['compact'],q)
        if q.startswith('Q'):s['wikipedia']=capture(wikipedia,p,q)
    if term:
        s['v57']=capture(lambda:v57.lookup(collection_dir=safe(p['v57']),language=lang,term=term,limit=limit))
        s['v58']=capture(lambda:v58.lookup(encyk_root=safe(p['encyk']),collection_dir=safe(p['v57']),language=lang,term=term,max_lexemes=min(limit,30),max_evidence=10))
    if ili or links:
        def cygnet():
            cache_path=safe(p['cache'])
            if any(cache_path.is_relative_to(safe(p[k])) for k in ('encyk','alpha7','v57','refs','gf','compiler')):raise ValueError('Cache must be outside source trees')
            cache=b.prepare(safe(p['cygnet']),cache_path)
            with b.Cygnet(cache/'cygnet.db',cache/'provenance.db') as c:
                return [c.lookup(i,[lang],limit=limit) for i in sorted({r['ili'] for r in links}|({ili} if ili else set()))]
        s['cygnet']=capture(cygnet)
    return out

def redirect_candidates(raw,output,collection):
    extract_api_redirects(source=raw,output=output,snapshot='manual-wikidata-action-api-r1')
    events=[json.loads(line) for line in output.read_text(encoding='utf-8').splitlines() if line.strip()]
    edges={r['source_id']:r['targets'][0] for r in events}; result=[]
    for r in events:
        seen={r['source_id']}; target=r['targets'][0]
        while target in edges:
            if target in seen:raise ValueError('Redirect cycle')
            seen.add(target);target=edges[target]
        if target in seen:raise ValueError('Redirect cycle')
        result.append({**r,'terminal_target':target,'target_state':collection.identity(target)[1],'status':'REVIEW_REQUIRED','publication_authorized':False})
    return result

def article_excerpt(p, page, direct_signature, max_chars=3500):
    """Bounded XML excerpt; reject mismatched revision or source signature."""
    import xml.etree.ElementTree as ET
    if not 1<=max_chars<=10000:raise ValueError('Excerpt bound')
    offsets=page.get('offset_records',[])
    if len(offsets)!=1 or page.get('redirect') or page.get('ns')!=0:raise ValueError('No unique nonredirect article')
    r=offsets[0]; path=safe(p['wiki_xml']).resolve(strict=True); st=path.stat()
    if r['is_redirect'] or r['namespace']!=0 or str(r['revision_id'])!=str(page['latest_revision']):raise ValueError('Revision or redirect mismatch')
    h=hashlib.sha256()
    with path.open('rb') as f:
        h.update(f.read(1024*1024));f.seek(max(0,st.st_size-1024*1024));h.update(f.read(1024*1024))
        actual={'path':str(path),'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'head_tail_sha256':h.hexdigest(),'hash_scope':'FIRST_AND_LAST_MIB_ONLY'}
        if actual!=direct_signature:raise ValueError('XML source signature mismatch')
        start,length=r['byte_offset'],r['byte_length']
        if not 0<=start<st.st_size or not 0<length<=8*1024*1024 or start+length>st.st_size:raise ValueError('Article outside bounds')
        f.seek(start);raw=f.read(length)
    if len(raw)!=length or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise ValueError('Invalid XML fragment')
    node=ET.fromstring(raw)
    # Strip namespaces for exact structural checks.
    for el in node.iter():el.tag=el.tag.rsplit('}',1)[-1]
    if node.tag!='page' or node.findtext('id')!=str(page['page_id']) or node.findtext('revision/id')!=str(page['latest_revision']) or node.findtext('ns')!='0' or node.find('redirect') is not None:raise ValueError('XML page/revision mismatch')
    text=node.findtext('revision/text')
    if text is None:raise ValueError('No article text')
    return {'page_id':page['page_id'],'revision_id':page['latest_revision'],'title':node.findtext('title'),'wikitext_excerpt':text[:max_chars],'truncated':len(text)>max_chars,'context_only':True,'publication_authorized':False}

def prepare_generation(p,ref):
    out={'profile':PROFILE,'publication_authorized':False,'approved_matches':0,'source_sha1':ref['source_sha1'],'oewn_commit':ref['oewn_commit'],'inventory':inventory(p),'reference_links':len(ref['links'])}
    print('RELECTURE OEWN : exceptions du commit qualifie',flush=True)
    out['exceptions']=capture(exceptions,p['english-wordnet'],ref)
    missing=[r for r in ref['links'] if r['wikidata_identity_state']!='FOUND']
    with Collection(safe(p['alpha7'])) as c:
        if c.source['sha1']!=ref['source_sha1']:raise ValueError('Different V6 source generation')
        out['four_historical_qids']=[{'qid':r['qid'],'ili':r['ili'],'v6_state':c.identity(r['qid'])[1],'compact':capture(compact,p['compact'],r['qid'])} for r in missing]
        extra=out['exceptions'].get('result',{}).get('additional_explicit_candidates',[])
        for r in extra:r['wikidata_identity_state']=c.identity(r['qid'])[1]
    print('CONSULTATION TEMOIN : Q89 / pomme / fr',flush=True)
    out['public_smoke_query']=query(p,ref,q='Q89',term='pomme',lang='fr',limit=5)
    print('CONSULTATION TEMOIN CYGNET : i42257 / fi',flush=True)
    out['cygnet_smoke_query']=query(p,ref,ili='i42257',lang='fi',limit=5)
    out['status']='CANDIDATE_GENERATION' if out['exceptions']['status']=='OBSERVED' else 'PARTIAL_CANDIDATE_GENERATION'
    return out
