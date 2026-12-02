import contextlib
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest
from dik import cygnet_bridge as b

MAIN='''CREATE TABLE synsets(rowid INTEGER PRIMARY KEY,ili TEXT,pos TEXT);
CREATE TABLE languages(rowid INTEGER PRIMARY KEY,code TEXT,name TEXT);
CREATE TABLE entries(rowid INTEGER PRIMARY KEY,language_rowid INTEGER,pos TEXT);
CREATE TABLE forms(rowid INTEGER PRIMARY KEY,entry_rowid INTEGER,form TEXT,rank INTEGER);
CREATE TABLE senses(rowid INTEGER PRIMARY KEY,entry_rowid INTEGER,synset_rowid INTEGER);
CREATE TABLE resources(rowid INTEGER PRIMARY KEY,code TEXT,version TEXT,label TEXT,url TEXT,licence TEXT,citation TEXT);
INSERT INTO synsets VALUES(1,'i1','NOUN'),(2,'i2','NOUN'),(3,NULL,'NOUN');
INSERT INTO languages VALUES(1,'fr','French'),(2,'nb','Bokmal');
INSERT INTO entries VALUES(1,1,'NOUN'),(2,2,'NOUN'),(3,1,'NOUN');
INSERT INTO forms VALUES(1,1,'chat',0),(2,1,'chats',1),(3,2,'katt',0),(4,3,'chat',0);
INSERT INTO senses VALUES(1,1,1),(2,2,1),(3,3,2);
INSERT INTO resources VALUES(1,'wolf','1','WOLF','example','CC BY','citation'),(2,'wolf','2','WOLF','example','OTHER','citation');'''
PROV='''CREATE TABLE prov_tables(rowid INTEGER PRIMARY KEY,name TEXT);
CREATE TABLE prov_resources(rowid INTEGER PRIMARY KEY,code TEXT);
CREATE TABLE provenance(rowid INTEGER PRIMARY KEY,table_rowid INTEGER,item_rowid INTEGER,resource_rowid INTEGER,version TEXT,original_id TEXT);
INSERT INTO prov_tables VALUES(1,'synsets'),(2,'entries'),(3,'senses');
INSERT INTO prov_resources VALUES(1,'wolf');
INSERT INTO provenance VALUES(1,3,1,1,'1','s1'),(2,3,1,1,'2','s2'),(3,3,999,1,'1','orphan');'''
class FakeV6:
    source={'sha1':'a'*40}
    def identity(self,q): return int(q[1:]),'FOUND' if q=='Q5' else 'IDENTITY_NOT_FOUND',None
    def observation(self,sid,code): return {'state':'LABEL_FOUND' if code=='fr' else 'NO_PREFERRED_LABEL'}

def mkdb(path,sql):
    with contextlib.closing(sqlite3.connect(path)) as db: db.executescript(sql); db.commit()

def link(q='Q5',ili='i1'):
    return {'qid':q,'ili':ili,'oewn_synset':'00000001-n','path':'src/yaml/noun.test.yaml','blob_sha256':'a'*64}

def bridge(*links): return {'commit':'b'*40,'files':{},'synsets_scanned':len(links),'issues':{},'links':list(links)}

