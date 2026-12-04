"""Consolidation lexicale dérivée, sans promotion des candidats ni mutation des sources."""
from __future__ import annotations
import json, sqlite3, shutil, tempfile
from pathlib import Path
from contextlib import closing, contextmanager
from . import qualification_r5 as r5, capitalisation_r4 as r4, local_federation_r1 as r1, linguistic_federation_r3 as r3
from .wikidata_v6 import Collection, QP
from .operational_v5 import OperationalDictionary

PROFILE='dik.lexical-consolidation/r6-observations'
FLAGS=dict(r5.FLAGS)
SCHEMA='''
CREATE TABLE surface(qid TEXT NOT NULL,locale TEXT NOT NULL,value TEXT NOT NULL,
 native_count INTEGER NOT NULL,native_review_count INTEGER NOT NULL,external_count INTEGER NOT NULL,
 PRIMARY KEY(qid,locale,value)) WITHOUT ROWID;
CREATE TABLE opportunity(qid TEXT NOT NULL,locale TEXT NOT NULL,base_state TEXT NOT NULL,
 priority TEXT NOT NULL,native_surfaces INTEGER NOT NULL,native_review_surfaces INTEGER NOT NULL,
 external_surfaces INTEGER NOT NULL,distinct_surfaces INTEGER NOT NULL,PRIMARY KEY(qid,locale)) WITHOUT ROWID;
CREATE INDEX opportunity_queue ON opportunity(locale,priority,qid);
'''
# Exact spelling and locale, not casefold or homograph equivalence. Each count is a source evidence observation.
NATIVE='''SELECT n.qid,t.locale,t.value,
 CASE WHEN n.state=? THEN 1 ELSE 0 END AS native,
 CASE WHEN n.state<>? THEN 1 ELSE 0 END AS pending,0 AS external
 FROM r5.native_review n JOIN r4.sense_link s ON s.sid=n.sid AND s.ordinal=n.ordinal
 JOIN r4.lexical_text t ON t.lid=s.lid AND t.kind='lemma'
 WHERE n.qid IS NOT NULL AND trim(t.value)<>'' '''
EXTERNAL='''SELECT c.qid,f.locale,f.form AS value,0,0,1 FROM r5.cili_review c
 JOIN r4.cygnet_form f ON f.ili=c.ili WHERE trim(f.form)<>'' '''

def populate(db):
    db.executescript(SCHEMA)
    print('Consolidation des surfaces exactes et des preuves R4/R5.',flush=True)
    db.execute('INSERT INTO surface SELECT qid,locale,value,SUM(native),SUM(pending),SUM(external) FROM ('+NATIVE+' UNION ALL '+EXTERNAL+') GROUP BY qid,locale,value',(r5.OK,r5.OK))
    db.execute('''INSERT INTO opportunity SELECT s.qid,s.locale,s.base_state,
       CASE WHEN s.base_state='LABEL_FOUND' THEN 'DIRECT_V6_PRESENT'
       WHEN s.base_state<>'NO_PREFERRED_LABEL' THEN 'DIRECT_V6_NOT_COMPARABLE'
       WHEN SUM(CASE WHEN f.native_count>0 THEN 1 ELSE 0 END)>0 THEN 'NATIVE_ATTESTATION_AVAILABLE'
       WHEN SUM(CASE WHEN f.external_count>0 THEN 1 ELSE 0 END)>0 THEN 'EXTERNAL_REVIEW_AVAILABLE'
       WHEN SUM(CASE WHEN f.native_review_count>0 THEN 1 ELSE 0 END)>0 THEN 'NATIVE_REVIEW_AVAILABLE'
       ELSE 'NO_SURFACE_IN_R4_R5' END,
       SUM(CASE WHEN f.native_count>0 THEN 1 ELSE 0 END),SUM(CASE WHEN f.native_review_count>0 THEN 1 ELSE 0 END),
       SUM(CASE WHEN f.external_count>0 THEN 1 ELSE 0 END),COUNT(f.value)
       FROM r5.supply s LEFT JOIN surface f ON f.qid=s.qid AND f.locale=s.locale GROUP BY s.qid,s.locale''')
    # Do not silently drop evidence outside candidate supply (possible for deprecated/native unresolved statements).
    extra=db.execute('SELECT COUNT(*) FROM surface f LEFT JOIN opportunity o ON o.qid=f.qid AND o.locale=f.locale WHERE o.qid IS NULL').fetchone()[0]
    sums=db.execute('SELECT COUNT(*),COALESCE(SUM(native_count),0),COALESCE(SUM(native_review_count),0),COALESCE(SUM(external_count),0) FROM surface').fetchone()
    expected=db.execute('SELECT COUNT(*) FROM ('+NATIVE+' UNION ALL '+EXTERNAL+')',(r5.OK,r5.OK)).fetchone()[0]
    if sum(sums[1:])!=expected:raise ValueError('Evidence cardinality mismatch')
    by={}
    for loc,priority,n in db.execute('SELECT locale,priority,COUNT(*) FROM opportunity GROUP BY locale,priority ORDER BY locale,priority'):
        by.setdefault(loc,{})[priority]=n
    return {'distinct_surface_rows':sums[0],'native_evidence_rows':sums[1],'native_review_evidence_rows':sums[2],'external_evidence_rows':sums[3],
      'total_evidence_rows':expected,'surface_rows_outside_r5_supply':extra,'pairs':db.execute('SELECT COUNT(*) FROM opportunity').fetchone()[0],
      'priority_totals':dict(db.execute('SELECT priority,COUNT(*) FROM opportunity GROUP BY priority')),
      'by_locale':by,'priority14':{l:by.get(l,{}) for l in r5.LANG14},'scope':'ALL_R5_SUPPLY_PAIRS_AND_R4_R5_EXACT_SURFACES_ONLY',
      'true_lacunae_measured':False,'approved_enrichments':0}

