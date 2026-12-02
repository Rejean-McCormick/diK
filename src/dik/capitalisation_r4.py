"""Immutable derived linguistic evidence index. No source or production mutation."""
from __future__ import annotations
from collections import Counter, defaultdict
from contextlib import closing
import hashlib, json, os, re, shutil, sqlite3, tempfile, unicodedata, zlib
from pathlib import Path
from . import wikidata_lexemes as lsf, local_federation_r1 as r, canonical_alignment_r2 as a
from .cygnet_bridge import prepare, RELEASE
from .wikidata_v6 import Collection

PROFILE='dik.linguistic-capitalisation/r4-candidate'
LEXEME_SHA='0048475cefca73d0bdc3bb030cba5ddc0ddb4ca6075b53bb06da3985ac3c3f2f'
R3_JSON_SHA='fe9b060b575cc03e20302a26bd20e4901ec51e5b5f71e603be26b4ca9c31dd38'
R2_SHA='90f7a3653fdbc78f5890c68e50a984e477ecb15608a6e50ac5443d5c2297194e'
FLAGS={'publication_authorized':False,'semantic_equivalence_approved':False,'canonical_mutation':False,'rights_status':'NOT_REVIEWED'}
SCHEMA='''
CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE lexeme(id TEXT PRIMARY KEY,language_item TEXT,category_item TEXT,ordinal INTEGER NOT NULL,raw_sha256 TEXT NOT NULL,raw_zlib BLOB NOT NULL,projection_state TEXT NOT NULL);
CREATE TABLE child(id TEXT PRIMARY KEY,lid TEXT NOT NULL,kind TEXT NOT NULL,features TEXT NOT NULL);
CREATE TABLE lexical_text(owner TEXT NOT NULL,lid TEXT NOT NULL,kind TEXT NOT NULL,locale TEXT NOT NULL,value TEXT NOT NULL,search_key TEXT NOT NULL,PRIMARY KEY(owner,kind,locale));
CREATE TABLE sense_link(sid TEXT NOT NULL,lid TEXT NOT NULL,ordinal INTEGER NOT NULL,original_qid TEXT,canonical_qid TEXT,rank TEXT,state TEXT NOT NULL,statement TEXT NOT NULL,PRIMARY KEY(sid,ordinal));
CREATE TABLE target(qid TEXT PRIMARY KEY,state TEXT NOT NULL);
CREATE TABLE projection_issue(lid TEXT PRIMARY KEY,error TEXT NOT NULL);
CREATE TABLE cili_link(ili TEXT NOT NULL,qid TEXT NOT NULL,status TEXT NOT NULL,evidence TEXT NOT NULL,PRIMARY KEY(ili,qid));
CREATE TABLE review_queue(kind TEXT NOT NULL,identity TEXT NOT NULL,evidence TEXT NOT NULL,PRIMARY KEY(kind,identity));
CREATE TABLE review_qid(qid TEXT PRIMARY KEY,taxon_context INTEGER NOT NULL,context TEXT NOT NULL);
CREATE TABLE review_synset(synset TEXT PRIMARY KEY,context TEXT NOT NULL);
CREATE TABLE cygnet_form(ili TEXT NOT NULL,synset INTEGER NOT NULL,sense INTEGER NOT NULL,entry INTEGER NOT NULL,form_id INTEGER NOT NULL,locale TEXT NOT NULL,pos TEXT,form TEXT NOT NULL,rank INTEGER,PRIMARY KEY(ili,sense,form_id));
CREATE TABLE candidate_gap(qid TEXT NOT NULL,locale TEXT NOT NULL,lexeme_lemmas INTEGER NOT NULL,cygnet_forms INTEGER NOT NULL,base_state TEXT NOT NULL,PRIMARY KEY(qid,locale));
'''
INDEXES='''
CREATE INDEX child_lid ON child(lid);
CREATE INDEX text_search ON lexical_text(locale,search_key,kind);
CREATE INDEX text_lid ON lexical_text(lid,kind,locale);
CREATE INDEX sense_q ON sense_link(canonical_qid,state);
CREATE INDEX sense_lid ON sense_link(lid);
CREATE INDEX cili_q ON cili_link(qid);
CREATE INDEX cygnet_ili_lang ON cygnet_form(ili,locale);
CREATE INDEX gap_lang ON candidate_gap(locale,base_state);
'''
def js(o):return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def key(s):return unicodedata.normalize('NFKC',s).strip().casefold()
def write_json(path,obj):r.b.write_json(path,obj)
def native_records(path):
    """Stream the verified native array; never scan the Q/P dump."""
    mode='start'; previous_comma=None
    for line in lsf._stream_source(path,max_line_bytes=64*1024*1024):
        if not line:continue
        if mode=='start':
            if line!='[':raise ValueError('Native lexeme JSON array required')
            mode='array';continue
        if mode=='closed':raise ValueError('Data after array end')
        if line==']':
            if previous_comma is True:raise ValueError('Trailing comma in lexeme array')
            mode='closed';continue
        if previous_comma is False:raise ValueError('Missing comma between entities')
        previous_comma=line.endswith(','); raw=line[:-1].rstrip() if previous_comma else line
        item=json.loads(raw)
        if not isinstance(item,dict) or not lsf.LID.fullmatch(str(item.get('id',''))) or item.get('type','lexeme')!='lexeme':raise ValueError('Non-lexeme or invalid native identifier')
        yield item,raw.encode('utf-8')
    if mode!='closed':raise ValueError('Incomplete lexeme array')

