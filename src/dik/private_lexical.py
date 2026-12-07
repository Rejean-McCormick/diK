"""Shared ML6 private external-reference display contract; not identity resolution."""
from collections import Counter
import re

LOCALES = ('fr','en','es','it','fi','de')
DIRECT = 'V6_DIRECT'
ATTESTED = 'R7_INTERNAL_ATTESTED_TERM_NOT_PREFERRED_LABEL'
FALLBACK = 'V6_DISPLAY_FALLBACK'
MISSING = frozenset({'NO_PREFERRED_LABEL','IDENTITY_NOT_FOUND','MULTIPLE_TERMS_NO_AUTOMATIC_PREFERENCE','RESOURCE_NOT_COMPILED'})

def select_observation(row):
    """Return the same compact display object for every private ML6 consumer."""
    if row.get('scope') != 'EXTERNAL_REFERENCE_ONLY' or row.get('publication_authorized') is not False:
        raise ValueError('Observation not private')
    q, lang = row.get('external_id'), row.get('requested_locale')
    if not isinstance(q,str) or not re.fullmatch(r'[QP][1-9][0-9]*',q) or lang not in LOCALES:
        raise ValueError('Invalid external ID or locale')
    s, status = row['selected_external_observation'], row['selection_status']
    if s is None:
        if status not in MISSING: raise ValueError('Unknown missing status')
        return {'status':status}
    source, term, loc, italic = (s[k] for k in ('source','term','locale','italic'))
    exact = source in (DIRECT,ATTESTED) and loc==lang and italic is False
    fallback = source==FALLBACK and loc=='en' and loc!=lang and italic is True
    if not isinstance(term,str) or not term.strip() or not (exact or fallback):
        raise ValueError('Invalid external term or locale')
    if status != source+'|'+('EXACT' if exact else 'FALLBACK'):
        raise ValueError('Observation status mismatch')
    return {'status':status,'source':source,'term':term,'locale':loc,'italic':italic}

def coverage_class(display):
    if display.get('source')==DIRECT:return 'DIRECT'
    if display.get('source')==ATTESTED:return 'ATTESTED'
    if display.get('source')==FALLBACK:return 'FALLBACK'
    return display['status']

def resolve_reference(book,collection,q,locale):
    """Use R7's existing policy, no changes to admitted terms or canonical identity."""
    from .admission_r7 import resolve
    result=resolve(book,collection,q,locale)
    b,s=result['base'],result['selected']
    status=s['source']+'|'+('EXACT' if s['locale']==locale else 'FALLBACK') if s else result.get('selection_status',b['status'])
    row={'external_id':q,'requested_locale':locale,'scope':'EXTERNAL_REFERENCE_ONLY','publication_authorized':False,'identity_state':b['identity_state'],'v6':b,'r7_dictionary':result['dictionary'],'selected_external_observation':s,'selection_status':status}
    select_observation(row)
    return row

def rank_gap(item):
    """Missing first, then high reuse, then property before entity, stable IDs."""
    return (item['coverage']=='FALLBACK',-item['occurrences'],not item['external_id'].startswith('P'),item['external_id'],item['locale'])
