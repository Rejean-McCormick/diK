<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Les bases R4–R7, V5.24.4 et V6 Alpha7 sont physiquement retrouvées; ne pas les recompiler. Le rapport R6/R7 apporte les compteurs réels; seule la couverture inverse V6 exhaustive reste à compléter sous conditions. Lire [le guide du patrimoine lexical et des compléments](docs/ai/RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases. Consulter [l’intégration et l’état réel](docs/SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](docs/ai/SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Réutiliser les générations V6/R4–R7 existantes et leurs interfaces de lecture, sans compiler ni transformer automatiquement un Q/P en identité canonique. Les règles propriétaires ci-dessous gardent toute leur autorité.
<!-- koa-sentient-linguistic-20261221:end -->

<!-- koa-c1-docs-20261207:begin -->
> **Actualisation opérationnelle — 7 décembre 2026 :** V6/R7 consultables par le contrat lexical ML6 commun ; les observations externes privées restent distinctes de la résolution canonique.  
> **Point d’entrée actuel :** [Guide d’utilisation pour les humains et les IA](docs/ai/USAGE_C1.md) — commandes, interfaces, choix du périmètre, preuves et limites. Lire ce guide avant de suivre une procédure ancienne. Les états datés, anciens bilans et consignes de reprise ci-dessous restent des archives lorsqu’ils décrivent une situation antérieure ; les contrats, pins, verrous et preuves propriétaires restent applicables. Cette actualisation ne confère aucune qualification indépendante ni autorisation de publication.
<!-- koa-c1-docs-20261207:end -->

<!-- koa-multilingual-v6-20261129:begin -->
> **Référence de développement multilingue :** [Architecture multilingue du dépôt](docs/MULTILINGUE_ARCHITECTURE.md). Elle décrit le fonctionnement cible achevé et prévaut sur les anciennes orientations linguistiques. Les [adaptations et vérifications du code](docs/CODE_A_METTRE_A_JOUR_MULTILINGUE.md) sont suivies séparément. Les états de version, preuves historiques, verrous et contrats d’exécution propriétaires restent inchangés.
<!-- koa-multilingual-v6-20261129:end -->

# Instructions impératives pour les agents IA — diK

> **État de référence — 2 décembre 2026 :** [reprise courante](docs/ai/START_HERE.md). Alpha7 (637 codes en réserve, profil 80 compilé) et fédération R1–R5 en place. R4/R5 construits sur Windows; totaux définitifs à recevoir. Ne pas recompiler. Les observations candidates ne sont pas des admissions; protection physique et intégration production restent des gates distincts.

**Reprise obligatoire :** lire le point d’entrée courant, réutiliser le code et les ressources existants. Ne pas répéter les extractions ni inventaires sans besoin. ZIP + commande PS7 vérifiée, tests et preuves; aucune publication automatique.


<!-- kOA-multilingual-resume-20261128:begin -->
## Reprise production multilingue — contexte historique (28 novembre 2026)

Lire le [guide de reprise daté](docs/ai/REPRISE_PRODUCTION_MULTILINGUE_2026-11-28.md) en complément du point d’entrée courant, avant intervention sur les articles : parcours natifs, registres et orchestrateur Spek, preuves privées Agriculture FR/EN, écarts restants. Les états précédents sont historiques; les contrats propriétaires prévalent. Réutiliser avant de développer; vérifier la lacune réelle. Aucune admission, activation ou publication automatique.
<!-- kOA-multilingual-resume-20261128:end -->


La source normative est `spec/diK-1.0/AGENTS.md`, puis `SPEC_LOCK.md`.

1. Le Framework v11 définit les KQ/KP/KA/KS. Aucun mot, URI historique ou Q Wikidata ne devient un identifiant canonique Kristal.
2. Aucun mapping `exactMatch` n'est accordé sur similarité de mots ou score de modèle. Revue et preuves KS nécessaires.
3. Le graphe historique, les dictionnaires importés et les engagements restent inchangés. Émettre des révisions isolées.
4. `clean.md` n'est pas réversible. Seule une enveloppe vérifiée contenant `canonical_graph` permet de restaurer.
5. Ne jamais prétendre que des tests/benchmarks/validations non exécutés sont réussis.
6. Ne pas modifier les contrats Framework existants ni réécrire les schémas vendored pour contourner un test.
7. Les nouveaux schémas diK 1.0 sont **candidats**, pas normatifs Framework.
8. `diK 1.0.0-alpha.6` est une implémentation partielle, pas une certification produit v1.0.
9. Tout nouveau changement requiert tests positifs/négatifs et mise à jour explicite du rapport de qualification.

## Contrat obligatoire de l’interface locale (alpha.2)

- Navigation par **intentions** (UX-01/UX-05/UX-06/UX-07) : un espace pour concepts et corrections, un pour complétude, un pour lecture. Les diagnostics restent secondaires (UX-09). Ne pas ajouter une page par commande CLI.
- Afficher les statuts **réels** : candidat lexical ≠ correspondance approuvée ; correction locale ≠ approbation cryptographique ; traduction repliée ≠ traduction directe.
- Toute édition Web doit être désactivée par défaut. Si explicitement activée, elle publie uniquement un **nouveau catalogue candidat** en dehors de la racine canonique, avec jeton CSRF, contrôle d’Origin/Host et confirmation. Jamais de mutation du graphe ni du crosswalk.
- La vue humaine épurée peut cacher les identifiants visuellement, mais l’export conserve toujours un **graphe canonique complet**. Restaurer seulement l’enveloppe vérifiée.
- Ne jamais « simplifier » les protections du serveur local ou déplacer des approbations d'identité vers l’UI sans modèle d’authentification ratifié.
- Lire `docs/docs/19_ATELIER_WEB_v1-alpha2.md` avant toute refonte d’interface; étendre les tests HTTP positifs et négatifs.

## Contrat supplémentaire alpha.3 — conciliation

- Les files `competing_preferred` et `shared_term` sont des **observations**, pas des décisions sémantiques. Interdiction de transformer les signaux lexicaux en `exactMatch` ou de fusionner des KQ/KP.
- Les différences entre couches de priorité distincte ne doivent pas être silencieusement supprimées : afficher les sources et la décision d'affichage séparément.
- Les index SQLite sont reconstruisibles : lorsqu'un index précédent ne comprend pas `dik-conciliation/1`, demander sa reconstruction, sans éditer ou migrer silencieusement les artefacts historiques.
- Aucun changement d'état par GET, rapport de conflits ou fiche de KQ. La correction opt-in crée seulement un nouveau catalogue candidat.
- Consulter `docs/docs/20_CONCILIATION_LEXICALE_v1-alpha3.md` avant toute modification de ce moteur ou de son interface.


## Contrat supplémentaire alpha.4 — synchronisation Wikidata

- Aucune source réseau n'est consultée implicitement. Seule une commande d'acquisition explicite peut contacter une URL Wikidata officielle HTTPS ; redirects non autorisés et URL tierces doivent être bloqués.
- Un hash SHA-256 calculé localement ne prouve pas une authentification Wikidata. Pour `sync import-mirror`, l'opérateur fournit indépendamment l'empreinte approuvée ; refuser les miroirs non vérifiés.
- La reprise HTTP vérifie `Range`, `If-Range`, validator et longueur ; jamais de concaténation aveugle. L'import d'un dump compressé ne prétend PAS reprendre arbitrairement à une position décompressée.
- `sync diff` compare des observations lexicales, ne transforme aucun événement en `exactMatch`, et n'écrase ni anciens catalogues ni corrections curatées.
- Consulter `docs/docs/21_MIROIR_WIKIDATA_REPRENABLE_v1-alpha4.md` avant de modifier import, miroir ou comparateur.


## Contrat supplémentaire alpha.5 — identités externes en mouvement

- `sync evolution` consomme des observations **normalisées**. Ne pas prétendre que le JSONL candidat est un format natif ou authentifié de dump Wikidata.
- Une redirection ou une fusion de Q/P n’autorise jamais une fusion de KQ/KP. Toute révision requiert une preuve externe indépendante et une décision humaine.
- Rejeter les chaînes cycliques, les types Q/P mélangés, les événements dupliqués et les sorties qui écraseraient les sources.
- Un split candidat n’est ni une vérité ni un nouveau KQ : garder les candidats et les références pour revue.
- Lire `docs/docs/22_EVOLUTIONS_WIKIDATA_v1-alpha5.md` avant d'étendre les imports, les alignements ou le graphe d'événements.


## Contrat alpha.6 — preuves issues de l’API Wikidata

- Seules les réponses officielles `action=query&redirects=1` peuvent être normalisées par `sync extract-redirects` : **aucune interprétation des absences comme suppression, scission ou fusion**.
- `sync probe-redirects` est manuel, ciblé sur les correspondances exactes déjà acceptées et strictement borné ; aucun réseau pendant lecture, projection ou vérification du canon.
- Conserver le fichier des réponses brutes et son SHA-256 ; le hash local ne prouve pas seul l’authenticité Wikidata. Une redirection ne change jamais un KQ/KP.
- Tout ajout d'un nouveau format amont nécessite validation explicite, jeux de tests adversariaux et documentation de la couverture réelle du format.
- Consulter `docs/docs/23_EXTRACTION_REDIRECTIONS_MEDIAWIKI_v1-alpha6.md` avant modification.

## Import alpha.7 — impératifs anti-drift

- Ne jamais interpréter un mot comme un KQ/KP. Importer uniquement les correspondances exactes approuvées.
- Conserver les imports historiques et les contrats Framework v11 draft.3 inchangés.
- Ne jamais transformer un hash local en preuve d'origine externe : `upstream_verified` dépend d'une empreinte fournie indépendamment.
- Une reprise gzip/bzip2 implique une relecture jusqu'au checkpoint : ne pas prétendre faire un seek aléatoire rapide.
- Ne pas annoncer une qualification réelle sur Wikidata massif à partir des tests synthétiques.
- Toute évolution de `import-large` doit avoir des tests positifs et négatifs sur les interruptions, les duplications et l'intégrité des publications.

## Interface fédérée diK V5.9 — règle additive candidate

Ne jamais traiter `dik.federated-semantic-registry/0.1-candidate` comme une source d’autorité canonique ou une permission de publier. Toute identité locale exige `namespace_id+KQ/KP`; un Q/P Wikidata n’est qu’un alignement externe revu. Le précontrôle vérifie uniquement l’intégrité. Consulter `docs/docs/68_REGISTRE_SEMANTIQUE_FEDERE_INTEROP_V5_9.md`. Les contraintes propriétaire existantes prévalent.

<!-- koa-knowledge-update-ku9-20261211:begin -->
> **Reprise KU9 — 11 décembre 2026:** Consultation lexicale privée KU5-A consommée par KU9 ; observations, candidats et revue distincts, aucune admission automatique. [Lire la référence](docs/KU9_CAPITALISATION_LEXICALE_2026-12-11.md). Réutiliser les générations qualifiées ; ne pas recompiler ou publier automatiquement. Les contrats propriétaires restent prioritaires.
<!-- koa-knowledge-update-ku9-20261211:end -->
