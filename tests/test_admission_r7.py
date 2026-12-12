from contextlib import closing
import json,sqlite3,unittest
from pathlib import Path
from unittest.mock import patch
from dik import admission_r7 as f, qualification_r5 as r5, capitalisation_r4 as r4, consolidation_r6 as r6
from test_qualification_r5 import R5
class TestR7(unittest.TestCase):
    def fixture(self):
        fx=R5();self.addCleanup(fx.doCleanups);a,root=fx.fixture()
        with closing(sqlite3.connect(a/'linguistic.sqlite')) as db, db:db.executemany('INSERT INTO target VALUES(?,?)',[(q,'FOUND') for q in ('Q89','Q90','Q92','Q93')])
        rep=r5.read(a/'report.json');rep.update(index_sha256=r5.sha(a/'linguistic.sqlite'),index_bytes=(a/'linguistic.sqlite').stat().st_size);(a/'report.json').unlink();(a/'manifest.json').unlink();r4.write_json(a/'report.json',rep);r4.write_json(a/'manifest.json',{'profile':r4.PROFILE,'files':{'report.json':r5.sha(a/'report.json'),'linguistic.sqlite':rep['index_sha256']},**r4.FLAGS})
        _,b=r5.build(a,root);rep,c=r6.build(a,b,root.parent/'r6');g=f.gen(rep);p,s=f.build(a,b,c,root.parent/'r7');return a,b,c,g,p,s
    def test_native_and_source_immutability(self):
        a,b,c,g,p,s=self.fixture();self.assertEqual(s['native_terms'],2);self.assertEqual(s['native_proofs'],3)
        with f.open_book(p,g) as db:
            self.assertEqual(f.lookup(db,'Q89','fr')['admitted_terms'],['pomme']);self.assertEqual(f.lookup(db,'Q92','fr')['admitted_terms'],[])
            with self.assertRaises(sqlite3.OperationalError):db.execute('DELETE FROM native')
        self.assertEqual(f.build(a,b,c,p.parent.parent)[0],p)
    def test_explicit_rejection_and_revision(self):
        a,b,c,g,p,s=self.fixture();packet=f.dossier(a,b,c,'Q89','fr','pomme');item={'qid':'Q89','locale':'fr','value':'pomme','decision':'REJECT','reason':'fixture external rejection','evidence_hash':packet['evidence_hash'],'previous_id':None}
        with f.open_book(p,g,write=True) as db,db:
            event=f.apply(db,item,packet);self.assertEqual(f.apply(db,item,packet),event)
            self.assertEqual(f.lookup(db,'Q89','fr')['admitted_terms'],['pomme'])
            with self.assertRaises(ValueError):f.apply(db,{**item,'decision':'APPROVE'},packet)
            f.apply(db,{**item,'decision':'APPROVE','previous_id':event},packet);self.assertEqual(db.execute('SELECT COUNT(*) FROM decision').fetchone()[0],2)
    def test_bad_hash_and_scope(self):
        a,b,c,g,p,s=self.fixture();packet=f.dossier(a,b,c,'Q89','fr','pomme');item={'qid':'Q89','locale':'fr','value':'pomme','decision':'APPROVE','reason':'fixture','evidence_hash':'wrong'}
        with f.open_book(p,g,write=True) as db,db:
            with self.assertRaises(ValueError):f.apply(db,item,packet)
            with self.assertRaises(ValueError):f.apply(db,{**item,'evidence_hash':packet['evidence_hash'],'qid':'Q90'},packet)
        with self.assertRaises(ValueError):f.dossier(a,b,c,'Q89','fr','invented')
        with self.assertRaises(ValueError):
            with f.open_book(p,{**g,'source_sha1':'wrong'}):pass
    def test_resolve_order(self):
        a,b,c,g,p,s=self.fixture()
        class C:
            def identity(self,q):return 89,'FOUND',None
            def lookup(self,q,l,allow_mul=False):return {'term':'apple','effective_locale':'en','italic':True}
            def observation(self,s,l):return {'state':'NO_PREFERRED_LABEL'}
        with f.open_book(p,g) as db:
            self.assertEqual(f.resolve(db,C(),'Q89','fr')['selected']['term'],'pomme')
            self.assertTrue(f.resolve(db,C(),'Q89','fi')['selected']['italic'])
        class D(C):
            def observation(self,s,l):return {'state':'LABEL_FOUND','label':'direct'}
        with f.open_book(p,g) as db:self.assertEqual(f.resolve(db,D(),'Q89','fr')['selected']['source'],'V6_DIRECT')
    def test_nonexistent_target_block(self):
        a,b,c,g,p,s=self.fixture()
        with self.assertRaises(ValueError):f.build(a,b,c,a/'child')
if __name__=='__main__':unittest.main()
