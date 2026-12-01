"""Entry point of the local/offline diK 0.1 CLI."""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import sqlite3
import zlib
from pathlib import Path

from . import __version__
from .operations import (DiKError, coverage_report, dictionaries_audit,
                         dictionary_resolve, import_wikidata_local, inspect,
                         load_project, serialize_json, write_new)
from ._framework.dictionaries import DictionaryError
from .projection import (project_graph, restore_projection, readable_markdown)
from .compact import project_compact
from .index import build as build_index, reverse_lookup
from .governance import append_review, journal_records
from .portfolio import portfolio_report
from .legacy import conversion_candidates, validate_plan_source
from .patches import inspect_patch
from .curation import publish_preference
from .sync import import_idempotent
from .mirror import fetch_dump
from .snapshot_diff import compare_snapshots
from .mirror_import import import_verified_mirror
from .large_import import import_large
from .wikidata_evolution import analyze_evolution
from .redirect_sources import extract_api_redirects
from .wikidata_probe import probe_crosswalk_redirects
from .webapp import serve
from .reconcile import publish_crosswalk
from .conciliation import conflicts,variants,conflict_detail


def make_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog='dik', description='diK — gestion locale des dictionnaires Kristal')
    p.add_argument('--version', action='version', version=f'diK {__version__}')
    sub = p.add_subparsers(dest='area', required=True)

    project = sub.add_parser('project', help='Inspecter un projet Kristal v11')
    ps = project.add_subparsers(dest='command', required=True)
    inspect_p = ps.add_parser('inspect', help='Vérifier graphe, registre, catalogues, crosswalk')
    inspect_p.add_argument('--project', required=True, help='Chemin vers dik.project.json')
    inspect_p.add_argument('--output', help='Créer un nouveau rapport JSON')

    dictionaries = sub.add_parser('dictionaries', help='Auditer ou consulter les dictionnaires')
    ds = dictionaries.add_subparsers(dest='command', required=True)
    audit = ds.add_parser('audit', help='Vérifier SHA-256, schémas, fallbacks et conflits')
    audit.add_argument('--project', required=True)
    audit.add_argument('--output')
    resolve = ds.add_parser('resolve', help='Obtenir un libellé sans modifier le graphe')
    resolve.add_argument('--project', required=True)
    resolve.add_argument('--id', required=True)
    resolve.add_argument('--locale', required=True)
    resolve.add_argument('--v6-collection', help='Collection alpha7 publiee, optionnelle, lecture seule')
    resolve.add_argument('--v5-db', help='Base dictionary.sqlite V5 opérationnelle, génération explicite en lecture seule')
    resolve.add_argument('--allow-mul', action='store_true', help='Libelle generique applicable (V6)')
    batch = ds.add_parser('resolve-batch', help='Consulter des KQ/KP en plusieurs langues, avec index natif en mémoire')
    source = batch.add_mutually_exclusive_group(required=True)
    source.add_argument('--project', help='Manifeste dik.project.json explicite')
    source.add_argument('--kristal', help='Racine avec profil authoring v11 déclaré')
    batch.add_argument('--id', nargs='+', help='KQ/KP sélectionnés; défaut: tous les KQ/KP du registre')
    batch.add_argument('--locale', nargs='+', required=True)
    batch.add_argument('--v6-collection', help='Collection alpha7 publiée facultative')
    batch.add_argument('--v5-db', help='Base dictionary.sqlite V5 opérationnelle, génération explicite en lecture seule')
    batch.add_argument('--allow-mul', action='store_true')
    batch.add_argument('--output', help='Nouveau rapport JSON privé')
    compare=ds.add_parser('compare',help='Comparer les sources d’un KQ/KP sans les fusionner')
    compare.add_argument('--project',required=True); compare.add_argument('--index',required=True)
    compare.add_argument('--id',required=True);compare.add_argument('--locale',required=True)
    con=ds.add_parser('conflicts',help='Liste paginée des contradictions et homonymes')
    con.add_argument('--project',required=True);con.add_argument('--index',required=True)
    con.add_argument('--locale',required=True);con.add_argument('--kind',choices=['KQ','KP','all'],default='all')
    con.add_argument('--type',choices=['competing_preferred','shared_term','all'],default='all')
    con.add_argument('--page',type=int,default=1);con.add_argument('--page-size',type=int,default=25)
    con.add_argument('--output')
    detail=ds.add_parser('conflict-detail',help='Observations vérifiables pour un conflit')
    detail.add_argument('--project',required=True);detail.add_argument('--index',required=True)
    detail.add_argument('--locale',required=True);detail.add_argument('--kind',required=True,choices=['KQ','KP'])
    detail.add_argument('--type',required=True,choices=['competing_preferred','shared_term'])
    detail.add_argument('--key',required=True)

    coverage = sub.add_parser('coverage', help='Rapport de complétude d’un Kristal')
    cs = coverage.add_subparsers(dest='command', required=True)
    report = cs.add_parser('report', help='KQ/KP couverts pour chaque langue sélectionnée')
    report.add_argument('--project', required=True)
    report.add_argument('--locales', help='Séparées par virgule; défaut: toutes les langues du catalogue')
    report.add_argument('--missing-sample-limit', type=int, default=25)
    report.add_argument('--output', help='Créer un rapport JSON sans écraser un fichier')
    report.add_argument('--csv', help='Créer un CSV récapitulatif séparé')

    scan14 = cs.add_parser('scan14', help='Scanner les 14 langues diK/Spek et exporter les lacunes KQ/KP')
    scan14.add_argument('--project', required=True, help='Manifeste diK de projet réel à auditer')
    scan14.add_argument('--out', required=True, help='Nouveau dossier de rapports (ne doit pas exister)')
    scan14.add_argument('--konstellation', help='Répertoire/ZIP Konstellation facultatif (inventaire non aligné)')
    scan14.add_argument('--corpus', default='data/demo.pack.json', help='Pack relatif au dossier Konstellation')
    scan14.add_argument('--spek', help='Répertoire/ZIP Spek pour contrôler les 14 cibles')
    scan14.add_argument('--handoff', help='Fichier handoff.json diK explicite pour contrôler les 14 cibles')

    multi14 = cs.add_parser('kristals14', help='Scanner tous les Kristals locaux × 14 langues; rapports sous diK/reports')
    multi14.add_argument('--root', default=r'C:\mycode' if sys.platform == 'win32' else '.',
                         help='Dossier racine des dépôts Kristals (Windows: C:\\mycode)')
    multi14.add_argument('--dik-root', help='Dossier du dépôt diK; défaut: dépôt contenant ce module')
    multi14.add_argument('--reports-root', help='Sous-dossier de diK pour les rapports (défaut: reports/scans_14_langues)')
    multi14.add_argument('--min-kristals', type=int, default=1, help='Nombre minimum attendu pour éviter un scan de mauvaise racine')

    resolved = cs.add_parser('resolve14', help='Resoudre les IDs des Kristals OFFICIELS dans 14 langues, sans traduction')
    resolved.add_argument('--official-root',
                          help='Repertoire kristals/ du catalogue officiel kristal-public')
    resolved.add_argument('--sources-root', default=r'C:\mycode' if sys.platform=='win32' else '.',
                          help='Recherche de catalogues v11 audites dans les depots locaux')
    resolved.add_argument('--dik-root', help='Depot diK recevant les rapports')
    resolved.add_argument('--reports-root', help='Sous-dossier de diK (defaut: reports/resolution_14_langues)')
    resolved.add_argument('--min-kristals', type=int, default=126, help='Minimum officiel attendu')
    resolved.add_argument('--resource-registry', help='Registre cree par dik sources discover; limite les catalogues examines')
    resolved.add_argument('--wikidata-source-id', help='Pointer explicitement un dump Q/P inventorie; observation uniquement')
    resolved.add_argument('--wikidata-dump', help='Dump local Wikidata Q/P JSONL(.gz/.bz2) facultatif')
    resolved.add_argument('--approved-sha256', help='Empreinte de reference du dump verifiee independamment (facultatif)')
    resolved.add_argument('--observe-qid-lexicon', action='store_true',
                          help='Observer les labels explicites du lexique QID local; candidats seulement, aucun ajout a la couverture')
    resolved.add_argument('--online-index', help='Cache Wikidata V5.6 déjà téléchargé (lecture locale vérifiée, candidats seulement)')
    resolved.add_argument('--observe-wikidata-thematic', action='store_true',
                          help='Inspecter les JSONL Wikidata thematiques avec SHA; sorties candidates separees, aucune activation')
    resolved.add_argument('--wikidata-max-rows-per-pass', type=int, default=0,
                          help='Budget de lignes par passage et source; 0=parcourir jusqu a EOF, reprise au prochain scan')
    resolved.add_argument('--wikidata-max-bytes-per-pass', type=int, default=0,
                          help='Budget d octets par passage/source; 0=jusqu a EOF')
    resolved.add_argument('--wikidata-max-candidates', type=int, default=40000,
                          help='Maximum de formes candidates en checkpoint par source (aucune activation)')

    sources = sub.add_parser('sources', help='Localiser et referencer les ressources linguistiques sans les deplacer')
    source_sub = sources.add_subparsers(dest='command', required=True)
    locate = source_sub.add_parser('discover', help='Inventaire cible hors-ligne; aucune activation implicite')
    locate.add_argument('--sources-root', default=r'C:\mycode' if sys.platform == 'win32' else '.')
    locate.add_argument('--extra-root', action='append', default=[], help='Dossier supplementaire autorise (repeatable)')
    locate.add_argument('--dik-root', help='Depot diK ou ranger le registre sous reports/resources')
    locate.add_argument('--reports-root', help='Sous-dossier relatif diK/reports (defaut: reports/resources)')
    locate.add_argument('--max-files', type=int, default=20000)
    locate.add_argument('--max-hash-bytes', type=int, default=64 * 1024 * 1024)
    check = source_sub.add_parser('verify', help='Controle des chemins et empreintes du registre; sans activation')
    check.add_argument('--registry', required=True)
    check.add_argument('--max-hash-bytes', type=int, default=64 * 1024 * 1024)
    qualify = source_sub.add_parser('qualify', help='Qualifier les pointeurs GF/Wikidata/v11, sans activer de sources')
    qualify.add_argument('--registry', required=True)
    qualify.add_argument('--dik-root', help='Depot diK recevant les rapports sous reports/resources')
    qualify.add_argument('--reports-root', default='reports/resources')
    qualify.add_argument('--max-hash-bytes', type=int, default=64 * 1024 * 1024)
    online_catalog = source_sub.add_parser('online-catalog',
        help='Répertoire des fournisseurs en ligne et de leurs conditions, sans réseau')
    online_fetch = source_sub.add_parser('online-fetch',
        help='Interroger Wikidata uniquement pour les Q/P exactMatch acceptés; cache candidat')
    online_fetch.add_argument('--official-root', required=True,
        help='Dossier des 126 Kristals officiels')
    online_fetch.add_argument('--dik-root', help='Répertoire diK; cache exclusivement sous reports')
    online_fetch.add_argument('--allow-network', action='store_true',
        help='Consentement explicite: requêtes HTTPS ciblées à Wikidata')
    online_fetch.add_argument('--max-ids', type=int, default=2500)
    online_fetch.add_argument('--batch-size', type=int, default=25)
    online_fetch.add_argument('--min-kristals', type=int, default=126)
    online_fetch.add_argument('--refresh', action='store_true',
        help='Rafraîchir les Q/P déjà en cache sans les approuver')
    online_fetch.add_argument('--user-agent',
        help='User-Agent Wikimedia descriptif avec contact, si disponible')

    exporter = source_sub.add_parser('export-v53', help='Alias historique : exporter le diagnostic Wikidata expurgé')
    exporter.add_argument('--dik-root', help='Depot diK pour le ZIP sous reports')
    exporter.add_argument('--resolution-dir', required=True, help='Dossier du scan V5.3 sous reports')
    exporter.add_argument('--registry', help='Registre local (seuls comptes agrégés exportés)')
    exporter54 = source_sub.add_parser('export-v54', help='Exporter le bilan V5.4 expurgé des chemins et formes')
    exporter54.add_argument('--dik-root', help='Depot diK pour le ZIP sous reports')
    exporter54.add_argument('--resolution-dir', required=True, help='Dossier du scan sous reports')
    exporter54.add_argument('--registry', help='Registre local (comptages agreges)')

    exporter56 = source_sub.add_parser('export-v56', help='Exporter le bilan V5.6 sans chemins ni formes en clair')
    exporter56.add_argument('--dik-root')
    exporter56.add_argument('--resolution-dir', required=True)
    exporter56.add_argument('--registry')

    exporter55 = source_sub.add_parser('export-v55', help='Exporter le bilan V5.5 expurgé des formes et chemins')
    exporter55.add_argument('--dik-root', help='Depot diK pour le ZIP sous reports')
    exporter55.add_argument('--resolution-dir', required=True, help='Dossier du scan sous reports')
    exporter55.add_argument('--registry', help='Registre local (comptages agreges)')

    projection = sub.add_parser('projection', help='Projeter et restaurer un Kristal sémantique sans perte')
    pjs = projection.add_subparsers(dest='command', required=True)
    export = pjs.add_parser('export', help='Créer une projection lisible réversible (JSON)')
    export.add_argument('--project', required=True)
    export.add_argument('--locale', required=True)
    export.add_argument('--output', required=True, help='Nouveau JSON de projection réversible')
    export.add_argument('--markdown', help='Copie de lecture humaine optionnelle, NON réversible seule')
    export.add_argument('--format', choices=['compact','verbose'], default='compact',
                        help='compact (defaut) de-duplique les libelles; verbose preserve le format v0.2')
    export.add_argument('--style', choices=['annotated','clean'], default='annotated',
                        help='Lecture annotée avec KQ/KP ou épurée (IDs dans JSON seulement)')
    restore = pjs.add_parser('restore', help='Restaurer le graphe pur depuis les références embarquées')
    restore.add_argument('--input', required=True, help='Enveloppe diK JSON générée par export')
    restore.add_argument('--output', required=True, help='Nouveau fichier graphe JSON (pas de remplacement)')
    restore.add_argument('--project', help='Recommandé: vérification contre le projet d’origine et dictionnaires')
    verify = pjs.add_parser('verify', help='Vérifier la projection sans écrire de graphe')
    verify.add_argument('--input', required=True)
    verify.add_argument('--project', help='Recommandé: contrôle renforcé contre le projet source')

    wikidata = sub.add_parser('wikidata', help='Importer depuis une copie locale Wikidata')
    ws = wikidata.add_subparsers(dest='command', required=True)
    imp = ws.add_parser('import-local', help='Import streaming .json/.jsonl/.gz/.bz2 (identités approuvées seulement)')
    imp.add_argument('--dump', required=True)
    imp.add_argument('--crosswalk', required=True)
    imp.add_argument('--registry', required=True)
    imp.add_argument('--namespace', required=True)
    imp.add_argument('--snapshot', required=True)
    imp.add_argument('--locales', required=True)
    imp.add_argument('--output', required=True, help='Nouveau dossier snapshot, doit être inexistant')
    idx = sub.add_parser('index', help='Index SQLite dérivé et reconstructible')
    xi = idx.add_subparsers(dest='command', required=True)
    bi=xi.add_parser('build'); bi.add_argument('--project',required=True);bi.add_argument('--output',required=True)
    ri=xi.add_parser('lookup');ri.add_argument('--project',required=True);ri.add_argument('--index',required=True)
    ri.add_argument('--term',required=True);ri.add_argument('--locale',required=True)
    ri.add_argument('--kind',required=True,choices=['KQ','KP'])
    rv=sub.add_parser('review',help='Décisions append-only vérifiables, pas de promotion automatique')
    vs=rv.add_subparsers(dest='command',required=True)
    a=vs.add_parser('append');a.add_argument('--project',required=True);a.add_argument('--decision',required=True);a.add_argument('--journal',required=True)
    l=vs.add_parser('list');l.add_argument('--journal',required=True)
    port=sub.add_parser('portfolio',help='Rapports de complétude multi-Kristals')
    ports=port.add_subparsers(dest='command',required=True)
    pr=ports.add_parser('coverage');pr.add_argument('--projects',required=True,nargs='+');pr.add_argument('--locales',required=True);pr.add_argument('--output')
    legacy=sub.add_parser('legacy',help='Plans de migration non exécutables')
    ls=legacy.add_subparsers(dest='command',required=True)
    plan=ls.add_parser('plan');plan.add_argument('--project',required=True);plan.add_argument('--source',required=True)
    plan.add_argument('--index',required=True);plan.add_argument('--roles',required=True)
    plan.add_argument('--locale',required=True);plan.add_argument('--output',required=True)
    pv=ls.add_parser('verify');pv.add_argument('--source',required=True);pv.add_argument('--plan',required=True)
    patch=sub.add_parser('patch',help='Vérifier une intention sans modifier le graphe')
    pts=patch.add_subparsers(dest='command',required=True)
    pat=pts.add_parser('verify');pat.add_argument('--intent',required=True);pat.add_argument('--graph',required=True)
    cura=sub.add_parser('curate',help='Nouvelle couche lexicale approuvée et immuable')
    cus=cura.add_subparsers(dest='command',required=True)
    edit=cus.add_parser('publish');edit.add_argument('--project',required=True);edit.add_argument('--id',required=True)
    edit.add_argument('--locale',required=True);edit.add_argument('--term',required=True)
    edit.add_argument('--reviewer',required=True);edit.add_argument('--decision-id',required=True)
    edit.add_argument('--reason',required=True);edit.add_argument('--output',required=True)
    sync=sub.add_parser('sync',help='Import local idempotent depuis snapshot Wikidata')
    ss=sync.add_subparsers(dest='command',required=True)
    fetch = ss.add_parser('fetch', help='Télécharger un dump HTTPS officiel avec reprise byte-range vérifiée')
    fetch.add_argument('--url', required=True, help='URL HTTPS officielle dumps.wikimedia.org')
    fetch.add_argument('--root', required=True, help='Dossier de miroirs, publication isolée par snapshot')
    fetch.add_argument('--snapshot', required=True, help='Nom immuable de snapshot')
    fetch.add_argument('--sha256', help='Empreinte amont de confiance; sinon dump marqué NON vérifié')
    fetch.add_argument('--max-bytes', type=int, default=250 * 1024**3)
    fetch.add_argument('--timeout', type=int, default=60)
    verified = ss.add_parser('import-mirror', help='Importer un miroir téléchargé avec SHA-256 amont approuvé')
    verified.add_argument('--manifest', required=True)
    verified.add_argument('--sha256', required=True, help='Empreinte approuvée indépendamment du manifeste du miroir')
    verified.add_argument('--crosswalk', required=True)
    verified.add_argument('--registry', required=True)
    verified.add_argument('--namespace', required=True)
    verified.add_argument('--locales', required=True)
    verified.add_argument('--root', required=True)
    diff = ss.add_parser('diff', help='Comparer deux catalogues Wikidata immuables, sans adoption')
    diff.add_argument('--before', required=True)
    diff.add_argument('--after', required=True)
    diff.add_argument('--crosswalk', required=True)
    diff.add_argument('--registry', required=True)
    diff.add_argument('--sample-limit', type=int, default=25)
    diff.add_argument('--events', help='Écrire un JSONL de tous les changements, sans écraser')
    diff.add_argument('--revision-only', action='store_true', help='Inclure les révisions purement techniques')
    probe=ss.add_parser('probe-redirects', help='Interroger explicitement l’API officielle pour les Q/P déjà approuvés (quotas stricts)')
    probe.add_argument('--crosswalk',required=True)
    probe.add_argument('--registry',required=True)
    probe.add_argument('--namespace',required=True)
    probe.add_argument('--output',required=True,help='Archive JSONL des réponses API, aucune adoption')
    probe.add_argument('--user-agent',required=True,help='Agent identifiable avec contact utilisateur')
    probe.add_argument('--max-ids',type=int,default=500)
    probe.add_argument('--batch-size',type=int,default=25)
    probe.add_argument('--timeout',type=int,default=30)
    probe.add_argument('--delay-seconds',type=float,default=1.0)
    extractor=ss.add_parser('extract-redirects', help='Normaliser des réponses réelles MediaWiki Action API en événements revus (hors ligne)')
    extractor.add_argument('--source',required=True,help='JSON ou JSONL de réponses action=query&redirects=1')
    extractor.add_argument('--format',choices=['action-api-json','action-api-jsonl'],default='action-api-json')
    extractor.add_argument('--snapshot',required=True)
    extractor.add_argument('--output',required=True,help='Nouveau JSONL normalisé, sans écrasement')
    extractor.add_argument('--approved-sha256',help='SHA-256 source approuvé indépendamment')
    extractor.add_argument('--max-bytes',type=int,default=128 * 1024 * 1024)
    extractor.add_argument('--max-records',type=int,default=250000)
    evo=ss.add_parser('evolution',help='Impact des redirections/retraits/scissions Wikidata sur les mappings actifs (revue seule)')
    evo.add_argument('--observations', required=True, help='JSONL normalisé par diK, PAS un dump Wikidata brut')
    evo.add_argument('--crosswalk', required=True)
    evo.add_argument('--registry', required=True)
    evo.add_argument('--namespace', required=True)
    evo.add_argument('--snapshot', required=True)
    evo.add_argument('--approved-sha256', help='SHA-256 indépendant des observations normalisées; sinon non authentifiées')
    evo.add_argument('--max-records', type=int, default=250000)
    evo.add_argument('--sample-limit', type=int, default=25)
    evo.add_argument('--events', help='JSONL complet des impacts; jamais écrasé')
    evo.add_argument('--output', help='Rapport JSON synthétique; jamais écrasé')
    large=ss.add_parser('import-large', help='Importer un dump local avec checkpoint SQLite et reprise')
    for name in ('dump','crosswalk','registry','namespace','snapshot','locales','root'):
        large.add_argument('--'+name,required=True)
    large.add_argument('--approved-sha256',help='SHA-256 d’origine vérifié indépendamment (optionnel)')
    large.add_argument('--batch-lines',type=int,default=5000)
    large.add_argument('--max-line-bytes',type=int,default=128 * 1024 * 1024)
    si=ss.add_parser('import-local')
    for name in ('dump','crosswalk','registry','namespace','snapshot','locales','root'):
        si.add_argument('--'+name,required=True)
    reconcile = sub.add_parser('reconcile', help='Exporter un nouveau crosswalk depuis décisions revues')
    reconcile.add_argument('--project',required=True);reconcile.add_argument('--journal',required=True)
    reconcile.add_argument('--revision-id',required=True);reconcile.add_argument('--output',required=True)
    serve_p = sub.add_parser('serve', help='Atelier local : consultation et curation optionnelle')
    serve_p.add_argument('--project',required=True);serve_p.add_argument('--index')
    serve_p.add_argument('--port',type=int,default=8765)
    serve_p.add_argument('--workspace',help='Dossier distinct pour publier de nouveaux catalogues locaux; absent = consultation seulement')
    world = sub.add_parser('world', help='DIK-LEX-1 : registre mondial, IANA, lexèmes et relais GF (candidats)')
    world_sub = world.add_subparsers(dest='world_command', required=True)
    v6 = world_sub.add_parser('v6-lookup', help='Lire les observations Q/P alpha7 sans dump ni compilateur')
    v6.add_argument('--collection', required=True)
    v6.add_argument('--id', nargs='+', required=True, help='Identifiants externes Q/P explicites')
    v6.add_argument('--locale', nargs='+', required=True)
    v6.add_argument('--allow-mul', action='store_true')
    v6.add_argument('--output')
    federation_build = world_sub.add_parser('federation-build', help='Indexer KQ/KP et crosswalk Wikidata, lecture seule des Kristals')
    federation_build.add_argument('--official-root', required=True)
    federation_build.add_argument('--output-dir', required=True)
    federation_build.add_argument('--min-kristals', type=int, default=126)
    federation_build.add_argument('--selection-file', help='Decisions explicites, empreintes SHA256, vue derivee seulement')
    federation_audit = world_sub.add_parser('federation-audit', help='Verifier le registre derive et son SHA256')
    federation_audit.add_argument('--dir', required=True)
    federation_query = world_sub.add_parser('federation-query', help='Chercher par namespace+KQ/KP OU par Q/P')
    federation_query.add_argument('--dir', required=True)
    federation_query.add_argument('--namespace')
    federation_query.add_argument('--id')
    federation_query.add_argument('--wikidata-id')
    federation_query.add_argument('--limit', type=int, default=100)
    revision_query = world_sub.add_parser('federation-revision-query', help='Preuves canoniques V11 par revision, sans approbation')
    revision_query.add_argument('--dir', required=True)
    revision_query.add_argument('--namespace')
    revision_query.add_argument('--id')
    revision_query.add_argument('--wikidata-id')
    revision_query.add_argument('--limit', type=int, default=100)
    selection_query = world_sub.add_parser('federation-selection-query', help='Rechercher dans les revisions selectionnees pour vue derivee (non approuve)')
    selection_query.add_argument('--dir', required=True)
    selection_query.add_argument('--namespace')
    selection_query.add_argument('--id')
    selection_query.add_argument('--wikidata-id')
    selection_query.add_argument('--limit',type=int,default=100)
    selection_review = world_sub.add_parser('federation-selection-review', help='Exporter localement la file de revue des revisions non selectionnees')
    selection_review.add_argument('--dir',required=True)
    selection_review.add_argument('--output-file',required=True)
    slot_init = world_sub.add_parser('collection-init', help='Créer le catalogue mondial clairsemé de 7 910 emplacements candidats')
    slot_init.add_argument('--index', required=True)
    slot_init.add_argument('--manifest', required=True)
    slot_init.add_argument('--output-dir', required=True)
    slot_audit = world_sub.add_parser('collection-audit', help='Auditer la collection candidate, sans feindre des dictionnaires')
    slot_audit.add_argument('--dir', required=True)
    lang_audit = world_sub.add_parser('languages-audit', help='Auditer les 7 910 codes candidats ISO 639-3')
    lang_audit.add_argument('--index', required=True);lang_audit.add_argument('--manifest', required=True)
    src_audit = world_sub.add_parser('sources-audit', help='Auditer inventaire v0.2 de sources de découverte')
    src_audit.add_argument('--inventory', required=True)
    cat_audit = world_sub.add_parser('resource-audit', help='Auditer catalogue mondial de ressources candidates')
    cat_audit.add_argument('--catalog', required=True)
    iana_fetch = world_sub.add_parser('iana-fetch', help='Téléchargement HTTPS explicite du registre officiel IANA')
    iana_fetch.add_argument('--output-file', required=True, help='Fichier nouveau, sans écrasement')
    iana_fetch.add_argument('--user-agent', required=True, help='Nom du projet et contact opérateur')
    iana_fetch.add_argument('--expected-sha256', help='Hash officiel/attesté indépendamment')
    iana_fetch.add_argument('--timeout', type=int, default=30)
    iana_fetch.add_argument('--max-bytes', type=int, default=25_000_000)
    iana_audit = world_sub.add_parser('iana-audit', help='Auditer un registre IANA local (TXT officiel)')
    iana_audit.add_argument('--registry', required=True)
    tag_check = world_sub.add_parser('tag-check', help='Contrôler des tags contre le registre IANA local')
    tag_check.add_argument('--registry', required=True)
    tag_check.add_argument('--tags', required=True, help='Tags séparés par virgule')
    iso_recon = world_sub.add_parser('reconcile-iso', help='Réconcilier les candidats ISO avec une version IANA')
    for attr in ('index', 'manifest', 'registry', 'output-dir'):
        iso_recon.add_argument('--' + attr, required=True)
    iso_audit = world_sub.add_parser('reconcile-audit', help='Vérifier un rapport immuable de réconciliation')
    iso_audit.add_argument('--dir', required=True)
    lex_import = world_sub.add_parser('lexemes-import', help='Importer L/S/F en observations séparées')
    for attr in ('dump', 'snapshot', 'output-dir'):
        lex_import.add_argument('--' + attr, required=True)
    lex_import.add_argument('--registry', help='Registre IANA TXT facultatif')
    lex_import.add_argument('--expected-sha256', help='Empreinte source vérifiée par opérateur')
    lex_import.add_argument('--max-records', type=int, default=5_000_000)
    lex_import.add_argument('--max-line-bytes', type=int, default=16 * 1024 * 1024)
    lex_audit = world_sub.add_parser('lexemes-audit', help='Auditer observations lexicales')
    lex_audit.add_argument('--dir', required=True)
    gf = world_sub.add_parser('gf-handoff', help='Produire les candidats à mapper en GF/SemantiK')
    gf.add_argument('--observations', required=True)
    gf.add_argument('--output-dir', required=True)
    gf.add_argument('--locale', required=True)
    sem = world_sub.add_parser('semantik-knowledge', help='Exporter un artefact SA 1.1 knowledge-only, jamais un RuntimeSet')
    sem.add_argument('--handoff', required=True)
    sem.add_argument('--output-dir', required=True)
    sem.add_argument('--max-entries', type=int, default=50000)
    sem_audit = world_sub.add_parser('semantik-knowledge-audit', help='Auditer un candidat knowledge-only diK')
    sem_audit.add_argument('--dir', required=True)
    gf_audit = world_sub.add_parser('gf-audit', help='Auditer handoff lexical candidat GF')
    gf_audit.add_argument('--dir', required=True)
    local_plan = world_sub.add_parser('local-plan14', help='DIK-LEX-1: plan lecture seule des 14 dictionnaires depuis EncyK D:')
    local_plan.add_argument('--encyk-root', default=r'D:\EncyKlopedia')
    local_plan.add_argument('--languages', help='Codes exacts separes par virgules (defaut: 14)')
    local_build = world_sub.add_parser('local-build14', help='Construire/reprendre les 14 dictionnaires locaux candidats, sans reseau')
    local_build.add_argument('--encyk-root', default=r'D:\EncyKlopedia')
    local_build.add_argument('--output-dir', default=r'D:\diK\lexical\collection-v57')
    local_build.add_argument('--languages', help='Codes exacts separes par virgules (defaut: 14)')
    local_build.add_argument('--batch-size', type=int, default=4000)
    local_build.add_argument('--max-rows-per-language', type=int, default=0, help='0=integralite; >0=essai partiel')
    local_build.add_argument('--min-free-gib', type=float, default=10.0)
    local_status = world_sub.add_parser('local-status14', help='Etat de la collection locale construite')
    local_status.add_argument('--collection-dir', default=r'D:\diK\lexical\collection-v57')
    local_export = world_sub.add_parser('local-export14', help='Exporter un petit bilan expurge de la collection locale')
    local_export.add_argument('--collection-dir', default=r'D:\diK\lexical\collection-v57')
    local_export.add_argument('--output-zip', required=True)
    local_lookup = world_sub.add_parser('local-lookup', help='Chercher un lemme ou une forme dans les dictionnaires candidats')
    local_lookup.add_argument('--collection-dir', default=r'D:\diK\lexical\collection-v57')
    local_lookup.add_argument('--language', required=True)
    local_lookup.add_argument('--term', required=True)
    local_lookup.add_argument('--limit', type=int, default=20)
    sem_plan = world_sub.add_parser('local-semantic-plan14', help='V5.8: verifier v0.5/v0.6 et la collection V5.7 en lecture seule')
    sem_plan.add_argument('--encyk-root', default=r'D:\EncyKlopedia')
    sem_plan.add_argument('--collection-dir', default=r'D:\diK\lexical\collection-v57')
    sem_plan.add_argument('--languages', help='Codes exacts separes par virgules')
    sem_bind = world_sub.add_parser('local-semantic-bind14', help='V5.8: lier les preuves en lecture seule sans copier les bases')
    sem_bind.add_argument('--encyk-root', default=r'D:\EncyKlopedia')
    sem_bind.add_argument('--collection-dir', default=r'D:\diK\lexical\collection-v57')
    sem_bind.add_argument('--languages', help='Codes exacts separes par virgules')
    sem_lookup = world_sub.add_parser('local-semantic-lookup', help='V5.8: gloses candidates et preuves de source, sans approbation')
    sem_lookup.add_argument('--encyk-root', default=r'D:\EncyKlopedia')
    sem_lookup.add_argument('--collection-dir', default=r'D:\diK\lexical\collection-v57')
    sem_lookup.add_argument('--language',required=True)
    sem_lookup.add_argument('--term',required=True)
    sem_lookup.add_argument('--max-lexemes',type=int,default=10)
    sem_lookup.add_argument('--max-evidence',type=int,default=8)
    sem_export = world_sub.add_parser('local-semantic-export14', help='V5.8: petit bilan expurge du raccordement')
    sem_export.add_argument('--encyk-root', default=r'D:\EncyKlopedia')
    sem_export.add_argument('--collection-dir', default=r'D:\diK\lexical\collection-v57')
    sem_export.add_argument('--output-zip',required=True)
    return p


