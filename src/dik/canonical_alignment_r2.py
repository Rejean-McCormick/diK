"""Derived canonical Q references, never semantic approval or source mutation."""
from collections import Counter, defaultdict
from contextlib import closing
import hashlib, json, re
from pathlib import Path
from . import local_federation_r1 as r
from .redirect_sources import extract_api_redirects
from .wikidata_v6 import Collection

PROFILE = 'dik.canonical-alignment/r2-candidate'
Q = re.compile(r'Q[1-9][0-9]*')
I = re.compile(r'i[1-9][0-9]*')

def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def observations(report):
    if (report.get('profile') != 'dik.consultation-pivot/1.0-observations' or
        report.get('snapshot_sha1') != r.SHA1 or report.get('publication_authorized') is not False or
        report.get('canonical_mutation') is not False):
        raise ValueError('Pivot evidence incompatible')
    source=report['sources']['live_redirects']
    if source['status']!='OBSERVED': raise ValueError('No live observation')
    result=source['result']; evidence=result['evidence']; mapping={}
    for row in result['observations']:
        old,new=row['requested'],row['terminal']
        if (not Q.fullmatch(old) or not Q.fullmatch(new) or old==new or old in mapping or
            row['state']!='REDIRECT_OBSERVED' or row['api_page_state']!='PAGE_RETURNED' or
            row['v6']['status']!='OBSERVED' or row['v6']['result']!='FOUND' or
            row['compact']['status']!='OBSERVED' or row['compact']['result']['state']!='FOUND' or
            not any(x['wid']==new for x in row['compact']['result']['rows'])):
            raise ValueError('Unqualified redirect observation: '+old)
        mapping[old]=new
    if set(mapping)&set(mapping.values()): raise ValueError('Nonterminal mapping')
    return mapping,evidence

def verify_raw(raw, output, mapping, evidence):
    raw=r.safe(raw)
    if raw.stat().st_size!=evidence['bytes'] or sha(raw)!=evidence['sha256']:
        raise ValueError('Raw API SHA-256/size differs from pivot report')
    extract_api_redirects(source=raw,output=output,snapshot='pivot-20261202-002511',approved_sha256=evidence['sha256'],max_records=100)
    events=[json.loads(line) for line in output.read_text(encoding='utf-8').splitlines()]
    edges={e['source_id']:e['targets'][0] for e in events}; traversed=set()
    for old,expected in mapping.items():
        cur=old; seen=set()
        while cur in edges:
            if cur in seen: raise ValueError('Redirect cycle')
            seen.add(cur);traversed.add(cur);cur=edges[cur]
        if cur!=expected: raise ValueError('Terminal differs from report: '+old)
    if set(edges)!=traversed: raise ValueError('Unexpected redirects')
    pages=json.loads(raw.read_bytes())['query']['pages']
    if not isinstance(pages,list): raise ValueError('Unexpected API format')
    valid={p['title'] for p in pages if isinstance(p,dict) and not p.get('missing') and not p.get('invalid') and isinstance(p.get('pageid'),int) and p['pageid']>0}
    if not set(mapping.values())<=valid: raise ValueError('Missing terminal API page')
    return events

