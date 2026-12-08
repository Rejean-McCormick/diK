import gzip, io, json, pickle, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from dik import encyk_reader as e, consultation_pivot as p

BACKEND={'compression':'bzip2','backend':'indexed_bzip2','parallel':True,'random_access':True,'threads':8}

class Bridge(unittest.TestCase):
    def test_real_backend_descriptor(self):
        self.assertTrue(e.indexed_backend(BACKEND))
        for bad in ('indexed_bzip2',None,{}, {**BACKEND,'backend':'bz2-stdlib'}, {**BACKEND,'random_access':False}, {**BACKEND,'compression':'gzip'}):
            self.assertFalse(e.indexed_backend(bad))

    def test_ids(self):
        self.assertEqual(e.ids_checked(['Q1','Q1','Q89']),['Q1','Q89'])
        for vals in (['P31'],['Q0'],['Q1|Q2'],[],['Q'+str(i) for i in range(1,27)]):
            with self.assertRaises(ValueError):e.ids_checked(vals)
    def test_offsets(self):
        self.assertEqual(e.load_offsets(io.BytesIO(pickle.dumps({0:0,100:200}))),{0:0,100:200})
        for value in (Path('x'),{'1':2},{1:-1},[1,2]):
            with self.assertRaises((ValueError,pickle.UnpicklingError)):e.load_offsets(io.BytesIO(pickle.dumps(value)))
    def fixture(self,d,rows,missing=(),rejected=()):
        out=d/'full-entities.jsonl.gz'
        with gzip.open(out,'wt',encoding='utf-8') as f:
            for row in rows:f.write(json.dumps(row)+'\n')
        out.with_suffix(out.suffix+'.reader.json').write_text(json.dumps({'format':e.FORMAT,'source_modified':False,'scan_entire_dump':False,'backend':BACKEND,'sha256':e.digest(out),'requested':len(rows)+len(missing)+len(rejected),'found':len(rows),'located':len(rows)+len(rejected),'unlocated_qids':list(missing),'rejected':list(rejected)}))
        out.with_suffix(out.suffix+'.bridge.json').write_text(json.dumps({'restricted_offsets':True,'runtime_backend':BACKEND}))
        return out
    def test_valid_partial(self):
        with tempfile.TemporaryDirectory() as t:
            out=self.fixture(Path(t),[{'id':'Q1'}],['Q2'],[{'qid':'Q3'}]);m=e.validate_output(out,['Q1','Q2','Q3']);self.assertTrue(m['unlocated_is_not_absence_proof']);self.assertFalse(m['publication_authorized'])
    def test_outside_scope(self):
        with tempfile.TemporaryDirectory() as t:
            out=self.fixture(Path(t),[{'id':'Q2'}]);self.assertRaises(ValueError,e.validate_output,out,['Q1'])
    def test_digest(self):
        with tempfile.TemporaryDirectory() as t:
            out=self.fixture(Path(t),[{'id':'Q1'}]);out.write_bytes(b'wrong');self.assertRaises(ValueError,e.validate_output,out,['Q1'])
    def test_no_duplicate(self):
        with tempfile.TemporaryDirectory() as t:
            out=self.fixture(Path(t),[{'id':'Q1'},{'id':'Q1'}]);self.assertRaises(ValueError,e.validate_output,out,['Q1','Q2'])
    def test_backend_manifest_mismatch(self):
        with tempfile.TemporaryDirectory() as t:
            out=self.fixture(Path(t),[{'id':'Q1'}])
            manifest=out.with_suffix(out.suffix+'.reader.json');m=json.loads(manifest.read_text())
            for bad in ('indexed_bzip2',{**BACKEND,'random_access':False},{**BACKEND,'threads':4}):
                manifest.write_text(json.dumps({**m,'backend':bad}))
                with self.assertRaises(ValueError):e.validate_output(out,['Q1'])
    def test_pivot_delegation(self):
        with patch.object(e,'extract',return_value={'found':1}) as f:
            self.assertEqual(p.full_local({},['Q1'],Path('x'),python='py'),{'found':1});f.assert_called_once_with({},['Q1'],Path('x'),python='py')