def build(src4,src5,output):
    src4=r1.safe(src4).resolve(strict=True);src5=r1.safe(src5).resolve(strict=True)
    report=r5.verify(src5,src4,full=True);root=r1.safe(output).resolve()
    if any(root.is_relative_to(p) for p in (src4,src5)):raise ValueError('R6 output must be outside R4/R5')
    root.mkdir(parents=True,exist_ok=True);dest=root/('r6-'+report['index_sha256'][:24]);fingerprints={str(p):r5.fingerprint(p) for p in (src4/'linguistic.sqlite',src5/'qualification.sqlite')}
    if dest.exists():return verify(dest,src4,src5,full=True),dest
    if shutil.disk_usage(root).free<1024**3:raise OSError('R6: at least 1 GiB free required')
    stage=Path(tempfile.mkdtemp(prefix='.r6-building-',dir=root))
    try:
        with closing(sqlite3.connect(stage/'consolidation.sqlite',uri=True)) as db:
            db.execute('PRAGMA journal_mode=DELETE');db.execute('PRAGMA synchronous=FULL');db.execute('PRAGMA temp_store=FILE')
            r5.attach(db,'r4',src4/'linguistic.sqlite');r5.attach(db,'r5',src5/'qualification.sqlite')
            summary=populate(db);db.commit()
            if db.execute('PRAGMA main.quick_check').fetchall()!=[('ok',)]:raise ValueError('R6 quick_check failed')
        if any(r5.fingerprint(Path(p))!=v for p,v in fingerprints.items()):raise ValueError('Source changed during R6')
        path=stage/'consolidation.sqlite';res={'profile':PROFILE,'status':'CONSOLIDATION_COMPLETE',**FLAGS,'source_sha1':report['source_sha1'],
          'r4_index_sha256':report['r4_index_sha256'],'r5_index_sha256':report['index_sha256'],'r5_report_sha256':r5.sha(src5/'report.json'),
          'source_stats':fingerprints,'index_sha256':r5.sha(path),'index_bytes':path.stat().st_size,'consolidation':summary,'r5_summary':report}
        r4.write_json(stage/'report.json',res);r4.write_json(stage/'manifest.json',{'profile':PROFILE,**FLAGS,'files':{'report.json':r5.sha(stage/'report.json'),'consolidation.sqlite':res['index_sha256']}})
        if dest.exists():raise FileExistsError(dest)
        stage.rename(dest);return res,dest
    finally:
        if stage.exists():shutil.rmtree(stage)

