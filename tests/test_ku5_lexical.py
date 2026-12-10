from dik import ku5_lexical as k
import json, sqlite3, tempfile, unittest, hashlib
from contextlib import closing
from pathlib import Path
D2="\nCREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT NOT NULL);\nCREATE TABLE IF NOT EXISTS q(qid TEXT PRIMARY KEY);\nCREATE TABLE IF NOT EXISTS anchor(language TEXT NOT NULL,lemma_key TEXT NOT NULL,state TEXT NOT NULL DEFAULT 'PENDING',candidate_json TEXT,PRIMARY KEY(language,lemma_key));\nCREATE TABLE IF NOT EXISTS q_anchor(qid TEXT NOT NULL,language TEXT NOT NULL,lemma_key TEXT NOT NULL,label TEXT NOT NULL,PRIMARY KEY(qid,language));\nCREATE INDEX IF NOT EXISTS qa_anchor ON q_anchor(language,lemma_key);\nCREATE TABLE IF NOT EXISTS source(source_id INTEGER PRIMARY KEY,descriptor TEXT NOT NULL,state TEXT NOT NULL DEFAULT 'PENDING',compressed_sha256 TEXT);\nCREATE TABLE IF NOT EXISTS hit(language TEXT NOT NULL,lemma_key TEXT NOT NULL,source_id INTEGER NOT NULL,source_line INTEGER NOT NULL,index_row TEXT NOT NULL,proof_json TEXT,PRIMARY KEY(language,lemma_key,source_id,source_line));\nCREATE INDEX IF NOT EXISTS hit_source ON hit(source_id,source_line);\nCREATE TABLE IF NOT EXISTS entry(source_id INTEGER NOT NULL,source_line INTEGER NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(source_id,source_line));\nCREATE TABLE IF NOT EXISTS rejected_locator(source_id INTEGER NOT NULL,source_line INTEGER NOT NULL,reason TEXT NOT NULL,diagnostic_json TEXT NOT NULL,PRIMARY KEY(source_id,source_line));\n"
D3='CREATE TABLE meta(k TEXT PRIMARY KEY,v TEXT NOT NULL); CREATE TABLE q(qid TEXT PRIMARY KEY); CREATE TABLE candidate(qid TEXT NOT NULL,word_language TEXT NOT NULL,source_id INTEGER NOT NULL,source_line INTEGER NOT NULL,sense_ordinal INTEGER NOT NULL,review TEXT NOT NULL,payload TEXT NOT NULL,PRIMARY KEY(qid,word_language,source_id,source_line,sense_ordinal)); CREATE TABLE anchor(qid TEXT NOT NULL,word_language TEXT NOT NULL,state TEXT NOT NULL,entry_count INTEGER NOT NULL,rejected_count INTEGER NOT NULL,PRIMARY KEY(qid,word_language)); CREATE INDEX review_idx ON candidate(review);'
def put(p,x):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(k.enc(x),encoding='utf-8'); return desc(p)
def desc(p):return {'path':p.name,'bytes':p.stat().st_size,'sha256':'sha256:'+k.sha(p)}
def fixture(root, bad_sense=False, bad_link=False):
    reg={'format':k.FORMAT,**k.FLAGS,'scope':{'light':2,'kon':2,'union':3},'source_sha1':'a'*40,'ku1_indices':{},'sources':{x:{'root':str(root/x),'indices':{}} for x in ('ku4c','ku4d2','ku4d3')}}
    for reader,extra in [('light','Q2'),('kon','Q3')]:
        qs=['Q1',extra]; ku1='sha256:'+'1'*64;reg['ku1_indices'][reader]=ku1
        base={'reader':reader,'mapping_policy':'accepted_exact_only' if reader=='light' else 'candidate_exact_only','scope_count':2,'ku1_index_sha256':ku1,**k.FLAGS}
        c=root/'ku4c'/reader;d=root/'ku4d2'/reader;o=root/'ku4d3'/reader;d.mkdir(parents=True);o.mkdir(parents=True)
        shards={}
        for q in qs:
            b=f'{int(q[1:]):03}';shards[b]=put(c/f'q-{b}.json',{'format':'koa.lexical-evidence-shard/1','reader':reader,**k.FLAGS,'records':{q:{'qid':q,'native_senses':[],'external_candidates':[],'lexical_context':{},**k.FLAGS}}})
        ch=put(c/'index.json',{**base,'format':'koa.lexical-evidence-index/1','provenance':{'generation':{'source_sha1':'a'*40}},'shards':shards})['sha256'];reg['sources']['ku4c']['indices'][reader]=ch
        p=d/'kaikki-candidates.sqlite';prov={'generation':'fixture'};proof=k.enc({'evidence':{'payload_json':'{}'},'interpretation':'UNQUALIFIED_EXISTING_EVIDENCE'});senses=[{'glosses':['lawyer'],'wikidata':['Q1']},{'glosses':['fruit'],'wikidata':['Q9']}];entry={'state':'OBSERVED_RAW_ENTRY','source_id':1,'source_line':2,'word_language':'fr','edition':'en','raw_line_sha256':'a'*64,'entry':{'word':'avocat','lang_code':'fr','pos':'noun','senses':senses,'translations':[{'code':'en','word':'lawyer'}]},**k.FLAGS}
        with closing(sqlite3.connect(p)) as db,db:
            db.executescript(D2);db.executemany('INSERT INTO q VALUES (?)',[(q,) for q in qs]);db.execute('INSERT INTO meta VALUES (?,?)',('identity',k.enc(prov)));db.execute("INSERT INTO q_anchor VALUES ('Q1','fr','avocat','avocat')");db.execute("INSERT INTO anchor VALUES ('fr','avocat','HITS',NULL)");db.execute("INSERT INTO source VALUES (1,'{}','COMPLETE','abc')");db.execute("INSERT INTO hit VALUES ('fr','avocat',1,2,'{}',?)",(proof,));db.execute("INSERT INTO hit VALUES ('fr','avocat',1,3,'{}',NULL)");db.execute("INSERT INTO rejected_locator VALUES (1,3,'mismatch','{}')");db.execute('INSERT INTO entry VALUES (1,2,?)',(k.enc(entry),))
        dbase=desc(p);dh=put(d/'index.json',{**base,'format':'koa.kaikki-evidence-index/2','ku4c_index_sha256':ch,'database':dbase,'provenance':prov,'summary':{'unique_raw_entries':1,'unique_rejected_locators':1,'unique_anchors':1}})['sha256'];reg['sources']['ku4d2']['indices'][reader]=dh
        identity={**base,'format':'koa.ku4d3/1','ku4c_index_sha256':ch,'ku4d2_index_sha256':dh,'ku4d2_database_sha256':dbase['sha256'],'source_projection_path':str(d),'semantic_policy':'review clues only; no automatic admission'}
        if bad_link:identity['ku4d2_index_sha256']='sha256:'+'0'*64
        p=o/'kaikki-review.sqlite'
        with closing(sqlite3.connect(p)) as db,db:
            db.executescript(D3);db.executemany('INSERT INTO q VALUES (?)',[(q,) for q in qs]);db.execute('INSERT INTO meta VALUES (?,?)',('identity',k.enc(identity)));db.execute("INSERT INTO anchor VALUES ('Q1','fr','HITS',1,1)")
            for i,sense in enumerate(senses):
                review='EXPLICIT_Q_REVIEW' if i==0 else 'CONFLICT_OR_AMBIGUITY';x={'q':'Q1','word_language':'fr','edition':'en','source_id':1,'source_line':2,'sense_ordinal_zero_based':i,'review':review,'raw_line_sha256':'a'*64,'sense_sha256':hashlib.sha256(k.enc(sense).encode()).hexdigest() if not bad_sense else '0'*64,'existing_enrichment_evidence_present':True,'existing_enrichment_evidence_sha256':hashlib.sha256(proof.encode()).hexdigest(),**k.FLAGS};db.execute('INSERT INTO candidate VALUES (?,?,?,?,?,?,?)',('Q1','fr',1,2,i,review,k.enc(x)))
        reg['sources']['ku4d3']['indices'][reader]=put(o/'index.json',{**identity,'database':desc(p),'summary':{'counts':{'sense_observations':2}}})['sha256']
    f=root/'generation.json';put(f,reg);return f,k.sha(f)

