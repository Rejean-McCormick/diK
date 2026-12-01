"""Qualification harness against the existing V6 and V5 fixtures."""
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
import test_wikidata_v6 as v6_fixture
import test_operational_v5 as v5_fixture
from dik.wikidata_v6 import Collection
from dik.operational_v5 import OperationalDictionary
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('qualification',ROOT/'scripts/qualifier_lecteurs_v6.py')
q=importlib.util.module_from_spec(spec); spec.loader.exec_module(q)

class Qualification(unittest.TestCase):
    def setUp(self):
        self.v6=v6_fixture.V6(); self.v6.setUp(); self.addCleanup(self.v6.doCleanups)
        self.v5=v5_fixture.OperationalV5(); self.v5.setUp(); self.addCleanup(self.v5.doCleanups)
        # Synthetic fixture has one orphan key? all lexical keys are registered.
    def test_sample_every_dictionary(self):
        with Collection(self.v6.root) as c, contextlib.redirect_stdout(io.StringIO()):
            r={}; q.qualify_v6(c,r)
        self.assertEqual(r['status'],'OK'); self.assertEqual(len(r['languages']),6)
        self.assertTrue(all(v['sampled'] for v in r['languages'].values()))
        self.assertEqual(r['uncompiled_probes'][-1]['requested_code_state'],'ABSENT_FROM_SNAPSHOT')
    def test_broken_file_not_lexical_gap(self):
        (self.v6.root/'languages/fr.sqlite3').unlink()
        with Collection(self.v6.root) as c, contextlib.redirect_stdout(io.StringIO()):
            r={}; q.qualify_v6(c,r)
        self.assertEqual(r['status'],'ERROR'); self.assertEqual(r['languages']['fr']['status'],'ERROR')
    def test_federated_modes(self):
        with Collection(self.v6.root) as c, OperationalDictionary(self.v5.path) as v, contextlib.redirect_stdout(io.StringIO()):
            r={}; q.qualify_project(self.v5.project.manifest,c,v,r,locales=['fr','de','no','nn'])
        self.assertEqual(r['status'],'OK'); self.assertEqual(set(r['runs']),{'catalogue','catalogue_v6','catalogue_v6_v5'})
        self.assertIn('DIK_OPERATIONAL_V5',r['runs']['catalogue_v6_v5']['sources'])
    def test_full_report_and_read_only(self):
        paths=[p for root in (self.v6.root,self.v5.root) for p in root.rglob('*') if p.is_file()]
        before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
        with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
            rc=q.main(['--collection',str(self.v6.root),'--v5-db',str(self.v5.path),'--project',str(self.v5.project.manifest),'--output-dir',out,'--evidence',str(Path(out)/'none')])
            with zipfile.ZipFile(next(Path(out).glob('*.zip'))) as z: report=json.loads(z.read('qualification.json'))
        self.assertEqual(rc,0); self.assertEqual(report['status'],'OK')
        self.assertEqual(before,{p:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    def test_missing_project_partial(self):
        with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
            rc=q.main(['--collection',str(self.v6.root),'--v5-db',str(self.v5.path),'--project',str(Path(out)/'missing'),'--output-dir',out,'--evidence',str(Path(out)/'none')])
            with zipfile.ZipFile(next(Path(out).glob('*.zip'))) as z: r=json.loads(z.read('qualification.json'))
        self.assertEqual(rc,2); self.assertEqual(r['projects'][0]['status'],'MISSING')
    def test_contract_violation(self):
        with self.assertRaises(ValueError): q.check_result({'publication_authorized':False,'term':'wrong','effective_locale':'en','italic':False},'fr')
    def test_evidence_mismatch(self):
        with Collection(self.v6.root) as c:
            with self.assertRaises(ValueError): q.qualify_v6(c,{}, {'state':{'source':{'sha1':'b'*40}}})

    def test_evidence_match(self):
        self.v6.publish()
        with Collection(self.v6.root) as c, contextlib.redirect_stdout(io.StringIO()):
            c.manifest['progress']['entities']=4
            evidence={'state':{'source':c.source,'progress':{'entities':4},'files':{str(x['language']):x for x in c.files.values()}}}
            r={}; q.qualify_v6(c,r,evidence)
        self.assertTrue(r['reference_manifest_match'])