def verify(dest,src4,src5,full=False):
    dest=r1.safe(dest);base=r5.verify(src5,src4,full=full)
    report=r5.read(r1.safe(dest/'report.json'));m=r5.read(r1.safe(dest/'manifest.json'));p=r1.safe(dest/'consolidation.sqlite')
    if any(x.get('profile')!=PROFILE or any(x.get(k)!=v for k,v in FLAGS.items()) for x in (report,m)) or report.get('status')!='CONSOLIDATION_COMPLETE':raise ValueError('Wrong R6 profile')
    if m.get('files')!={'report.json':r5.sha(dest/'report.json'),'consolidation.sqlite':report['index_sha256']} or p.stat().st_size!=report['index_bytes']:raise ValueError('R6 receipt mismatch')
    if base['index_sha256']!=report['r5_index_sha256'] or base['r4_index_sha256']!=report['r4_index_sha256'] or r5.sha(Path(src5)/'report.json')!=report['r5_report_sha256']:raise ValueError('R6 source generation mismatch')
    if any(r5.fingerprint(Path(p))!=v for p,v in report['source_stats'].items()):raise ValueError('R6 source changed')
    if full and r5.sha(p)!=report['index_sha256']:raise ValueError('R6 SHA mismatch')
    return report

@contextmanager
def open_index(dest,src4,src5):
    verify(dest,src4,src5)
    with closing(sqlite3.connect(r5.uri(Path(dest)/'consolidation.sqlite'),uri=True)) as db:
        db.row_factory=sqlite3.Row;r5.attach(db,'r4',Path(src4)/'linguistic.sqlite');r5.attach(db,'r5',Path(src5)/'qualification.sqlite');db.execute('PRAGMA query_only=ON');yield db

def surfaces(db,qid,locale,limit):
    return r5.bounded(db,'SELECT * FROM surface WHERE qid=? AND locale=? ORDER BY (native_count>0) DESC,value',(qid,locale),limit)

def classify(identity,direct,native,external,pending):
    if identity!='FOUND':return 'IDENTITY_NOT_AVAILABLE'
    if direct=='LABEL_FOUND':return 'DIRECT_V6_PRESENT'
    if direct!='NO_PREFERRED_LABEL':return 'DIRECT_V6_NOT_COMPARABLE'
    if native:return 'NATIVE_ATTESTATION_AVAILABLE'
    if external:return 'EXTERNAL_REVIEW_AVAILABLE'
    if pending:return 'NATIVE_REVIEW_AVAILABLE'
    return 'NO_ATTESTATION_IN_CHECKED_IDENTITY_SOURCES_NOT_A_TRUE_LACUNA'

def v5_context(path,qid,locale,namespace,limit):
    # Only explicit project namespace plus explicit wid. Never infer KQ from digits.
    with OperationalDictionary(r1.safe(path)) as source:
        rows=source.db.execute('''SELECT i.ns,i.sid,i.kind,i.wid,p.label,p.source,p.provenance
         FROM identity i JOIN preferred p ON p.ns=i.ns AND p.sid=i.sid
         WHERE i.ns=? AND i.wid=? AND p.lang=? ORDER BY i.sid LIMIT ?''',(namespace,qid,locale,limit+1)).fetchall()
        out=[]
        for ns,sid,kind,wid,label,origin,raw in rows[:limit]:
            structured=source.db.execute('SELECT value_type,shape_kind,provenance FROM structured_value_v5222 WHERE ns=? AND sid=?',(ns,sid)).fetchone()
            provenance=json.loads(raw)
            out.append({'namespace':ns,'sid':sid,'kind':kind,'wid':wid,'label':label,'source':origin,'provenance':provenance,
                'structured_value':{'value_type':structured[0],'shape_kind':structured[1],'provenance':json.loads(structured[2])} if structured else None,
                'scope':'PROJECT_CONTEXT_ONLY_NO_UNIVERSAL_ADMISSION'})
        return {'version':source.version,'generation':source.generation,'rows':out,'truncated':len(rows)>limit}

