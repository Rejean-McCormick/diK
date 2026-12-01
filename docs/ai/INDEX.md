<!-- koa-multilingual-v6-20261129:begin -->
> **Référence de développement multilingue :** [Architecture multilingue du dépôt](../MULTILINGUE_ARCHITECTURE.md). Elle décrit le fonctionnement cible achevé et prévaut sur les anciennes orientations linguistiques. Les [adaptations et vérifications du code](../CODE_A_METTRE_A_JOUR_MULTILINGUE.md) sont suivies séparément. Les états de version, preuves historiques, verrous et contrats d’exécution propriétaires restent inchangés.
<!-- koa-multilingual-v6-20261129:end -->

<!-- kOA Doc Server · Docs IA · lot 02 · rédaction dérivée d’une capture, à valider par le propriétaire -->
# Navigation IA — diK

> **Cible V6 actualisée le 29 novembre 2026.** Toutes les identités Q/P, 80 langues à sélectionner + `mul`, une base par langue, extraction locale résiliente. Lire [architecture](../ARCHITECTURE_CIBLE_V6.md), [reprise IA](../ai/REPRISE_DIK_V6_2026-11-29.md) et [état opérationnel](../ETAT_OPERATIONNEL_2026-11-29.md) avant de développer. Les 6/14 langues restent les profils applicatifs ; les contrats propriétaires en vigueur restent applicables. Les états antérieurs sont historiques.

**Reprise obligatoire :** ne pas relancer alpha5 ni refaire un inventaire global sans raison. Le dernier état est documenté ; le prochain travail est la sélection des 80 langues et la qualification du format existant, puis une extraction propre. Ne pas annoncer une opération locale comme faite sans rapport. Les ZIP + commande PS7 vérifiée et tests constituent le mode de livraison local ; aucune publication automatique.


<!-- kOA-multilingual-resume-20261128:begin -->
## Reprise production multilingue — lire en premier (28 novembre 2026)

Lire le [guide de reprise daté](REPRISE_PRODUCTION_MULTILINGUE_2026-11-28.md) **avant toute intervention sur les langues ou les articles** : parcours natifs, registres et orchestrateur Spek, preuves privées Agriculture FR/EN, écarts restants. Les états précédents sont historiques; les contrats propriétaires prévalent. Réutiliser avant de développer; vérifier la lacune réelle. Aucune admission, activation ou publication automatique.
<!-- kOA-multilingual-resume-20261128:end -->


**Rôle observé :** Dictionnaires multilingues et liens lexicaux révisables séparés des identités KQ/KP.

**Autorité :** Le graphe Kristal reste l'autorité; les Q/P Wikidata sont des références externes examinées.

**Provenance :** `SmartDump_20261120_221507.zip` → `diK_Code_snapshot.zip` (20 novembre 2026). Cette capture ne prouve ni la présence actuelle du dossier Windows, ni un déploiement, ni une qualification.

## Ordre de lecture fondé sur les sources

1. [`README.md`](../../README.md) — source propriétaire présente dans le snapshot.
2. [`docs/README.md`](../../docs/README.md) — source propriétaire présente dans le snapshot.
3. [`docs/docs/02_ARCHITECTURE.md`](../../docs/docs/02_ARCHITECTURE.md) — source propriétaire présente dans le snapshot.
4. [`docs/docs/07_CONVERSION_LEGACY.md`](../../docs/docs/07_CONVERSION_LEGACY.md) — source propriétaire présente dans le snapshot.
5. [`docs/inventory/README.md`](../../docs/inventory/README.md) — source propriétaire présente dans le snapshot.
6. [`docs/BRANCH02_FRAMEWORK_INTEROP.md`](../../docs/BRANCH02_FRAMEWORK_INTEROP.md) — source propriétaire présente dans le snapshot.
7. [`docs/CHANGELOG.md`](../../docs/CHANGELOG.md) — source propriétaire présente dans le snapshot.
8. [`docs/DEMARRAGE_RAPIDE.md`](../../docs/DEMARRAGE_RAPIDE.md) — source propriétaire présente dans le snapshot.

## Pour une intervention IA

1. Définir le changement envisagé et relire les documents propriétaires ci-dessus.
2. Vérifier Framework pin et couverture linguistique, proposer des conversions, comparer les projections et leurs reçus.
3. Identifier les tests de la révision locale et préserver les traces avant de proposer une modification.
4. Présenter les limites de couverture et demander l’accord du propriétaire avant une opération à effet.

## Limites à ne pas perdre

- Version alpha et cible draft.3 dans le snapshot; ne pas inférer compatibilité automatique avec draft.4.
- L’overlay ne certifie pas le produit et n’autorise pas une écriture distante.
- Les contrats et `AGENTS.md` propriétaires priment sur cet index dérivé.
- Le Framework Kristal v11 est une cible documentaire facultative; toute adoption exige un profil explicitement épinglé.

## Aides complémentaires

- [`AI_CONTEXT.md`](AI_CONTEXT.md) — workflow et frontières de confiance propres au dépôt.
- `PROFIL_INGENIERIE.md` — facultatif, mesuré par RepoSurveyor sur le checkout local avec confirmation.

## Multilingual alignment — 2026-11-26

Read the [dated owner-context addendum](MULTILINGUAL_ALIGNMENT_2026-11-26.md). It records the observed scope, authority and pending gates; it does not replace owner contracts or certify current code.


<!-- DIK-PROTECTION-ALPHA7-20261201:BEGIN -->
## Priorité de reprise — 1 décembre 2026

Lire [../ETAT_OPERATIONNEL_2026-12-01.md](../ETAT_OPERATIONNEL_2026-12-01.md) avant les anciens plans. Alpha7 a terminé le profil 80 et sa réserve mondiale. Ne pas relancer le dump. Protection et audit physique à confirmer, puis fédération.
<!-- DIK-PROTECTION-ALPHA7-20261201:END -->
