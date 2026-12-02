"""Derived qualification and evidence API over a sealed R4 index. No admissions."""
from __future__ import annotations
import hashlib, json, sqlite3, tempfile, shutil, re
from collections import Counter
from contextlib import closing, contextmanager
from pathlib import Path
from . import capitalisation_r4 as r4

PROFILE='dik.linguistic-qualification/r5-observations'
FLAGS=dict(r4.FLAGS)
LANG14='fr en es it fi de nl sv da no nn et af pt'.split()
SCHEMA='''
CREATE TABLE native_review(sid TEXT NOT NULL,ordinal INTEGER NOT NULL,qid TEXT,state TEXT NOT NULL,PRIMARY KEY(sid,ordinal));
CREATE INDEX native_q ON native_review(qid,state);
CREATE TABLE cili_review(ili TEXT NOT NULL,qid TEXT NOT NULL,state TEXT NOT NULL,taxon_context INTEGER NOT NULL,PRIMARY KEY(ili,qid));
CREATE INDEX cili_q ON cili_review(qid,state);
CREATE TABLE supply(qid TEXT NOT NULL,locale TEXT NOT NULL,native_lemmas INTEGER NOT NULL,r4_lemmas INTEGER NOT NULL,cygnet_forms INTEGER NOT NULL,base_state TEXT NOT NULL,priority TEXT NOT NULL,PRIMARY KEY(qid,locale));
CREATE INDEX supply_locale ON supply(locale,priority,qid);
'''
OK='NATIVE_SENSE_ATTESTATION'
ACTIVE={'EXPLICIT_CANONICAL_CANDIDATE','EXPLICIT_R2_CORRECTED_CANDIDATE'}

def sha(p):return r4.a.sha(p)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def fingerprint(p):
    s=Path(p).stat();return {'bytes':s.st_size,'mtime_ns':s.st_mtime_ns}
def uri(p):return r4.r.safe(p).resolve(strict=True).as_uri()+'?mode=ro'
def attach(db,name,path):
    if name not in ('r4','r5'):raise ValueError('Invalid alias')
    db.execute('ATTACH DATABASE ? AS '+name,(uri(path),))
def clean_statement(row):
    s=json.loads(row['statement']);q,state=r4.target_q(s)
    if state!='EXPLICIT_CANDIDATE' or q!=row['original_qid']:return False
    # Keep scoped/qualified assertions for review. References do not limit scope.
    return not s.get('qualifiers') and not s.get('qualifiers-order') and row['rank']==s.get('rank')

def qualify_group(rows):
    """One active target per sense, not one per lexeme. No inferred exactMatch."""
    active=[x for x in rows if x['state']!='DEPRECATED']
    targets={x['canonical_qid'] for x in active if x['state'] in ACTIVE and x['canonical_qid']}
    unresolved=any(x['state'] not in ACTIVE or not x['canonical_qid'] for x in active)
    out=[]
    for x in rows:
        if x['state']=='DEPRECATED':state='HISTORICAL_DEPRECATED'
        elif x['state'] not in ACTIVE or not x['canonical_qid']:state='UNRESOLVED_NATIVE_STATEMENT'
        elif len(targets)>1:state='MULTIPLE_ACTIVE_TARGETS'
        elif unresolved:state='OTHER_ACTIVE_STATEMENT_UNRESOLVED'
        elif not clean_statement(x):state='SCOPED_OR_INCONSISTENT_STATEMENT'
        else:state=OK
        out.append((x['sid'],x['ordinal'],x['canonical_qid'],state))
    return out

