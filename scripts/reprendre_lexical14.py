"""Reprise privée Lexical14: réutilise le résolveur natif, jamais les imports.

Le résultat historique reste à son emplacement; la nouvelle campagne écrit
uniquement ses propres résultats et un rapport de références. Aucun canon modifié.
"""
from __future__ import annotations
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from dik._framework import dictionaries as ref
from dik.operations import load_authoring_project
from dik.operational_v5 import OperationalDictionary
from dik.wikidata_v6 import Collection, ProjectResolver

LOCALES = 'fr en es it fi de nl sv da no nn et af pt'.split()
V5_GENERATION = 'DIK_V5243_20261128_184905_28a68496'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def signature(data):
    return data['namespace_id'], data['graph_sha256'], data['catalog_sha256']


def prepare_projects(root):
    projects = {}
    for folder in sorted(root.iterdir()):
        if not folder.is_dir() or not (folder/'.kristal/v11/authoring.json').is_file():
            continue
        # Scope is the explicitly declared local authoring portfolio. No activation.
        p = load_authoring_project(folder)
        graph = ref.read_json(p.graph)
        registry = ref.read_json(p.registry)
        sig = (graph['namespace_id'], ref.sha256(p.graph), ref.sha256(p.catalog))
        require(sig not in projects, f'Profil ambigu (même signature): {folder}')
        ids = {r['id'] for r in registry['identities'] if r['kind'] in ('entity','property')}
        projects[sig] = (folder.name, p, ids)
    return projects


def read_batch(path):
    data = ref.read_json(path)
    if not isinstance(data, dict) or not {'namespace_id','graph_sha256','catalog_sha256','results','locales','identities'}.issubset(data):
        return None
    return data


def validate_batch(data, sig, ids, v5, mirror):
    require(signature(data) == sig, 'Signature projet divergente')
    require(data.get('operational_v5_included') is True and
            data.get('operational_v5_generation') == v5.generation and
            data.get('operational_v5_version') == v5.version, 'Génération V5 divergente')
    require(data.get('mirror_configured') is (mirror is not None), 'Mode V6 divergent')
    require(data.get('publication_authorized') is False and data.get('gf_bindings_created') == 0,
            'Autorisation ou GF inattendus')
    require(len(data['locales']) == len(LOCALES) and set(data['locales']) == set(LOCALES), 'Profil linguistique divergent')
    require(data['identities'] == len(ids), 'Nombre d’identités divergent')
    pairs = set()
    for row in data['results']:
        require(row.get('namespace_id') == sig[0] and row.get('graph_sha256') == sig[1] and
                row.get('catalog_sha256') == sig[2] and row.get('publication_authorized') is False,
                'Cellule non conforme au projet')
        require(row.get('mirror_source_sha1') == (mirror.source['sha1'] if mirror else None), 'Source V6 divergente')
        pair = (row['semantic_id'], row['requested_locale'])
        require(pair[0] in ids and pair[1] in LOCALES and pair not in pairs, 'Cellule inattendue ou dupliquée')
        pairs.add(pair)
    require(len(pairs) == len(ids)*len(LOCALES), 'Lot incomplet')


def prior_batches(directory, projects, v5, expected):
    prior = {}
    for path in sorted(directory.rglob('*.json')):
        try:
            data = read_batch(path)
        except (ValueError, OSError) as exc:
            # Failed jobs may have left incomplete JSON; never count as success.
            print(f'Non exploitable: {path}: {exc}', file=sys.stderr)
            continue
        if data is None:
            continue
        sig = signature(data)
        require(sig in projects, f'Ancien résultat sans profil courant identique: {path}')
        require(sig not in prior, f'Résultats historiques ambigus: {path}')
        validate_batch(data, sig, projects[sig][2], v5, None)
        prior[sig] = {'path': str(path), 'sha256': ref.sha256(path)}
    require(len(prior) == expected, f'{len(prior)} résultats historiques qualifiés; {expected} attendus. Aucun traitement lancé.')
    return prior


