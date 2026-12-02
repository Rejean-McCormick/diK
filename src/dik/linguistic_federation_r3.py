"""Read-only linguistic extensions to R2; native identifiers and evidence only."""
from collections import Counter, defaultdict
from contextlib import closing
import hashlib, json, re, tomllib, unicodedata
from pathlib import Path
from . import local_federation_r1 as r, wikidata_lexemes as lsf
from .cygnet_bridge import cili_tables, ILI, SYNSET

PROFILE = 'dik.linguistic-federation/r3-observations'
LANG = {'fr':'Fre','en':'Eng','es':'Spa','it':'Ita','fi':'Fin','de':'Ger','nl':'Dut','sv':'Swe','da':'Dan','et':'Est','af':'Afr','pt':'Por'}
FLAGS = {'publication_authorized':False,'semantic_equivalence_approved':False,'rights_status':'NOT_REVIEWED'}

def hash_bytes(raw): return hashlib.sha256(raw).hexdigest()
def raw_file(root, rel, maximum=64*1024*1024):
    root=r.safe(root).resolve(strict=True); p=r.safe(root/rel).resolve(strict=True)
    if not p.is_relative_to(root) or not p.is_file() or p.stat().st_size>maximum: raise ValueError('File outside scope or too large: '+str(rel))
    return p.read_bytes()

def reverse(m):
    out=defaultdict(set)
    for ili,offsets in m.items():
        for offset in offsets: out[offset].add(ili)
    return out

def classify(g, maps):
    # OEWN synset IDs are NOT automatically PWN3.1 offsets.
    rev=reverse(maps['31']); groups=defaultdict(set); qgroups=defaultdict(set)
    for x in g['links']:groups[x['ili']].add(x['qid']);qgroups[x['qid']].add(x['ili'])
    missing=[]
    for row in g['unresolved_ili']:
        hypotheses=sorted(rev.get(row['oewn_synset'],[]))
        missing.append({'original':row,'pwn31_offset_hypotheses':hypotheses,'status':'OFFSET_HYPOTHESIS_ONLY' if hypotheses else 'NO_EXPLICIT_ILI_PROOF',**FLAGS})
    return {'multiple_qids':[{'ili':i,'qids':sorted(q),'status':'REVIEW_REQUIRED',**FLAGS} for i,q in sorted(groups.items()) if len(q)>1], 'multiple_ilis':[{'qid':q,'ilis':sorted(i),'status':'REVIEW_REQUIRED',**FLAGS} for q,i in sorted(qgroups.items()) if len(i)>1], 'missing_ili':missing,'recovered_ili':0}

def harvester(path,term,lang,limit=30):
    if not term or len(term)>200 or not 1<=limit<=100:raise ValueError('Term/limit invalid')
    key=unicodedata.normalize('NFKC',term).strip().casefold()[:300]
    sql='''SELECT e.*,s.kind,s.edition,s.relative_path,s.status AS source_status,s.source_sha256_verified,s.size_bytes,s.mtime_ns FROM entries e JOIN source_files s ON s.id=e.source_id WHERE e.language_code=? AND e.lemma_key=? AND s.kind=? LIMIT ?'''
    out={}
    with closing(r.b.ro(r.safe(path))) as db:
        for kind in ('wikidata','unimorph','kaikki'):
            rows=r.indexed(db,sql,(lang,key,kind,limit+1))
            out[kind]={'rows':rows[:limit],'truncated':len(rows)>limit,'scope':'INDEXED_LEMMA_ONLY','source_complete':all(x['source_status']=='complete' for x in rows) if rows else None}
    return {'term':term,'lang':lang,'sources':out,'lexeme_index_scope':'Harvester retains L ID and counts, not S/F records',**FLAGS}

