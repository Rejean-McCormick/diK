"""Dictionnaire complémentaire diK: attestations natives et journal de décisions.
Les sources R4/R5/R6 restent en lecture seule; aucune autorisation de publication.
"""
from __future__ import annotations
import hashlib,json,sqlite3,os,tempfile
from pathlib import Path
from contextlib import closing,contextmanager
from datetime import datetime,timezone
from . import consolidation_r6 as r6, qualification_r5 as r5, capitalisation_r4 as r4, local_federation_r1 as r1
from .wikidata_v6 import Collection, QP
PROFILE='dik.dictionary-admission/r7.1'
POLICY='chatgpt-native-sense-attestation-v1'
FLAGS={'publication_authorized':False,'canonical_mutation':False,'rights_status':'NOT_REVIEWED_FOR_PUBLICATION'}
SCHEMA='''
CREATE TABLE meta(k TEXT PRIMARY KEY,v TEXT NOT NULL);
CREATE TABLE native(qid TEXT,locale TEXT,value TEXT,proof_count INTEGER NOT NULL,PRIMARY KEY(qid,locale,value)) WITHOUT ROWID;
CREATE TABLE decision(id INTEGER PRIMARY KEY,qid TEXT NOT NULL,locale TEXT NOT NULL,value TEXT NOT NULL,decision TEXT NOT NULL CHECK(decision IN ('APPROVE','REJECT','DEFER')),reason TEXT NOT NULL,evidence_hash TEXT NOT NULL,evidence TEXT NOT NULL,reviewer TEXT NOT NULL,created_at TEXT NOT NULL,previous_id INTEGER REFERENCES decision(id),token TEXT UNIQUE NOT NULL);
CREATE INDEX decision_key ON decision(qid,locale,value,id);
CREATE VIEW latest_decision AS SELECT d.* FROM decision d WHERE d.id=(SELECT MAX(e.id) FROM decision e WHERE e.qid=d.qid AND e.locale=d.locale AND e.value=d.value);
'''
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def stamp():return datetime.now(timezone.utc).isoformat()
def gen(report):return {k:report[k] for k in ('source_sha1','r4_index_sha256','r5_index_sha256','index_sha256')}
def validate(q,l,v=None):
    if not QP.fullmatch(q) or not r4.lsf.LOCALE.fullmatch(l) or (v is not None and (not isinstance(v,str) or not v.strip() or len(v)>1000)):raise ValueError('Invalid Q/P, locale or surface')

def build(a,b,c,root):
    report=r6.verify(c,a,b,full=True);generation=gen(report);root=r1.safe(root).resolve();sources=[Path(x).resolve() for x in (a,b,c)]
    if any(root.is_relative_to(p) for p in sources):raise ValueError('Output must be outside sources')
    root.mkdir(parents=True,exist_ok=True);dest=root/('r7-'+report['index_sha256'][:24]);dest.mkdir(exist_ok=True);p=dest/'dictionary.sqlite'
    if p.exists():
        with open_book(p,generation) as db: return p,summary(db,c,a,b)
    fd,tmp=tempfile.mkstemp(prefix='.building-',suffix='.sqlite',dir=dest);os.close(fd);tmp=Path(tmp)
    try:
        with closing(sqlite3.connect(tmp,uri=True)) as db:
            db.execute('PRAGMA synchronous=FULL');db.execute('PRAGMA foreign_keys=ON');db.executescript(SCHEMA)
            db.execute('ATTACH DATABASE ? AS r6',(r5.uri(Path(c)/'consolidation.sqlite'),));r5.attach(db,'r4',Path(a)/'linguistic.sqlite');r5.attach(db,'r5',Path(b)/'qualification.sqlite')
            db.executemany('INSERT INTO meta VALUES(?,?)',[(k,canonical(v)) for k,v in {'profile':PROFILE,'generation':generation,'policy':POLICY,'created_at':stamp()}.items()])
            # Only source-native sense-level attestations, not external links or inferred preferred terms.
            db.execute('''INSERT INTO native SELECT f.qid,f.locale,f.value,f.native_count FROM r6.surface f JOIN r4.target t ON t.qid=f.qid AND t.state='FOUND' WHERE f.native_count>0''')
            expected=db.execute('SELECT COUNT(*) FROM r6.surface WHERE native_count>0').fetchone()[0]
            if db.execute('SELECT COUNT(*) FROM native').fetchone()[0]!=expected:raise ValueError('Native target cardinality mismatch')
            db.commit()
            if db.execute('PRAGMA main.quick_check').fetchall()!=[('ok',)]:raise ValueError('R7 quick_check failed')
        r6.verify(c,a,b)
        # Windows rename fails if another process created destination; POSIX link also no overwrite.
        if os.name=='nt':tmp.rename(p)
        else:os.link(tmp,p)
    finally:tmp.unlink(missing_ok=True)
    with open_book(p,generation) as db:return p,summary(db,c,a,b)

