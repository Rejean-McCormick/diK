"""Read published alpha7 Q/P SQLite dictionaries without the compiler or dump.

This is a lexical observation source, not an identity authority, GF binding or
publication approval. Local references require the project's accepted exact
crosswalk. The caller decides whether a language-neutral label is applicable.
"""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sqlite3
import zlib

from ._framework import dictionaries as ref

VERSION = '6.0-alpha7'
QP = re.compile(r'[QP][1-9][0-9]{0,17}\Z')


def _locale(value):
    # Exact source code, including case and variants. No spelling-based merges.
    if not isinstance(value, str) or not value or len(value.encode('utf-8')) > 100 or any(ord(c) < 32 for c in value):
        raise ValueError('Invalid source language code')
    return value


def _payload(raw):
    if raw[:1] == b'Z':
        raw = zlib.decompress(raw[1:])
    elif raw[:1] == b'J':
        raw = raw[1:]
    else:
        raise ValueError('Unknown alpha7 lexical payload')
    value = json.loads(raw)
    if (not isinstance(value, list) or len(value) != 3 or
            (value[0] is not None and not isinstance(value[0], str)) or
            (value[1] is not None and (not isinstance(value[1], list) or not all(isinstance(a, str) for a in value[1]))) or
            (value[2] is not None and not isinstance(value[2], str))):
        raise ValueError('Invalid alpha7 lexical payload')
    return dict(label=value[0], aliases=value[1] or [], description=value[2])


class Collection:
    """One explicit published snapshot; connections reused for a batch of lookups."""
    def __init__(self, directory):
        self.root = Path(directory).resolve()
        self.manifest = json.loads((self.root / 'manifest.json').read_text(encoding='utf-8'))
        m = self.manifest
        if m.get('version') != VERSION or m.get('progress', {}).get('complete') is not True:
            raise ValueError('A complete alpha7 reserve manifest is required')
        self.source = m['source']
        if not re.fullmatch(r'[0-9a-f]{40}', self.source.get('sha1', '')):
            raise ValueError('Invalid source snapshot SHA-1')
        self.available = set(map(_locale, m['available_codes']))
        self.files = {}
        for item in m['files']:
            code = item['language']
            if code is not None:
                _locale(code)
                if code not in self.available:
                    raise ValueError('Published code not in reserve')
            if code in self.files:
                raise ValueError('Duplicate alpha7 dictionary')
            self.files[code] = item
        self.connections = {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        for db in self.connections.values():
            db.close()
        self.connections.clear()

    def code_state(self, code):
        return ('COMPILED' if code in self.files else
                'NOT_COMPILED' if code is None or code in self.available else 'ABSENT_FROM_SNAPSHOT')

    def _db(self, code):
        if code not in self.files:
            return None
        if code not in self.connections:
            item = self.files[code]
            # Manifests written on Windows use backslashes. Both separators are
            # accepted, but absolute / parent / drive paths are never admitted.
            raw = item['file']
            win = PureWindowsPath(raw)
            rel = PurePosixPath(raw.replace('\\', '/'))
            if win.drive or win.root or rel.is_absolute() or '..' in rel.parts:
                raise ValueError('Unsafe alpha7 dictionary path')
            path = self.root.joinpath(*rel.parts).resolve()
            if not path.is_relative_to(self.root):
                raise ValueError('Alpha7 dictionary path escapes collection')
            if not path.is_file() or path.stat().st_size != item['bytes']:
                raise OSError('Published alpha7 dictionary absent or size changed: ' + str(code))
            db = sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)
            try:
                meta = {k: json.loads(v) for k, v in db.execute('SELECT key,value FROM meta')}
                if (meta.get('key') != ('@registry' if code is None else code) or
                        meta.get('source') != self.source or meta.get('complete') is not True or
                        meta.get('rows') != item['rows']):
                    raise ValueError('Alpha7 dictionary metadata diverges from manifest')
            except BaseException:
                db.close()
                raise
            self.connections[code] = db
        return self.connections[code]

    def identity(self, external_id):
        if not isinstance(external_id, str) or not QP.fullmatch(external_id):
            raise ValueError('Explicit Wikidata Q/P required; local KQ/KP needs a crosswalk')
        sid = int(external_id[1:]) * (-1 if external_id.startswith('P') else 1)
        db = self._db(None)
        row = None if db is None else db.execute('SELECT revision,datatype FROM identities WHERE id=?', (sid,)).fetchone()
        return sid, ('REGISTRY_NOT_COMPILED' if db is None else 'IDENTITY_NOT_FOUND' if row is None else 'FOUND'), row

    def observation(self, sid, code):
        state = self.code_state(code)
        if state != 'COMPILED':
            return {'state': state}
        row = self._db(code).execute('SELECT payload FROM lexical WHERE id=?', (sid,)).fetchone()
        if row is None:
            return {'state': 'NO_PREFERRED_LABEL'}
        data = _payload(row[0])
        return {**data, 'state': 'LABEL_FOUND' if (data['label'] or '').strip() else 'NO_PREFERRED_LABEL'}

    def lookup(self, external_id, locale, *, allow_mul=False):
        locale = _locale(locale)
        sid, state, row = self.identity(external_id)
        result = {'namespace_id': 'wikidata', 'external_id': external_id,
                  'source_sha1': self.source['sha1'], 'identity_state': state,
                  'requested_locale': locale, 'requested_code_state': self.code_state(locale),
                  'effective_locale': None, 'term': None, 'italic': False,
                  'source_kind': 'WIKIDATA_V6_MIRROR', 'publication_authorized': False,
                  'rights_status': 'NOT_REVIEWED_FOR_PUBLICATION', 'status': state}
        if row is None:
            return result
        result.update(revision=row[0], datatype=row[1], observations={})
        for code in _ordered_codes(locale, (), allow_mul):
            obs = self.observation(sid, code)
            result['observations'][code] = obs
            if obs['state'] == 'LABEL_FOUND':
                result.update(status='OBSERVED_LABEL', effective_locale=code, term=obs['label'],
                              mode=_mode(locale, code), italic=code == 'en' and locale != 'en')
                return result
        states = [v['state'] for v in result['observations'].values()]
        result['status'] = 'RESOURCE_NOT_COMPILED' if 'NOT_COMPILED' in states else 'NO_PREFERRED_LABEL'
        return result