def populate(db):
    db.executescript(SCHEMA);counts=Counter();batch=[];group=[];prev=None
    def flush_group():
        for row in qualify_group(group):counts[row[3]]+=1;batch.append(row)
    for row in db.execute('SELECT * FROM r4.sense_link ORDER BY sid,ordinal'):
        if prev is not None and row['sid']!=prev:
            flush_group();group=[]
        group.append(row);prev=row['sid']
        if len(batch)>=10000:
            db.executemany('INSERT INTO native_review VALUES(?,?,?,?)',batch);batch.clear()
    if group:flush_group()
    db.executemany('INSERT INTO native_review VALUES(?,?,?,?)',batch)
    # Preserve multiple QIDs and taxon signal; even singleton external mappings are unapproved.
    db.execute('''INSERT INTO cili_review SELECT l.ili,l.qid,
        CASE WHEN g.n>1 THEN 'MULTIPLE_QIDS_REVIEW' WHEN l.status='BLOCKED_FOR_REVIEW' THEN 'SOURCE_BLOCKED_REVIEW' ELSE 'EXTERNAL_EQUIVALENCE_REVIEW' END,
        COALESCE(q.taxon_context,0) FROM r4.cili_link l JOIN
        (SELECT ili,COUNT(*) n FROM r4.cili_link GROUP BY ili) g ON g.ili=l.ili
        LEFT JOIN r4.review_qid q ON q.qid=l.qid''')
    print('Attestations natives et correspondances externes classees.',flush=True)
    # Deduplicate lemma supply by L and locale, not by number of senses/statements.
    db.execute('''CREATE TEMP TABLE native_supply AS SELECT n.qid,t.locale,COUNT(DISTINCT t.lid) n
        FROM native_review n JOIN r4.sense_link s ON s.sid=n.sid AND s.ordinal=n.ordinal
        JOIN r4.lexical_text t ON t.lid=s.lid AND t.kind='lemma'
        WHERE n.state=? AND trim(t.value)<>'' GROUP BY n.qid,t.locale''',(OK,))
    db.execute('CREATE UNIQUE INDEX temp.native_supply_key ON native_supply(qid,locale)')
    db.execute('''INSERT INTO supply SELECT g.qid,g.locale,COALESCE(n.n,0),g.lexeme_lemmas,g.cygnet_forms,g.base_state,
        CASE WHEN g.base_state='LABEL_FOUND' THEN 'DIRECT_V6_PRESENT'
        WHEN g.base_state<>'NO_PREFERRED_LABEL' THEN 'DIRECT_V6_NOT_COMPARABLE'
        WHEN COALESCE(n.n,0)>0 THEN 'NATIVE_ATTESTATION_AVAILABLE'
        WHEN g.cygnet_forms>0 THEN 'EXTERNAL_REVIEW_AVAILABLE'
        ELSE 'NATIVE_REVIEW_AVAILABLE' END
        FROM r4.candidate_gap g LEFT JOIN native_supply n ON n.qid=g.qid AND n.locale=g.locale''')
    if db.execute('SELECT COUNT(*) FROM native_supply n LEFT JOIN supply s ON s.qid=n.qid AND s.locale=n.locale WHERE s.qid IS NULL').fetchone()[0]:raise ValueError('R4 supply incomplete')
    by_locale={}
    for loc,priority,n in db.execute('SELECT locale,priority,COUNT(*) FROM supply GROUP BY locale,priority ORDER BY locale,priority'):
        by_locale.setdefault(loc,{})[priority]=n
    totals=dict(db.execute('SELECT priority,COUNT(*) FROM supply GROUP BY priority'))
    return {'native_statements':dict(counts),'native_distinct_senses':db.execute('SELECT COUNT(DISTINCT sid) FROM native_review WHERE state=?',(OK,)).fetchone()[0],
        'external_pairs':dict(db.execute('SELECT state,COUNT(*) FROM cili_review GROUP BY state')),
        'external_taxon_context_pairs':db.execute('SELECT COUNT(*) FROM cili_review WHERE taxon_context=1').fetchone()[0],
        'review_queue':dict(db.execute('SELECT kind,COUNT(*) FROM r4.review_queue GROUP BY kind')),
        'supply_pairs':sum(totals.values()),'supply_totals':totals,'by_locale':by_locale,
        'priority14':{x:by_locale.get(x,{}) for x in LANG14},'scope':'R4_CANDIDATE_SUPPLY_VS_DIRECT_V6_ONLY',
        'true_lacunae_measured':False,'approved_enrichments':0}