def target_q(statement):
    """P5137 at sense level only. Reject uncertain or malformed snaks."""
    if not isinstance(statement,dict):return None,'UNSUPPORTED_STATEMENT'
    snak=statement.get('mainsnak');rank=statement.get('rank')
    if not isinstance(snak,dict) or snak.get('property')!='P5137' or snak.get('snaktype')!='value':return None,'NON_VALUE_OR_INVALID_SNAK'
    dv=snak.get('datavalue');v=dv.get('value') if isinstance(dv,dict) and dv.get('type')=='wikibase-entityid' else None
    if not isinstance(v,dict) or v.get('entity-type')!='item' or not r.b.QID.fullmatch(str(v.get('id',''))):return None,'INVALID_TARGET'
    q=v['id'];num=v.get('numeric-id')
    if num is not None and (type(num)!=int or num!=int(q[1:])):return None,'INVALID_TARGET'
    if rank=='deprecated':return q,'DEPRECATED'
    if rank not in ('normal','preferred'):return q,'UNSUPPORTED_RANK'
    return q,'EXPLICIT_CANDIDATE'

def index_lexemes(db,path,collection,corrections,progress=10000):
    counts=Counter();langs=Counter();targets={};projection_counts={k:Counter() for k in ('lemmas','forms','glosses')}
    def lookup(q):
        if q not in targets:
            state=collection.identity(q)[1];targets[q]=state;db.execute('INSERT INTO target VALUES(?,?)',(q,state))
        return targets[q]
    def texts(owner,lid,kind,rows):
        for row in rows:
            locale,value=row['locale'],row['value'];langs[(kind,locale)]+=1;counts[kind+'_texts']+=1
            db.execute('INSERT INTO lexical_text VALUES(?,?,?,?,?,?)',(owner,lid,kind,locale,value,key(value)))
    for n,(item,raw) in enumerate(native_records(path),1):
        lid=item['id'];counts['lexemes']+=1
        try:proj=lsf._project(item,None,projection_counts);state='PROJECTED'
        except (ValueError,TypeError,AttributeError,KeyError) as e:
            proj=None;state='RAW_ONLY_REVIEW';counts['projection_issues']+=1
            db.execute('INSERT INTO projection_issue VALUES(?,?)',(lid,type(e).__name__+': '+str(e)))
        db.execute('INSERT INTO lexeme VALUES(?,?,?,?,?,?,?)',(lid,item.get('language') if isinstance(item.get('language'),str) else None,item.get('lexicalCategory') if isinstance(item.get('lexicalCategory'),str) else None,n,hashlib.sha256(raw).hexdigest(),zlib.compress(raw,3),state))
        if proj is not None:
            texts(lid,lid,'lemma',proj['lemmas'])
            for form in proj['forms']:
                counts['forms']+=1;db.execute('INSERT INTO child VALUES(?,?,?,?)',(form['id'],lid,'form',js(form['grammatical_features'])))
                texts(form['id'],lid,'form',form['representations'])
            for sense in proj['senses']:
                counts['senses']+=1;db.execute('INSERT INTO child VALUES(?,?,?,?)',(sense['id'],lid,'sense','[]'))
                texts(sense['id'],lid,'gloss',sense['glosses'])
            for sense in item.get('senses',[]):
                claims=sense.get('claims',{});statements=claims.get('P5137',[]) if isinstance(claims,dict) else []
                if not isinstance(statements,list):statements=[statements]
                for i,stmt in enumerate(statements):
                    q,state=target_q(stmt);can=None
                    if q and state=='EXPLICIT_CANDIDATE':
                        dest=corrections.get(q,q)
                        if lookup(dest)=='FOUND':can=dest;state='EXPLICIT_CANONICAL_CANDIDATE' if dest==q else 'EXPLICIT_R2_CORRECTED_CANDIDATE'
                        else:state='TARGET_NOT_IN_V6'
                    counts['P5137_statements']+=1;counts['P5137_'+state]+=1
                    rank=stmt.get('rank') if isinstance(stmt,dict) and isinstance(stmt.get('rank'),str) else None
                    db.execute('INSERT INTO sense_link VALUES(?,?,?,?,?,?,?,?)',(sense['id'],lid,i,q,can,rank,state,js(stmt)))
        if n%progress==0:db.commit();print('Lexemes indexes :',n,flush=True)
    if not counts['lexemes']:raise ValueError('Empty lexeme dump')
    db.commit();return {'counts':dict(counts),'locale_counts':{kind:{loc:v for (k,loc),v in sorted(langs.items()) if k==kind} for kind in ('lemma','form','gloss')},'distinct_targets_checked':len(targets),'array_complete':True,'projection_complete':not counts['projection_issues']}

