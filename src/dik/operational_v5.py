"""Read the operational V5.24 dictionary in place; never compile or promote it.

Physical tables from the V5.22 producer and V5.24.3/4 deliveries. One explicit
completed generation, selected by the caller. No automatic activation.
"""
from __future__ import annotations

import json
from pathlib import Path
import sqlite3


# Earlier producers did not consistently store a display_only flag. Preserve
# the explicitly display-oriented methods as such, not as grammatical lexemes.
_DISPLAY_SOURCES = {'english_gloss_v5221', 'english_technical_v5222',
                    'english_reference_display_v5230'}
_DISPLAY_METHODS = {'assistant_authored_technical_gloss',
                    'historical_english_key_display', 'document_reference_rendered',
                    'metadata_field_readable', 'metadata_value_readable',
                    'legacy_physics_key_readable',
                    'ENGLISH_ASSISTANT_TECHNICAL_GLOSS_PROPOSED'}


def _provenance_flags(provenance, source):
    """Preserve evidence as-is; derive a conservative aggregate only.

    Multiple reviews are never upgraded: expose a scalar only on unanimity.
    Opaque/empty lists are display-only rather than qualified observations.
    """
    if isinstance(provenance, dict):
        entries = [provenance]
    elif isinstance(provenance, list):
        entries = provenance
    else:
        raise ValueError('V5 provenance must be an object or list')
    opaque = not entries or any(not isinstance(item, dict) for item in entries)
    records = [item for item in entries if isinstance(item, dict)]
    display_only = (opaque or source in _DISPLAY_SOURCES or any(
        item.get('display_only') is True or item.get('kind') in _DISPLAY_METHODS
        or item.get('source') in _DISPLAY_SOURCES for item in records))
    reviews = [item.get('review_status') for item in records]
    review_status = (reviews[0] if not opaque and reviews and
                     all(value == reviews[0] for value in reviews) else None)
    return display_only, review_status


class OperationalDictionary:
    """Read-only connection reusable across projects. No new persistent index."""
    def __init__(self, path):
        self.path = Path(path).resolve(strict=True)
        # The producer writes these two files only on completion. Use its
        # existing completion protocol; do not rehash the entire dictionary.
        report = json.loads((self.path.parent / 'report.json').read_text(encoding='utf-8'))
        complete = (self.path.parent / 'COMPLETE').read_text(encoding='ascii').strip()
        if not complete or report.get('database_sha256') != complete:
            raise ValueError('V5 generation report/COMPLETE mismatch')
        self.db = sqlite3.connect(self.path.as_uri() + '?mode=ro', uri=True)
        try:
            self.db.execute('PRAGMA query_only=ON')
            self.db.execute('BEGIN')
            row = self.db.execute("SELECT v FROM meta WHERE k='report'").fetchone()
            if row is None:
                raise ValueError('V5 embedded report missing')
            embedded = json.loads(row[0])
            if embedded.get('version') != report.get('version') or any(
                embedded.get(key) != report.get(key) for key in ('identities', 'structured_total', 'preferred_after')
            ) or report.get('publication_authorized') is not False:
                raise ValueError('V5 embedded report does not match selected generation')
            self.version = report['version']
            self.generation = self.path.parent.name
        except BaseException:
            self.db.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    def project(self, namespace, kinds, mappings, codes):
        """Index only the relevant namespace, KQ/KP and locales in memory."""
        result = {}
        for sid, kind, wid in self.db.execute(
            'SELECT sid,kind,wid FROM identity WHERE ns=?', (namespace,)
        ):
            if sid not in kinds:
                continue
            state = ('KIND_MISMATCH' if kind != kinds[sid] else
                     'MAPPING_MISMATCH' if wid and wid != mappings.get(sid) else 'FOUND')
            result[sid] = {'state': state, 'external_id': wid, 'cells': {}}
        for sid, typ, shape, raw in self.db.execute(
            'SELECT sid,value_type,shape_kind,provenance FROM structured_value_v5222 WHERE ns=?', (namespace,)
        ):
            entry = result.get(sid)
            if entry and entry['state'] == 'FOUND':
                entry['structured_value'] = {'value_type': typ, 'shape_kind': shape,
                                             'provenance': json.loads(raw)}
        for sid, lang, label, source, raw in self.db.execute(
            'SELECT sid,lang,label,source,provenance FROM preferred WHERE ns=?', (namespace,)
        ):
            entry = result.get(sid)
            if (not entry or entry['state'] != 'FOUND' or lang not in codes or
                not isinstance(label, str) or not label.strip()):
                continue
            provenance = json.loads(raw)
            display_only, review_status = _provenance_flags(provenance, source)
            entry['cells'][lang] = {'term': label, 'source': source,
                'provenance': provenance, 'display_only': display_only,
                'review_status': review_status,
                'publication_authorized': False}
        return result

    def original_hints(self, namespace, semantic_id):
        rows = self.db.execute(
            "SELECT lang,label,source,provenance FROM preferred WHERE ns=? AND sid=? "
            "ORDER BY CASE lang WHEN 'fr' THEN 0 ELSE 1 END, lang LIMIT 4", (namespace, semantic_id)
        ).fetchall()
        rows += self.db.execute(
            "SELECT lang,label,source,provenance FROM lexical WHERE ns=? AND sid=? AND lang='und' "
            "ORDER BY source LIMIT 4", (namespace, semantic_id)
        ).fetchall()
        return [{'language': lang, 'label': label, 'source': source, 'provenance': json.loads(raw)}
                for lang, label, source, raw in rows]
