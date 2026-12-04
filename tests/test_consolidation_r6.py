import json,sqlite3,unittest
from unittest.mock import patch
from pathlib import Path
from dik import consolidation_r6 as f,qualification_r5 as r5
from test_qualification_r5 import R5 as Fixture

class R6(unittest.TestCase):
    def fixture(self):
        # Reuse actual R5 regression fixture, with original native and CILI observations.
        fx=Fixture();self.addCleanup(fx.doCleanups);src4,root=fx.fixture();_,src5=r5.build(src4,root)
        out=root.parent/'r6';res,dest=f.build(src4,src5,out);return src4,src5,res,dest,out
    def test_exact_merge_and_proofs(self):
        a,b,res,d,_=self.fixture()
        s=res['consolidation'];self.assertEqual(s['native_evidence_rows'],3);self.assertEqual(s['native_review_evidence_rows'],2);self.assertEqual(s['external_evidence_rows'],2)
        self.assertEqual(s['total_evidence_rows'],7);self.assertEqual(s['pairs'],5)
        with f.open_index(d,a,b) as db:
            rows=f.surfaces(db,'Q89','fr',10)['rows'];self.assertEqual(len(rows),1);self.assertEqual(rows[0]['value'],'pomme');self.assertEqual(rows[0]['native_count'],2);self.assertEqual(rows[0]['external_count'],1)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM r4.sense_link').fetchone()[0],5)
            with self.assertRaises(sqlite3.OperationalError):db.execute('DELETE FROM surface')
            with self.assertRaises(sqlite3.OperationalError):db.execute('DELETE FROM r4.lexeme')
        self.assertEqual(f.review_batch(d,a,b,'fr')['rows'][0]['qid'],'Q89');self.assertFalse(res['publication_authorized'])
    def test_no_approval_no_false_gap(self):
        self.assertEqual(f.classify('FOUND','LABEL_FOUND',0,1,0),'DIRECT_V6_PRESENT')
        self.assertEqual(f.classify('FOUND','NO_PREFERRED_LABEL',1,4,0),'NATIVE_ATTESTATION_AVAILABLE')
        self.assertEqual(f.classify('FOUND','NO_PREFERRED_LABEL',0,4,0),'EXTERNAL_REVIEW_AVAILABLE')
        self.assertEqual(f.classify('FOUND','NO_PREFERRED_LABEL',0,0,1),'NATIVE_REVIEW_AVAILABLE')
        self.assertIn('NOT_A_TRUE_LACUNA',f.classify('FOUND','NO_PREFERRED_LABEL',0,0,0))
        self.assertEqual(f.classify('FOUND','NOT_COMPILED',1,0,0),'DIRECT_V6_NOT_COMPARABLE')
        self.assertEqual(f.classify('IDENTITY_NOT_FOUND','NO_PREFERRED_LABEL',1,0,0),'IDENTITY_NOT_AVAILABLE')
    def test_verify_idempotent_and_tamper(self):
        a,b,res,d,out=self.fixture();self.assertEqual(f.build(a,b,out),(res,d));self.assertEqual(f.verify(d,a,b,True),res)
        p=d/'consolidation.sqlite';data=p.read_bytes();p.write_bytes(data[:-1]+bytes([data[-1]^1]))
        with self.assertRaises(ValueError):f.verify(d,a,b,True)
    def test_no_write_in_source(self):
        a,b,_,_,_=self.fixture()
        with self.assertRaises(ValueError):f.build(a,b,b/'child')
    def test_context_and_exact_locale(self):
        a,b,_,d,_=self.fixture()
        class C:
            source={'sha1':'sample'}
            def __init__(self,*x):pass
            def __enter__(self):return self
            def __exit__(self,*x):pass
            def identity(self,q):return 89,'FOUND',None
            def observation(self,s,l):return {'state':'NO_PREFERRED_LABEL'}
            def lookup(self,q,l,allow_mul=False):return {'term':'apple','effective_locale':'en','italic':True}
        with patch.object(f,'Collection',C):
            q=f.consult(d,a,b,{'alpha7':Path('.')},'Q89','fr');self.assertEqual(q['assessment'],'NATIVE_ATTESTATION_AVAILABLE');self.assertEqual(q['v6_display']['effective_locale'],'en');self.assertEqual(len(q['native_proofs']['rows']),2);self.assertEqual(len(q['external_proofs']['rows']),1);self.assertFalse(q['true_lacuna_confirmed'])
            q=f.consult(d,a,b,{'alpha7':Path('.')},'Q89','no');self.assertIn('nb_auxiliary_observations',q);self.assertFalse(q['true_lacuna_confirmed'])
    def test_v5_provenance_list_and_namespace(self):
        from test_operational_v5 import OperationalV5,NS
        from contextlib import closing
        fx=OperationalV5();self.addCleanup(fx.doCleanups);fx.setUp()
        with closing(sqlite3.connect(fx.path)) as db:
            db.execute('UPDATE preferred SET provenance=? WHERE ns=? AND sid=? AND lang=?',(json.dumps([{'source':'one'},{'source':'two'}]),NS,'KQ1001','de'));db.commit()
        rows=f.v5_context(fx.path,'Q8018','de',NS,10)['rows'];self.assertEqual(len(rows),1);self.assertEqual(len(rows[0]['provenance']),2)
        self.assertEqual(f.v5_context(fx.path,'Q8018','de','other',10)['rows'],[])
    def test_pages(self):
        a,b,_,d,_=self.fixture();p=f.review_batch(d,a,b,'fr',limit=1);self.assertEqual(p['next_after'],None)
        self.assertEqual(f.review_batch(d,a,b,'fr',after='Q89')['rows'],[])
        with self.assertRaises(ValueError):f.review_batch(d,a,b,'fr',priority='APPROVED')
if __name__=='__main__':unittest.main()