def index_r2(db,g):
    groups=defaultdict(list);n=0
    for link in g['links']:
        if link.get('publication_authorized') is not False or link.get('semantic_equivalence_approved') is not False:raise ValueError('Unexpected approval in R2')
        ili,q=link['ili'],link['qid'];db.execute('INSERT INTO cili_link VALUES(?,?,?,?)',(ili,q,link['status'],js(link)));groups[ili].append(q);n+=len(link['evidence'])
    for ili,qs in groups.items():
        if len(set(qs))>1:db.execute('INSERT INTO review_queue VALUES(?,?,?)',('MULTIPLE_QIDS',ili,js(sorted(set(qs)))))
    for i,row in enumerate(g['unresolved_ili']):db.execute('INSERT INTO review_queue VALUES(?,?,?)',('MISSING_ILI',str(i),js(row)))
    if n!=g['counts']['source_observations']:raise ValueError('R2 evidence count mismatch')
    db.commit();return {'pairs':len(g['links']),'proofs':n,'multiple_qids':sum(len(set(q))>1 for q in groups.values()),'missing_ili':len(g['unresolved_ili'])}

def index_cygnet(db,cache):
    """Store linked observations and native rowids, not duplicate provenance DB."""
    ilis={x[0] for x in db.execute('SELECT DISTINCT ili FROM cili_link')};n=0;languages=Counter();covered=set()
    with closing(r.b.ro(cache/'cygnet.db')) as c:
        concept_ids=[x[0] for x in c.execute('SELECT rowid,ili FROM synsets WHERE ili IS NOT NULL') if x[1] in ilis]
        for start in range(0,len(concept_ids),300):
            ids=concept_ids[start:start+300];marks=','.join('?' for _ in ids)
            sql=f'''SELECT sn.ili,s.synset_rowid,s.rowid,e.rowid,f.rowid,l.code,e.pos,f.form,f.rank FROM senses s INDEXED BY idx_senses_synset JOIN synsets sn ON sn.rowid=s.synset_rowid JOIN entries e ON e.rowid=s.entry_rowid JOIN forms f ON f.entry_rowid=e.rowid JOIN languages l ON l.rowid=e.language_rowid WHERE s.synset_rowid IN ({marks})'''
            for row in c.execute(sql,ids):
                if not isinstance(row[7],str) or not row[7].strip():continue
                db.execute('INSERT INTO cygnet_form VALUES(?,?,?,?,?,?,?,?,?)',tuple(row));covered.add(row[0]);languages[row[5]]+=1;n+=1
                if n%50000==0:db.commit();print('Formes Cygnet candidates :',n,flush=True)
    db.commit();return {'release':RELEASE,'forms':n,'ili_with_forms':len(covered),'by_original_locale':dict(languages),'provenance':'Native rowids in verified Cygnet main/provenance cache; not independently attributed forms'}