class Tests(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.reg,self.digest=fixture(self.root)
    def book(self,reader='light'):return k.LexicalBook(self.reg,self.digest,reader)
    def test_verify_and_provenance(self):
        with self.book() as b:
            self.assertEqual(b.verify_all()['candidate_observations'],2);r=b.consult('Q1','fr');self.assertEqual(r['anchor']['rejected_count'],1);self.assertEqual(len(r['kaikki']),2);a=r['kaikki'][0];self.assertEqual(a['original_sense']['glosses'],['lawyer']);self.assertIsNone(a['gloss_locale']);self.assertFalse(a['entry_context_is_sense_assignment']);self.assertFalse(a['semantic_equivalence_approved']);self.assertEqual(a['review_evidence']['review'],'EXPLICIT_Q_REVIEW');self.assertEqual(r['kaikki'][1]['review_evidence']['review'],'CONFLICT_OR_AMBIGUITY');self.assertIsNotNone(a['existing_enrichment_evidence'])
    def test_pagination(self):
        with self.book() as b:
            a=b.consult('Q1','fr',limit=1);z=b.consult('Q1','fr',limit=1,offset=a['next_offset']);self.assertEqual(z['kaikki'][0]['original_sense']['glosses'],['fruit']);self.assertIsNone(z['next_offset'])
    def test_review_filter(self):
        with self.book() as b:self.assertEqual(len(b.consult('Q1','fr',review='CONFLICT_OR_AMBIGUITY')['kaikki']),1)
    def test_reader_scope(self):
        with self.book() as b:self.assertEqual(b.consult('Q3','fr')['state'],'OUTSIDE_PINNED_SCOPE');self.assertIsNone(b.consult('Q2','fr')['anchor'])
        with self.book('kon') as b:self.assertEqual(b.consult('Q2','fr')['state'],'OUTSIDE_PINNED_SCOPE');self.assertEqual(b.consult('Q1','fr')['mapping_policy'],'candidate_exact_only')
    def test_language(self):
        with self.book() as b:self.assertEqual(b.consult('Q1','en')['kaikki'],[])
    def test_inputs(self):
        with self.book() as b:
            for q,l,kw in [('KQ1','fr',{}),('Q01','fr',{}),('Q1','xx',{}),('Q1','fr',{'limit':26}),('Q1','fr',{'review':'accepted'})]:
                with self.assertRaises(ValueError):b.consult(q,l,**kw)
    def test_registry_tamper(self):
        with self.reg.open('ab') as f:f.write(b' ')
        with self.assertRaises(ValueError):self.book()
    def test_index_tamper(self):
        p=self.root/'ku4d3/light/index.json';p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaises(ValueError):self.book()
    def test_database_tamper(self):
        p=self.root/'ku4d2/light/kaikki-candidates.sqlite';p.write_bytes(p.read_bytes()+b' ')
        with self.assertRaises(ValueError):self.book()
    def test_shard_tamper(self):
        p=self.root/'ku4c/light/q-001.json';p.write_bytes(p.read_bytes()+b' ')
        with self.book() as b:
            with self.assertRaises(ValueError):b.consult('Q1','fr')
    def test_readonly_and_close(self):
        with self.book() as b:
            with self.assertRaises(sqlite3.OperationalError):b.raw.execute("DELETE FROM q")
        with self.assertRaises(ValueError):b.consult('Q1','fr')
    def test_wal_rejected(self):
        p=self.root/'ku4d2/light/kaikki-candidates.sqlite-wal';p.write_bytes(b'not checkpointed')
        with self.assertRaises(ValueError):self.book()
    def test_cross_generation(self):
        self.reg,self.digest=fixture(self.root/'bad',bad_link=True)
        with self.assertRaises(ValueError):self.book()
    def test_sense_digest(self):
        self.reg,self.digest=fixture(self.root/'bad',bad_sense=True)
        with self.book() as b:
            with self.assertRaises(ValueError):b.consult('Q1','fr')
    def test_cached_record_isolation(self):
        with self.book() as b:
            r=b.consult('Q1','fr');r['ku4c']['native_senses'].append('invalid');self.assertEqual(b.consult('Q1','fr')['ku4c']['native_senses'],[])
if __name__=='__main__':unittest.main()
