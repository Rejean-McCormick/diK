"""Native alpha7 physical format and the opt-in project resolver."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import zlib

from dik.cli import main
from dik.operations import load_project, load_authoring_project
from dik.wikidata_v6 import Collection, ProjectResolver, resolve_project

DEMO = Path(__file__).resolve().parents[1] / 'examples' / 'demo'


class V6(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = {'sha1': 'a' * 40}
        self.files = []
        self.make(None, [(5, 7, None), (8018, 9, None), (-31, 8, 'wikibase-item'), (1002, 7, None)])
        self.make('fr', [(5, ['être humain', ['humain'], None]), (8018, ['Augustin miroir', None, None])])
        self.make('en', [(5, ['human', None, None]), (8018, ['Augustine', None, None]), (-31, ['instance of', None, None])])
        self.make('de', [(5, [None, ['Mensch'], 'Beschreibung']), (8018, ['Augustinus', None, None])])
        self.make('nb', [(5, ['menneske', None, None])])
        self.make('mul', [(1002, ['Nom', None, None])])
        self.make('fr-CA', [(8018, ['Augustin canadien', None, None])])
        self.publish()

    def make(self, code, rows):
        rel = 'identities.sqlite3' if code is None else 'languages/' + code + '.sqlite3'
        p = self.root / rel
        p.parent.mkdir(exist_ok=True)
        with contextlib.closing(sqlite3.connect(p)) as db:
            db.execute('CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL)')
            db.executemany('INSERT INTO meta VALUES (?,?)', [(k, json.dumps(v)) for k, v in {'source': self.source, 'key': code if code is not None else '@registry', 'complete': True, 'rows': len(rows)}.items()])
            if code is None:
                db.execute('CREATE TABLE identities(id INTEGER PRIMARY KEY,revision INTEGER,datatype TEXT)')
                db.executemany('INSERT INTO identities VALUES (?,?,?)', rows)
            else:
                db.execute('CREATE TABLE lexical(id INTEGER PRIMARY KEY,payload BLOB NOT NULL)')
                db.executemany('INSERT INTO lexical VALUES (?,?)', [(sid, b'Z' + zlib.compress(json.dumps(value, ensure_ascii=False).encode())) for sid, value in rows])
            db.commit()
        self.files.append({'language': code, 'file': rel.replace('/', '\\'), 'bytes': p.stat().st_size, 'rows': len(rows), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})

    def publish(self):
        (self.root / 'manifest.json').write_text(json.dumps({'version': '6.0-alpha7', 'source': self.source, 'progress': {'complete': True}, 'files': self.files, 'available_codes': ['zh-hans', 'no', 'nn', 'fr', 'fr-CA', 'de', 'en', 'nb', 'mul']}))

    def test_exact_and_qp(self):
        with Collection(self.root) as c:
            self.assertEqual(c.lookup('Q5', 'fr')['term'], 'être humain')
            self.assertEqual(c.lookup('P31', 'en')['datatype'], 'wikibase-item')
            self.assertEqual(c.lookup('Q5', 'fr')['revision'], 7)
            with self.assertRaises(ValueError): c.lookup('KQ5', 'fr')

    def test_distinct_missing_and_fallback(self):
        with Collection(self.root) as c:
            d = c.lookup('Q5', 'de')
            self.assertTrue(d['italic'])
            self.assertEqual(d['observations']['de']['state'], 'NO_PREFERRED_LABEL')
            self.assertEqual(d['observations']['de']['aliases'], ['Mensch'])
            self.assertEqual(c.lookup('Q5', 'zh-hans')['requested_code_state'], 'NOT_COMPILED')
            self.assertEqual(c.lookup('Q5', 'ja')['requested_code_state'], 'ABSENT_FROM_SNAPSHOT')
            self.assertEqual(c.lookup('Q1002', 'zh-hans')['status'], 'RESOURCE_NOT_COMPILED')
            self.assertEqual(c.lookup('Q9999', 'fr')['status'], 'IDENTITY_NOT_FOUND')

    def test_variants_and_mul(self):
        with Collection(self.root) as c:
            self.assertEqual(c.lookup('Q5', 'no')['effective_locale'], 'nb')
            self.assertEqual(c.lookup('Q5', 'nn')['effective_locale'], 'en')
            self.assertEqual(c.lookup('Q1002', 'fr')['status'], 'NO_PREFERRED_LABEL')
            self.assertEqual(c.lookup('Q1002', 'fr', allow_mul=True)['effective_locale'], 'mul')

    def test_project_precedence_and_exact_mapping(self):
        p = load_project(DEMO / 'dik.project.json')
        with Collection(self.root) as c:
            self.assertEqual(resolve_project(p, 'KQ1001', 'fr', c)['term'], 'Saint Augustin')
            d = resolve_project(p, 'KQ1001', 'de', c)
            self.assertEqual((d['term'], d['external_id'], d['namespace_id']), ('Augustinus', 'Q8018', 'example.org/kristal-demo'))
            self.assertEqual(d['status'], 'OBSERVED_LABEL')
            self.assertFalse(d['publication_authorized'])
            self.assertEqual(resolve_project(p, 'KQ1001', 'fr-CA', c)['term'], 'Augustin canadien')
            self.assertEqual(resolve_project(p, 'KQ1002', 'en', c)['status'], 'NO_ACCEPTED_WIKIDATA_MAPPING')

    def test_io_not_missing(self):
        (self.root / 'languages/fr.sqlite3').unlink()
        with Collection(self.root) as c:
            with self.assertRaises(OSError): c.lookup('Q5', 'fr')
            # Curated exact label doesn't require reading a mirror file.
            self.assertEqual(resolve_project(load_project(DEMO/'dik.project.json'), 'KQ1001', 'fr', c)['term'], 'Saint Augustin')

    def test_registry_not_compiled(self):
        self.files = [f for f in self.files if f['language'] is not None]
        self.publish()
        with Collection(self.root) as c:
            self.assertEqual(c.lookup('Q5', 'fr')['status'], 'REGISTRY_NOT_COMPILED')

    def test_cli_batch(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            rc = main(['world','v6-lookup','--collection',str(self.root),'--id','Q5','P31','--locale','fr','en'])
        self.assertEqual(rc, 0)
        self.assertEqual(len(json.loads(output.getvalue())['results']), 4)

    def test_project_cli_opt_in(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            rc = main(['dictionaries','resolve','--project',str(DEMO/'dik.project.json'),'--id','KQ1001','--locale','de','--v6-collection',str(self.root)])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(output.getvalue())['term'], 'Augustinus')

    def test_batch_matches_single_and_reuses_layer_index(self):
        from unittest.mock import patch
        from dik import scan14
        p = load_project(DEMO / 'dik.project.json')
        ids = ['KQ1001', 'KQ1002']
        locales = ['fr', 'de', 'no', 'nn', 'en']
        with Collection(self.root) as c:
            with patch.object(scan14, '_preindexed_layers', wraps=scan14._preindexed_layers) as indexed:
                batch = ProjectResolver(p, c, locales, semantic_ids=ids).batch()
                self.assertEqual(indexed.call_count, 1)
            self.assertEqual(batch['results'], [resolve_project(p, sid, locale, c)
                                                for locale in locales for sid in ids])
            self.assertEqual(sum(batch['counts']['fr'].values()), 2)
            self.assertFalse(batch['operational_v5_included'])

    def test_batch_without_mirror_cli(self):
        target = self.root / 'result.json'
        with contextlib.redirect_stdout(io.StringIO()) as output:
            rc = main(['dictionaries','resolve-batch','--project',str(DEMO/'dik.project.json'),
                       '--id','KQ1001','--locale','fr','de','--output',str(target)])
        self.assertEqual(rc, 0)
        report = json.loads(target.read_text(encoding='utf-8'))
        self.assertEqual(report, json.loads(output.getvalue()))
        self.assertFalse(report['mirror_configured'])
        self.assertEqual(report['results'][0]['term'], 'Saint Augustin')
        self.assertEqual(report['results'][1]['requested_code_state'], 'NOT_CONFIGURED')
        self.assertEqual(report['results'][1]['mirror_identity_state'], 'RESOURCE_NOT_CONFIGURED')

    def test_authoring_profile_explicit_selection(self):
        import shutil
        root = self.root / 'kristal'
        shutil.copytree(DEMO, root)
        profile = root / '.kristal/v11/authoring.json'
        profile.parent.mkdir(parents=True)
        original = json.loads((root/'dik.project.json').read_text())
        paths = {k: original[k] for k in ('graph','registry','crosswalk','catalog')}
        profile.write_text(json.dumps({'format':'kristal.authoring-v11-profile/1.0',
                'semantic_profile':'kristal.semantic-identity/11.0', **paths}))
        state = root / 'canon/state.index.json'
        state.parent.mkdir()
        state.write_text(json.dumps({'canonical_artifacts':[{'path':v} for v in paths.values()]}))
        p = load_authoring_project(root)
        self.assertEqual(ProjectResolver(p, None, ['fr'], semantic_ids=['KQ1001']).batch()['results'][0]['term'], 'Saint Augustin')
        state.write_text(json.dumps({'canonical_artifacts':[]}))
        with self.assertRaises(ValueError): load_authoring_project(root)

if __name__ == '__main__': unittest.main()
