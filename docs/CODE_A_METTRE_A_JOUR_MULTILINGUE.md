> **État de référence — 2 décembre 2026 :** [reprise courante](ai/START_HERE.md). Alpha7 (637 codes en réserve, profil 80 compilé) et fédération R1–R5 en place. R4/R5 construits sur Windows; totaux définitifs à recevoir. Ne pas recompiler. Les observations candidates ne sont pas des admissions; protection physique et intégration production restent des gates distincts.

# diK — code et intégrations à mettre à jour

**Registre de développement séparé de l’architecture cible.** Source historique : export documentaire kOA du 30 novembre 2026 UTC (partiel); actualisation à partir du snapshot diK du 2 décembre et des rapports/journaux reçus. Aucun audit exhaustif des exécutables : les constats ci-dessous sont documentaires; les adaptations restent à confirmer par inspection du code et tests. Les chemins cités sont des documents d’entrée, pas des fichiers de code supposés défaillants.

| ID | Priorité | État | Travail |
|---|---|---|---|
| ML-DIK-01 | P0 | Lecteurs exercés; R1–R5 en place | Alpha7 terminé; sondages V6/V5.24 OK, rapport global PARTIAL; R4/R5 construits. Exploiter et qualifier multisource en R6; ne pas recréer le lecteur. |
| ML-DIK-02 | P1 | À vérifier | Cartographier les points de consommation linguistique et les champs de langue/ID/révision; réutiliser le contrat propriétaire et l’adaptateur diK là où il y a des concepts, sans dépendance diK artificielle. |
| ML-DIK-03 | P1 | À qualifier | Tester ajout de langue sans dump, priorités de résolution, collisions namespaces, licence, cache révisionné, absence versus erreur I/O. |
| ML-DIK-04 | P1 | R6 proposé | Comparer les ressources pour les demandes réelles; conserver preuves et droits, qualifier avant admission, pas de nouveau dictionnaire concurrent. |
| ML-DIK-05 | P1 | R5 disponible | Consommation explicite et contractuelle; pas de branchement automatique au résolveur opérationnel. |

## Jalons historiques — 29 novembre

[Lecture alpha7 depuis diK](LECTURE_ALPHA7_DIK.md) : lecteur Q/P en lecture seule, commande native et extension optionnelle de `dictionaries resolve`. 32 tests ciblés réussis et exercice du producteur alpha7 sur son dump synthétique, avec ajout de langues sans dump. La qualification sur W: et la fédération V5.24.3/V5.7/L/S/F restent ouvertes.

## Conditions de réalisation

1. Inspecter les implémentations réelles, tests et schémas propriétaires; préciser chemins et fonctions, identifier ce qui est déjà conforme. Pour un dépôt de contenu ou de spécification, adapter les métadonnées et outils propriétaires en amont plutôt que créer du code local inutile.
2. Si un contrat doit évoluer, préparer la révision propriétaire et ses fixtures; ne pas changer un pin, un lock, une autorisation, une publication ou une identité implicitement.
3. Implémenter uniquement l’écart confirmé; tester les profils supportés et au moins une langue hors profil quand le produit est extensible, sans déclarer 80 langues grammaticalement validées.
4. Enregistrer preuves, versions, résultats et périmètre. Fermer une tâche uniquement après vérification; aucun statut de release automatique.

## Sources documentaires à vérifier

- `AGENTS.md`
- `README.md`
- `docs/ai/AI_CONTEXT.md`
- `docs/ai/INDEX.md`
- `docs/ARCHITECTURE_CIBLE_V6.md`
- `docs/ai/MULTILINGUAL_ALIGNMENT_2026-11-26.md`
- `docs/docs/02_ARCHITECTURE.md`
- `spec/diK-1.0/contracts/README.md`
- `spec/diK-1.0/docs/09_ARCHITECTURE.md`

## Jalon historique — 30 novembre

[Résolution collective](LECTURE_ALPHA7_DIK.md#résolution-collective--30-novembre-2026) :
`dictionaries resolve-batch`, profil Kit déclaré ou manifeste diK, préindexage
scan14 réutilisé, miroir alpha7 facultatif. 43 tests ciblés réussis et trois
Kristals réels lus. La fédération V5 opérationnelle et la qualification sur
W: restent ouvertes. Les transferts L/S/F existants ne sont pas remplacés.

## Fédération opérationnelle V5.24 — 30 novembre

La lecture privée de V5.24 est implémentée dans `src/dik/operational_v5.py`
et intégrée au résolveur collectif existant (`--v5-db`). Voir
[recette et qualification](LECTURE_ALPHA7_DIK.md#fédération-du-dictionnaire-opérationnel-v524--30-novembre).
47 tests ciblés réussis, 820 compléments du lot Aerospace retrouvé en base de
contrôle. Le travail V5.24 n'exige plus de nouveau producteur ni de reconstruction;
interroger la génération locale réellement disponible. La qualification du V6 mondial sur W:, V5.7/V5.8,
L/S/F et qualification grammaticale complète restent des travaux distincts.


## Priorités courantes

Voir [ROADMAP](ROADMAP_V6.md), [bilan](ETAT_OPERATIONNEL_2026-12-02.md) et [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md). La protection alpha7 est installée; aucun rapport d’audit physique reçu. R4/R5 construits sur Windows, reçus détaillés à récupérer. Le chantier Lexical14 parallèle garde ses propres résultats.
