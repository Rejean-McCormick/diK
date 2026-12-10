"""diK private lexical consultation, pinned KU4 generations; observations, never admissions.
The caller must authorize reader and resolve its local identity before requesting an external Q.
No HTTP, no network, no writes to source data. One context-managed book per reader/session.
"""
from __future__ import annotations
import argparse
from contextlib import ExitStack, closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3

FORMAT = 'dik.private-lexical-generation/1'
RESULT = 'dik.private-lexical-consultation/1'
LANGS = ('fr','en','es','it','fi','de')
FLAGS = dict(publication_authorized=False, semantic_equivalence_approved=False,
             canonical_mutation=False, rights_status='NOT_REVIEWED_FOR_PUBLICATION')
Q = re.compile(r'Q[1-9][0-9]{0,19}\Z')
REVIEW = ('EXPLICIT_Q_REVIEW','ATTESTED_SID_REFERENCE_REVIEW','TEXT_OR_SID_REVIEW',
          'CONTEXT_REVIEW','LEMMA_ONLY_REVIEW','NORMALIZED_LEMMA_ONLY_REVIEW',
          'CONFLICT_OR_AMBIGUITY','NO_GLOSS')

def need(ok, message):
    if not ok: raise ValueError(message)

def safe(p):
    p = Path(p).absolute()
    need(not any(x.is_symlink() or getattr(x,'is_junction',lambda:False)() for x in (p,*p.parents)), 'Link/junction refused')
    return p

def sha(p):
    with safe(p).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def normalized_digest(h):
    need(isinstance(h,str) and re.fullmatch(r'(?:sha256:)?[a-f0-9]{64}',h), 'Invalid SHA256')
    return h.removeprefix('sha256:')

def read(p,h,size=None):
    p=safe(p); n=p.stat().st_size
    need(0<n<=64*1024*1024 and (size is None or size==n),'Invalid JSON size')
    b=p.read_bytes(); need(hashlib.sha256(b).hexdigest()==normalized_digest(h),'JSON digest mismatch: '+p.name)
    return json.loads(b)

def signature(p):
    p=safe(p); st=p.stat()
    for ext in ('-wal','-journal'):
        side=safe(Path(str(p)+ext)); need(not side.exists() or side.stat().st_size==0,'Uncheckpointed database: '+p.name)
    return (st.st_size,st.st_mtime_ns,st.st_ino,st.st_dev)

def open_db(stack,p,d):
    p=safe(p); before=signature(p)
    need(d['path']==p.name and before[0]==d['bytes'] and sha(p)==normalized_digest(d['sha256']),'Database pin mismatch: '+p.name)
    db=stack.enter_context(closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True,timeout=2)))
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA query_only=ON'); db.execute('PRAGMA trusted_schema=OFF'); db.execute('BEGIN')
    if hasattr(db,'setlimit'): db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,8*1024*1024)
    need(signature(p)==before,'Database changed during open')
    return db,before