def _csv_coverage(report: dict) -> str:
    out = io.StringIO(newline='')
    writer = csv.writer(out)
    writer.writerow(['namespace', 'graph_id', 'langue', 'famille', 'total',
                     'direct', 'fallback', 'missing', 'conflicted', 'complete_direct', 'complete_usable'])
    for lang in report['locales']:
        for fam in ('KQ', 'KP'):
            row = lang[fam]
            writer.writerow([report['namespace_id'], report['graph_id'], lang['tag'], fam, row['total'],
                             row['direct'], row['fallback'], row['missing'], row['conflicted'],
                             lang['complete_direct'], lang['complete_usable']])
    return out.getvalue()


def _run_world(args: argparse.Namespace) -> dict:
    """DIK-LEX-1 operations are deliberately separate from Framework publication."""
    from .world_languages import inspect_language_candidates
    from .world_collection import build_collection_slots, audit_collection_slots
    from .source_inventory import inspect_inventory
    from .world_sources import inspect_resource_catalog
    from .iana_registry import check_tag, load_registry
    from .iana_fetch import fetch_iana_registry
    from .world_reconciliation import build_reconciliation, audit_reconciliation
    from .wikidata_lexemes import import_lexeme_observations, audit_lexeme_observations
    from .gf_handoff import build_gf_handoff, audit_gf_handoff

    cmd = args.world_command
    if cmd == 'v6-lookup':
        from .wikidata_v6 import Collection
        with Collection(args.collection) as source:
            return {'source_sha1': source.source['sha1'], 'publication_authorized': False,
                    'results': [source.lookup(wid, loc, allow_mul=args.allow_mul)
                                for wid in args.id for loc in args.locale]}
    if cmd=='federation-selection-review':
        from .canonical_selection import review_queue
        return review_queue(Path(args.dir),Path(args.output_file))
    if cmd=='federation-selection-query':
        from .canonical_selection import query as selection_query
        return selection_query(Path(args.dir),namespace=args.namespace,semantic_id=args.id,
                               wikidata_id=args.wikidata_id,limit=args.limit)
    if cmd=='federation-revision-query':
        from .canonical_v11 import query as canonical_query
        return canonical_query(Path(args.dir),namespace=args.namespace,semantic_id=args.id,
                               wikidata_id=args.wikidata_id,limit=args.limit)
    if cmd in ('federation-build','federation-audit','federation-query'):
        from .federated_registry import build as fed_build, audit as fed_audit, query as fed_query
        if cmd=='federation-build':
            return fed_build(official_root=Path(args.official_root),output_dir=Path(args.output_dir),
                             min_kristals=args.min_kristals,
                             selection_file=Path(args.selection_file) if args.selection_file else None)
        if cmd=='federation-audit':
            return fed_audit(Path(args.dir))
        return fed_query(directory=Path(args.dir),namespace=args.namespace,
                         semantic_id=args.id,wikidata_id=args.wikidata_id,limit=args.limit)
    if cmd in ('local-plan14', 'local-build14', 'local-status14', 'local-lookup', 'local-export14'):
        from .local_lexical_library import plan, build, status, lookup, export_summary
        if cmd=='local-plan14':
            return plan(encyk_root=Path(args.encyk_root),languages=args.languages)
        if cmd=='local-build14':
            return build(encyk_root=Path(args.encyk_root),output_dir=Path(args.output_dir),
                         languages=args.languages,batch_size=args.batch_size,
                         max_rows_per_language=args.max_rows_per_language,
                         min_free_gib=args.min_free_gib)
        if cmd=='local-status14':
            return status(collection_dir=Path(args.collection_dir))
        if cmd=='local-export14':
            return export_summary(collection_dir=Path(args.collection_dir), output_zip=Path(args.output_zip))
        return lookup(collection_dir=Path(args.collection_dir),language=args.language,term=args.term,limit=args.limit)
    if cmd in ('local-semantic-plan14','local-semantic-bind14','local-semantic-lookup','local-semantic-export14'):
        from .semantic_evidence_bridge import plan as sem_plan, bind as sem_bind, lookup as sem_lookup, export_summary as sem_export
        common={'encyk_root':Path(args.encyk_root),'collection_dir':Path(args.collection_dir)}
        if cmd=='local-semantic-plan14':
            return sem_plan(**common,languages=args.languages)
        if cmd=='local-semantic-bind14':
            return sem_bind(**common,languages=args.languages)
        if cmd=='local-semantic-lookup':
            return sem_lookup(**common,language=args.language,term=args.term,
                              max_lexemes=args.max_lexemes,max_evidence=args.max_evidence)
        return sem_export(**common,output_zip=Path(args.output_zip))
    if cmd == 'collection-init':
        return build_collection_slots(index=Path(args.index), language_manifest=Path(args.manifest),
                                      output_dir=Path(args.output_dir))
    if cmd == 'collection-audit':
        return audit_collection_slots(Path(args.dir))
    if cmd == 'languages-audit':
        return inspect_language_candidates(Path(args.index), Path(args.manifest))
    if cmd == 'sources-audit':
        return inspect_inventory(json.loads(Path(args.inventory).read_text(encoding='utf-8')))
    if cmd == 'resource-audit':
        return inspect_resource_catalog(Path(args.catalog))
    if cmd == 'iana-fetch':
        return fetch_iana_registry(output=Path(args.output_file), user_agent=args.user_agent,
                                   expected_sha256=args.expected_sha256,
                                   timeout=args.timeout, max_bytes=args.max_bytes)
    if cmd == 'iana-audit':
        return load_registry(Path(args.registry)).summary()
    if cmd == 'tag-check':
        reg = load_registry(Path(args.registry))
        tags = args.tags.split(',')
        if not tags or any(not x for x in tags) or len(tags) > 500:
            raise ValueError('invalid tag selection')
        return {'registry_date':reg.file_date, 'results': [check_tag(tag, reg) for tag in tags]}
    if cmd == 'reconcile-iso':
        return build_reconciliation(index=Path(args.index), source_manifest=Path(args.manifest),
                                    iana_registry=Path(args.registry), output_dir=Path(args.output_dir))
    if cmd == 'reconcile-audit':
        return audit_reconciliation(Path(args.dir))
    if cmd == 'lexemes-import':
        return import_lexeme_observations(dump=Path(args.dump), snapshot=args.snapshot,
                                          output_dir=Path(args.output_dir),
                                          iana_registry=Path(args.registry) if args.registry else None,
                                          expected_sha256=args.expected_sha256,
                                          max_records=args.max_records, max_line_bytes=args.max_line_bytes)
    if cmd == 'lexemes-audit':
        return audit_lexeme_observations(Path(args.dir))
    if cmd == 'gf-handoff':
        return build_gf_handoff(observations_dir=Path(args.observations),
                                output_dir=Path(args.output_dir), locale=args.locale)
    if cmd == 'semantik-knowledge':
        from .semantik_handoff import build_semantik_knowledge_candidate
        return build_semantik_knowledge_candidate(handoff_dir=Path(args.handoff), output_dir=Path(args.output_dir), max_entries=args.max_entries)
    if cmd == 'semantik-knowledge-audit':
        from .semantik_handoff import audit_semantik_knowledge_candidate
        return audit_semantik_knowledge_candidate(Path(args.dir))
    if cmd == 'gf-audit':
        return audit_gf_handoff(Path(args.dir))
    raise ValueError('unknown world command')