def index_review_context(db,report):
    if hashlib.sha256(js(report).encode('utf-8')).hexdigest()!=R3_JSON_SHA or report.get('r2_generation_sha256')!=R2_SHA or report.get('profile')!='dik.linguistic-federation/r3-observations':raise ValueError('R3 context differs from observed report')
    s=report['sources']; qs=s['review_context']['result']['qids']; syn=s['oewn_context']['result']['records'];taxa=0
    for q,row in qs.items():
        tax=any(e['target_id']==16521 for e in row.get('P31',{}).get('rows',[]));taxa+=tax
        db.execute('INSERT INTO review_qid VALUES(?,?,?)',(q,int(tax),js(row)))
    for row in syn:db.execute('INSERT INTO review_synset VALUES(?,?)',(row['oewn_synset'],js(row)))
    db.commit();return {'qids':len(qs),'taxon_context_qids':taxa,'oewn_synsets':len(syn),'normalized_report_sha256':R3_JSON_SHA,'status':'CONTEXT_ONLY_NO_SEMANTIC_DECISION'}

def survey(db,c):
    """Candidate supply vs direct V6 only, not true missing translations."""
    sql='''SELECT qid,locale,SUM(ls),SUM(cy) FROM (
    SELECT DISTINCT s.canonical_qid qid,t.locale,t.owner||':'||t.locale obs,1 ls,0 cy FROM sense_link s JOIN lexical_text t ON t.lid=s.lid AND t.kind='lemma' WHERE s.canonical_qid IS NOT NULL
    UNION ALL SELECT l.qid,f.locale,CAST(f.sense AS TEXT)||':'||f.form_id,0,1 FROM cili_link l JOIN cygnet_form f ON f.ili=l.ili
    ) GROUP BY qid,locale ORDER BY locale,qid'''
    stats=defaultdict(Counter);n=0
    for q,loc,ls,cy in db.execute(sql):
        if c.code_state(loc)!='COMPILED':state=c.code_state(loc)
        else:state=c.observation(int(q[1:]),loc)['state']
        db.execute('INSERT INTO candidate_gap VALUES(?,?,?,?,?)',(q,loc,ls,cy,state));stats[loc][state]+=1;n+=1
        if n%25000==0:print('Couples Q/langue compares :',n,flush=True)
    db.commit();return {'pairs':n,'by_locale':{k:dict(v) for k,v in sorted(stats.items())},'scope':'DIRECT_V6_ONLY_NOT_TRUE_LACUNAE; excludes no/nb, mul and English fallbacks; no admission'}

