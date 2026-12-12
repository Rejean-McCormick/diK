from contextlib import closing
import copy, json, sqlite3, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
from dik import canonical_alignment_r2 as a, local_federation_r1 as r

ROOT=Path(__file__).resolve().parents[1]
class Alignment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref=r.load_reference(ROOT/'docs/evidence/CYGNET_PONT_20261201_RAPPORT.zip')
        with zipfile.ZipFile(ROOT/'docs/pivot-generation-r1.zip') as z:cls.gen=json.loads(z.read('report.json'))
        cls.report=json.loads((ROOT/'docs/evidence/PIVOT_20261202_002511_69bf81e3_REPORT.json').read_text(encoding='utf-8'))
        cls.mapping,cls.evidence=a.observations(cls.report)
        cls.g=a.build(cls.ref,cls.gen,cls.mapping,cls.evidence)
    def test_real_counts(self):
        self.assertEqual(self.g['counts'],{'source_observations':13887,'corrected_observations':16,'canonical_pairs':13875,'duplicate_pair_groups':12,'redundant_pair_observations':12,'unique_canonical_qids':13875,'missing_ili_records':117,'approved_equivalences':0})
    def test_all_evidence_preserved(self):
        originals=self.ref['links']+self.gen['exceptions']['result']['additional_explicit_candidates']
        proofs=sorted((p for x in self.g['links'] for p in x['evidence']),key=lambda p:p['source_row_index'])
        self.assertEqual([p['original'] for p in proofs],originals)
        self.assertFalse(set(self.mapping)&{x['qid'] for x in self.g['links']})
    def test_duplicate_keeps_both(self):
        group=next(x for x in self.g['links'] if x['ili']=='i50907' and x['qid']=='Q485027')
        self.assertEqual(len(group['evidence']),2);self.assertFalse(group['semantic_equivalence_approved']);self.assertFalse(group['publication_authorized'])
    def test_wrong_scope(self):
        with self.assertRaises(ValueError):a.build(self.ref,self.gen,{},self.evidence)
    def test_bad_report_state(self):
        p=copy.deepcopy(self.report);p['sources']['live_redirects']['result']['observations'][0]['v6']['result']='NOT_FOUND'
        with self.assertRaises(ValueError):a.observations(p)
    def test_raw_proof(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td); raw=d/'api.json';raw.write_text(json.dumps({'query':{'redirects':[{'from':'Q1','to':'Q2'},{'from':'Q2','to':'Q3'}],'pages':[{'title':'Q3','pageid':123}]}}));e={'bytes':raw.stat().st_size,'sha256':a.sha(raw)}
            self.assertEqual(len(a.verify_raw(raw,d/'events',{'Q1':'Q3'},e)),2)
            with self.assertRaises(ValueError):a.verify_raw(raw,d/'other',{'Q1':'Q4'},e)
            raw.write_text('{}')
            with self.assertRaises(ValueError):a.verify_raw(raw,d/'bad',{'Q1':'Q3'},e)
    def test_raw_unrelated_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);raw=d/'api.json';raw.write_text(json.dumps({'query':{'redirects':[{'from':'Q1','to':'Q3'},{'from':'Q4','to':'Q5'}],'pages':[{'title':'Q3','pageid':123}]}}));e={'bytes':raw.stat().st_size,'sha256':a.sha(raw)}
            with self.assertRaises(ValueError):a.verify_raw(raw,d/'events',{'Q1':'Q3'},e)
    def test_local_validation(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);db=d/'compact.db'
            with closing(sqlite3.connect(db)) as con, con:con.executescript("CREATE TABLE meta(key,value); INSERT INTO meta VALUES('schema_version','encyklopedia-wikidata-compact-index/v1'),('complete','1'),('dump_file','wikidata-20260922-all.json.bz2'); CREATE TABLE entity(wid TEXT UNIQUE); INSERT INTO entity VALUES('Q2');")
            class C:
                source={'sha1':r.SHA1}
                def __init__(self,*args):pass
                def __enter__(self):return self
                def __exit__(self,*args):pass
                def identity(self,q):return (0,'FOUND' if q=='Q2' else 'IDENTITY_NOT_FOUND',None)
            g={'source_sha1':r.SHA1,'links':[{'qid':'Q2'}],'corrections':[{'old_qid':'Q1'}]}
            with patch.object(a,'Collection',C):
                self.assertEqual(a.verify_local({'alpha7':d,'compact':db},g)['status'],'VERIFIED')
                g['links'].append({'qid':'Q3'});self.assertEqual(a.verify_local({'alpha7':d,'compact':db},g)['status'],'BLOCKED')
    def test_manifest_integrity(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td); (d/'generation.json').write_text(json.dumps(self.g));
            for name in ('api-redirects.json','redirect-events.jsonl','report.json'):(d/name).write_text('{}')
            (d/'manifest.json').write_text(json.dumps({'profile':a.PROFILE,'status':'VERIFIED_CANDIDATE_GENERATION','files':{x.name:a.sha(x) for x in d.iterdir()}}))
            self.assertEqual(a.read_generation(d)['counts'],self.g['counts']);(d/'report.json').write_text('bad')
            with self.assertRaises(ValueError):a.read_generation(d)
