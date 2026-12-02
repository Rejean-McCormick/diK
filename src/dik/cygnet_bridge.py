"""Read-only Cygnet / OEWN candidate federation, not a canonical crosswalk.

No network, no mutation of external databases, no automatic admission.
"""
from __future__ import annotations
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
import os
from collections import Counter, defaultdict
from contextlib import ExitStack, closing

RELEASE = '2026.05.12'
ARCHIVES = {
    'cygnet': ('65e93f3620d7cc5444350d9e204259e961096138767d9ea73403ade38964cc48',401182720),
    'provenance': ('f880cc1c7c01f7046d363a4c58b82dc56cdd7f8adea8d93150d45e22d2d089c8',324583424),
}
LANGUAGES14 = 'fr en es it fi de nl sv da no nn et af pt'.split()
ILI = re.compile(r'i[1-9][0-9]*\Z')
QID = re.compile(r'Q[1-9][0-9]{0,17}\Z')
SYNSET = re.compile(r'[0-9]{8}-[nvasr]\Z')
PROFILE = 'dik.cygnet-bridge/0.1-candidate'

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(4*1024*1024),b''):
            h.update(block)
    return h.hexdigest()

def ro(path):
    path=Path(path).resolve(strict=True)
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA query_only=ON')
    return db

def write_json(path,data):
    path=Path(path)
    with path.open('x',encoding='utf-8') as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
        f.write('\n')

def prepare(source,cache,*,archives=ARCHIVES):
    """Verify compressed inputs, make immutable-by-convention cache generation.
    A cached database is reused only with the receipt and its verified hash.
    Never writes inside the source directory.
    """
    source=Path(source).resolve(); cache=Path(cache).resolve()
    if cache==source or cache.is_relative_to(source):
        raise ValueError('Cache must be outside source')
    cache.mkdir(parents=True,exist_ok=True)
    generation=cache/RELEASE
    for name,(expected,size) in archives.items():
        if digest(source/(name+'.db.gz'))!=expected:
            raise ValueError('Archive SHA256 mismatch: '+name)
    if generation.exists():
        receipt=json.loads((generation/'receipt.json').read_text(encoding='utf-8'))
        for name,(expected,size) in archives.items():
            p=generation/(name+'.db')
            r=receipt['files'][name]
            if r['archive_sha256']!=expected or p.stat().st_size!=size or digest(p)!=r['sqlite_sha256']:
                raise ValueError('Cache invalid; preserve it and choose another cache: '+name)
        return generation
    import shutil
    stage=Path(tempfile.mkdtemp(prefix='.cygnet-',dir=cache))
    try:
        receipt={'release':RELEASE,'files':{}}
        for name,(expected,size) in archives.items():
            print('CACHE',name,flush=True)
            h=hashlib.sha256(); total=0
            # Hash exact bytes read by gzip, independently of first verification.
            with gzip.open(source/(name+'.db.gz'),'rb') as i,(stage/(name+'.db')).open('xb') as o:
                for block in iter(lambda:i.read(4*1024*1024),b''):
                    total+=len(block)
                    if total>size: raise ValueError('Unexpected decompressed size')
                    h.update(block); o.write(block)
                o.flush(); os.fsync(o.fileno())
            if total!=size or digest(source/(name+'.db.gz'))!=expected:
                raise ValueError('Archive changed or size mismatch: '+name)
            with closing(ro(stage/(name+'.db'))) as db:
                if [r[0] for r in db.execute('PRAGMA quick_check')]!=['ok']:
                    raise ValueError('SQLite quick_check failed: '+name)
            receipt['files'][name]={'archive_sha256':expected,'sqlite_sha256':h.hexdigest(),'bytes':total}
        write_json(stage/'receipt.json',receipt)
        stage.rename(generation)
        return generation
    except BaseException:
        shutil.rmtree(stage,ignore_errors=True)
        raise

def git(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args],creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))