def publish_new(path, data):
    # Commit sans écrasement: lien atomique d'un fichier intégralement écrit.
    fd, name = tempfile.mkstemp(prefix='.lexical-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
        os.link(name, path)  # same volume; NTFS or POSIX; fails if target exists
    finally:
        Path(name).unlink(missing_ok=True)


def campaign(args):
    locals_root = args.locals.resolve(strict=True)
    output = args.output.resolve()
    previous = args.previous.resolve(strict=True) if args.previous else None
    require(not output.is_relative_to(locals_root) and not locals_root.is_relative_to(output), 'Sortie et corpus doivent être séparés')
    require(previous is None or (not output.is_relative_to(previous) and not previous.is_relative_to(output)), 'Sortie et résultats historiques doivent être séparés')
    require(not (previous and args.v6_collection), 'Reprise V5 et génération fédérée V6 doivent rester distinctes')
    projects = prepare_projects(locals_root)
    require(len(projects) == args.expected_profiles, f'{len(projects)} profils déclarés; {args.expected_profiles} attendus')
    with ExitStack() as stack:
        v5 = stack.enter_context(OperationalDictionary(args.v5_db))
        require(v5.version == '5.24.3' and v5.generation == V5_GENERATION, 'Sélectionner la génération V5.24.3 historique complète')
        mirror = stack.enter_context(Collection(args.v6_collection)) if args.v6_collection else None
        if mirror:
            require(all(mirror.code_state(code)=='COMPILED' for code in [None,*LOCALES,'nb']), 'Registre ou langue requise non compilée')
            for code in [None,*LOCALES,'nb']:
                mirror._db(code)  # native read-only metadata validation, no full scans
        prior = prior_batches(previous, projects, v5, args.expected_previous) if previous else {}
        output.mkdir(parents=True, exist_ok=True)
        report = {'mode': 'V5_V6' if mirror else 'V5_REPRISE', 'locales': LOCALES,
                  'v5_generation': v5.generation, 'v6_source_sha1': mirror.source['sha1'] if mirror else None,
                  'publication_authorized': False, 'profiles': len(projects), 'entries': []}
        for index, (sig, (name, project, ids)) in enumerate(projects.items(), 1):
            row = {'kristal': name, 'namespace_id': sig[0], 'graph_sha256': sig[1], 'catalog_sha256': sig[2]}
            report['entries'].append(row)
            print(f'{index}/{len(projects)} {name}', flush=True)
            try:
                if sig in prior:
                    row.update(status='PRESERVED', **prior[sig]); continue
                target = output/(name+'.json')
                if target.exists():
                    data = read_batch(target)
                    require(data is not None, f'Sortie existante non valide: {target}')
                    validate_batch(data, sig, ids, v5, mirror)
                    row.update(status='REUSED', path=str(target), sha256=ref.sha256(target),
                               legacy_unreviewed_structured_fields_excluded=len(data.get('legacy_unreviewed_structured_fields_excluded', []))); continue
                data = ProjectResolver(project, mirror, LOCALES, operational=v5).batch()
                validate_batch(data, sig, ids, v5, mirror)
                publish_new(target, data)
                row.update(status='OK', path=str(target), sha256=ref.sha256(target),
                           legacy_wikidata_aliases_omitted=data['legacy_wikidata_aliases_omitted'],
                           legacy_unreviewed_structured_fields_excluded=len(data.get('legacy_unreviewed_structured_fields_excluded', [])),
                           counts=data['counts'])
            except Exception as exc:
                row.update(status='ERROR', error=f'{type(exc).__name__}: {exc}')
                print(row['error'], file=sys.stderr, flush=True)
        report['counts'] = {status: sum(r['status']==status for r in report['entries']) for status in ['PRESERVED','REUSED','OK','ERROR']}
        receipt = output/('rapport-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]+'.json')
        publish_new(receipt, report)
        print(json.dumps(report['counts']), '\nRapport:', receipt, flush=True)
        return 2 if report['counts']['ERROR'] else 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--locals', required=True, type=Path)
    p.add_argument('--v5-db', required=True, type=Path)
    p.add_argument('--previous', type=Path)
    p.add_argument('--v6-collection', type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--expected-profiles', type=int, default=77)
    p.add_argument('--expected-previous', type=int, default=18)
    args = p.parse_args()
    try:
        return campaign(args)
    except (OSError, ValueError, KeyError) as exc:
        print(f'Reprise interrompue: {exc}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