class Tests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.root=Path(tmp.name)
        self.main=self.root/'cygnet.db'; self.prov=self.root/'provenance.db'
        mkdb(self.main,MAIN); mkdb(self.prov,PROV)
    def test_lookup_multiple_evidence_and_no_fallback(self):
        with b.Cygnet(self.main,self.prov) as c:
            r=c.lookup('i1',['fr','no'])
            self.assertEqual([x['form'] for x in r['observations']],['chat','chats'])
            self.assertEqual([e['resource_matches'][0]['licence'] for e in r['observations'][0]['senses_evidence']],['CC BY','OTHER'])
            self.assertFalse(r['publication_authorized']); self.assertEqual(c.lookup('i9',['fr'])['observations'],[])
            self.assertTrue(c.lookup('i1',['fr'],1)['truncated'])
            with self.assertRaises(ValueError): c.lookup('KQ5',['fr'])
            with self.assertRaises(sqlite3.OperationalError): c.db.execute('DELETE FROM senses')
    def test_conflicts(self):
        with b.Cygnet(self.main,self.prov) as c:
            r=b.qualify(bridge(link(),link('Q6','i1'),link('Q5','i2')),FakeV6(),c)
            self.assertEqual(r['counts'],{'BLOCKED_FOR_REVIEW':3})
            self.assertEqual(r['coverage_by_original_language'],{})
    def test_gap_survey(self):
        with b.Cygnet(self.main,self.prov) as c:
            r=b.qualify(bridge(link()),FakeV6(),c)
            self.assertEqual(r['counts'],{'REVIEW_REQUIRED':1})
            b.lexical_gap_survey(r,FakeV6(),c,['fr','no'])
            self.assertEqual(r['direct_label_gap_survey']['fr']['v6_direct_states'],{'LABEL_FOUND':1})
            self.assertEqual(r['direct_label_gap_survey']['nb']['sample_qids_without_direct_label'],['Q5'])
            self.assertEqual(r['direct_label_gap_survey']['no']['qid_candidates_with_forms'],0)
            self.assertEqual(r['approved_matches'],0)
    def test_absent_ili(self):
        with b.Cygnet(self.main,self.prov) as c:
            r=b.qualify(bridge(link('Q5','i99')),FakeV6(),c)
            self.assertIn('CYGNET_ILI_ABSENT',r['links'][0]['issues'])
    def test_cache_and_corruption(self):
        spec={}
        for name in ('cygnet','provenance'):
            raw=(self.root/(name+'.db')).read_bytes(); p=self.root/(name+'.db.gz'); p.write_bytes(gzip.compress(raw));spec[name]=(b.digest(p),len(raw))
        dest=self.root.parent/(self.root.name+'cache'); self.addCleanup(__import__('shutil').rmtree,dest,True)
        c=b.prepare(self.root,dest,archives=spec);self.assertEqual(c,b.prepare(self.root,dest,archives=spec))
        (c/'cygnet.db').write_bytes(b'bad')
        with self.assertRaises(ValueError): b.prepare(self.root,dest,archives=spec)
    def git_fixture(self,raw):
        repo=self.root/'repo'; repo.mkdir(); subprocess.run(['git','init','-q',str(repo)],check=True)
        (repo/'src/yaml').mkdir(parents=True)
        path=repo/'src/yaml/noun.test.yaml'; path.write_text(raw,encoding='utf-8')
        for ver in ('30','31'): (repo/f'ili-map-pwn{ver}.tab').write_text('i1\t00000001-n\n')
        b.git(repo,'add','.'); b.git(repo,'-c','user.name=Test','-c','user.email=test@example.org','commit','-qm','fixture')
        return repo,path
    def test_pinned_git_and_cili(self):
        repo,path=self.git_fixture('00000001-n:\n  ili: i1\n  wikidata: Q5\n00000002-n:\n  ili: in\n  wikidata: Q8\n')
        path.write_text('uncommitted change')
        data=b.oewn_links(repo);self.assertEqual(len(data['links']),1);self.assertEqual(data['issues'],{'NO_VALID_ILI':1})
        with b.Cygnet(self.main,self.prov) as c:
            r=b.enrich_cili(b.qualify(data,FakeV6(),c),repo)
            self.assertEqual(r['links'][0]['pwn_offsets']['31'],['00000001-n'])
    def test_duplicate_yaml_refused(self):
        repo,_=self.git_fixture('00000001-n:\n  ili: i1\n  wikidata: Q5\n  wikidata: Q6\n')
        with self.assertRaises(ValueError): b.oewn_links(repo)
    def test_archive_hash_refused(self):
        (self.root/'cygnet.db.gz').write_bytes(b'bad')
        dest=self.root.parent/(self.root.name+'cache'); self.addCleanup(__import__('shutil').rmtree,dest,True)
        with self.assertRaises(ValueError): b.prepare(self.root,dest)
