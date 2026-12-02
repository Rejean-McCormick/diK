"""Campaign integration on a synthetic completed V5 generation and authoring profile."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
from types import SimpleNamespace
import unittest

import test_operational_v5 as fixtures
from dik._framework import dictionaries as ref

spec = importlib.util.spec_from_file_location('resume_lexical14', Path(__file__).resolve().parents[1]/'scripts/reprendre_lexical14.py')
resume = importlib.util.module_from_spec(spec); spec.loader.exec_module(resume)

class ResumeLexical14(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.OperationalV5(); fixture.setUp(); self.addCleanup(fixture.doCleanups)
        self.root = fixture.root
        self.v5_dir = self.root/resume.V5_GENERATION; self.v5_dir.mkdir()
        for n in ('dictionary.sqlite','report.json','COMPLETE'):
            shutil.copy2(self.root/n, self.v5_dir/n)
        self.locals = self.root/'locals'; self.locals.mkdir()
        project = self.locals/'Kristal-Demo'; shutil.copytree(fixtures.DEMO.parent, project)
        paths = {k:v for k,v in ref.read_json(fixtures.DEMO).items() if k in ('graph','registry','crosswalk','catalog')}
        (project/'.kristal/v11').mkdir(parents=True); (project/'canon').mkdir()
        (project/'.kristal/v11/authoring.json').write_text(json.dumps({'format':'kristal.authoring-v11-profile/1.0','semantic_profile':'kristal.semantic-identity/11.0',**paths}))
        (project/'canon/state.index.json').write_text(json.dumps({'canonical_artifacts':[{'path':p} for p in paths.values()]}))
        self.args = SimpleNamespace(locals=self.locals, output=self.root/'old', previous=None,
            v5_db=self.v5_dir/'dictionary.sqlite', v6_collection=None, expected_profiles=1, expected_previous=1)

    def run_campaign(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(resume.campaign(self.args),0)
        reports = sorted(self.args.output.glob('rapport-*.json'))
        return [ref.read_json(p) for p in reports]

    def test_preserve_then_reuse(self):
        self.assertEqual(self.run_campaign()[0]['counts']['OK'],1)
        old = self.args.output/'Kristal-Demo.json'; digest = ref.sha256(old)
        self.assertTrue(any(r['counts']['REUSED']==1 for r in self.run_campaign()))
        self.args.previous = self.args.output; self.args.output = self.root/'new'
        self.assertEqual(self.run_campaign()[0]['counts']['PRESERVED'],1)
        self.assertEqual(ref.sha256(old),digest)
        self.assertFalse((self.args.output/'Kristal-Demo.json').exists())

    def test_wrong_prior_count_fails_before_output(self):
        self.run_campaign(); self.args.previous = self.args.output; self.args.output = self.root/'new'
        self.args.expected_previous=2
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(ValueError,'attendus'):
            resume.campaign(self.args)
        self.assertFalse(self.args.output.exists())