def build(ref, gen, mapping, evidence):
    if (gen['profile']!=r.PROFILE or gen['source_sha1']!=ref['source_sha1'] or
        gen['oewn_commit']!=ref['oewn_commit'] or gen['publication_authorized'] is not False or
        gen['approved_matches']!=0 or gen['status']!='CANDIDATE_GENERATION' or gen['exceptions']['status']!='OBSERVED'):
        raise ValueError('Incompatible candidate generation')
    extra=gen['exceptions']['result']; originals=ref['links']+extra['additional_explicit_candidates']
    missing={x['qid'] for x in originals if x['wikidata_identity_state']!='FOUND'}
    if missing!=set(mapping): raise ValueError('Redirect scope differs from missing QIDs')
    groups=defaultdict(list); corrections=[]
    for n,row in enumerate(originals):
        old,ili=row['qid'],row['ili']
        if (not Q.fullmatch(old) or not I.fullmatch(ili) or row['publication_authorized'] is not False or
            ref['source_files'].get(row['path'])!=row['blob_sha256'] or
            row['status'] not in ('REVIEW_REQUIRED','BLOCKED_FOR_REVIEW')):
            raise ValueError('Invalid source row')
        new=mapping.get(old,old)
        proof={'source_row_index':n,'source_generation':'CYGNET' if n<len(ref['links']) else 'R1_EXTRA','original':row}
        if old!=new:
            proof['identity_correction']={'old_qid':old,'canonical_qid':new,'basis':'WIKIDATA_ACTION_API_REDIRECT','api_sha256':evidence['sha256'],'observed_at_utc':evidence['observed_at_utc']}
            corrections.append({'ili':ili,'source_row_index':n,**proof['identity_correction']})
        groups[ili,new].append(proof)
    links=[]
    for (ili,qid),proofs in sorted(groups.items()):
        issues=sorted({issue for proof in proofs for issue in proof['original']['issues'] if issue!='IDENTITY_NOT_FOUND'})
        links.append({'ili':ili,'qid':qid,'status':'BLOCKED_FOR_REVIEW' if issues else 'REVIEW_REQUIRED','issues':issues,'semantic_equivalence_approved':False,'publication_authorized':False,'evidence':proofs})
    unresolved=[x for x in extra['rows'] if 'NO_VALID_ILI' in x['issues']]
    counts={'source_observations':len(originals),'corrected_observations':len(corrections),'canonical_pairs':len(links),'duplicate_pair_groups':sum(len(v)>1 for v in groups.values()),'redundant_pair_observations':len(originals)-len(links),'unique_canonical_qids':len({x['qid'] for x in links}),'missing_ili_records':len(unresolved),'approved_equivalences':0}
    return {'profile':PROFILE,'source_sha1':ref['source_sha1'],'oewn_commit':ref['oewn_commit'],'publication_authorized':False,'canonical_mutation':False,'semantic_equivalence_approved':False,'counts':counts,'links':links,'corrections':corrections,'unresolved_ili':unresolved,'original_exceptions':extra['rows'],'api_evidence':evidence}

def verify_local(paths, generation):
    """Revalidate every distinct destination in V6 and compact, old Qs absent."""
    ids=sorted({x['qid'] for x in generation['links']},key=lambda q:int(q[1:])); old={x['old_qid'] for x in generation['corrections']}
    bad=[]
    with Collection(r.safe(paths['alpha7'])) as c, closing(r.b.ro(r.safe(paths['compact']))) as db:
        if c.source['sha1']!=generation['source_sha1']: raise ValueError('V6 snapshot mismatch')
        meta=dict(db.execute('SELECT key,value FROM meta'))
        if meta.get('schema_version')!='encyklopedia-wikidata-compact-index/v1' or meta.get('complete')!='1' or Path(meta.get('dump_file','')).name!='wikidata-20260922-all.json.bz2': raise ValueError('Compact index mismatch')
        # Verify index plan once; keep both connections open throughout.
        sql='SELECT wid FROM entity WHERE wid=?'
        r.indexed(db,sql,(ids[0],))
        for n,q in enumerate(ids,1):
            state=c.identity(q)[1]; present=db.execute(sql,(q,)).fetchone() is not None
            if state!='FOUND' or not present: bad.append({'qid':q,'v6':state,'compact':present})
            if n%1000==0: print(f'Verification des destinations : {n}/{len(ids)}',flush=True)
        for q in old:
            if c.identity(q)[1]!='IDENTITY_NOT_FOUND' or db.execute(sql,(q,)).fetchone() is not None:
                bad.append({'historical_qid':q,'error':'Unexpected old identity present'})
    return {'checked_qids':len(ids),'historical_qids_checked':len(old),'discrepancies':bad,'status':'VERIFIED' if not bad else 'BLOCKED'}

def read_generation(path):
    path=r.safe(path); m=json.loads((path/'manifest.json').read_text(encoding='utf-8'))
    expected={'generation.json','api-redirects.json','redirect-events.jsonl','report.json'}
    if set(m['files'])!=expected or m['profile']!=PROFILE or m['status']!='VERIFIED_CANDIDATE_GENERATION': raise ValueError('Invalid generation manifest')
    for name,digest in m['files'].items():
        if sha(r.safe(path/name))!=digest: raise ValueError('Generation hash mismatch: '+name)
    g=json.loads((path/'generation.json').read_text(encoding='utf-8'))
    if g['profile']!=PROFILE or g['source_sha1']!=r.SHA1 or g['publication_authorized'] is not False or g['semantic_equivalence_approved'] is not False: raise ValueError('Invalid generation')
    return g