def omw(root, ilis, lang, maps, limit=30):
    if not 1<=limit<=100:raise ValueError('Limit invalid')
    manifest=json.loads(raw_file(root,'_DIK_EXPORT_MANIFEST.json')); files={x['exported']:x for x in manifest['files']}
    def verified(rel):
        raw=raw_file(root,rel); rec=files[rel]
        if len(raw)!=rec['bytes'] or hash_bytes(raw)!=rec['sha256']:raise ValueError('OMW export hash differs: '+rel)
        return raw
    catalog=tomllib.loads(verified('index.toml').decode('utf-8')); offsets=defaultdict(set)
    for ili in ilis:
        for off in maps['30'].get(ili,[]): offsets[off].add(ili)
    packages=[]
    for name,meta in sorted(catalog['packages'].items()):
        if meta.get('language')!=lang:continue
        rel=meta.get('source'); deps=meta.get('requires',catalog.get('package-defaults',{}).get('requires'))
        if not isinstance(rel,str) or deps!={'id':'omw-en','version':'2.0'}:
            packages.append({'package':name,'state':'UNSUPPORTED_REFERENCE_VERSION'});continue
        if rel not in files:packages.append({'package':name,'state':'SOURCE_NOT_IN_EXPORT'});continue
        raw=verified(rel); rows=[]; count=0
        for n,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
            if line.startswith('#') or not line.strip():continue
            fields=line.split('\t')
            if len(fields)<3 or fields[0] not in offsets:continue
            count+=1
            if len(rows)<limit:rows.append({'pwn30':fields[0],'ili_candidates':sorted(offsets[fields[0]]),'field':fields[1],'values':fields[2:],'line':n,**FLAGS})
        packages.append({'package':name,'state':'OBSERVED','source':rel,'sha256':hash_bytes(raw),'license_declaration':meta.get('license'),'citation':meta.get('citation'),'match_count':count,'rows':rows,'truncated':count>len(rows)})
    return {'language':lang,'omw_export_commit':manifest['commit'],'packages':packages,'scope':'PWN30_VERSIONED_OMW_PACKAGES_ONLY',**FLAGS}

GF_FUN=re.compile(r'^\s*fun\s+([\w\u0080-\uffff\']+)\s*:\s*(.*?)\s*;\s*--\s*([0-9]{8}-[nvasr])(?:\s|$)')
GF_LIN=re.compile(r'^\s*lin\s+([\w\u0080-\uffff\']+)\s*=')
def gf(root,ilis,lang,maps,limit=30):
    if not 1<=limit<=100:raise ValueError('Limit invalid')
    readme=raw_file(root,'README.md')
    if b'WordNet 3.1 synset offset' not in readme:raise ValueError('GF WordNet offset version unconfirmed')
    offsets=defaultdict(set)
    for i in ilis:
        for off in maps['31'].get(i,[]):offsets[off].add(i)
    abstract=raw_file(root,'WordNet.gf'); matches=[]; count=0
    for n,line in enumerate(abstract.decode('utf-8-sig').splitlines(),1):
        m=GF_FUN.match(line)
        if m and m[3] in offsets:
            count+=1
            if len(matches)<limit:matches.append({'function':m[1],'gf_category':m[2],'pwn31':m[3],'ili_candidates':sorted(offsets[m[3]]),'line':n,'declaration':line,**FLAGS})
    suffix=LANG.get(lang); concrete=None
    if suffix:
        rel='WordNet'+suffix+'.gf'
        try:
            raw=raw_file(root,rel); selected={x['function'] for x in matches}; lines=[]
            for n,line in enumerate(raw.decode('utf-8-sig').splitlines(),1):
                m=GF_LIN.match(line)
                if m and m[1] in selected:lines.append({'function':m[1],'line':n,'first_line_only':line,'complete_linearization':False,'unchecked_marker':'--unchecked' in line})
            concrete={'file':rel,'sha256':hash_bytes(raw),'lines':lines,'state':'SOURCE_DECLARATIONS_ONLY'}
        except FileNotFoundError:concrete={'file':rel,'state':'ABSENT'}
    return {'abstract_sha256':hash_bytes(abstract),'version_evidence_sha256':hash_bytes(readme),'abstract_matches':matches,'match_count':count,'truncated':count>len(matches),'concrete':concrete,'language':lang,'scope':'GF_SOURCE_NOT_EXECUTED',**FLAGS}