def build(paths,generation,output_root,expected_lexeme_sha=LEXEME_SHA,review_report=None):
    generation=r.safe(generation);g=a.read_generation(generation);gsha=a.sha(generation/'generation.json')
    if gsha!=R2_SHA:raise ValueError('R2 generation differs from verified report; review version first')
    dump=r.safe(paths['lexeme_dump']);before=dump.stat();digest=a.sha(dump)
    if digest!=expected_lexeme_sha:raise ValueError('Lexeme dump SHA differs from R3; explicit --lexeme-sha256 required for new source')
    output_root=r.safe(output_root).resolve()
    for k in ('encyk','alpha7','cache','v57'):
        if output_root.is_relative_to(r.safe(paths[k]).resolve()):raise ValueError('Output must be outside source/cache')
    output_root.mkdir(parents=True,exist_ok=True)
    if review_report is None:raise ValueError('R3 report required for context capitalisation')
    review=json.loads(r.safe(review_report).read_text(encoding='utf-8-sig'))
    if hashlib.sha256(js(review).encode('utf-8')).hexdigest()!=R3_JSON_SHA:raise ValueError('R3 report content differs')
    dest=output_root/('r4-'+digest[:16]+'-'+gsha[:16]);
    if dest.exists():return verify(dest,full=True),dest
    if shutil.disk_usage(output_root).free<8*1024**3:raise OSError('Reserve at least 8 GiB free for candidate index; use --output-root')
    stage=Path(tempfile.mkdtemp(prefix='.r4-building-',dir=output_root))
    try:
        with Collection(r.safe(paths['alpha7'])) as c,closing(sqlite3.connect(stage/'linguistic.sqlite')) as db:
            if c.source['sha1']!=g['source_sha1'] or c.code_state(None)!='COMPILED':raise ValueError('V6 snapshot/registry mismatch')
            db.execute('PRAGMA journal_mode=DELETE');db.execute('PRAGMA synchronous=FULL');db.execute('PRAGMA temp_store=FILE');db.executescript(SCHEMA)
            rr=index_r2(db,g);review_result=index_review_context(db,review);print('Indexation integrale L/S/F.',flush=True)
            lex=index_lexemes(db,dump,c,{x['old_qid']:x['canonical_qid'] for x in g['corrections']})
            after=dump.stat()
            if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns) or a.sha(dump)!=digest:raise ValueError('Lexeme source changed during indexation')
            print('Verification du cache Cygnet et capitalisation.',flush=True)
            cache=prepare(r.safe(paths['cygnet']),r.safe(paths['cache']));receipt=json.loads((cache/'receipt.json').read_text(encoding='utf-8'))
            cy=index_cygnet(db,cache);db.executescript(INDEXES);print('Comparaison des candidats avec V6.',flush=True);gaps=survey(db,c)
            report={'profile':PROFILE,'status':'CANDIDATE_INDEX_COMPLETE','source_sha1':g['source_sha1'],'lexeme_source':{'path':str(dump),'sha256':digest,'bytes':before.st_size,'hash_scope':'LOCAL_COMPRESSED_BYTES'},'r2_generation_sha256':gsha,'r2':rr,'review_context':review_result,'lexemes':lex,'cygnet':{**cy,'cache':str(cache),'receipt':receipt},'candidate_supply':gaps,**FLAGS,'approved_enrichments':0,'true_lacunae_measured':False,'source_originals_modified':False}
            db.execute('INSERT INTO meta VALUES(?,?)',('report',js(report)));db.commit()
            if db.execute('PRAGMA quick_check').fetchall()!=[('ok',)]:raise ValueError('SQLite quick_check failed')
        report['index_bytes']=(stage/'linguistic.sqlite').stat().st_size;report['index_sha256']=a.sha(stage/'linguistic.sqlite');write_json(stage/'report.json',report)
        write_json(stage/'manifest.json',{'profile':PROFILE,'files':{'report.json':a.sha(stage/'report.json'),'linguistic.sqlite':report['index_sha256']},**FLAGS})
        if dest.exists():raise FileExistsError(str(dest))
        stage.rename(dest);return report,dest
    finally:
        if stage.exists():shutil.rmtree(stage,ignore_errors=True)

