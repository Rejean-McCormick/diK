from contextlib import closing
import json, tempfile, unittest, sqlite3, hashlib, subprocess
from pathlib import Path
from dik import local_federation_r1 as r
from dik import cygnet_bridge as b

class R1(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
    def test_inventory_no_scan(self):
        p=self.root/'a';p.write_text('abc'); out=r.inventory({'x':p,'y':self.root/'missing'})
        self.assertEqual(out['resources']['x']['bytes'],3);self.assertEqual(out['resources']['y']['state'],'ABSENT');self.assertFalse(out['source_authority_granted'])
    def test_formats(self):
        self.assertEqual(r.parse_fields(['Q5','Q6','Q5','bad'],'i1'),(['Q5','Q6'],['NON_SCALAR_WIKIDATA','UNSUPPORTED_VALUE_RETAINED']))
        self.assertEqual(r.parse_fields('Q5',None),(['Q5'],['NO_VALID_ILI']))
        self.assertEqual(r.parse_fields({'id':'Q5'},'i1')[0],[])
    def test_indexed_refuses_scan(self):
        db=sqlite3.connect(':memory:');self.addCleanup(db.close);db.row_factory=sqlite3.Row;db.execute('CREATE TABLE t(x INTEGER)')
        with self.assertRaises(ValueError):r.indexed(db,'SELECT x FROM t WHERE x=?',(1,))
        db.execute('CREATE INDEX ix ON t(x)');db.execute('INSERT INTO t VALUES (1)');self.assertEqual(r.indexed(db,'SELECT x FROM t WHERE x=?',(1,)),[{'x':1}])
    def test_pinned_exceptions(self):
        repo=self.root/'repo';repo.mkdir();subprocess.run(['git','init','-q',str(repo)],check=True)
        (repo/'.gitattributes').write_bytes(b'*.yaml text eol=lf\n')
        name='src/yaml/noun.test.yaml'; f=repo/name;f.parent.mkdir(parents=True);f.write_bytes(b'00000001-n:\r\n  wikidata: [Q5, Q6]\r\n  ili: i1\r\n00000002-n:\r\n  wikidata: Q7\r\n  ili: null\r\n')
        b.git(repo,'add','.');b.git(repo,'-c','user.name=T','-c','user.email=t@x.test','commit','-qm','fixture');commit=b.git(repo,'rev-parse','HEAD').decode().strip()
        blob=b.git(repo,'show',commit+':'+name)
        self.assertNotEqual(f.read_bytes(),blob)  # CRLF worktree vs normalized Git blob
        ref={'oewn_commit':commit,'source_files':{name:hashlib.sha256(blob).hexdigest()},'parse_issues':{'INVALID_OR_UNSUPPORTED_WIKIDATA_FIELD':1,'NO_VALID_ILI':1}}
        out=r.exceptions(repo,ref);self.assertEqual(len(out['rows']),2);self.assertEqual(len(out['additional_explicit_candidates']),2);self.assertFalse(out['additional_explicit_candidates'][0]['publication_authorized'])
        ref['source_files'][name]='0'*64
        with self.assertRaises(ValueError):r.exceptions(repo,ref)
    def test_redirects(self):
        raw=self.root/'api.json';raw.write_text(json.dumps({'query':{'redirects':[{'from':'Q1','to':'Q2'},{'from':'Q2','to':'Q5'}]}}));output=self.root/'events.jsonl'
        class C:
            def identity(self,q):return (0,'FOUND',None)
        out=r.redirect_candidates(raw,output,C());self.assertEqual(out[0]['terminal_target'],'Q5');self.assertFalse(out[0]['publication_authorized'])
    def test_xml(self):
        xml=self.root/'wiki.xml';raw=b'<page><title>Test</title><ns>0</ns><id>1</id><revision><id>2</id><text>Hello</text></revision></page>';xml.write_bytes(raw);st=xml.stat()
        sig={'path':str(xml.resolve()),'bytes':st.st_size,'mtime_ns':st.st_mtime_ns,'head_tail_sha256':hashlib.sha256(raw+raw).hexdigest(),'hash_scope':'FIRST_AND_LAST_MIB_ONLY'}
        page={'page_id':1,'latest_revision':2,'redirect':0,'ns':0,'offset_records':[{'byte_offset':0,'byte_length':len(raw),'namespace':0,'revision_id':'2','is_redirect':0}]}
        self.assertEqual(r.article_excerpt({'wiki_xml':xml},page,sig)['wikitext_excerpt'],'Hello')
        page['latest_revision']=3
        with self.assertRaises(ValueError):r.article_excerpt({'wiki_xml':xml},page,sig)
    def test_paths_no_collision(self):
        p=r.paths({'encyk':str(self.root/'EncyK'),'refs':str(self.root/'refs')})
        self.assertEqual(p['cygnet'],self.root/'EncyK'/'10_sources/lexical/cygnet/2026.05.12')
        self.assertEqual(p['ref_cygnet'],self.root/'refs'/'cygnet')
    def test_compact_and_wiki(self):
        compact=self.root/'compact.sqlite'; wiki=self.root/'wiki.sqlite'; direct=self.root/'direct.sqlite'
        with closing(sqlite3.connect(compact)) as db, db:
            db.executescript("CREATE TABLE meta(key TEXT,value TEXT); INSERT INTO meta VALUES('schema_version','encyklopedia-wikidata-compact-index/v1'),('complete','1'); CREATE TABLE entity(id INTEGER PRIMARY KEY,wid TEXT UNIQUE,kind TEXT,label_fr TEXT,label_en TEXT,label_mul TEXT,description_fr TEXT,description_en TEXT); INSERT INTO entity VALUES(5,'Q5','item','humain','human',NULL,NULL,NULL); CREATE TABLE entity_edge(subject_id INTEGER,property_id INTEGER,target_id INTEGER,statement_count INTEGER,best_rank INTEGER); CREATE INDEX ixedge ON entity_edge(subject_id,property_id,target_id); INSERT INTO entity_edge VALUES(5,31,1,1,1);")
        with closing(sqlite3.connect(wiki)) as db, db:
            db.executescript("CREATE TABLE wiki_qid(page_id INTEGER PRIMARY KEY,qid TEXT); CREATE INDEX ixqid ON wiki_qid(qid); INSERT INTO wiki_qid VALUES(12,'Q5'); CREATE TABLE wiki_pages(page_id INTEGER PRIMARY KEY,title TEXT,latest_revision INTEGER,redirect INTEGER,ns INTEGER); INSERT INTO wiki_pages VALUES(12,'Human',20,0,0);")
        with closing(sqlite3.connect(direct)) as db, db:
            db.executescript("CREATE TABLE v21_meta(name TEXT,value TEXT); INSERT INTO v21_meta VALUES('complete','true'); CREATE TABLE pages(page_id INTEGER PRIMARY KEY,byte_offset INTEGER,byte_length INTEGER,namespace INTEGER,title TEXT,revision_id TEXT,is_redirect INTEGER); INSERT INTO pages VALUES(12,100,400,0,'Human','20',0);")
        self.assertEqual(r.compact(compact,'Q5')['aggregated_edges']['P31']['rows'][0]['target_id'],1)
        self.assertEqual(r.compact(compact,'Q99')['state'],'NOT_FOUND')
        self.assertEqual(r.wikipedia({'wiki_sql':wiki,'wiki_direct':direct},'Q5')['pages'][0]['offset_records'][0]['byte_offset'],100)