def _ordered_codes(locale, variants, allow_mul):
    return list(dict.fromkeys([locale, *[v for v in variants if v not in ('mul', 'en')],
                               *(['nb'] if locale == 'no' else []),
                               *(['mul'] if allow_mul else []), 'en']))


def _mode(requested, effective):
    return 'EXACT' if requested == effective else 'ENGLISH_FALLBACK' if effective == 'en' else 'AUTHORIZED_VARIANT'


class ProjectResolver:
    """Reuse the native scan14 in-memory index for one validated project.

    A resolver lives only for a single batch against unchanged input files.
    Local catalogues remain usable before a complete alpha7 source is available.
    """
    def __init__(self, project, collection, locales, *, semantic_ids=None, allow_mul=False, operational=None):
        from .operations import inspect, DiKError
        from .scan14 import _preindexed_layers
        from .legacy_lexical_reader import LegacyWikidataReader
        reader = LegacyWikidataReader()
        self.checked = inspect(project, record_reader=reader)
        self.legacy_aliases_omitted = reader.missing_aliases
        self.excluded_structured_fields = reader.excluded
        self.excluded_by_id = {}
        for observation in self.excluded_structured_fields:
            observation['path'] = Path(observation['path']).relative_to(project.catalog.resolve().parent).as_posix()
            self.excluded_by_id.setdefault(observation['record']['semantic_id'], []).append(observation)
        self.collection = collection
        self.allow_mul = allow_mul
        self.namespace = self.checked['namespace_id']
        registry = ref.read_json(project.registry)
        kinds = {i['id']: i['kind'] for i in registry['identities'] if i['kind'] in ('entity', 'property')}
        known = set(kinds)
        self.ids = sorted(known) if semantic_ids is None else list(semantic_ids)
        if not self.ids or len(set(self.ids)) != len(self.ids) or set(self.ids) - known:
            raise DiKError('Expected unique registered KQ/KP references')
        self.locales = [ref.check_locale(code) for code in locales]
        if not self.locales or len(set(self.locales)) != len(self.locales):
            raise DiKError('Expected unique requested locales')
        self.id_set = set(self.ids)
        crosswalk = ref.read_json(project.crosswalk)
        _, self.by_local = ref.accepted_exact(crosswalk, self.namespace)
        self.mappings = {m['local_ref']['id']: m for m in crosswalk['mappings']
                         if m['status'] == 'accepted' and m['relation'] == 'exactMatch'
                         and m['local_ref']['namespace_id'] == self.namespace}
        cat = ref.read_json(project.catalog)
        variants = {lang['tag']: lang['fallbacks'] for lang in cat['languages']}
        self.codes = {locale: _ordered_codes(locale, variants.get(locale, ()),
                      allow_mul or 'mul' in variants.get(locale, ())) for locale in self.locales}
        needed = {code for codes in self.codes.values() for code in codes}
        self.by_locale, _ = _preindexed_layers(project, cat, self.id_set, locales=needed,
                                                record_reader=reader.resolution_records)
        self.identity_cache = {}
        self.operational = operational
        self.hint_cache = {}
        self.v5 = operational.project(self.namespace, {sid: kinds[sid] for sid in self.ids},
                                      self.by_local, needed) if operational else {}

    def resolve(self, semantic_id, locale):
        from .operations import DiKError
        if semantic_id not in self.id_set or locale not in self.codes:
            raise DiKError('Reference or locale outside prepared resolution batch')
        checked = self.checked
        collection = self.collection
        external = self.by_local.get(semantic_id)
        mapping = self.mappings.get(semantic_id)
        base = {'namespace_id': self.namespace, 'semantic_id': semantic_id, 'requested_locale': locale,
                'mirror_source_sha1': collection.source['sha1'] if collection else None,
                'external_id': external, 'catalog_id': checked['catalog_id'],
                'catalog_sha256': checked['catalog_sha256'], 'graph_sha256': checked['graph_sha256'],
                'requested_code_state': collection.code_state(locale) if collection else 'NOT_CONFIGURED',
                'mapping_id': mapping['mapping_id'] if mapping else None,
                'mapping_review': mapping['review'] if mapping else None,
                'effective_locale': None, 'term': None, 'italic': False,
                'publication_authorized': False, 'observations': {}}
        if semantic_id in self.excluded_by_id:
            base['unreviewed_structured_field_excluded'] = True
        identity_state = ('NO_ACCEPTED_WIKIDATA_MAPPING' if not external else
                          'RESOURCE_NOT_CONFIGURED' if collection is None else 'NOT_QUERIED')
        base['mirror_identity_state'] = identity_state
        v5 = self.v5.get(semantic_id, {})
        if self.operational is not None:
            base.update(operational_v5_version=self.operational.version,
                        operational_v5_generation=self.operational.generation,
                        operational_v5_state=v5.get('state', 'IDENTITY_NOT_FOUND'),
                        operational_v5_external_id=v5.get('external_id'))
            if 'structured_value' in v5:
                return {**base, 'status': 'STRUCTURED_VALUE', 'source_kind': 'DIK_OPERATIONAL_V5',
                        'structured_value': v5['structured_value'], 'lexical_label_required': False,
                        'representation_required': True}
        sid = row = None
        identity_checked = False
        for code in self.codes[locale]:
            local = self.by_locale.get(code, {}).get(semantic_id)
            if local is not None:
                _, term, layer = local
                return {**base, 'status': 'resolved', 'effective_locale': code,
                        'source_kind': 'KRISTAL_CATALOG', 'term': term, 'layer': layer,
                        'fallback': code != locale, 'mode': _mode(locale, code),
                        'italic': code == 'en' and locale != 'en'}
            cell = v5.get('cells', {}).get(code)
            if cell is not None and not cell['display_only']:
                return {**base, **cell, 'status': 'OBSERVED_LABEL', 'source_kind': 'DIK_OPERATIONAL_V5',
                        'effective_locale': code, 'fallback': code != locale,
                        'mode': _mode(locale, code), 'italic': code == 'en' and locale != 'en'}
            if collection is not None and external and not identity_checked:
                if external not in self.identity_cache:
                    self.identity_cache[external] = collection.identity(external)
                sid, identity_state, row = self.identity_cache[external]
                base['mirror_identity_state'] = identity_state
                identity_checked = True
            if row is not None:
                obs = collection.observation(sid, code)
                base['observations'][code] = obs
                if obs['state'] == 'LABEL_FOUND':
                    return {**base, 'status': 'OBSERVED_LABEL', 'source_kind': 'WIKIDATA_V6_MIRROR',
                            'revision': row[0], 'datatype': row[1], 'effective_locale': code,
                            'rights_status': 'NOT_REVIEWED_FOR_PUBLICATION',
                            'term': obs['label'], 'fallback': code != locale, 'mode': _mode(locale, code),
                            'italic': code == 'en' and locale != 'en'}
            if cell is not None:  # display-only, never mask a real term in the same language
                return {**base, **cell, 'status': 'DISPLAY_ONLY_LABEL', 'source_kind': 'DIK_OPERATIONAL_V5',
                        'effective_locale': code, 'fallback': code != locale,
                        'mode': _mode(locale, code), 'italic': code == 'en' and locale != 'en'}
        status = identity_state if row is None else ('RESOURCE_NOT_COMPILED' if any(o['state'] == 'NOT_COMPILED' for o in base['observations'].values()) else 'NO_PREFERRED_LABEL')
        if self.operational is not None and v5.get('state') == 'FOUND':
            if semantic_id not in self.hint_cache:
                self.hint_cache[semantic_id] = self.operational.original_hints(self.namespace, semantic_id)
            base['original_hints'] = self.hint_cache[semantic_id]
            base['operational_v5_state'] = 'NO_LABEL_IN_REQUESTED_CHAIN'
        return {**base, 'status': status}

    def batch(self):
        from collections import Counter
        results = [self.resolve(sid, locale) for locale in self.locales for sid in self.ids]
        counts = {}
        for locale in self.locales:
            c = Counter()
            for r in results:
                if r['requested_locale'] != locale:
                    continue
                c[('DISPLAY_ONLY_' + r['mode']) if r.get('display_only') else
                  r['mode'] if r['term'] is not None else r['status']] += 1
            counts[locale] = dict(c)
        return {'namespace_id': self.namespace, 'graph_sha256': self.checked['graph_sha256'],
                'catalog_sha256': self.checked['catalog_sha256'], 'identities': len(self.ids),
                'locales': self.locales, 'coverage_scope': ('KRISTAL_CATALOG_AND_OPERATIONAL_V5_AND_OPTIONAL_ALPHA7' if self.operational
                                   else 'KRISTAL_CATALOG_AND_OPTIONAL_ALPHA7_ONLY'),
                'legacy_wikidata_aliases_omitted': self.legacy_aliases_omitted,
                'legacy_unreviewed_structured_fields_excluded': self.excluded_structured_fields,
                'catalog_review_status': ('PARTIAL_UNREVIEWED_FIELDS_EXCLUDED' if self.excluded_structured_fields else 'NO_SUCH_EXCLUSIONS'),
                'mirror_configured': self.collection is not None,
                'operational_v5_included': self.operational is not None,
                'operational_v5_version': self.operational.version if self.operational else None,
                'operational_v5_generation': self.operational.generation if self.operational else None,
                'operational_v5_identity_states': dict(Counter(
                    self.v5.get(sid, {}).get('state', 'IDENTITY_NOT_FOUND') for sid in self.ids
                )) if self.operational else None, 'gf_bindings_created': 0,
                'publication_authorized': False, 'counts': counts, 'results': results}


def resolve_project(project, semantic_id, locale, collection, *, allow_mul=False, operational=None):
    return ProjectResolver(project, collection, [locale], semantic_ids=[semantic_id],
                           allow_mul=allow_mul, operational=operational).resolve(semantic_id, locale)
