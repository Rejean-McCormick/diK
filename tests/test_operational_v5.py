"""Exercise the operational V5 table contract alongside the native V6 resolver."""
import contextlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from dik.cli import main
from dik.operations import load_project
from dik.operational_v5 import OperationalDictionary
from dik.wikidata_v6 import ProjectResolver

DEMO = Path(__file__).resolve().parents[1] / 'examples/demo/dik.project.json'
NS = 'example.org/kristal-demo'


class OperationalV5(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path = self.root / 'dictionary.sqlite'
        report = {'version': '5.24.3', 'publication_authorized': False,
                  'database_sha256': 'fixture', 'identities': 3, 'structured_total': 0,
                  'preferred_after': 4}
        (self.root/'report.json').write_text(json.dumps(report))
        (self.root/'COMPLETE').write_text('fixture')
        with contextlib.closing(sqlite3.connect(self.path)) as c:
            c.executescript('''CREATE TABLE identity(ns TEXT,sid TEXT,kind TEXT,slug TEXT,wid TEXT,PRIMARY KEY(ns,sid));
            CREATE TABLE preferred(ns TEXT,sid TEXT,lang TEXT,label TEXT,source TEXT,provenance TEXT,folded TEXT,PRIMARY KEY(ns,sid,lang));
            CREATE TABLE structured_value_v5222(ns TEXT,sid TEXT,value_type TEXT,shape_kind TEXT,provenance TEXT,PRIMARY KEY(ns,sid));
            CREATE TABLE lexical(ns TEXT,sid TEXT,lang TEXT,label TEXT,source TEXT,provenance TEXT,PRIMARY KEY(ns,sid,lang,source));
            CREATE TABLE meta(k TEXT PRIMARY KEY,v TEXT);''')
            c.execute('INSERT INTO meta VALUES (?,?)', ('report',json.dumps(report)))
            c.executemany('INSERT INTO identity VALUES (?,?,?,?,?)',[(NS,'KQ1001','entity','demo','Q8018'), (NS,'KQ1002','entity','demo',None),('other','KQ1002','entity','other',None)])
            c.executemany('INSERT INTO preferred VALUES (?,?,?,?,?,?,?)',[(NS,'KQ1001','fr','Not the curated label','canonical','{}',''),(NS,'KQ1001','de','Augustinus V5','encyk_kaikki_chatgpt_v5243','{"review_status":"provisional","display_only":false}',''),(NS,'KQ1002','en','Technical title','english_reference_display_v5230','{"display_only":true}',''),('other','KQ1002','de','Wrong namespace','canonical','{}',''),(NS,'KQ1001','nb','Augustin NB','canonical','{}','')]); c.commit()
        self.project = load_project(DEMO)

    def test_batch_precedence_provenance_and_display(self):
        with OperationalDictionary(self.path) as source:
            r = ProjectResolver(self.project,None,['fr','de','no','nn'],semantic_ids=['KQ1001','KQ1002'],operational=source)
            self.assertEqual(r.resolve('KQ1001','fr')['term'],'Saint Augustin')
            de = r.resolve('KQ1001','de')
            self.assertEqual((de['term'],de['review_status']),('Augustinus V5','provisional'))
            self.assertFalse(de['publication_authorized'])
            self.assertEqual(r.resolve('KQ1001','no')['effective_locale'],'nb')
            self.assertNotEqual(r.resolve('KQ1001','nn')['effective_locale'],'nb')
            d = r.resolve('KQ1002','de')
            self.assertEqual((d['status'],d['term'],d['italic']),('DISPLAY_ONLY_LABEL','Technical title',True))
            self.assertEqual(r.batch()['counts']['de']['DISPLAY_ONLY_ENGLISH_FALLBACK'],1)
            with self.assertRaises(sqlite3.OperationalError): source.db.execute('DELETE FROM identity')

    def test_list_provenance_all_evidence_and_conservative_restrictions(self):
        cases = [
            ([{'review_status':'provisional','display_only':False}, {'review_status':'provisional','evidence':'KS2'}], False, 'provisional'),
            ([{'display_only':False,'review_status':'verified'}, {'display_only':True,'review_status':'provisional'}], True, None),
            ([{'display_only':False}, {'kind':'historical_english_key_display'}], True, None),
            ([{'display_only':False}, {'source':'english_gloss_v5221'}], True, None),
            (['legacy evidence', {'review_status':'verified'}], True, None),
            ([], True, None),
        ]
        for evidence, display, review in cases:
            with self.subTest(evidence=evidence):
                with contextlib.closing(sqlite3.connect(self.path)) as c:
                    c.execute('UPDATE preferred SET provenance=? WHERE ns=? AND sid=? AND lang=?', (json.dumps(evidence), NS, 'KQ1001','de')); c.commit()
                with OperationalDictionary(self.path) as source:
                    r = ProjectResolver(self.project,None,['de'],semantic_ids=['KQ1001'],operational=source).resolve('KQ1001','de')
                    self.assertEqual(r['provenance'], evidence)
                    self.assertEqual(r['display_only'], display)
                    self.assertEqual(r['review_status'], review)
                    self.assertEqual(r['status'], 'DISPLAY_ONLY_LABEL' if display else 'OBSERVED_LABEL')
                    self.assertFalse(r['publication_authorized'])

    def test_structured_and_mapping(self):
        with contextlib.closing(sqlite3.connect(self.path)) as c:
            c.execute('INSERT INTO structured_value_v5222 VALUES (?,?,?,?,?)',(NS,'KQ1002','number','quantity','{}'))
            c.execute('UPDATE identity SET wid=? WHERE ns=? AND sid=?',('Q123',NS,'KQ1001')); c.commit()
        with OperationalDictionary(self.path) as source:
            r = ProjectResolver(self.project,None,['de'],semantic_ids=['KQ1001','KQ1002'],operational=source)
            self.assertEqual(r.resolve('KQ1001','de')['operational_v5_state'],'MAPPING_MISMATCH')
            self.assertNotEqual(r.resolve('KQ1001','de')['term'],'Augustinus V5')
            d = r.resolve('KQ1002','de'); self.assertEqual(d['status'],'STRUCTURED_VALUE'); self.assertIsNone(d['term'])

    def test_cli(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            rc = main(['dictionaries','resolve-batch','--project',str(DEMO),'--id','KQ1001','--locale','de','--v5-db',str(self.path)])
        self.assertEqual(rc,0); self.assertEqual(json.loads(output.getvalue())['results'][0]['term'],'Augustinus V5')

    def test_original_hints_not_translations(self):
        with contextlib.closing(sqlite3.connect(self.path)) as c:
            c.execute('DELETE FROM preferred WHERE ns=? AND sid=?',(NS,'KQ1002'))
            c.execute('INSERT INTO lexical VALUES (?,?,?,?,?,?)',(NS,'KQ1002','und','Original','canonical','{}')); c.commit()
        with OperationalDictionary(self.path) as source:
            r = ProjectResolver(self.project,None,['de'],semantic_ids=['KQ1002'],operational=source).resolve('KQ1002','de')
            self.assertIsNone(r['term']); self.assertEqual(r['original_hints'][0]['label'],'Original')

if __name__ == '__main__': unittest.main()