LS_ID=re.compile(r'L[1-9][0-9]*(?:-[SF][1-9][0-9]*)?\Z')
def lexemes(path,ids):
    # Explicit targeted pass over the *lexeme* dump, never over Q/P.
    ids=set(ids)
    if not ids or len(ids)>12 or any(not LS_ID.fullmatch(i) for i in ids):raise ValueError('1..12 L/S/F identifiers required')
    parents={i.split('-')[0] for i in ids}; seen=set(); rows=[]; requested_found=set(); counts={k:Counter() for k in ('lemmas','forms','glosses')}; path=r.safe(path); before=path.stat(); n=0; ended=False; retained=0
    for line in lsf._stream_source(path,max_line_bytes=16*1024*1024):
        if not line or line=='[':continue
        if line==']':ended=True;break
        # Parse each entity, not substring matching.
        item=json.loads(line.rstrip(',')); n+=1
        if item.get('id') not in parents:continue
        retained+=len(line.encode('utf-8'))
        if retained>32*1024*1024:raise ValueError('Targeted records exceed 32 MiB')
        lid=item['id']
        if lid in seen:raise ValueError('Duplicate requested lexeme')
        seen.add(lid); projected=lsf._project(item,None,counts)
        found={lid}|{x['id'] for x in projected['forms']+projected['senses']}; requested_found.update(ids&found)
        rows.append({'projection':projected,'native_record':item,'entity_ordinal':n,**FLAGS})
        if seen==parents:break
    source_sha256=r.b.digest(path)
    after=path.stat()
    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise ValueError('Source changed while reading')
    return {'records':rows,'requested':sorted(ids),'found':sorted(requested_found),'not_observed':sorted(ids-requested_found),'entities_read':n,'array_end_observed':ended,'source':str(path),'bytes':after.st_size,'mtime_ns':after.st_mtime_ns,'source_sha256':source_sha256,'source_hash_scope':'COMPRESSED_FILE_LOCAL_SHA256_NOT_UPSTREAM_AUTHENTICATION',**FLAGS}

def review_context(path, classification):
    """Prepare human review of competing candidates, never choose by word similarity."""
    with closing(r.b.ro(r.safe(path))) as db:
        meta=dict(db.execute('SELECT key,value FROM meta'))
        if meta.get('schema_version')!='encyklopedia-wikidata-compact-index/v1' or meta.get('complete')!='1' or Path(meta.get('dump_file','')).name!='wikidata-20260922-all.json.bz2':raise ValueError('Compact index mismatch')
        ids=sorted({q for x in classification['multiple_qids'] for q in x['qids']}|{x['qid'] for x in classification['multiple_ilis']}); result={}
        sql='SELECT wid,label_fr,label_en,description_fr,description_en FROM entity WHERE wid=?'
        for q in ids:
            rows=r.indexed(db,sql,(q,)); result[q]={'rows':rows,'status':'OBSERVED' if rows else 'NOT_FOUND'}
            if rows:
                for p in (31,279):
                    edges=r.indexed(db,'SELECT target_id,statement_count,best_rank FROM entity_edge WHERE subject_id=? AND property_id=? AND target_id>? ORDER BY target_id LIMIT 21',(int(q[1:]),p,0))
                    result[q]['P'+str(p)]={'rows':edges[:20],'truncated':len(edges)>20}
    return {'qids':result,'scope':'COMPACT_CONTEXT_NOT_ORIGINAL_STATEMENTS',**FLAGS}

def oewn_context(repo,g,classification):
    """Read exactly the committed blobs used by R2; contextualize all unresolved cases."""
    import yaml
    commit=g['oewn_commit']
    if not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('Invalid OEWN commit')
    targets=defaultdict(dict); multi={x['ili'] for x in classification['multiple_qids']}
    for link in g['links']:
        if link['ili'] in multi:
            for proof in link['evidence']:
                row=proof['original'];targets[row['path']][row['oewn_synset']]=row['blob_sha256']
    for x in classification['missing_ili']:
        row=x['original'];targets[row['path']][row['oewn_synset']]=row['blob_sha256']
    result=[]
    for rel,items in sorted(targets.items()):
        if not re.fullmatch(r'src/yaml/[A-Za-z0-9_.-]+\.yaml',rel):raise ValueError('Unexpected OEWN path')
        raw=r.b.git(r.safe(repo),'show',commit+':'+rel);sha=hash_bytes(raw)
        if set(items.values())!={sha}:raise ValueError('OEWN source SHA mismatch: '+rel)
        data=yaml.safe_load(raw)
        for syn in sorted(items):
            doc=data[syn]
            result.append({'oewn_synset':syn,'source':rel,'sha256':sha,'ili_raw':doc.get('ili'),'wikidata_raw':doc.get('wikidata'),'definition':doc.get('definition'),'members':doc.get('members'),'status':'SOURCE_CONTEXT_ONLY',**FLAGS})
    return {'commit':commit,'records':result,**FLAGS}
