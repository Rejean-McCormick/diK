# Complément lexical — spécification de travail candidate (23 décembre 2026)

**Statut : PROPOSÉ, non implémenté, non autorisé à construire une base massive.** Dépend des contrats propriétaires et des résultats Pack27.1. Les [ressources existantes](ai/RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) restent la base. Ce document ne crée pas un schéma wire normatif, une release, une décision d'admission ou une activation.

## Objectif

Donner à SenTient une interface de lecture de candidats lexicaux et référentiels sur les ressources existantes. Le cycle visé : texte multilingue → analyse GF/RGL et interprétations typées → observations et identités candidates → registre/crosswalk accepté + Skope et preuves documentaires → proposition native Kristal → contrôle Kit/Framework et admission explicite → réalisation SemantiK/GF. Aucune inférence par modèle entraîné à l'exécution. SenTient est facultatif pour une source déjà structurée.

## A. Réutiliser, avant d'ajouter

- **A0 (décision actuelle)** : suspendre Pack27 initial qui cherchait par plage dans le compact sans accès lexical correct. Récupérer Pack27.1 `SUMMARY.json` et rapport détaillé et vérifier les vrais chemins, témoins, plans et bornes ; livré, pas de reçu d'exécution terrain fourni. L'inventaire du 23/12 confirme schéma `name(norm)` et six familles inverses; aucune nouvelle campagne globale. Vérifier séparément l'éventuel index OpenTapioca/Solr historique (volume non localisé; pas de démarrage ni ingestion), le vieux monolithe D: (à ne pas sélectionner), les index projet explicites et les chemins non inspectés. En cas de preuve positive, annuler le chantier redondant.
- **A1 (complément prioritaire réellement nécessaire)** : exposer / faire évoluer la consultation fédérée de diK **sans duplication de données**. Réutiliser R4, V5.7/V5.8, Cygnet, V5 opérationnel, Wikidata Lexemes ; brancher le registre/crosswalk propriétaire et l'interface Skope pour les noms/contextes. Éviter un deuxième moteur lexical dans SenTient. Pour les bases V5.24.4 et R6/R7, l'inverse de certaines tables n'est pas une API complète ; ne l'ajouter que si besoin mesuré. Conserver ML6/R7 direct inchangé. Le pont de Harvester reste différé (WAL), obtenir l'accès cohérent du propriétaire, ne pas recopier.
- **A2 (FR/EN d'abord)** : faire évoluer chez Skope son lecteur indexé pour rendre la ligne `name`, langue, type label/alias et valeur, non simplement le node avec fallback. Réutiliser la normalisation du producteur (NFKD, suppression de marques combinantes, casefold, ponctuation vers espaces), version explicite. Limiter la longueur et signaler coupure; ne pas traiter la normalisation désaccentuée comme égalité (e.g. cote/côté). Sur `name`, `norm` seul est indexé : `lang` filtre résiduel, aucune promesse de rapidité pour les homonymes très fréquents. Plan doit contraindre `norm`, budget VM/temps, pagination/cursor ou résultat partiel, jamais cap global avant filtre sans signaler perte. Lecture *ponctuelle* de `entity` pour vérifier `wid`, ne pas calculer Q/P depuis l'entier avec le codage signé de diK. Préfixe uniquement mode explicite, jamais identité. Réutiliser les lecteurs d'arêtes bornées; agrégats et rang ≠ statement natif, preuves à extraire si besoin.
- **A3** : traiter les demandes linguistiques GF→SenTient. Produire des alternatives par forme, catégorie et sens ; retirer doublons d'affichage mais préserver les preuves; filtrer langue demandée, forme, statut et scope. Confronter Q/P direct V6 exact et contexte, sans imposer libellé préféré identique aux alias ni transformer une attestation R7 en libellé Wikidata. Traiter les ambiguïtés par contraintes explicites, jamais premier résultat ni fréquence seule.

## B. Contrat candidat de consultation fédérée

Le nom exact de module/endpoint est à fixer **après** lecture des API en vigueur; ne pas coder un CLI fictif. Proposer une opération `lookup_candidates` (nom de travail) derrière diK ; SenTient l'adapte, Skope est propriétaire du chemin externe. Requête proposée :

```json
{
  "text": "pomme",
  "locale": "fr",
  "intent": "lexeme_or_reference",
  "namespace_id": null,
  "expected_kind": null,
  "match_modes": ["exact", "source_normalized"],
  "limit": 30,
  "budget_ms": 1000
}
```

Les valeurs de limite/budget sont exemples à mesurer, non SLA. Réponse candidate (structure indicative, à valider avant de figer un contrat) : liste d'observations avec `surface_original`, offsets, `requested_locale`, `effective_locale`, `match_mode`, `normalizer_id`, `id_type` (UID, L, S, F, ILI, synset/version, Q, P, ou namespace+KQ/KP), `id`, POS/traits, liens typés **candidats**, `resource_id`, génération/digest + force de preuve, ligne/statement/source, `rights_status`, duplicats/provenances conservés. Statuts distincts PROPOSED_CANDIDATE / OBSERVED / NO_MATCH_IN_SCOPE / NOT_COMPILED / DEFERRED / ERROR / PARTIAL, `truncated`, cursors, budgets et `coverage_scope` par source. Aucun `identity_approved=true` déduit de la recherche. Une demande locale ne doit produire un KQ/KP qu'à partir de son registre/crosswalk exact, pour l'intention et **le namespace**. Validation propriétaire et revue restent séparées.

Ordre logique pour intention lexicale : lemmes/formes R4/V57/WordNet, preuves V5.8/Cygnet/Wikidata Lexemes et R5 ; enrichissements R6/R7 dans leur scope et lecture directe ; pour noms/alias, Skope compact et diK V5 par namespace, puis Q/P direct V6. Ces routes se complètent; elles ne sont pas un classement ambiguïté par nombre de sources. Les sources indisponibles peuvent être différées, mais une sortie partielle doit le dire. Ne pas faire d'appel réseau implicite, RAG, LLM, embeddings, classification apprise.

## C. Complément V6 : uniquement si besoin confirmé

### Observation

Les 82 bases Alpha7 ont `lexical(id INTEGER PRIMARY KEY,payload BLOB NOT NULL)`. Le producteur `langclone.py` et `reserve_dik.py` ne livrent pas d'index lexical inverse persistant dans ces fichiers : libellés/alias sont encapsulés dans payload JSON ou zlib. Le Skope compact offre déjà des noms/alias fr/en/mul d'un snapshot documenté; R4/V57/V5/Cygnet offrent des chemins partiels dans d'autres codes. L'exhaustivité noms/alias pour les 82 codes, puis 637 réservés, n'est **pas démontrée**. Ce constat n'autorise pas à reconstruire 121,8 M identités. Un index global Solr historique ou une autre projection pourrait déjà être utilisable : confirmer avant installation.

### Conception proposée — source dérivée indépendante, sans modification V6

Seulement si A1–A3 montrent un manque réel de couverture/latence, et après décision du propriétaire :

1. Constituer un rapport **des lacunes par code, intention et demandes réelles** ; utiliser `manifest.json` Alpha7 pour retrouver les shards et compteurs; ni réouvrir le dump bzip2 ni matérialiser les 555 codes non compilés automatiquement.
2. Choisir la plus petite projection nécessaire : compléter locales non couvertes ou critères absents, plutôt que dupliquer le compact fr/en/mul. Si un index secondaire existant est extensible sans écriture sur sources, préférer son format. Mesurer la couverture alias/label sur une sélection déterministe du manifeste. Index point exact/prefix; pas index full-text des descriptions si besoin absent. Ne pas convertir l'identité externe en Kristal.
3. Si nécessaire, dériver un **sidecar par code et génération** depuis les SQLite V6 scellés en parcourant les paires `id,payload` une seule fois pour les codes approuvés. Réutiliser le décodage validé de `wikidata_v6._payload` (ou exposer une API itérateur documentée, jamais réinventer l'encodage); conserver original, alias distincts, kind Q/P, code exact, identifiant source, preuve de manifeste. Le signe Q/P est spécifique à V6, utiliser la résolution officielle, pas celui de Skope. Normaliseur versionné; NFC exact séparé des variantes casefold/désaccentuation, jamais fusion implicite.
4. Schéma conceptuel d'une projection SQLite candidate (alternative FST/trie possible après mesures; ce n'est pas une instruction SQL à exécuter sur les bases existantes) :

```sql
-- uniquement dans le NOUVEAU sidecar de locale, jamais dans V6/Harvester
CREATE TABLE reference_term(
  source_id INTEGER NOT NULL,
  term_kind TEXT NOT NULL CHECK(term_kind IN ('label','alias')),
  surface TEXT NOT NULL,
  key_exact TEXT NOT NULL,
  key_norm TEXT NOT NULL,
  PRIMARY KEY(source_id,term_kind,surface)
) WITHOUT ROWID;
CREATE INDEX ix_exact ON reference_term(key_exact,source_id,term_kind);
CREATE INDEX ix_norm ON reference_term(key_norm,source_id,term_kind);
```

La locale/l'identité du snapshot et du normalisateur doivent être dans le manifeste du shard; aucune colonne de description par défaut. Le choix de deux index dépend du pilote (ne pas entretenir les deux si l'un est superflu). Utiliser bornes, `LIMIT + 1`, signaler plus de résultats, ordre stable et déduplication sans effacer la preuve. Plan de requête contraint sur clé. Cap du shard et budget contrôlés. Comparer taille, I/O, débit et compromis de collation entre SQLite, FST et interfaces Skope; pas de chiffres d'estimation inventés.

