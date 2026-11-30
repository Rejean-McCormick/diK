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

## Objet et état de cette fiche

La description ci-dessous est rattachée au `README.md` du snapshot; vérifier le code actif sur le poste. Cette fiche est un **guide de navigation**, non une spécification normative ni une validation de maturité.

## Processus conseillé

1. **Identifier la source et le profil.** Vérifier Framework pin et couverture linguistique, proposer des conversions, comparer les projections et leurs reçus.
2. **Contrôler l’autorité.** Le graphe Kristal reste l'autorité; les Q/P Wikidata sont des références externes examinées.
3. **Préparer un environnement de test.** Utiliser les fichiers réels de la révision étudiée et des données fictives ou autorisées.
4. **Vérifier sans promouvoir.** Documenter commandes, périmètre, résultat, chemins et empreintes; ne jamais transformer une observation locale en preuve historique validée.
5. **Revue propriétaire.** Une publication, activation, import ou effet externe nécessite l’accord du propriétaire et les gates correspondants.

## Garde-fous particuliers

- Version alpha et cible draft.3 dans le snapshot; ne pas inférer compatibilité automatique avec draft.4.
- N’inclure aucun secret, donnée personnelle, sauvegarde privée ou sortie de diagnostic non autorisée dans les exports Doc Server.
- Préserver l’intégrité des sources et des états historiques; éviter toute réécriture automatique des références.

## Sources d’orientation vérifiables dans le snapshot

1. [`README.md`](../../README.md) — source propriétaire présente dans le snapshot.
2. [`docs/README.md`](../../docs/README.md) — source propriétaire présente dans le snapshot.
3. [`docs/docs/02_ARCHITECTURE.md`](../../docs/docs/02_ARCHITECTURE.md) — source propriétaire présente dans le snapshot.
4. [`docs/docs/07_CONVERSION_LEGACY.md`](../../docs/docs/07_CONVERSION_LEGACY.md) — source propriétaire présente dans le snapshot.
5. [`docs/inventory/README.md`](../../docs/inventory/README.md) — source propriétaire présente dans le snapshot.
6. [`docs/BRANCH02_FRAMEWORK_INTEROP.md`](../../docs/BRANCH02_FRAMEWORK_INTEROP.md) — source propriétaire présente dans le snapshot.
7. [`docs/CHANGELOG.md`](../../docs/CHANGELOG.md) — source propriétaire présente dans le snapshot.
8. [`docs/DEMARRAGE_RAPIDE.md`](../../docs/DEMARRAGE_RAPIDE.md) — source propriétaire présente dans le snapshot.

## Compatibilité Framework

S’il y a une dépendance Kristal, lire la révision du Framework et le profil **effectivement adoptés** par ce dépôt. Les nouvelles conventions v11 (identités sémantiques, dictionnaires séparés, provenance) servent de référence lorsque compatibles; **ne pas bloquer** la navigation IA ni imposer la migration de données historiques pour cette seule raison.

## Multilingual alignment — 2026-11-26

Read the [dated owner-context addendum](MULTILINGUAL_ALIGNMENT_2026-11-26.md). It records the observed scope, authority and pending gates; it does not replace owner contracts or certify current code.