def verify(dest,full=False):
    dest=r.safe(dest);m=json.loads(r.safe(dest/'manifest.json').read_text(encoding='utf-8'));report=json.loads(r.safe(dest/'report.json').read_text(encoding='utf-8'));r.safe(dest/'linguistic.sqlite')
    if m.get('profile')!=PROFILE or any(m.get(k)!=v for k,v in FLAGS.items()) or set(m['files'])!={'report.json','linguistic.sqlite'} or a.sha(dest/'report.json')!=m['files']['report.json']:raise ValueError('Invalid R4 manifest')
    if report.get('profile')!=PROFILE or any(report.get(k)!=v for k,v in FLAGS.items()) or report.get('status')!='CANDIDATE_INDEX_COMPLETE' or (dest/'linguistic.sqlite').stat().st_size!=report['index_bytes'] or m['files']['linguistic.sqlite']!=report['index_sha256']:raise ValueError('Invalid R4 receipt')
    if full and a.sha(dest/'linguistic.sqlite')!=report['index_sha256']:raise ValueError('Index SHA mismatch')
    return report

def query(dest,*,qid=None,ili=None,lexeme=None,term=None,lang='fr',limit=30,native=False):
    report=verify(dest);dbpath=r.safe(dest/'linguistic.sqlite')
    if sum(x is not None for x in (qid,ili,lexeme,term))!=1 or not 1<=limit<=100 or not lsf.LOCALE.fullmatch(lang):raise ValueError('One query and valid locale/limit required')
    out={'profile':PROFILE,'status':'CANDIDATE_OBSERVATIONS','source_sha1':report['source_sha1'],**FLAGS,'index_hash_verified_this_query':False}
    with closing(r.b.ro(dbpath)) as db:
        def rows(name,sql,args):
            data=[dict(x) for x in db.execute(sql+' LIMIT ?',(*args,limit+1))];out[name]={'rows':data[:limit],'truncated':len(data)>limit}
        if qid:
            if not r.b.QID.fullmatch(qid):raise ValueError('QID required')
            rows('review_context','SELECT * FROM review_qid WHERE qid=?',(qid,));rows('sense_links','SELECT * FROM sense_link WHERE canonical_qid=?',(qid,));rows('cili','SELECT * FROM cili_link WHERE qid=?',(qid,));rows('forms','SELECT f.* FROM cili_link l JOIN cygnet_form f ON f.ili=l.ili WHERE l.qid=? AND f.locale=?',(qid,lang));rows('candidate_supply','SELECT * FROM candidate_gap WHERE qid=? AND locale=?',(qid,lang));rows('lemmas','SELECT DISTINCT t.* FROM sense_link s JOIN lexical_text t ON t.lid=s.lid WHERE s.canonical_qid=? AND t.kind=? AND t.locale=?',(qid,'lemma',lang))
        elif ili:
            if not r.b.ILI.fullmatch(ili):raise ValueError('ILI required')
            rows('cili','SELECT * FROM cili_link WHERE ili=?',(ili,));rows('forms','SELECT * FROM cygnet_form WHERE ili=? AND locale=?',(ili,lang))
        elif lexeme:
            if not re.fullmatch(r'L[1-9][0-9]*(?:-[SF][1-9][0-9]*)?',lexeme):raise ValueError('L/S/F required')
            lid=lexeme.split('-')[0];rows('children','SELECT * FROM child WHERE lid=?',(lid,));rows('texts','SELECT * FROM lexical_text WHERE lid=?',(lid,));rows('sense_links','SELECT * FROM sense_link WHERE lid=?',(lid,));x=db.execute('SELECT * FROM lexeme WHERE id=?',(lid,)).fetchone()
            if x:
                out['lexeme']={k:x[k] for k in x.keys() if k!='raw_zlib'}
                if native:
                    raw=zlib.decompress(x['raw_zlib']);
                    if hashlib.sha256(raw).hexdigest()!=x['raw_sha256']:raise ValueError('Native record hash mismatch')
                    out['native_record']=json.loads(raw)
        else:
            if not term.strip() or len(term)>200:raise ValueError('Invalid term')
            rows('lexical_matches','SELECT * FROM lexical_text WHERE locale=? AND search_key=? AND kind IN (\'lemma\',\'form\')',(lang,key(term)));rows('possible_sense_links','SELECT DISTINCT s.* FROM lexical_text t JOIN sense_link s ON s.lid=t.lid WHERE t.locale=? AND t.search_key=? AND t.kind IN (\'lemma\',\'form\')',(lang,key(term)))
    return out