def oewn_links(repo):
    """Read exact Git commit blobs, not uncommitted files nor upstream scripts."""
    try:
        import yaml
    except ImportError as exc:
        raise RuntimeError('PyYAML required for OEWN YAML (install explicitly)') from exc
    class UniqueLoader(getattr(yaml,'CSafeLoader',yaml.SafeLoader)):
        pass
    def mapping(loader,node):
        loader.flatten_mapping(node)
        result={}
        for k,v in node.value:
            key=loader.construct_object(k)
            if key in result: raise ValueError('Duplicate YAML key: '+str(key))
            result[key]=loader.construct_object(v)
        return result
    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,mapping)
    repo=Path(repo).resolve(strict=True)
    commit=git(repo,'rev-parse','HEAD').decode().strip()
    files=[p.decode('utf-8') for p in git(repo,'ls-tree','-r','--name-only','-z',commit,'src/yaml').split(b'\0') if p]
    files=[p for p in files if p.endswith('.yaml') and 'entries' not in p and 'frames' not in p]
    if not files: raise ValueError('No OEWN synset YAML in src/yaml at HEAD')
    rows=[]; issues=Counter(); seen=set(); hashes={}
    for p in sorted(files):
        raw=git(repo,'show',commit+':'+p); hashes[p]=hashlib.sha256(raw).hexdigest()
        data=yaml.load(raw,Loader=UniqueLoader)
        if not isinstance(data,dict): raise ValueError('Unexpected YAML: '+p)
        for syn,props in data.items():
            if not isinstance(syn,str) or not SYNSET.fullmatch(syn) or not isinstance(props,dict):
                raise ValueError('Unexpected synset: '+str(syn))
            if syn in seen: raise ValueError('Duplicate synset '+syn)
            seen.add(syn)
            if 'wikidata' not in props: continue
            q=props['wikidata']; ili=props.get('ili')
            # Upstream format is a scalar; reject unknown formats, retain issue counts.
            if not isinstance(q,str) or not QID.fullmatch(q):
                issues['INVALID_OR_UNSUPPORTED_WIKIDATA_FIELD']+=1; continue
            if not isinstance(ili,str) or not ILI.fullmatch(ili):
                issues['NO_VALID_ILI']+=1; continue
            rows.append({'qid':q,'ili':ili,'oewn_synset':syn,'path':p,'blob_sha256':hashes[p]})
    if not seen or not rows: raise ValueError('No usable explicit OEWN ILI/Wikidata pairs')
    # Keep all competing mappings; no automatic acceptance.
    return {'commit':commit,'files':hashes,'synsets_scanned':len(seen),'issues':dict(issues),'links':rows}

class Cygnet:
    def __init__(self,main,provenance):
        self.stack=ExitStack()
        try:
            self.db=self.stack.enter_context(closing(ro(main)))
            self.prov=self.stack.enter_context(closing(ro(provenance)))
            self.concepts=defaultdict(list)
            for r in self.db.execute('SELECT rowid,ili FROM synsets WHERE ili IS NOT NULL'):
                self.concepts[r['ili']].append(r['rowid'])
            self.resources=defaultdict(list)
            for r in self.db.execute('SELECT rowid,code,version,label,url,licence,citation FROM resources'):
                self.resources[(r['code'],r['version'])].append(dict(r))
            self.tables={r['name']:r['rowid'] for r in self.prov.execute('SELECT rowid,name FROM prov_tables')}
            for t in ('entries','senses','synsets'):
                if t not in self.tables: raise ValueError('Missing provenance table mapping: '+t)
        except BaseException:
            self.stack.close(); raise
    def __enter__(self): return self
    def __exit__(self,*_): self.stack.close()
    def evidence(self,table,item):
        rows=self.prov.execute('''SELECT p.rowid,pr.code,p.version,p.original_id
            FROM provenance p JOIN prov_resources pr ON pr.rowid=p.resource_rowid
            WHERE p.table_rowid=? AND p.item_rowid=? ORDER BY p.rowid''',(self.tables[table],item))
        return [{**dict(r),'resource_matches':self.resources.get((r['code'],r['version']),[])} for r in rows]
    def lookup(self,ili,languages,limit=2000):
        if not ILI.fullmatch(ili): raise ValueError('Explicit ILI required')
        langs=list(dict.fromkeys(languages))
        if not langs or len(langs)>637 or not 1<=limit<=10000: raise ValueError('Invalid query bounds')
        concepts=self.concepts.get(ili,[])
        result={'profile':PROFILE,'release':RELEASE,'ili':ili,'status':'CANDIDATE_ONLY',
                'publication_authorized':False,'rights_status':'NOT_REVIEWED',
                'concept_rowids':concepts,'observations':[],'truncated':False}
        if not concepts: return result
        marks=lambda seq:','.join('?' for _ in seq)
        # Exact original language only; no hidden no/nb, no English fallback.
        sql=f'''SELECT s.rowid sense_rowid,e.rowid entry_rowid,f.rowid form_rowid,
          s.synset_rowid,l.code language,e.pos,f.form,f.rank
          FROM senses s JOIN entries e ON e.rowid=s.entry_rowid
          JOIN forms f ON f.entry_rowid=e.rowid JOIN languages l ON l.rowid=e.language_rowid
          WHERE s.synset_rowid IN ({marks(concepts)}) AND l.code IN ({marks(langs)})
          ORDER BY l.code,s.rowid,f.rank,f.rowid LIMIT ?'''
        found=self.db.execute(sql,(*concepts,*langs,limit+1)).fetchall()
        result['truncated']=len(found)>limit
        memo={}
        for r in found[:limit]:
            d=dict(r)
            for table,col in [('synsets','synset_rowid'),('entries','entry_rowid'),('senses','sense_rowid')]:
                key=(table,r[col])
                if key not in memo: memo[key]=self.evidence(*key)
                d[table+'_evidence']=memo[key]
            d['form_provenance']='NOT_INDEPENDENTLY_ATTRIBUTED'
            result['observations'].append(d)
        return result
    def coverage(self,links):
        concepts={i for r in links for i in self.concepts.get(r['ili'],[])}
        result=Counter(); covered=defaultdict(set)
        # Scan senses once, without copying the database or text values.
        for r in self.db.execute('''SELECT s.synset_rowid,l.code FROM senses s JOIN entries e
            ON e.rowid=s.entry_rowid JOIN languages l ON l.rowid=e.language_rowid'''):
            if r[0] in concepts:
                result[r[1]]+=1; covered[r[1]].add(r[0])
        return {k:{'senses':v,'concepts':len(covered[k])} for k,v in sorted(result.items())}