def run(args: argparse.Namespace) -> dict:
    if args.area == 'sources' and args.command in ('online-fetch','online-catalog'):
        from .online_sources import PROVIDERS, DEFAULT_USER_AGENT, fetch_accepted
        if args.command == 'online-catalog':
            return {'schema':'dik.online-source-catalog/5.6.0',
                    'network_used':False,'providers':list(PROVIDERS)}
        return fetch_accepted(official_root=args.official_root,
                              dik_root=args.dik_root or Path(__file__).resolve().parents[2],
                              allow_network=args.allow_network,
                              max_ids=args.max_ids,batch_size=args.batch_size,
                              min_kristals=args.min_kristals,refresh=args.refresh,
                              user_agent=args.user_agent or DEFAULT_USER_AGENT)
    if args.area == 'sources':
        if args.command in ('export-v53','export-v54','export-v55','export-v56'):
            from .v53_export import export_v53
            return export_v53(dik_root=args.dik_root or Path(__file__).resolve().parents[2],
                              resolution_dir=args.resolution_dir, registry_file=args.registry, version='v56' if args.command=='export-v56' else ('v55' if args.command=='export-v55' else 'v54'))
        from .resource_locator import discover_resources, save_registry, validate_registry
        if args.command == 'qualify':
            from .source_qualification import qualify_resources
            return qualify_resources(registry_file=args.registry,
                                     dik_root=args.dik_root or Path(__file__).resolve().parents[2],
                                     reports_root=args.reports_root, max_hash_bytes=args.max_hash_bytes)
        if args.command == 'verify':
            result = validate_registry(args.registry, max_hash_bytes=args.max_hash_bytes)
            if result['status'] == 'STALE':
                raise ValueError(f"Registre périmé ou source modifiée: {result['counts']}")
            return result
        registry = discover_resources(sources_root=args.sources_root, extra_roots=tuple(args.extra_root),
                                      max_files=args.max_files, max_hash_bytes=args.max_hash_bytes)
        return save_registry(registry, dik_root=args.dik_root or Path(__file__).resolve().parents[2],
                             reports_root=args.reports_root)
    if args.area == 'coverage' and args.command == 'resolve14':
        from .resolution14 import scan_resolution14
        return scan_resolution14(official_root=args.official_root, sources_root=args.sources_root,
                                 dik_root=args.dik_root, reports_root=args.reports_root,
                                 min_kristals=args.min_kristals, wikidata_dump=args.wikidata_dump,
                                 approved_sha256=args.approved_sha256,
                                 resource_registry=args.resource_registry,
                                 online_index=args.online_index,
                                 wikidata_source_id=args.wikidata_source_id,
                                 observe_qid_lexicon=args.observe_qid_lexicon,
                                 observe_wikidata_thematic=args.observe_wikidata_thematic,
                                 wikidata_max_rows_per_pass=args.wikidata_max_rows_per_pass,
                                 wikidata_max_bytes_per_pass=args.wikidata_max_bytes_per_pass,
                                 wikidata_max_candidates=args.wikidata_max_candidates)
    if args.area == 'coverage' and args.command == 'kristals14':
        from .kristals14 import scan_kristals14
        return scan_kristals14(root=args.root, dik_root=args.dik_root,
                               reports_root=args.reports_root, min_kristals=args.min_kristals)
    if args.area == 'coverage' and args.command == 'scan14':
        from .scan14 import scan14
        return scan14(project=args.project, output=args.out,
                      konstellation=args.konstellation, corpus=args.corpus,
                      spek=args.spek, handoff=args.handoff)
    if args.area == 'world':
        return _run_world(args)
    if args.area=='reconcile':
        return publish_crosswalk(load_project(args.project),Path(args.journal),Path(args.output),args.revision_id)
    if args.area == 'serve':
        serve(load_project(args.project),Path(args.index) if args.index else None,args.port,
              workspace=Path(args.workspace) if args.workspace else None)
        return {'server':'stopped'}
    if args.area == 'index':
        project=load_project(args.project)
        if args.command=='build': return build_index(project,Path(args.output))
        return reverse_lookup(project,Path(args.index),term=args.term,locale=args.locale,kind=args.kind)
    if args.area == 'review':
        if args.command=='list':
            records=journal_records(Path(args.journal))
            return {'events':records,'count':len(records)}
        return append_review(Path(args.journal),json.loads(Path(args.decision).read_text(encoding='utf-8')),load_project(args.project))
    if args.area=='portfolio':
        result=portfolio_report(args.projects,args.locales.split(','))
        if args.output:write_new(Path(args.output),serialize_json(result))
        return result
    if args.area=='legacy':
        if args.command=='verify':
            return validate_plan_source(json.loads(Path(args.plan).read_text(encoding='utf-8')),Path(args.source))
        roles=json.loads(Path(args.roles).read_text(encoding='utf-8'))
        result=conversion_candidates(load_project(args.project),Path(args.source),Path(args.index),roles,locale=args.locale)
        write_new(Path(args.output),serialize_json(result));return result
    if args.area=='patch':
        return inspect_patch(json.loads(Path(args.intent).read_text(encoding='utf-8')),Path(args.graph))
    if args.area=='curate':
        return publish_preference(load_project(args.project),semantic_id=args.id,locale=args.locale,
            term=args.term,reviewer=args.reviewer,decision_id=args.decision_id,
            reason=args.reason,destination=Path(args.output))
    if args.area=='sync' and args.command=='fetch':
        return fetch_dump(url=args.url, root=Path(args.root), snapshot=args.snapshot,
            expected_sha256=args.sha256, max_bytes=args.max_bytes, timeout=args.timeout)
    if args.area=='sync' and args.command=='import-large':
        return import_large(dump=Path(args.dump),crosswalk=Path(args.crosswalk),
            registry=Path(args.registry),namespace=args.namespace,snapshot=args.snapshot,
            locales=args.locales.split(','),root=Path(args.root),batch_lines=args.batch_lines,
            max_line_bytes=args.max_line_bytes, approved_sha256=args.approved_sha256)
    if args.area=='sync' and args.command=='import-mirror':
        return import_verified_mirror(manifest=Path(args.manifest),crosswalk=Path(args.crosswalk),
            registry=Path(args.registry),namespace=args.namespace,
            locales=args.locales.split(','),root=Path(args.root),approved_sha256=args.sha256)
    if args.area=='sync' and args.command=='probe-redirects':
        return probe_crosswalk_redirects(crosswalk=Path(args.crosswalk), registry=Path(args.registry),
            namespace=args.namespace, output=Path(args.output),user_agent=args.user_agent,
            max_ids=args.max_ids, batch_size=args.batch_size, timeout=args.timeout,
            delay_seconds=args.delay_seconds)
    if args.area=='sync' and args.command=='extract-redirects':
        return extract_api_redirects(source=Path(args.source), output=Path(args.output),
            snapshot=args.snapshot,input_format=args.format,approved_sha256=args.approved_sha256,
            max_bytes=args.max_bytes,max_records=args.max_records)
    if args.area=='sync' and args.command=='evolution':
        if args.output and Path(args.output).exists():
            raise DiKError('OUTPUT_EXISTS')
        if args.output and args.events and Path(args.output).resolve()==Path(args.events).resolve():
            raise DiKError('OUTPUT_PATH_COLLISION')
        result=analyze_evolution(observations=Path(args.observations),crosswalk=Path(args.crosswalk),
            registry=Path(args.registry),namespace=args.namespace,snapshot=args.snapshot,
            approved_sha256=args.approved_sha256,sample_limit=args.sample_limit,
            max_records=args.max_records,events_jsonl=Path(args.events) if args.events else None)
        if args.output:
            write_new(Path(args.output),serialize_json(result))
        return result
    if args.area=='sync' and args.command=='diff':
        return compare_snapshots(before=Path(args.before),after=Path(args.after),
            crosswalk=Path(args.crosswalk),registry=Path(args.registry),
            sample_limit=args.sample_limit,events_path=Path(args.events) if args.events else None,
            include_revision_only=args.revision_only)
    if args.area=='sync':
        return import_idempotent(dump=Path(args.dump),crosswalk=Path(args.crosswalk),registry=Path(args.registry),
           namespace=args.namespace,snapshot=args.snapshot,locales=args.locales.split(','),root=Path(args.root))
    if args.area == 'projection':
        if args.command == 'export':
            project = load_project(args.project)
            proj = (project_compact(project, args.locale) if args.format == 'compact'
                    else project_graph(project, args.locale))
            files = [(Path(args.output), serialize_json(proj))]
            if args.markdown:
                files.append((Path(args.markdown), readable_markdown(proj,args.style)))
            if len({path.resolve() for path, _ in files}) != len(files):
                raise DiKError('Les chemins de sortie doivent être distincts')
            for path, _ in files:
                if path.exists():
                    raise DiKError(f'Le fichier existe déjà: {path}')
            created = []
            try:
                for path, payload in files:
                    write_new(path, payload)
                    created.append(path)
            except Exception:
                for path in created:
                    path.unlink()
                raise
            return {'action':'projection-export', 'locale':args.locale,
                    'projection':str(args.output), 'markdown':args.markdown, 'style':args.style,
                    'format':args.format,
                    'coverage_counts':proj['lexicon' if args.format == 'compact' else 'readable']['coverage_counts'],
                    'canonical_graph_sha256':proj['digests']['canonical_graph']}
        envelope = json.loads(Path(args.input).read_text(encoding='utf-8'))
        project = load_project(args.project) if args.project else None
        graph = restore_projection(envelope,project)
        if args.command == 'restore':
            write_new(Path(args.output),serialize_json(graph))
        return {'action':'projection-'+args.command, 'graph_id':graph['graph_id'],
                'namespace_id':graph['namespace_id'], 'projection_verified':True,
                'verified_against_project':project is not None,
                'output':getattr(args,'output',None),
                'warning':None if project else 'Sans projet source, les empreintes détectent les accidents, mais ne sont pas une signature cryptographique.'}
    if args.area == 'wikidata':
        return import_wikidata_local(dump=Path(args.dump), crosswalk=Path(args.crosswalk),
                                    registry=Path(args.registry), namespace=args.namespace,
                                    snapshot=args.snapshot,
                                    locales=args.locales.split(','), output=Path(args.output))
    if args.area == 'dictionaries' and args.command == 'resolve-batch':
        from .operations import load_authoring_project
        from .wikidata_v6 import Collection, ProjectResolver
        from contextlib import nullcontext
        from .operational_v5 import OperationalDictionary
        project = load_authoring_project(args.kristal) if args.kristal else load_project(args.project)
        with (Collection(args.v6_collection) if args.v6_collection else nullcontext()) as source, \
             (OperationalDictionary(args.v5_db) if args.v5_db else nullcontext()) as v5:
            return ProjectResolver(project, source, args.locale, semantic_ids=args.id,
                                   allow_mul=args.allow_mul, operational=v5).batch()
    project = load_project(args.project)
    if args.area == 'project':
        return inspect(project)
    if args.area == 'dictionaries':
        if args.command=='compare':
            return variants(project,Path(args.index),args.id,args.locale)
        if args.command=='conflict-detail':
            return conflict_detail(project,Path(args.index),locale=args.locale,kind=args.kind,
                                   conflict_type=args.type,key=args.key)
        if args.command=='conflicts':
            result=conflicts(project,Path(args.index),locale=args.locale,kind=args.kind,
                conflict_type=args.type,page=args.page,page_size=args.page_size)
            if args.output:write_new(Path(args.output),serialize_json(result))
            return result
        if args.command == 'audit':
            return dictionaries_audit(project)
        if args.v6_collection or args.v5_db:
            from .wikidata_v6 import Collection, resolve_project
            from .operational_v5 import OperationalDictionary
            from contextlib import nullcontext
            with (Collection(args.v6_collection) if args.v6_collection else nullcontext()) as source, \
                 (OperationalDictionary(args.v5_db) if args.v5_db else nullcontext()) as v5:
                return resolve_project(project, args.id, args.locale, source, allow_mul=args.allow_mul, operational=v5)
        return dictionary_resolve(project, args.id, args.locale)
    locales = args.locales.split(',') if args.locales else None
    report = coverage_report(project, locales=locales, sample_limit=args.missing_sample_limit)
    # All-or-nothing publication of multiple reports; never overwrite.
    files = []
    if args.output:
        files.append((Path(args.output), serialize_json(report)))
    if args.csv:
        files.append((Path(args.csv), _csv_coverage(report)))
    if len({p.resolve() for p, _ in files}) != len(files):
        raise DiKError('La sortie JSON et CSV doivent être deux chemins différents')
    for path, _ in files:
        if path.exists():
            raise DiKError(f'Rapport déjà existant: {path}')
    created = []
    try:
        for path, text in files:
            write_new(path, text)
            created.append(path)
    except Exception:
        for path in created:
            path.unlink()
        raise
    return report


def main(argv: list[str] | None = None) -> int:
    parser = make_parser()
    try:
        args = parser.parse_args(argv)
        result = run(args)
        if getattr(args, 'output', None) and args.area not in ('coverage','sources','projection','index','legacy','portfolio','curate','sync','wikidata') and not (args.area=='dictionaries' and args.command=='conflicts'):
            write_new(args.output, serialize_json(result))
        print(serialize_json(result), end='')
        return 0
    except (DiKError, DictionaryError, OSError, ValueError, KeyError, json.JSONDecodeError, sqlite3.Error, zlib.error) as e:
        print(f'diK: {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