def consult(dest,src4,src5,paths,qid,locale='fr',*,term=None,context=False,namespace=None,allow_mul=False,limit=30):
    if not QP.fullmatch(qid) or not r4.lsf.LOCALE.fullmatch(locale) or not 1<=limit<=100:raise ValueError('Q/P, locale and limit required')
    if term is not None and (not term.strip() or len(term)>200):raise ValueError('Invalid term')
    if namespace is not None and (not namespace.strip() or len(namespace)>200):raise ValueError('Invalid namespace')
    report=verify(dest,src4,src5)
    with Collection(r1.safe(paths['alpha7'])) as c:
        if c.source['sha1']!=report['source_sha1']:raise ValueError('V6 source mismatch')
        sid,identity,_=c.identity(qid)
        direct=c.observation(sid,locale) if identity=='FOUND' else {'state':identity}
        display=c.lookup(qid,locale,allow_mul=allow_mul)
    with open_index(dest,src4,src5) as db:
        rows=surfaces(db,qid,locale,limit)
        counts=db.execute('SELECT COALESCE(SUM(native_count),0),COALESCE(SUM(external_count),0),COALESCE(SUM(native_review_count),0) FROM surface WHERE qid=? AND locale=?',(qid,locale)).fetchone()
        nb=surfaces(db,qid,'nb',limit) if locale=='no' else None
        ilis=[x[0] for x in db.execute('SELECT ili FROM r5.cili_review WHERE qid=? ORDER BY ili',(qid,))]
        proofs=r5.bounded(db,'''SELECT n.sid,n.ordinal,n.state,s.original_qid,s.statement,t.value AS lemma,l.raw_sha256 FROM r5.native_review n JOIN r4.sense_link s ON s.sid=n.sid AND s.ordinal=n.ordinal JOIN r4.lexical_text t ON t.lid=s.lid AND t.kind='lemma' JOIN r4.lexeme l ON l.id=s.lid WHERE n.qid=? AND t.locale=? ORDER BY n.sid,n.ordinal''',(qid,locale),limit)
        for x in proofs['rows']:x['statement']=json.loads(x['statement'])
        ext=r5.bounded(db,'''SELECT c.ili,c.state,c.taxon_context,f.synset,f.sense,f.entry,f.form_id,f.form,f.pos,l.evidence FROM r5.cili_review c JOIN r4.cygnet_form f ON f.ili=c.ili JOIN r4.cili_link l ON l.ili=c.ili AND l.qid=c.qid WHERE c.qid=? AND f.locale=? ORDER BY c.ili,f.sense,f.form_id''',(qid,locale),limit)
        for x in ext['rows']:x['evidence']=json.loads(x['evidence'])
    out={'profile':PROFILE,**FLAGS,'qid':qid,'locale':locale,'identity_state':identity,'direct_v6':direct,'v6_display':display,'surface_observations':rows,
         'native_proofs':proofs,'external_proofs':ext,'source_context':{},'assessment':classify(identity,direct['state'],*counts),'true_lacuna_confirmed':False,
         'scope':'IDENTITY_LINKED_EVIDENCE_R4_R5; CONTEXT_BY_TERM_NOT_EQUIVALENCE'}
    if nb is not None:out['nb_auxiliary_observations']=nb
    s=out['source_context']
    if namespace:s['v5']=r1.capture(v5_context,paths['operational'],qid,locale,namespace,limit)
    if context:
        # Exact local terms only; never use English display fallback as a translation pivot.
        anchor=term or (direct.get('label') if direct['state']=='LABEL_FOUND' else None)
        anchor_scope='USER_TERM' if term else 'DIRECT_V6_TERM'
        if not anchor and not rows['truncated']:
            # An exact, unique source-native lemma (or unique external observation) is a search anchor, never an approved translation.
            native_values=[x['value'] for x in rows['rows'] if x['native_count']>0]
            external_values=[x['value'] for x in rows['rows'] if x['external_count']>0]
            if len(native_values)==1:anchor=native_values[0];anchor_scope='NATIVE_ATTESTATION_TERM_CONTEXT_ONLY'
            elif not native_values and len(external_values)==1:anchor=external_values[0];anchor_scope='EXTERNAL_CANDIDATE_TERM_CONTEXT_ONLY'
        if anchor and len(anchor)<=200:
            s['term_anchor']={'term':anchor,'scope':anchor_scope}
            s['v57']=r1.capture(r1.v57.lookup,collection_dir=paths['v57'],language=locale,term=anchor,limit=limit)
            s['v58']=r1.capture(r1.v58.lookup,encyk_root=paths['encyk'],collection_dir=paths['v57'],language=locale,term=anchor,max_lexemes=min(limit,10),max_evidence=8)
            s['harvester']=r1.capture(r3.harvester,paths['lexical'],anchor,locale,limit)
        else:s['term_anchor']={'status':'NO_EXACT_LOCALE_ANCHOR'}
        if ilis:
            # R4 retained the native row IDs and exact cache receipt. Verify its cache before retrieving source-level provenance.
            def cygnet_context():
                record=report['r5_summary']['r4_summary']['cygnet'];cache=r1.safe(Path(record['cache']))
                receipt=r5.read(r1.safe(cache/'receipt.json'))
                if receipt!=record['receipt']:raise ValueError('Cygnet receipt differs from R4')
                for name in ('cygnet','provenance'):
                    file=r1.safe(cache/(name+'.db'));info=receipt['files'][name]
                    if file.stat().st_size!=info['bytes'] or r5.sha(file)!=info['sqlite_sha256']:raise ValueError('Cygnet cache changed: '+name)
                with r1.b.Cygnet(cache/'cygnet.db',cache/'provenance.db') as c:
                    return {'release':receipt['release'],'records':[c.lookup(i,[locale],limit=limit) for i in ilis]}
            s['cygnet_provenance']=r1.capture(cygnet_context)
            try:
                commit,hashes,maps=r3.cili_tables(r1.safe(paths['cili']));s['cili_source']={'commit':commit,'sha256':hashes}
                s['omw']=r1.capture(r3.omw,paths['omw-data-Windows'],ilis,locale,maps,limit)
                s['gf']=r1.capture(r3.gf,paths['gf-wordnet'],ilis,locale,maps,limit)
            except Exception as e:s['cili_source']={'status':'UNAVAILABLE_OR_INCOMPATIBLE','error':str(e)}
        else:s['omw_gf']={'status':'NO_CILI_LINK_IN_R2'}
    return out

