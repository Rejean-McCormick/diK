> **État de référence — 1 décembre 2026 :** [reprise courante](ai/START_HERE.md). Réserve alpha7 complète (637 codes), profil 80 compilé (83 fichiers avec registre). Ne pas relancer le dump. Protection physique à confirmer; lecteurs V6 et V5.24 implémentés, qualification Windows à poursuivre. Les contrats propriétaires et preuves historiques restent inchangés.

# diK — code et intégrations à mettre à jour

**Registre de développement séparé de l’architecture cible.** Source : export documentaire kOA du 30 novembre 2026 UTC (partiel). Aucun audit exhaustif des exécutables : les constats ci-dessous sont documentaires; les adaptations restent à confirmer par inspection du code et tests. Les chemins cités sont des documents d’entrée, pas des fichiers de code supposés défaillants.

| ID | Priorité | État | Travail |
|---|---|---|---|
| ML-DIK-01 | P0 | Lecteur alpha7 candidat implémenté ; suite ouverte | Réserve alpha7 et 80 langues attestées par rapport final; lecteurs V6/V5.24 présents. Qualifier Windows, puis fédérer V5.7/V5.8/L/S/F et Cygnet; ne pas recréer le lecteur. |
| ML-DIK-02 | P1 | À vérifier | Cartographier les points de consommation linguistique et les champs de langue/ID/révision; réutiliser le contrat propriétaire et l’adaptateur diK là où il y a des concepts, sans dépendance diK artificielle. |
| ML-DIK-03 | P1 | À qualifier | Tester ajout de langue sans dump, priorités de résolution, collisions namespaces, licence, cache révisionné, absence versus erreur I/O. |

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

Voir [ROADMAP](ROADMAP_V6.md). La protection R2 est installée; aucun rapport d’audit physique reçu.
