import json, sqlite3, tempfile, unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from dik import consultation_pivot as p

class Fake:
    status=200
    def __init__(self,obj,url='https://www.wikidata.org/w/api.php'):self.raw=json.dumps(obj).encode();self.url=url
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def geturl(self):return self.url
    def read(self,n):return self.raw[:n]
    def open(self,req,timeout):self.req=req;return self

class Pivot(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.d=Path(self.tmp.name)
    def test_ids(self):
        self.assertEqual(p.validate_ids(['Q1','Q1','P31']),['Q1','P31'])
        for q in ['Q0','KQ5','Q5|Q6','Q9999999999999999999']:
            with self.assertRaises(ValueError):p.validate_ids([q])
    def test_local_search(self):
        f=self.d/'index.sqlite'
        with closing(sqlite3.connect(f)) as db, db:
            db.executescript("CREATE TABLE meta(key,value); INSERT INTO meta VALUES('complete','1'),('schema_version','encyklopedia-wikidata-compact-index/v1'); CREATE TABLE name(norm,entity_id); CREATE INDEX idx_name_norm ON name(norm); CREATE TABLE entity(id INTEGER PRIMARY KEY,wid,kind,label_fr,label_en,label_mul,description_fr,description_en); INSERT INTO name VALUES('pomme',89),('pomme de terre',10998); INSERT INTO entity VALUES(89,'Q89','item','pomme','apple',NULL,NULL,NULL),(10998,'Q10998','item','pomme de terre','potato',NULL,NULL,NULL);")
        self.assertEqual([x['wid'] for x in p.find_local(f,'Pômme')],['Q89','Q10998'])
    def test_archive(self):
        op=Fake({'query':{'pages':[]}})
        obj,m,f=p.acquire({'action':'query','titles':'Q5'},self.d,'a','diK-test/1 (test contact)',op)
        self.assertEqual(m['sha256'],p.hashlib.sha256(f.read_bytes()).hexdigest());self.assertIn('maxlag=5',op.req.full_url)
    def test_bad_host(self):
        with self.assertRaises(Exception):p.acquire({'action':'query'},self.d,'a','diK-test/1 (test contact)',Fake({},'https://example.com/w/api.php'))
        self.assertFalse((self.d/'a.json').exists())
    def test_api_error_retained(self):
        with self.assertRaises(ValueError):p.acquire({'action':'query'},self.d,'a','diK-test/1 (test contact)',Fake({'error':{'code':'maxlag'}}))
        self.assertTrue((self.d/'a.json').exists())
    def test_redirect(self):
        obj={'query':{'redirects':[{'from':'Q1','to':'Q2'},{'from':'Q2','to':'Q3'}],'pages':[{'title':'Q3','pageid':12},{'title':'Q4','missing':True}]}}
        with patch.object(p.r,'compact',return_value={'state':'FOUND'}):
            rows=p.redirects({'alpha7':self.d,'compact':self.d},['Q1','Q4'],self.d,'diK-test/1 (test contact)',Fake(obj))['observations']
        self.assertEqual(rows[0]['terminal'],'Q3');self.assertEqual(rows[1]['api_page_state'],'MISSING_REPORTED');self.assertIn('NOT_PROOF',rows[1]['state'])
    def test_scope(self):
        with self.assertRaises(ValueError):p.redirects({},['Q1'],self.d,'diK-test/1 (test contact)',Fake({'query':{'redirects':[{'from':'Q5','to':'Q6'}],'pages':[]}}))
    def test_offline_default(self):
        with patch.object(p.r,'query',return_value={'sources':{}}),patch.object(p,'acquire',side_effect=AssertionError('network')) as a:
            report=p.consult({}, {'source_sha1':'x'},self.d,ids=['Q89'])
            a.assert_not_called();self.assertFalse(report['publication_authorized'])
    def test_full_reject_property(self):
        with self.assertRaises(ValueError):p.full_local({},['P31'],self.d)
    def test_refuse_network_search_without_term(self):
        with self.assertRaises(ValueError):p.consult({}, {'source_sha1':'x'},self.d,ids=['Q5'],online_search=True)