def review_batch(dest,src4,src5,locale,priority='NATIVE_ATTESTATION_AVAILABLE',limit=100,after=''):
    if not r4.lsf.LOCALE.fullmatch(locale) or not 1<=limit<=1000 or (after and not QP.fullmatch(after)) or priority not in ('NATIVE_ATTESTATION_AVAILABLE','EXTERNAL_REVIEW_AVAILABLE','NATIVE_REVIEW_AVAILABLE','DIRECT_V6_NOT_COMPARABLE','NO_SURFACE_IN_R4_R5'):raise ValueError('Invalid review selection')
    with open_index(dest,src4,src5) as db:
        page=r5.bounded(db,'SELECT * FROM opportunity WHERE locale=? AND priority=? AND qid>? ORDER BY qid',(locale,priority,after),limit)
        for row in page['rows']:
            row['surface_observations']=surfaces(db,row['qid'],locale,20)
            row['native_evidence_refs']=r5.bounded(db,'''SELECT n.sid,n.ordinal,n.state,t.value AS lemma,l.raw_sha256
                FROM r5.native_review n JOIN r4.sense_link s ON s.sid=n.sid AND s.ordinal=n.ordinal
                JOIN r4.lexical_text t ON t.lid=s.lid AND t.kind='lemma' JOIN r4.lexeme l ON l.id=s.lid
                WHERE n.qid=? AND t.locale=? ORDER BY n.sid,n.ordinal''',(row['qid'],locale),20)
            row['external_evidence_refs']=r5.bounded(db,'''SELECT c.ili,c.state,c.taxon_context,f.sense,f.entry,f.form_id,f.form,f.pos
                FROM r5.cili_review c JOIN r4.cygnet_form f ON f.ili=c.ili WHERE c.qid=? AND f.locale=?
                ORDER BY c.ili,f.sense,f.form_id''',(row['qid'],locale),20)
    return {'profile':PROFILE,**FLAGS,'scope':'CANDIDATES_NOT_TRUE_LACUNAE','locale':locale,'priority':priority,'rows':page['rows'],'next_after':page['rows'][-1]['qid'] if page['truncated'] else None}