5. **Pilote limité** seulement après ordre explicite : locale non couverte et demandes témoins, profil de volume, mesure de lignes, taille disque/sort/temp, p50/p95 froid/chaud, bornes collision, reprise, coût temps et espace imposé. Rapports et checkpoints atomiques, empreintes de la source/dérivé, aucun overwrite. Utiliser un volume de sortie décidé par l'opérateur ; protéger D:/W: et vérifier espace avant build. Reprendre à partir du checkpoint uniquement si pins identiques. Ne publier aucune base, contenu lexical ou décision privée; code/documentation/schéma candidat et stats minimisées uniquement après revue.
6. Étendre code par code uniquement si besoin confirmé, manifeste explicite avec statut NOT_BUILT / PARTIAL / COMPLETE pour chaque code, source digest et normalizer; vérifier correspondance exact des lignes traitées et conservation des collisions. Pour les réserves non compilées, **décision distincte** de matérialisation/accès à la réserve ; ne pas présumer 637 DB actives. Ne pas changer l'API directe V6/R7 ni canon.

### Critères de décision

| Gate | Preuve | Décision |
|---|---|---|
| G0 Inventaire | chemins, schémas, versions et erreurs, rapport Pack27.1 | aucune reconstruction si route réutilisable |
| G1 Fédération minimale | appels natifs, témoins exacts, provenance, budgets, cas non couverts | adopter route lecture seule, diff code minimal |
| G2 Lacune mesurée | demandes FR/EN et autres locales justifiées, couverture distincte forme/nom/sens/contextes | si aucune lacune, clôturer complément V6 |
| G3 Choix technique | estimation empirique volume/temps/espace, options, accord du propriétaire | autoriser pilote limité, pas global |
| G4 Pilote | plans indexés, intégrité et reprise, couverture contre source, négatifs, latence mesurée | sélectionner ou abandonner |
| G5 Extension | rapport séparé par langue, droits & ressources | extension incrémentale uniquement ; pas d'activation/publication automatique |