def build(source,output_root):
    source=r4.r.safe(source).resolve(strict=True);report=r4.verify(source,full=True)
    src=source/'linguistic.sqlite';fp=fingerprint(src)
    root=r4.r.safe(output_root).resolve()
    if root.is_relative_to(source):raise ValueError('R5 output must be outside R4')
    root.mkdir(parents=True,exist_ok=True);dest=root/('r5-'+report['index_sha256'][:24])
    if dest.exists():return verify(dest,source,full=True),dest
    stage=Path(tempfile.mkdtemp(prefix='.r5-building-',dir=root))
    try:
        with closing(sqlite3.connect(stage/'qualification.sqlite',uri=True)) as db:
            db.row_factory=sqlite3.Row;db.execute('PRAGMA journal_mode=DELETE');db.execute('PRAGMA synchronous=FULL');db.execute('PRAGMA temp_store=FILE')
            attach(db,'r4',src);summary=populate(db);db.commit()
            if [tuple(x) for x in db.execute('PRAGMA main.quick_check')]!=[('ok',)]:raise ValueError('R5 SQLite quick_check failed')
        if fingerprint(src)!=fp:raise ValueError('R4 changed during qualification')
        result={'profile':PROFILE,'status':'QUALIFICATION_OBSERVATIONS_COMPLETE',**FLAGS,
            'r4_index_sha256':report['index_sha256'],'r4_report_sha256':sha(source/'report.json'),'r4_stat':fp,
            'source_sha1':report['source_sha1'],'r4_summary':report,'qualification':summary,
            'index_sha256':sha(stage/'qualification.sqlite'),'index_bytes':(stage/'qualification.sqlite').stat().st_size}
        r4.write_json(stage/'report.json',result);r4.write_json(stage/'manifest.json',{'profile':PROFILE,'files':{'report.json':sha(stage/'report.json'),'qualification.sqlite':result['index_sha256']},**FLAGS})
        if dest.exists():raise FileExistsError(str(dest))
        stage.rename(dest);return result,dest
    finally:
        if stage.exists():shutil.rmtree(stage)

def verify(dest,source,full=False):
    dest=r4.r.safe(dest);source=r4.r.safe(source);base=r4.verify(source,full=full)
    m=read(r4.r.safe(dest/'manifest.json'));p=r4.r.safe(dest/'qualification.sqlite');report=read(r4.r.safe(dest/'report.json'))
    if m.get('profile')!=PROFILE or report.get('profile')!=PROFILE or report.get('status')!='QUALIFICATION_OBSERVATIONS_COMPLETE' or any(m.get(k)!=v or report.get(k)!=v for k,v in FLAGS.items()):raise ValueError('Invalid R5 profile')
    if m.get('files')!={'report.json':sha(dest/'report.json'),'qualification.sqlite':report['index_sha256']} or p.stat().st_size!=report['index_bytes']:raise ValueError('Invalid R5 receipt')
    if base['index_sha256']!=report['r4_index_sha256'] or sha(source/'report.json')!=report['r4_report_sha256'] or fingerprint(source/'linguistic.sqlite')!=report['r4_stat']:raise ValueError('R4 generation changed; rebuild R5 in new output root')
    if full and sha(p)!=report['index_sha256']:raise ValueError('R5 SHA mismatch')
    return report

@contextmanager
def open_evidence(dest,source):
    verify(dest,source)
    with closing(sqlite3.connect(uri(dest/'qualification.sqlite'),uri=True)) as db:
        db.row_factory=sqlite3.Row;attach(db,'r4',source/'linguistic.sqlite');db.execute('PRAGMA query_only=ON');yield db

def bounded(db,sql,args,limit):
    rows=[dict(x) for x in db.execute(sql+' LIMIT ?',(*args,limit+1))];return {'rows':rows[:limit],'truncated':len(rows)>limit}

