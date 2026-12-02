# Qualification privée — compatibilité des lecteurs Lexical14 — 2026-12-01

Exigences : LEX-001, LEX-002, LEX-003, LEX-004, COV-004. Autorité Framework 11.0.0-draft.3; comparaison de schémas avec le snapshot draft.4 réussie. Changement compatible opt-in du résolveur privé, sans modification des schémas, données, graphes, crosswalks, compilateur ou admission. Aucun changement du numéro de version.

- `legacy_lexical_reader.py`: valide les anciens enregistrements Wikidata sans aliases sur une vue transitoire; l'objet d'origine est rendu sans alias inventé. `legacy_wikidata_aliases_omitted` compte les omissions dans les couches auditées, pas des synonymes absents. Le lecteur normatif et les audits ordinaires restent stricts.
- `_framework/dictionaries.py`, `operations.py`, `scan14.py`, `wikidata_v6.py`: point d'injection explicite, audit et préindexage partagent le même adaptateur. Tous les autres contrôles d'intégrité, de références, de provenance et de priorité sont inchangés. Extension locale versionnée de l'interface de lecture (v1); pas de changement sémantique de l'audit par défaut.
- `operational_v5.py`: provenance objet/liste conservée intégralement. Un indicateur d'affichage dans une observation suffit. Une liste vide ou contenant une preuve opaque est conservativement display-only; statut scalaire de revue uniquement si unanime, sinon null. Aucune preuve n'est supprimée ou promue. La provenance d'une valeur structurée ou d'un hint reste brute.
- `scripts/reprendre_lexical14.py`: réutilise `ProjectResolver`, `OperationalDictionary`, `Collection` et le profil déclaré. Références SHA-256 aux anciens résultats, sans les copier ni les modifier; sortie nouvelle, reprenable; erreurs par Kristal. La reprise V5 est distincte de la campagne fédérée V5+V6. Une divergence de compte, génération, graph/catalog ou cellules historiques interrompt la reprise. Les anciens rapports ne contiennent pas de hash individuel registry/crosswalk: la vérification de reprise ne peut donc pas prouver leur identité historique. NTFS/POSIX avec liens physiques requis pour la publication atomique locale des résultats privés.

## Preuves
Snapshot diK SHA-256 : `5d076f86f65d2ab3fe50847107bc540d2dea6dccb98010029a79af9b570ad604` (concorde avec DELIVERY_MANIFEST). Manifeste mondial transmis SHA-256 : `8bdc2df72cbca0e271c38879d962afff8b5a58ad6599cd62d85568ceba4358b4`. Fixture demo en.jsonl originale SHA-256 : `abff5561ac1510fd69d07bd7020c6010e27dc7bfe120facd469a94339ec65db5`.

| Exigences | Tests | Résultat |
|---|---|---|
| LEX-001/002/003/004 | test_legacy_lexical_readers (compatibilité, refus de mapping/namespace/locale/snapshot/digest/alias invalide, immutabilité) | PASS |
| LEX-001/004, COV-004 | test_operational_v5 (liste, restrictions, hints, valeurs structurées, absence d'autorisation) | PASS |
| LEX-002/003/004 | test_reprendre_lexical14 (reprise, préservation, refus compte divergent) | PASS |
| Transversal | PYTHONPATH=src DIK_TEST_FRAMEWORK_SOURCE=/tmp/koa_framework python -m pytest -q | 389 PASS, 1 SKIP (échantillon utilisateur absent), 25 sous-tests PASS |
| Framework | tools/v11/validate_v11.py avec exemples registry/graph/crosswalk/lexicon-en du snapshot fourni | PASS |
| Oracles documentaires | python spec/diK-1.0/tools/verify_reference_vectors.py | 27 PASS, documentaire uniquement |
| TCK cible complet 1.0, lock documentaire strict 13 sources | non exécutés en totalité | NOT_RUN |
| Corpus locals, 18 résultats V5 historiques, 59 reprises Windows, SQLite V5/V6 réels | non fournis dans cette livraison SmartDump | NOT_RUN |

Avant correction, les nouveaux tests reproduisaient exactement les exceptions aliases et list.get. Le snapshot public contient 27 624 enregistrements sans aliases sur 96 fichiers de dictionnaires (plusieurs révisions historiques, pas un inventaire des profils locaux actifs). Les sources du patch et la campagne ont été exercées sous Linux avec fixtures. PowerShell 7 et les volumes Windows ne sont pas accessibles ici. Aucune certification mondiale ou grammaticale, aucune publication autorisée.

Ce document est additif pour éviter un conflit documentaire avec le chantier parallèle diK; intégrer au point d'entrée après qualification réelle Windows.
