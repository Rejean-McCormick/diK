from contextlib import closing
import hashlib,json,sqlite3,tempfile,unittest
from pathlib import Path
from dik import qualification_r5 as f,capitalisation_r4 as r4

def stmt(q,rank='normal',qualifiers=None):
    s={'rank':rank,'mainsnak':{'property':'P5137','snaktype':'value','datavalue':{'type':'wikibase-entityid','value':{'entity-type':'item','id':q,'numeric-id':int(q[1:])}}},'references':[{'hash':'proof'}]}
    if qualifiers:s['qualifiers']=qualifiers
    return s

def row(sid='L1-S1',ordinal=0,q='Q89',state='EXPLICIT_CANONICAL_CANDIDATE',rank='normal',qualifiers=None):
    return dict(sid=sid,lid=sid.split('-')[0],ordinal=ordinal,original_qid=q,canonical_qid=q if state in f.ACTIVE else None,rank=rank,state=state,statement=json.dumps(stmt(q,rank,qualifiers)))

class R5(unittest.TestCase):
    def test_native(self):self.assertEqual(f.qualify_group([row()])[0][3],f.OK)
    def test_duplicate(self):self.assertEqual([x[3] for x in f.qualify_group([row(),row(ordinal=1)])],[f.OK,f.OK])
    def test_competing(self):self.assertEqual({x[3] for x in f.qualify_group([row(),row(ordinal=1,q='Q90')])},{'MULTIPLE_ACTIVE_TARGETS'})
    def test_unresolved(self):self.assertEqual(f.qualify_group([row(),row(ordinal=1,state='TARGET_NOT_IN_V6')])[0][3],'OTHER_ACTIVE_STATEMENT_UNRESOLVED')
    def test_deprecated(self):self.assertEqual([x[3] for x in f.qualify_group([row(),row(ordinal=1,q='Q90',state='DEPRECATED',rank='deprecated')])],[f.OK,'HISTORICAL_DEPRECATED'])
    def test_qualifiers(self):self.assertEqual(f.qualify_group([row(qualifiers={'P1':[{}]})])[0][3],'SCOPED_OR_INCONSISTENT_STATEMENT')
    def test_wrong_rank(self):
        r=row();r['rank']='preferred';self.assertEqual(f.qualify_group([r])[0][3],'SCOPED_OR_INCONSISTENT_STATEMENT')
    def test_corrected(self):
        r=row(state='EXPLICIT_R2_CORRECTED_CANDIDATE');r['canonical_qid']='Q90';self.assertEqual(f.qualify_group([r])[0],('L1-S1',0,'Q90',f.OK))
    def fixture(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);root=Path(t.name);src=root/'r4';src.mkdir();p=src/'linguistic.sqlite'
        with closing(sqlite3.connect(p)) as db, db:
            db.executescript(r4.SCHEMA)
            for lid in ('L1','L2'):
                db.execute('INSERT INTO lexeme VALUES(?,?,?,?,?,?,?)',(lid,'Q150','Q1084',int(lid[1:]),'raw-sha',b'abc','PROJECTED'))
                db.execute('INSERT INTO lexical_text VALUES(?,?,?,?,?,?)',(lid,lid,'lemma','fr','pomme','pomme'))
            for rr in [row(),row(ordinal=1),row('L1-S2',q='Q90'),row('L2-S1',q='Q92'),row('L2-S1',ordinal=1,q='Q93')]:
                db.execute('INSERT INTO sense_link VALUES(?,?,?,?,?,?,?,?)',tuple(rr[k] for k in ('sid','lid','ordinal','original_qid','canonical_qid','rank','state','statement')))
            for ili,q in [('i1','Q89'),('i1','Q90'),('i2','Q92')]:db.execute('INSERT INTO cili_link VALUES(?,?,?,?)',(ili,q,'CANDIDATE','{}'))
            db.execute('INSERT INTO review_qid VALUES(?,?,?)',('Q90',1,'{}'));db.execute('INSERT INTO review_queue VALUES(?,?,?)',('MULTIPLE_QIDS','i1','[]'))
            db.execute('INSERT INTO cygnet_form VALUES(?,?,?,?,?,?,?,?,?)',('i1',1,2,3,4,'fr','NOUN','pomme',0))
            db.execute('INSERT INTO review_queue VALUES(?,?,?)',('MISSING_ILI','0',json.dumps({'oewn_synset':'00000001-n'})))
            db.execute('INSERT INTO review_synset VALUES(?,?)',('00000001-n',json.dumps({'gloss':'fixture'})))
            for q,ls,cy,state in [('Q89',1,1,'NO_PREFERRED_LABEL'),('Q90',1,1,'LABEL_FOUND'),('Q92',1,0,'NO_PREFERRED_LABEL'),('Q93',1,0,'NOT_COMPILED'),('Q94',0,1,'NO_PREFERRED_LABEL')]:
                db.execute('INSERT INTO candidate_gap VALUES(?,?,?,?,?)',(q,'fr',ls,cy,state))
            db.executescript(r4.INDEXES)
        report={'profile':r4.PROFILE,'status':'CANDIDATE_INDEX_COMPLETE','source_sha1':'sample','index_bytes':p.stat().st_size,'index_sha256':f.sha(p),**r4.FLAGS}
        r4.write_json(src/'report.json',report);r4.write_json(src/'manifest.json',{'profile':r4.PROFILE,'files':{'report.json':f.sha(src/'report.json'),'linguistic.sqlite':f.sha(p)},**r4.FLAGS})
        return src,root/'r5'
    def test_build_query(self):
        src,root=self.fixture();before=f.sha(src/'linguistic.sqlite');report,dest=f.build(src,root);s=report['qualification'];self.assertEqual(s['native_statements'][f.OK],3);self.assertEqual(s['native_distinct_senses'],2);self.assertEqual(s['supply_pairs'],5);self.assertEqual(s['external_pairs']['MULTIPLE_QIDS_REVIEW'],2);self.assertEqual(s['external_taxon_context_pairs'],1)
        q=f.query(dest,src,'Q89');self.assertEqual(len(q['native_attestations']['rows']),2);self.assertEqual(q['supply']['rows'][0]['native_lemmas'],1);self.assertEqual(q['native_attestations']['rows'][0]['statement']['references'][0]['hash'],'proof');self.assertEqual(q['external_review_forms']['rows'][0]['state'],'MULTIPLE_QIDS_REVIEW');self.assertFalse(q['publication_authorized']);self.assertEqual(f.sha(src/'linguistic.sqlite'),before)
        self.assertEqual(f.query(dest,src,'Q92')['native_attestations']['rows'],[]);self.assertEqual(f.query(dest,src,'Q89','en')['native_attestations']['rows'],[])
        self.assertEqual(f.review_batch(dest,src)['rows'][0]['qid'],'Q89');self.assertEqual(f.review_batch(dest,src,priority='EXTERNAL_REVIEW_AVAILABLE')['rows'][0]['qid'],'Q94')
        d=f.identity_reviews(dest,src);self.assertEqual(len(d['multiple_or_selected_ili']),1);self.assertEqual(len(d['multiple_or_selected_ili'][0]['candidates']),2);self.assertEqual(d['missing_ili'][0]['oewn_context']['gloss'],'fixture');self.assertEqual(f.identity_reviews(dest,src,'i2')['missing_ili'],[])
        self.assertEqual(f.build(src,root)[1],dest);self.assertEqual(f.verify(dest,src,True),report)
        with f.open_evidence(dest,src) as db:
            with self.assertRaises(sqlite3.OperationalError):db.execute('DELETE FROM r4.lexeme')
            with self.assertRaises(sqlite3.OperationalError):db.execute('DELETE FROM native_review')
    def test_tamper(self):
        src,root=self.fixture();_,dest=f.build(src,root);p=dest/'qualification.sqlite'
        with p.open('r+b') as h:h.seek(-1,2);b=h.read(1);h.seek(-1,2);h.write(bytes([b[0]^1]))
        with self.assertRaises(ValueError):f.verify(dest,src,True)
    def test_source_tamper(self):
        src,root=self.fixture();_,dest=f.build(src,root);p=src/'linguistic.sqlite'
        with p.open('ab') as h:h.write(b'x')
        with self.assertRaises(ValueError):f.query(dest,src,'Q89')
    def test_no_overwrite(self):
        src,root=self.fixture();self.assertRaises(ValueError,f.build,src,src/'r5')
if __name__=='__main__':unittest.main()
