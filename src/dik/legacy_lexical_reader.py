"""Private diK adapter for two historical dictionary formats.

The strict Framework audit remains the default. Missing Wikidata aliases are
unobserved. Historical structured-field records lacking alignment decisions
are audited as observations but excluded from lexical resolution, never promoted.
"""
import json
from ._framework import dictionaries as ref


class LegacyWikidataReader:
    def __init__(self):
        self.missing_aliases = 0
        self.excluded = []

    @staticmethod
    def _unreviewed_field(record):
        return (isinstance(record, dict)
                and record.get('source_system') == 'kristal-structured-value-model'
                and record.get('source_snapshot') == 'wikidata-structured-20261026-v3'
                and record.get('language') == 'en'
                and record.get('license') == 'CC0-1.0'
                and isinstance(record.get('semantic_id'), str)
                and record['semantic_id'].startswith('KP')
                and isinstance(record.get('preferred_term'), str)
                and record.get('source_record_id') == 'field:' + record['preferred_term']
                and isinstance(record.get('alignment'), dict)
                and set(record['alignment']) == {'evidence_refs'})

    @staticmethod
    def _validate_observation(record):
        # Validate against the unchanged external schema. The ONLY tolerated
        # errors for this excluded observation are the two absent review fields.
        # No fabricated values, no claim of schema conformity or approval.
        schema = ref.read_json(ref.SCHEMAS/'kristal-external-lexical-record.schema.json')
        errors = list(ref.Draft202012Validator(schema).iter_errors(record))
        expected = {"'decision_id' is a required property", "'reviewer' is a required property"}
        if (len(errors) != 2 or any(e.validator != 'required' or list(e.path) != ['alignment'] for e in errors)
                or {e.message for e in errors} != expected):
            ref.check_schema(record, 'kristal-external-lexical-record.schema.json')
            raise ref.DictionaryError('Unexpected legacy structured-field validation state')

    def __call__(self, path, kind):
        yield from self._records(path, kind, audit=True)

    def resolution_records(self, path, kind):
        yield from self._records(path, kind, audit=False)

    def _records(self, path, kind, *, audit):
        if kind not in ('wikidata', 'external'):
            yield from ref.layer_records(path, kind)
            return
        with path.open('r', encoding='utf-8') as stream:
            for line_no, line in enumerate(stream, 1):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except ValueError as exc:
                    raise ref.DictionaryError(f'{path.name}:{line_no}: invalid JSONL: {exc}') from exc
                if kind == 'external':
                    if self._unreviewed_field(record):
                        self._validate_observation(record)
                        if audit:
                            # The existing audit checks the original layer digest,
                            # namespace, locale, license, registered identity, KS
                            # evidence, duplicate and NFC rules on this raw record.
                            self.excluded.append({'path': str(path), 'line': line_no,
                                'reason': 'MISSING_ALIGNMENT_DECISION_AND_REVIEWER', 'record': record})
                            yield record, None
                        # Never index or select this observation for resolution.
                        continue
                    ref.check_schema(record, 'kristal-external-lexical-record.schema.json')
                elif isinstance(record, dict) and 'aliases' not in record:
                    ref.check_schema({**record, 'aliases': []}, 'kristal-wikidata-lexical-record.schema.json')
                    if audit:
                        self.missing_aliases += 1
                else:
                    ref.check_schema(record, 'kristal-wikidata-lexical-record.schema.json')
                yield record, None