## D. Qualification SenTient/Kit/SemantiK après accès

Le rapport IA 23/12 décrit INTAKE26 : 2/13 textes avec candidats ancrés dans leur périmètre propriétaire, pas une couverture exhaustive. Ne pas relancer Pack27 initial; ne pas inventer l'exécution Pack27.1. Après G1 : comparer le corpus indépendant à un lot FR/EN, garder formes, rôles, polarité, modalité, portée, temps, quantification, ordre sémantique et coréférence. Les tranches GF/RGL/WordNet existantes restent scopées. Données hors grammaire/lexique ⇒ diagnostics et spans; aucune assertion inventée. Candidats Q/P, crosswalk approuvé, assertion déjà existante et dossier d'admission documentée sont distincts. Construire seulement via Kristalizer/Kit/Framework dans staging privé après autorisation. Réalisation native SemantiK et relecture GF doivent comparer la **sémantique** (pas égalité des chaînes; réalisation primaire peut omettre des détails, signaler). Le round-trip, les PGF manifestés et la grammaire ne garantissent pas l'admission ni la complétude. Tests et gates sont proposés pour l'étape de développement ultérieure, pas exécutés par la présente MAJ.

## E. Documentation et publication GitHub

Mettre à jour les routes de navigation des dépôts propriétaires via C0; ne pas créer de nouveau canon ou dupliquer le registre de ressources. Toute évolution du contrat lexical/Framework doit être proposée et revue séparément. Les données observées sur poste privé, manifestations d'évidence, grosses bases, entrées Cygnet/Kaikki, journaux R7, archives et droits incertains restent localisés, **pas de push implicite**. Seuls les documents/contrats de travail, code d'adaptateur futur, tests synthétiques et preuves minimisées revus peuvent faire l'objet d'un commit séparé après revue; un pilote d'index n'est pas une qualification globale.
