import bz2, json, sqlite3, hashlib
from collections import defaultdict
from pathlib import Path
import pytest
from dik import linguistic_federation_r3 as f

def maps():return {'30':{'i1':{'00000001-n'}},'31':{'i1':{'00000002-n'}}}
def test_classification_no_inferred_ili():
    x=f.classify({'links':[{'ili':'i1','qid':'Q1'},{'ili':'i1','qid':'Q2'}],'unresolved_ili':[{'oewn_synset':'00000002-n'},{'oewn_synset':'99999999-n'}]},maps())
    assert len(x['multiple_qids'])==1 and x['recovered_ili']==0
    assert x['missing_ili'][0]['pwn31_offset_hypotheses']==['i1'] and not x['missing_ili'][0]['semantic_equivalence_approved']
    assert x['missing_ili'][1]['status']=='NO_EXPLICIT_ILI_PROOF'
def test_omw_verified_versioned(tmp_path):
    items={'index.toml':b'[package-defaults]\nrequires={id="omw-en",version="2.0"}\n[packages.omw-fr]\nlanguage="fr"\nsource="fr.tab"\nlicense="test"\n','fr.tab':b'00000001-n\tfra:lemma\tpomme\n00000002-n\tfra:lemma\twrong\n'}
    for n,b in items.items():(tmp_path/n).write_bytes(b)
    (tmp_path/'_DIK_EXPORT_MANIFEST.json').write_text(json.dumps({'commit':'test','files':[{'exported':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()} for n,b in items.items()]}))
    x=f.omw(tmp_path,['i1'],'fr',maps()); assert [r['values'] for r in x['packages'][0]['rows']]==[['pomme']]
    assert x['packages'][0]['license_declaration']=='test'
    (tmp_path/'fr.tab').write_text('tampered')
    with pytest.raises(ValueError):f.omw(tmp_path,['i1'],'fr',maps())
def test_omw_no_language_fallback(tmp_path):
    raw=b'[packages.omw-nb]\nlanguage="nb"\nsource="nb.tab"\n';(tmp_path/'index.toml').write_bytes(raw);(tmp_path/'_DIK_EXPORT_MANIFEST.json').write_text(json.dumps({'commit':'test','files':[{'exported':'index.toml','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}]}))
    assert f.omw(tmp_path,['i1'],'no',maps())['packages']==[]
def test_gf_explicit_offsets(tmp_path):
    (tmp_path/'README.md').write_text('WordNet 3.1 synset offset');(tmp_path/'WordNet.gf').write_text('fun apple_N : N ; -- 00000002-n\nfun wrong_N : N ; -- 00000001-n\n');(tmp_path/'WordNetFre.gf').write_text('lin apple_N = mkN "pomme" ; --unchecked\n')
    x=f.gf(tmp_path,['i1'],'fr',maps());assert x['match_count']==1 and x['abstract_matches'][0]['function']=='apple_N';assert x['concrete']['lines'][0]['unchecked_marker'];assert not x['concrete']['lines'][0]['complete_linearization']
    (tmp_path/'README.md').write_text('unknown version')
    with pytest.raises(ValueError):f.gf(tmp_path,['i1'],'fr',maps())
def test_path_escape(tmp_path):
    with pytest.raises((OSError,ValueError)):f.raw_file(tmp_path,'../outside')
def test_harvester(tmp_path):
    path=tmp_path/'h.db'
    with sqlite3.connect(path) as d:
        d.executescript('CREATE TABLE entries(id INTEGER PRIMARY KEY,source_id INTEGER,language_code TEXT,lemma_key TEXT,lemma TEXT,external_id TEXT,form_surface TEXT,grammatical_features TEXT);CREATE INDEX idx ON entries(language_code,lemma_key);CREATE TABLE source_files(id INTEGER PRIMARY KEY,kind TEXT,edition TEXT,relative_path TEXT,status TEXT,source_sha256_verified INTEGER,size_bytes INTEGER,mtime_ns INTEGER);')
        d.executemany('INSERT INTO source_files VALUES(?,?,?,?,?,?,?,?)',[(1,'unimorph','fra','x.zip','complete',0,12,1),(2,'wikidata','lexemes','y.bz2','complete',0,12,1)])
        d.executemany('INSERT INTO entries VALUES(?,?,?,?,?,?,?,?)',[(1,1,'fr','pomme','pomme',None,'pommes','N;PL'),(2,2,'fr','pomme','pomme','L123',None,None),(3,1,'en','pomme','pomme',None,'pommes','N;PL')])
    before=path.read_bytes(); x=f.harvester(path,'POMME','fr'); assert x['sources']['unimorph']['rows'][0]['form_surface']=='pommes' and x['sources']['wikidata']['rows'][0]['external_id']=='L123';assert path.read_bytes()==before
    with sqlite3.connect(path) as d:d.execute('DROP INDEX idx')
    with pytest.raises(ValueError):f.harvester(path,'pomme','fr')
def test_lexemes_native_records(tmp_path):
    row={'id':'L123','language':'Q150','lexicalCategory':'Q1084','lemmas':{'fr':{'language':'fr','value':'pomme'}},'forms':[{'id':'L123-F1','representations':{'fr':{'language':'fr','value':'pommes'}},'grammaticalFeatures':['Q146786']}],'senses':[{'id':'L123-S1','glosses':{'fr':{'language':'fr','value':'fruit'}},'claims':{'P5137':[]}}]}
    p=tmp_path/'x.bz2';p.write_bytes(bz2.compress(('['+'\n'+json.dumps(row)+'\n]\n').encode()))
    x=f.lexemes(p,['L123-F1','L123-S1']);assert x['found']==['L123-F1','L123-S1'];assert x['records'][0]['native_record']['senses'][0]['claims']=={'P5137':[]};assert not x['semantic_equivalence_approved']
    with pytest.raises(ValueError):f.lexemes(p,['Q89'])
def test_lexeme_missing_not_deleted(tmp_path):
    p=tmp_path/'x.bz2';p.write_bytes(bz2.compress(b'[\n]\n'));x=f.lexemes(p,['L123']);assert x['not_observed']==['L123'] and x['array_end_observed']