def meta(db): return json.loads(db.execute("SELECT v FROM meta WHERE k='identity'").fetchone()[0])
def enc(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def nonauthority(x):
    need(x['publication_authorized'] is False and x['semantic_equivalence_approved'] is False,'Unexpected authority flag')

class LexicalBook:
    def __init__(self, registry, registry_sha256, reader):
        need(reader in ('light','kon'),'Explicit reader required')
        self.reader=reader; self.registry_sha256=normalized_digest(registry_sha256)
        self.registry=read(registry,self.registry_sha256); self.stack=ExitStack(); self.closed=True
        self.roots={}; self.indices={}; self.files={}; self.last_shard=None; self.last_records=None
        try: self._open()
        except BaseException: self.stack.close(); raise
        self.closed=False
    def _open(self):
        r=self.registry; nonauthority(r); need(r['format']==FORMAT,'Registry format mismatch')
        need(set(r['sources'])=={'ku4c','ku4d2','ku4d3'},'Registry source mismatch')
        reader=self.reader; self.policy='accepted_exact_only' if reader=='light' else 'candidate_exact_only'
        for name,fmt in [('ku4c','koa.lexical-evidence-index/1'),('ku4d2','koa.kaikki-evidence-index/2'),('ku4d3','koa.ku4d3/1')]:
            desc=r['sources'][name]; root=safe(Path(desc['root'])/reader); idx=read(root/'index.json',desc['indices'][reader]); nonauthority(idx)
            need(idx['format']==fmt and idx['reader']==reader and idx['mapping_policy']==self.policy and idx['scope_count']==r['scope'][reader],'Reader/scope contract mismatch')
            need(idx['ku1_index_sha256']==r['ku1_indices'][reader],'KU1 mismatch')
            self.roots[name]=root; self.indices[name]=idx
        c,d2,d3=(self.indices[k] for k in ('ku4c','ku4d2','ku4d3'))
        need(c['provenance']['generation']['source_sha1']==r['source_sha1'],'V6 source mismatch')
        ch=r['sources']['ku4c']['indices'][reader]; dh=r['sources']['ku4d2']['indices'][reader]
        need(d2['ku4c_index_sha256']==d3['ku4c_index_sha256']==ch and d3['ku4d2_index_sha256']==dh and d3['ku4d2_database_sha256']==d2['database']['sha256'],'Cross-generation mismatch')
        need(safe(d3['source_projection_path'])==self.roots['ku4d2'],'D3 source path mismatch')
        for k,n in [('ku4d2','kaikki-candidates.sqlite'),('ku4d3','kaikki-review.sqlite')]:
            p=self.roots[k]/n; db,sig=open_db(self.stack,p,self.indices[k]['database']); self.files[k]=(p,sig)
            if k=='ku4d2': self.raw=db; need(meta(db)==d2['provenance'],'D2 metadata mismatch')
            else:
                self.review=db; need(meta(db)=={a:b for a,b in d3.items() if a not in ('database','summary')},'D3 metadata mismatch')
        self._scope=set(x[0] for x in self.review.execute('SELECT qid FROM q'))
        need(len(self._scope)==r['scope'][reader] and all(Q.fullmatch(q) for q in self._scope) and self._scope==set(x[0] for x in self.raw.execute('SELECT qid FROM q')),'D2/D3 scope mismatch')
        need(not self.raw.execute('SELECT 1 FROM source WHERE state!=\'COMPLETE\' LIMIT 1').fetchone(),'Incomplete D2 source')
        need(not self.raw.execute('SELECT 1 FROM entry JOIN rejected_locator USING(source_id,source_line) LIMIT 1').fetchone(),'Rejected entry present')
        need(set(c['shards'])=={f'{int(q[1:])%256:03}' for q in self._scope},'C shard scope mismatch')
        self._stable()
    def _stable(self):
        for p,sig in self.files.values(): need(signature(p)==sig,'Source changed; reopen with verified generation')
    def __enter__(self): need(not self.closed,'Closed book'); return self
    def __exit__(self,*args): self.close()
    def close(self): self.stack.close(); self.closed=True; self.last_records=None
    def _ready(self): need(not self.closed,'Closed book'); self._stable()
    def _shard(self,k,cache=True):
        idx=self.indices['ku4c']; desc=idx['shards'][k]; need(re.fullmatch(r'\d{3}',k) and desc['path']==f'q-{k}.json','Invalid shard path')
        # Read and hash the exact bytes on each new shard access. Cache only validated content.
        if cache and self.last_shard==k and self.last_records is not None: return self.last_records
        obj=read(self.roots['ku4c']/desc['path'],desc['sha256'],desc['bytes']); nonauthority(obj)
        need(obj['format']=='koa.lexical-evidence-shard/1' and obj['reader']==self.reader,'Invalid shard identity')
        rows=obj['records']; need(set(rows)=={q for q in self._scope if int(q[1:])%256==int(k)},'C shard Q mismatch')
        for q,row in rows.items(): need(row['qid']==q,'C row mismatch'); nonauthority(row)
        if cache: self.last_shard=k; self.last_records=rows
        return rows
    def verify_all(self):
        """Activation verification: all C shards, both SQLite checks, pinned row counts."""
        self._ready(); total=sum(len(self._shard(k,False)) for k in self.indices['ku4c']['shards']); need(total==len(self._scope),'Incomplete C scope')
        for db in (self.raw,self.review): need(db.execute('PRAGMA quick_check').fetchone()[0]=='ok','SQLite integrity failed')
        d2=self.indices['ku4d2']['summary']; d3=self.indices['ku4d3']['summary']['counts']
        for t,k in [('entry','unique_raw_entries'),('anchor','unique_anchors'),('rejected_locator','unique_rejected_locators')]: need(self.raw.execute('SELECT COUNT(*) FROM '+t).fetchone()[0]==d2[k],'D2 count mismatch')
        need(self.review.execute('SELECT COUNT(*) FROM candidate').fetchone()[0]==d3['sense_observations'],'D3 count mismatch')
        self._stable(); return {'scope_q':total,'candidate_observations':d3['sense_observations'],'raw_entries':d2['unique_raw_entries'],'quarantined_locators':d2['unique_rejected_locators']}
    def _candidate(self,row,q,lang):
        sid,line,ordinal=row['source_id'],row['source_line'],row['sense_ordinal']; x=json.loads(row['payload']); nonauthority(x)
        need((x['q'],x['word_language'],x['source_id'],x['source_line'],x['sense_ordinal_zero_based'],x['review'])==(q,lang,sid,line,ordinal,row['review']) and row['review'] in REVIEW,'D3 candidate mismatch')
        found=self.raw.execute('''SELECT e.payload,h.proof_json,h.index_row,a.label,s.descriptor,s.compressed_sha256 FROM q_anchor a JOIN hit h ON h.language=a.language AND h.lemma_key=a.lemma_key JOIN entry e ON e.source_id=h.source_id AND e.source_line=h.source_line JOIN source s ON s.source_id=e.source_id WHERE a.qid=? AND a.language=? AND h.source_id=? AND h.source_line=? AND s.state='COMPLETE' ''',(q,lang,sid,line)).fetchone()
        need(found is not None,'D2 candidate pointer missing'); p=json.loads(found['payload']); nonauthority(p)
        need(p['state']=='OBSERVED_RAW_ENTRY' and (p['source_id'],p['source_line'],p['word_language'],p['edition'],p['raw_line_sha256'])==(sid,line,lang,x['edition'],x['raw_line_sha256']),'D2 pointer mismatch')
        e=p['entry']; need(e['lang_code']==lang and 0<=ordinal<len(e['senses']),'Sense ordinal mismatch'); sense=e['senses'][ordinal]
        need(hashlib.sha256(enc(sense).encode()).hexdigest()==x['sense_sha256'],'Sense digest mismatch')
        proof=found['proof_json']; need((hashlib.sha256(proof.encode()).hexdigest() if proof else None)==x['existing_enrichment_evidence_sha256'] and (proof is not None)==x['existing_enrichment_evidence_present'],'Enrichment proof mismatch')
        # Entry context remains explicitly unassigned; sense data is not promoted or flattened.
        return {'review_evidence':x,'original_sense':sense,'entry_context':{k:v for k,v in e.items() if k!='senses'},'entry_context_is_sense_assignment':False,'anchor_label':found['label'],'index_observation':json.loads(found['index_row']),'existing_enrichment_evidence':json.loads(proof) if proof else None,'source_descriptor':json.loads(found['descriptor']),'compressed_sha256':found['compressed_sha256'],'gloss_locale':None,'gloss_locale_state':'NOT_VERIFIED',**FLAGS}
    def consult(self,q,word_language,*,limit=10,offset=0,review=None):
        """External Q, not a Kristal ID. KU4-C all locales; Kaikki page by word language.
        review filter is exact and optional. Out-of-scope is distinct from absence of evidence.
        """
        self._ready(); need(isinstance(q,str) and Q.fullmatch(q),'Exact external Q required'); need(word_language in LANGS,'Explicit supported word language required')
        need(type(limit) is int and 1<=limit<=25 and type(offset) is int and 0<=offset<=1000000,'Invalid pagination')
        need(review is None or review in REVIEW,'Unknown review filter')
        result={'format':RESULT,'reader':self.reader,'mapping_policy':self.policy,'external_q':q,'word_language':word_language,'registry_sha256':self.registry_sha256,'source_indices':{k:v['indices'][self.reader] for k,v in self.registry['sources'].items()},'identity_policy':'caller resolves local identity; no mapping admission',**FLAGS}
        if q not in self._scope: return {**result,'state':'OUTSIDE_PINNED_SCOPE','ku4c':None,'anchor':None,'kaikki':[],'next_offset':None}
        native=self._shard(f'{int(q[1:])%256:03}')[q]
        # Return a fresh copy: caller cannot mutate verified cached data.
        native=json.loads(enc(native)); anchor=self.review.execute('SELECT state,entry_count,rejected_count FROM anchor WHERE qid=? AND word_language=?',(q,word_language)).fetchone()
        sql='SELECT * FROM candidate WHERE qid=? AND word_language=?'; args=[q,word_language]
        if review is not None: sql+=' AND review=?'; args.append(review)
        sql+=' ORDER BY source_id,source_line,sense_ordinal LIMIT ? OFFSET ?'; args.extend([limit+1,offset]); rows=self.review.execute(sql,args).fetchall()
        output=[self._candidate(row,q,word_language) for row in rows[:limit]]; self._stable()
        return {**result,'state':'OBSERVATIONS_ONLY','ku4c':native,'ku4c_locale_policy':'ALL_SOURCE_LOCALES','anchor':dict(anchor) if anchor else None,'anchor_policy':'D2 targeted KU4-C gaps only; missing anchor is not absence of lexical knowledge','kaikki':output,'review_filter':review,'next_offset':offset+limit if len(rows)>limit else None}

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--registry',required=True); ap.add_argument('--sha256',required=True); ap.add_argument('--reader',required=True,choices=['light','kon']); ap.add_argument('--q',required=True); ap.add_argument('--language',required=True,choices=LANGS); ap.add_argument('--limit',type=int,default=5); ap.add_argument('--offset',type=int,default=0); ap.add_argument('--review',choices=REVIEW); a=ap.parse_args()
    with LexicalBook(a.registry,a.sha256,a.reader) as b: print(json.dumps(b.consult(a.q,a.language,limit=a.limit,offset=a.offset,review=a.review),ensure_ascii=True,indent=2))
if __name__=='__main__': main()