def query(dest,source,qid,lang='fr',limit=50):
    """Consumer API: source-native sense observations, never a resolved label."""
    if not r4.r.b.QID.fullmatch(qid) or not r4.lsf.LOCALE.fullmatch(lang) or not 1<=limit<=200:raise ValueError('QID, locale, limit required')
    with open_evidence(dest,source) as db:
        native=bounded(db,'''SELECT n.sid,s.lid,n.ordinal,n.qid,s.original_qid,s.rank,s.statement,
        t.value AS lemma,t.locale,l.language_item,l.category_item,l.raw_sha256 FROM native_review n
        JOIN r4.sense_link s ON s.sid=n.sid AND s.ordinal=n.ordinal
        JOIN r4.lexeme l ON l.id=s.lid JOIN r4.lexical_text t ON t.lid=s.lid AND t.kind='lemma'
        WHERE n.qid=? AND n.state=? AND t.locale=? ORDER BY n.sid,n.ordinal,t.value''',(qid,OK,lang),limit)
        for x in native['rows']:
            x['statement']=json.loads(x['statement']);x['scope']='SENSE_ATTESTATION_LEMMA_OF_PARENT_LEXEME';x.update(FLAGS)
        ext=bounded(db,'''SELECT c.ili,c.qid,c.state,c.taxon_context,f.synset,f.sense,f.entry,f.form_id,f.form,f.pos,f.locale
            FROM cili_review c JOIN r4.cygnet_form f ON f.ili=c.ili WHERE c.qid=? AND f.locale=? ORDER BY c.ili,f.sense,f.form_id''',(qid,lang),limit)
        blocked=bounded(db,'SELECT * FROM native_review WHERE qid=? AND state<>? ORDER BY sid,ordinal',(qid,OK),limit)
        supply=bounded(db,'SELECT * FROM supply WHERE qid=? AND locale=?',(qid,lang),1)
        return {'profile':PROFILE,'qid':qid,'locale':lang,**FLAGS,'native_attestations':native,'external_review_forms':ext,'native_review':blocked,'supply':supply,'scope':'EXACT_LOCALE_ONLY_NO_FALLBACK_NO_ADMISSION','index_hash_verified_this_query':False}

def review_batch(dest,source,lang='fr',limit=100,offset=0,priority='NATIVE_ATTESTATION_AVAILABLE'):
    if not r4.lsf.LOCALE.fullmatch(lang) or not 1<=limit<=1000 or offset<0 or priority not in ('NATIVE_ATTESTATION_AVAILABLE','EXTERNAL_REVIEW_AVAILABLE','NATIVE_REVIEW_AVAILABLE','DIRECT_V6_NOT_COMPARABLE'):raise ValueError('Invalid review selection')
    with open_evidence(dest,source) as db:
        rows=[dict(x) for x in db.execute('SELECT * FROM supply WHERE locale=? AND priority=? ORDER BY qid LIMIT ? OFFSET ?',(lang,priority,limit+1,offset))]
    return {'profile':PROFILE,**FLAGS,'locale':lang,'priority':priority,'offset':offset,'rows':rows[:limit],'next_offset':offset+limit if len(rows)>limit else None,'scope':'DIRECT_V6_ONLY_NOT_TRUE_LACUNAE'}

def identity_reviews(dest,source,ili=None):
    """Review dossiers with source claims, local context and native IDs. No decisions."""
    if ili is not None and not r4.r.b.ILI.fullmatch(ili):raise ValueError('ILI required')
    with open_evidence(dest,source) as db:
        def synset(syn):
            x=db.execute('SELECT context FROM r4.review_synset WHERE synset=?',(syn,)).fetchone()
            return json.loads(x[0]) if x else None
        if ili is None:ids=[x[0] for x in db.execute("SELECT identity FROM r4.review_queue WHERE kind='MULTIPLE_QIDS' ORDER BY identity")]
        else:ids=[ili]
        groups=[]
        for ident in ids:
            candidates=[];synsets=set()
            for x in db.execute('''SELECT c.*,l.evidence FROM cili_review c JOIN r4.cili_link l ON l.ili=c.ili AND l.qid=c.qid WHERE c.ili=? ORDER BY c.qid''',(ident,)):
                d=dict(x);d['evidence']=json.loads(d['evidence']);ctx=db.execute('SELECT context FROM r4.review_qid WHERE qid=?',(d['qid'],)).fetchone();d['wikidata_context']=json.loads(ctx[0]) if ctx else None
                for e in d['evidence'].get('evidence',[]):
                    s=e.get('original',{}).get('oewn_synset')
                    if s:synsets.add(s)
                candidates.append(d)
            if candidates:groups.append({'ili':ident,'candidates':candidates,'oewn_context':{s:synset(s) for s in sorted(synsets)},'decision':'NOT_REVIEWED'})
        missing=[]
        if ili is None:
            for x in db.execute("SELECT identity,evidence FROM r4.review_queue WHERE kind='MISSING_ILI' ORDER BY identity"):
                v=json.loads(x[1]);missing.append({'review_id':x[0],'source_record':v,'oewn_context':synset(v.get('oewn_synset')),'decision':'NO_ILI_ASSIGNED'})
    return {'profile':PROFILE,**FLAGS,'multiple_or_selected_ili':groups,'missing_ili':missing,'scope':'REVIEW_DOSSIERS_NO_EQUIVALENCE_DECISION'}