@contextmanager
def open_book(p,generation,write=False):
    p=r1.safe(p).resolve(strict=True)
    with closing(sqlite3.connect(p.as_uri()+'?mode='+('rw' if write else 'ro'),uri=True,timeout=30)) as db:
        db.row_factory=sqlite3.Row;db.execute('PRAGMA foreign_keys=ON')
        if not write:db.execute('PRAGMA query_only=ON')
        meta={x[0]:json.loads(x[1]) for x in db.execute('SELECT k,v FROM meta')}
        if meta.get('profile')!=PROFILE or meta.get('generation')!=generation or meta.get('policy')!=POLICY:raise ValueError('R7 source generation or policy mismatch')
        yield db

def summary(db,c,a,b):
    with r6.open_index(c,a,b) as src:
        # For the scope of native approvals, independently count native-backed missing pairs.
        coverage=dict(src.execute('SELECT locale,COUNT(*) FROM opportunity WHERE priority=\'NATIVE_ATTESTATION_AVAILABLE\' GROUP BY locale'))
    return {'profile':PROFILE,**FLAGS,'policy':POLICY,'native_terms':db.execute('SELECT COUNT(*) FROM native').fetchone()[0],
        'native_proofs':db.execute('SELECT COALESCE(SUM(proof_count),0) FROM native').fetchone()[0],
        'native_pairs':db.execute('SELECT COUNT(*) FROM (SELECT DISTINCT qid,locale FROM native)').fetchone()[0],
        'r6_native_gap_pairs_by_locale':coverage,'decision_events':db.execute('SELECT COUNT(*) FROM decision').fetchone()[0],
        'current_explicit_decisions':dict(db.execute('SELECT decision,COUNT(*) FROM latest_decision GROUP BY decision')),
        'true_lacunae_measured':False}

def dossier(a,b,c,q,l,v):
    validate(q,l,v);g=gen(r6.verify(c,a,b))
    with r6.open_index(c,a,b) as db:
        surface=db.execute('SELECT * FROM surface WHERE qid=? AND locale=? AND value=?',(q,l,v)).fetchone()
        if surface is None or not surface['external_count']:raise ValueError('No external observation for requested surface')
        rows=[dict(x) for x in db.execute('''SELECT c.ili,c.state,c.taxon_context,f.synset,f.sense,f.entry,f.form_id,f.pos,l.evidence
        FROM r5.cili_review c JOIN r4.cygnet_form f ON f.ili=c.ili JOIN r4.cili_link l ON l.ili=c.ili AND l.qid=c.qid
        WHERE c.qid=? AND f.locale=? AND f.form=? ORDER BY c.ili,f.sense,f.form_id LIMIT 501''',(q,l,v))]
        for x in rows:x['evidence']=json.loads(x['evidence'])
        ctx=db.execute('SELECT context FROM r4.review_qid WHERE qid=?',(q,)).fetchone()
        opp=db.execute('SELECT * FROM opportunity WHERE qid=? AND locale=?',(q,l)).fetchone()
        evidence={'generation':g,'qid':q,'locale':l,'value':v,'surface':dict(surface),'opportunity':dict(opp) if opp else None,
          'external_proofs':rows[:500],'truncated':len(rows)>500,'wikidata_review_context':json.loads(ctx[0]) if ctx else None}
    return {'evidence':evidence,'evidence_hash':digest(evidence)}