def qualify(bridge,collection,cygnet):
    """Resolve only explicit QIDs via existing V6 registry, then count candidates."""
    rows=bridge['links']; q_to_ili=defaultdict(set); ili_to_q=defaultdict(set)
    for r in rows:
        q_to_ili[r['qid']].add(r['ili']); ili_to_q[r['ili']].add(r['qid'])
    states={q:collection.identity(q)[1] for q in sorted(q_to_ili)}
    qualified=[]; counts=Counter()
    for r in rows:
        q,ili=r['qid'],r['ili']; present=cygnet.concepts.get(ili,[])
        issues=[]
        if states[q]!='FOUND': issues.append(states[q])
        if len(present)!=1: issues.append('CYGNET_ILI_ABSENT' if not present else 'CYGNET_ILI_AMBIGUOUS')
        if len(q_to_ili[q])!=1 or len(ili_to_q[ili])!=1: issues.append('MULTIPLE_EXPLICIT_LINKS')
        status='REVIEW_REQUIRED' if not issues else 'BLOCKED_FOR_REVIEW'
        counts[status]+=1
        qualified.append({**r,'cygnet_rowids':present,'wikidata_identity_state':states[q],
                          'status':status,'issues':issues,'publication_authorized':False})
    usable=[r for r in qualified if r['status']=='REVIEW_REQUIRED']
    return {'profile':PROFILE,'oewn_commit':bridge['commit'],'source_sha1':collection.source['sha1'],
            'source_files':bridge['files'],'synsets_scanned':bridge['synsets_scanned'],'parse_issues':bridge['issues'],
            'counts':dict(counts),'unique_qids':len(q_to_ili),'unique_ilis':len(ili_to_q),
            'coverage_by_original_language':cygnet.coverage(usable),'links':qualified,
            'approved_matches':0,'publication_authorized':False}

def cili_tables(repo):
    """Versioned PWN offset evidence, never a substitute for an explicit ILI."""
    commit=git(repo,'rev-parse','HEAD').decode().strip()
    maps={}; hashes={}
    for ver in ('30','31'):
        name='ili-map-pwn'+ver+'.tab'
        raw=git(repo,'show',commit+':'+name); hashes[name]=hashlib.sha256(raw).hexdigest()
        rows=defaultdict(set)
        for line in raw.decode('utf-8').splitlines():
            if not line.strip(): continue
            ili,offset=line.split('\t')
            if not ILI.fullmatch(ili) or not SYNSET.fullmatch(offset): raise ValueError('Unexpected CILI mapping: '+line)
            rows[ili].add(offset)
        maps[ver]=rows
    return commit,hashes,maps

def enrich_cili(report,repo):
    commit,hashes,maps=cili_tables(repo)
    report['cili_source']={'commit':commit,'sha256':hashes,'note':'PWN version-specific offsets; not CILI lifecycle status'}
    for row in report['links']:
        row['pwn_offsets']={ver:sorted(mapping.get(row['ili'],[])) for ver,mapping in maps.items()}
    return report

def lexical_gap_survey(report,collection,cygnet,languages=LANGUAGES14):
    usable=[r for r in report['links'] if r['status']=='REVIEW_REQUIRED']
    by_concept={r['cygnet_rowids'][0]:r['qid'] for r in usable}
    langs=set(languages)|{'nb'}
    candidates=defaultdict(set)
    # Presence of at least one actual form, rather than a sense without forms.
    for r in cygnet.db.execute('''SELECT DISTINCT s.synset_rowid,l.code FROM senses s
        JOIN entries e ON e.rowid=s.entry_rowid JOIN languages l ON l.rowid=e.language_rowid
        WHERE EXISTS(SELECT 1 FROM forms f WHERE f.entry_rowid=e.rowid AND length(trim(f.form))>0)'''):
        if r[0] in by_concept and r[1] in langs:
            candidates[r[1]].add(by_concept[r[0]])
    result={}
    for code in dict.fromkeys([*languages,'nb']):
        print('COUVERTURE',code,flush=True)
        counts=Counter(); examples=[]
        for q in sorted(candidates[code]):
            obs=collection.observation(int(q[1:]),code)
            state=obs['state']; counts[state]+=1
            if state=='NO_PREFERRED_LABEL' and len(examples)<20: examples.append(q)
        result[code]={'qid_candidates_with_forms':len(candidates[code]),'v6_direct_states':dict(counts),
                      'sample_qids_without_direct_label':examples,
                      'note':'Presence only; no semantic or licensing approval; original codes, no fallback'}
    report['direct_label_gap_survey']=result
    return report
