"""Regression: LEX-001/002/003/004; no migration or admission."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from dik._framework import dictionaries as ref
from dik.operations import load_project, inspect
from dik.wikidata_v6 import ProjectResolver

DEMO = Path(__file__).resolve().parents[1] / 'examples/demo'

class LegacyAliases(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'demo'
        shutil.copytree(DEMO, self.root)
        self.project = load_project(self.root / 'dik.project.json')
        self.layer = self.root / 'dictionaries/imported/wikidata/demo-snapshot/en.jsonl'
        self.record = json.loads(self.layer.read_text())
        self.record.pop('aliases')

    def write(self, update_digest=True):
        self.layer.write_text(json.dumps(self.record)+'\n', encoding='utf-8')
        if update_digest:
            cat = ref.read_json(self.project.catalog)
            cat['languages'][1]['layers'][0]['sha256'] = ref.sha256(self.layer)
            self.project.catalog.write_text(json.dumps(cat), encoding='utf-8')

    def resolve(self):
        return ProjectResolver(self.project, None, ['en'], semantic_ids=['KQ1001']).batch()

    def test_legacy_missing_aliases_read_only_and_strict_audit_unchanged(self):
        self.write()
        before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob('*') if p.is_file()}
        with self.assertRaisesRegex(ref.DictionaryError, 'aliases'):
            inspect(self.project)
        result = self.resolve()
        self.assertEqual(result['results'][0]['term'], 'Augustine of Hippo')
        self.assertEqual(result['legacy_wikidata_aliases_omitted'], 1)
        self.assertFalse(result['publication_authorized'])
        self.assertEqual(before, {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in before})

    def test_invalid_aliases_not_repaired(self):
        for invalid in (None, 'alias', ['x','x']):
            with self.subTest(invalid=invalid):
                self.record['aliases'] = invalid
                self.write()
                with self.assertRaises(ref.DictionaryError): self.resolve()

    def test_mapping_namespace_and_missing_required_still_rejected(self):
        original = dict(self.record)
        for key, value in [('external_id','Q123'), ('namespace_id','other'), ('language','de'), ('source_snapshot','other'), ('preferred_term',None)]:
            with self.subTest(key=key):
                self.record = dict(original, **{key:value})
                self.write()
                with self.assertRaises(ref.DictionaryError): self.resolve()
        self.record = dict(original)
        del self.record['source_snapshot']
        self.write()
        with self.assertRaises(ref.DictionaryError): self.resolve()

    def test_digest_still_rejected(self):
        self.write(update_digest=False)
        with self.assertRaisesRegex(ref.DictionaryError, 'digest mismatch'): self.resolve()


class LegacyStructuredFields(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)/'demo'; shutil.copytree(DEMO,self.root)
        self.project = load_project(self.root/'dik.project.json')
        self.layer = self.project.catalog.parent/'structured.jsonl'
        self.record = {'semantic_id':'KP2001','namespace_id':'example.org/kristal-demo',
            'language':'en','preferred_term':'upperBound','source_system':'kristal-structured-value-model',
            'source_snapshot':'wikidata-structured-20261026-v3','license':'CC0-1.0',
            'source_record_id':'field:upperBound','alignment':{'evidence_refs':['KS4001']}}

    def write(self, *, digest=True, duplicate=False):
        self.layer.write_text((json.dumps(self.record)+'\n')*(2 if duplicate else 1),encoding='utf-8')
        cat = ref.read_json(self.project.catalog)
        cat['languages'][1]['layers'] = [l for l in cat['languages'][1]['layers'] if l['kind']!='external']
        cat['languages'][1]['layers'].append({'kind':'external','layer_id':'structured-fields-v3',
            'path':'structured.jsonl','priority':300,'sha256':ref.sha256(self.layer) if digest else '0'*64,
            'source_system':'kristal-structured-value-model','source_snapshot':'wikidata-structured-20261026-v3','license':'CC0-1.0'})
        self.project.catalog.write_text(json.dumps(cat),encoding='utf-8')

    def resolve(self):
        return ProjectResolver(self.project,None,['en'],semantic_ids=['KP2001']).batch()

    def test_excluded_with_original_evidence_and_strict_audit(self):
        self.write(); before=ref.sha256(self.layer)
        with self.assertRaisesRegex(ref.DictionaryError,'decision_id'): inspect(self.project)
        result=self.resolve()
        self.assertNotEqual(result['results'][0]['term'],'upperBound')
        self.assertTrue(result['results'][0]['unreviewed_structured_field_excluded'])
        self.assertEqual(result['legacy_unreviewed_structured_fields_excluded'][0]['record'],self.record)
        self.assertEqual(result['catalog_review_status'],'PARTIAL_UNREVIEWED_FIELDS_EXCLUDED')
        self.assertEqual(before,ref.sha256(self.layer))
        self.assertFalse(result['publication_authorized'])

    def test_valid_review_is_not_excluded(self):
        self.record['alignment'].update(decision_id='actual-fixture-decision',reviewer='fixture reviewer')
        self.write(); self.assertEqual(self.resolve()['results'][0]['term'],'upperBound')
        self.assertEqual(self.resolve()['legacy_unreviewed_structured_fields_excluded'],[])

    def test_invalid_evidence_and_metadata_rejected(self):
        import copy
        original=copy.deepcopy(self.record)
        for change in ({'alignment':{'evidence_refs':[]}}, {'alignment':{'evidence_refs':['KS999']}},
                       {'alignment':{'evidence_refs':['KQ1001']}}, {'alignment':{'evidence_refs':['KS4001'],'reviewer':'x'}},
                       {'namespace_id':'wrong'},{'semantic_id':'KP999'}, {'source_system':'other'},
                       {'source_record_id':'field:wrong'}, {'language':'fr'}, {'license':'wrong'},
                       {'preferred_term':'e\u0301','source_record_id':'field:e\u0301'}, {'unexpected':True}):
            with self.subTest(change=change):
                self.record={**copy.deepcopy(original),**change}; self.write()
                with self.assertRaises(ref.DictionaryError): self.resolve()

    def test_hash_and_duplicates_rejected(self):
        self.write(digest=False)
        with self.assertRaisesRegex(ref.DictionaryError,'digest mismatch'): self.resolve()
        self.write(duplicate=True)
        with self.assertRaisesRegex(ref.DictionaryError,'duplicate'): self.resolve()
