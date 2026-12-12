from contextlib import closing
import bz2, json, sqlite3, tempfile, unittest, hashlib, zlib
from pathlib import Path
from dik import capitalisation_r4 as f

def stmt(q='Q89',rank='normal'):
    return {'rank':rank,'mainsnak':{'property':'P5137','snaktype':'value','datavalue':{'type':'wikibase-entityid','value':{'entity-type':'item','id':q,'numeric-id':int(q[1:])}}},'references':[{'hash':'proof'}]}
def record(lid='L15282'):
    return {'id':lid,'type':'lexeme','language':'Q150','lexicalCategory':'Q1084','lemmas':{'fr':{'language':'fr','value':'pomme'}},'forms':[{'id':lid+'-F1','representations':{'fr':{'language':'fr','value':'pommes'}},'grammaticalFeatures':['Q146786']}],'senses':[{'id':lid+'-S1','glosses':{'fr':{'language':'fr','value':'fruit'}},'claims':{'P5137':[stmt(),stmt('Q12'),stmt('Q404'),stmt('Q89','deprecated')]}}]}
class Collection:
    def identity(self,q):return (int(q[1:]),'IDENTITY_NOT_FOUND' if q=='Q404' else 'FOUND',None)
    def code_state(self,c):return 'COMPILED' if c=='fr' else 'NOT_COMPILED'
    def observation(self,q,c):return {'state':'NO_PREFERRED_LABEL' if q==89 else 'LABEL_FOUND'}
class R4(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.d=Path(self.temp.name);self.db=sqlite3.connect(':memory:');self.addCleanup(self.db.close);self.db.executescript(f.SCHEMA)
    def dump(self,items):
        p=self.d/'lexemes.bz2';p.write_bytes(bz2.compress((' [\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in items)+'\n]\n').encode()));return p
    def test_native(self):
        r=record(); p=self.dump([r]);a=list(f.native_records(p));self.assertEqual(a[0][0],r)
    def test_missing_close(self):
        p=self.d/'bad';p.write_text('[\n'+json.dumps(record()));self.assertRaises(ValueError,list,f.native_records(p))
    def test_trailing_data(self):
        p=self.d/'bad';p.write_text('[\n'+json.dumps(record())+'\n]\n{}');self.assertRaises(ValueError,list,f.native_records(p))
    def test_nonlexeme(self):self.assertRaises(ValueError,list,f.native_records(self.dump([{'id':'Q89'}])))
    def test_invalid_target(self):
        s=stmt();s['mainsnak']['datavalue']['value']['numeric-id']=90;self.assertEqual(f.target_q(s),(None,'INVALID_TARGET'))
    def test_deprecated(self):self.assertEqual(f.target_q(stmt(rank='deprecated')),('Q89','DEPRECATED'))
    def test_novalue(self):self.assertEqual(f.target_q({'mainsnak':{'property':'P5137','snaktype':'novalue'}}),(None,'NON_VALUE_OR_INVALID_SNAK'))
    def test_index(self):
        r=record();z=f.index_lexemes(self.db,self.dump([r]),Collection(),{'Q12':'Q90'});self.assertEqual(z['counts']['P5137_statements'],4);self.assertEqual(z['counts']['forms'],1);self.assertEqual(z['counts']['senses'],1);self.assertEqual(z['distinct_targets_checked'],3)
        rows=self.db.execute('SELECT original_qid,canonical_qid,state FROM sense_link ORDER BY ordinal').fetchall();self.assertEqual(rows,[('Q89','Q89','EXPLICIT_CANONICAL_CANDIDATE'),('Q12','Q90','EXPLICIT_R2_CORRECTED_CANDIDATE'),('Q404',None,'TARGET_NOT_IN_V6'),('Q89',None,'DEPRECATED')]);self.assertEqual(json.loads(zlib.decompress(self.db.execute('SELECT raw_zlib FROM lexeme').fetchone()[0])),r)
        self.assertIn('proof',self.db.execute('SELECT statement FROM sense_link').fetchone()[0])
    def test_raw_only(self):
        r=record();r['forms'][0]['id']='invalid';z=f.index_lexemes(self.db,self.dump([r]),Collection(),{});self.assertFalse(z['projection_complete']);self.assertEqual(self.db.execute('SELECT projection_state FROM lexeme').fetchone()[0],'RAW_ONLY_REVIEW')
    def test_duplicate(self):self.assertRaises(sqlite3.IntegrityError,f.index_lexemes,self.db,self.dump([record(),record()]),Collection(),{})
    def test_review_and_survey(self):
        links=[{'ili':'i1','qid':q,'publication_authorized':False,'semantic_equivalence_approved':False,'status':'REVIEW_REQUIRED','evidence':[{}]} for q in ('Q89','Q90')];g={'links':links,'unresolved_ili':[{}],'counts':{'source_observations':2}}
        self.assertEqual(f.index_r2(self.db,g)['multiple_qids'],1);self.db.execute('INSERT INTO cygnet_form VALUES(?,?,?,?,?,?,?,?,?)',('i1',1,2,3,4,'fr','NOUN','pomme',0));f.index_lexemes(self.db,self.dump([record()]),Collection(),{'Q12':'Q90'});self.db.executescript(f.INDEXES);s=f.survey(self.db,Collection());self.assertEqual(s['pairs'],2);self.assertEqual(s['by_locale']['fr'],{'NO_PREFERRED_LABEL':1,'LABEL_FOUND':1});self.assertEqual(self.db.execute('SELECT lexeme_lemmas,cygnet_forms FROM candidate_gap WHERE qid=?',('Q89',)).fetchone(),(1,1))
    def test_approval_refused(self):self.assertRaises(ValueError,f.index_r2,self.db,{'links':[{'publication_authorized':True}]})
    def test_query_and_integrity(self):
        dbpath=self.d/'linguistic.sqlite';f.index_lexemes(self.db,self.dump([record()]),Collection(),{});self.db.executescript(f.INDEXES)
        with closing(sqlite3.connect(dbpath)) as dst, dst:self.db.backup(dst)
        report={'profile':f.PROFILE,'status':'CANDIDATE_INDEX_COMPLETE','source_sha1':'sample','index_bytes':dbpath.stat().st_size,'index_sha256':f.a.sha(dbpath),**f.FLAGS};f.write_json(self.d/'report.json',report);f.write_json(self.d/'manifest.json',{'profile':f.PROFILE,'files':{'report.json':f.a.sha(self.d/'report.json'),'linguistic.sqlite':report['index_sha256']},**f.FLAGS});self.assertEqual(f.verify(self.d,full=True),report);q=f.query(self.d,lexeme='L15282-S1',native=True);self.assertEqual(q['native_record']['id'],'L15282');self.assertFalse(q['publication_authorized']);self.assertEqual(len(f.query(self.d,term='POMMES')['lexical_matches']['rows']),1);self.assertRaises(ValueError,f.query,self.d,qid='Q89',term='pomme')
        with dbpath.open('r+b') as h:h.seek(-1,2);b=h.read(1);h.seek(-1,2);h.write(bytes([b[0]^1]))
        self.assertRaises(ValueError,f.verify,self.d,True)
if __name__=='__main__':unittest.main()