def apply(db,item,packet,*,reviewer='ChatGPT'):
    e=packet['evidence'];h=packet['evidence_hash'];q,l,v=(e[k] for k in ('qid','locale','value'));validate(q,l,v)
    if digest(e)!=h or item.get('evidence_hash')!=h:raise ValueError('Evidence mismatch; regenerate dossier')
    if any(item.get(k)!=e[k] for k in ('qid','locale','value')):raise ValueError('Decision scope mismatch')
    d=item.get('decision');reason=item.get('reason');previous=item.get('previous_id')
    if d not in ('APPROVE','REJECT','DEFER') or not isinstance(reason,str) or not reason.strip() or len(reason)>4000:raise ValueError('Invalid decision')
    if (e['truncated'] or not e['external_proofs']) and d=='APPROVE':raise ValueError('Incomplete evidence')
    # A native attestation remains an attestation even if the external source is rejected.
    token=digest({'evidence_hash':h,'decision':d,'reason':reason,'previous_id':previous,'reviewer':reviewer})
    existing=db.execute('SELECT id FROM decision WHERE token=?',(token,)).fetchone()
    if existing:return existing[0]
    current=db.execute('SELECT id FROM latest_decision WHERE qid=? AND locale=? AND value=?',(q,l,v)).fetchone()
    if (current[0] if current else None)!=previous:raise ValueError('Stale decision; refresh dossier')
    return db.execute('INSERT INTO decision(qid,locale,value,decision,reason,evidence_hash,evidence,reviewer,created_at,previous_id,token) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(q,l,v,d,reason,h,canonical(e),reviewer,stamp(),previous,token)).lastrowid

def lookup(db,q,l,*,limit=100):
    validate(q,l)
    if not 1<=limit<=1000:raise ValueError('limit 1..1000')
    n=[dict(x) for x in db.execute('SELECT value,proof_count FROM native WHERE qid=? AND locale=? ORDER BY value LIMIT ?',(q,l,limit+1))]
    d=[dict(x) for x in db.execute('SELECT id,value,decision,reason,evidence_hash,reviewer FROM latest_decision WHERE qid=? AND locale=? ORDER BY value LIMIT ?',(q,l,limit+1))]
    all_values=sorted({x['value'] for x in n}|{x['value'] for x in d if x['decision']=='APPROVE'})
    return {'qid':q,'locale':l,'native_attestations':n[:limit],'external_decisions':d[:limit],'admitted_terms':all_values[:limit],
      'truncated':len(n)>limit or len(d)>limit or len(all_values)>limit,**FLAGS}

def resolve(db,collection,q,l,*,allow_mul=False):
    """Explicit consumer API; native and external internal admissions do not replace V6 labels."""
    validate(q,l);sid,state,_=collection.identity(q);base=collection.lookup(q,l,allow_mul=allow_mul)
    obs=lookup(db,q,l);result={'base':base,'dictionary':obs,'selected':None,**FLAGS}
    if state!='FOUND':return result
    # Direct requested locale, then approved requested-locale terms, then nb, mul and English base fallback.
    direct=collection.observation(sid,l)
    if direct['state']=='LABEL_FOUND':result['selected']={'term':direct['label'],'locale':l,'source':'V6_DIRECT','italic':False};return result
    if direct['state'] not in ('NO_PREFERRED_LABEL','NOT_COMPILED'):return result
    def choose(o,loc):
        if not o['truncated'] and len(o['admitted_terms'])==1:return {'term':o['admitted_terms'][0],'locale':loc,'source':'R7_INTERNAL_ATTESTED_TERM_NOT_PREFERRED_LABEL','italic':False}
    choice=choose(obs,l)
    if choice:result['selected']=choice;return result
    if obs['admitted_terms'] or obs['truncated']:result['selection_status']='MULTIPLE_TERMS_NO_AUTOMATIC_PREFERENCE';return result
    if l=='no':
        nb=collection.observation(sid,'nb')
        if nb['state']=='LABEL_FOUND':result['selected']={'term':nb['label'],'locale':'nb','source':'V6_NB_AUXILIARY','italic':False};return result
        aux=lookup(db,q,'nb');result['nb_auxiliary']=aux;choice=choose(aux,'nb')
        if choice:result['selected']=choice;return result
        if aux['admitted_terms'] or aux['truncated']:result['selection_status']='MULTIPLE_NB_TERMS';return result
    if base.get('term'):result['selected']={'term':base['term'],'locale':base.get('effective_locale'),'source':'V6_DISPLAY_FALLBACK','italic':base.get('italic',False)}
    return result
