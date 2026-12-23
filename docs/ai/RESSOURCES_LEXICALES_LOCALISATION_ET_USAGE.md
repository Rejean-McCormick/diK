# Patrimoine lexical diK — localiser, consulter et réutiliser

**État documentaire : 23 décembre 2026.** Cette fiche actualise les états historiques R1–R7, sans remplacer les contrats, pins ou reçus propriétaires. Voir le [registre d'observations machine-lisible](../inventory/RESSOURCES_LEXICALES_LOCALES_2026-12-23.v1.json) et la [proposition de complément](../PROPOSITION_COMPLEMENT_INDEX_INVERSE_V6.md). Ce registre date les faits et chemins, ce n'est ni un fichier de configuration actif ni un deuxième C0.

## 1. Instructions à l'IA : trouver avant de construire

1. Lire AGENTS, la navigation IA en vigueur, les contrats exacts et le registre d'observations. Pour les dépôts, résoudre le checkout via C0 `kOA-Digital-Ecosystem/docs/inventory/repositories.json` ; ne pas utiliser un backup, un vendor ou un autre dépôt du même nom. C0 est le propriétaire de l'identité des repos, diK des consultations lexicales. Le compilateur V6 est un outil compagnon, pas un nouveau dépôt à enregistrer implicitement.
2. Identifier l'intention : **forme/lemme → sens possible**, **nom/alias → Q/P candidat**, **KQ/KP du namespace → libellé**, **Q/P → observation V6/R7**, **graphe/contexte**, ou **document/source**. Un même mot peut répondre à plusieurs intentions. Ne jamais fusionner les identités (UID, L/S/F, ILI, synset versionné, Q/P, KQ/KP/KA/KS).
3. Résoudre les chemins à partir du registre daté, avec `%LOCALAPPDATA%` et les racines fournies explicitement par l'opérateur. Si un chemin manque, lire catalogues/manifestes et demander une racine précise ; pas de balayage de tout C:, D: ou W:, aucun téléchargement automatique. Un fichier présent n'est pas nécessairement la génération active. Choisir le manifeste/reçu et le namespace réellement demandés ; contrôler version, tailles, état et empreintes selon le contrat. Ne pas relancer les campagnes de hachage intégral pour une simple découverte.
4. Préférer le lecteur propriétaire existant. Pour une base SQLite scellée, `mode=ro` ; `immutable=1` **uniquement** si statique et sans WAL/journal susceptible de modifier les données. Si WAL/SHM présent, différer ou obtenir l'API/snapshot cohérent du propriétaire ; aucun checkpoint, suppression, VACUUM ni écriture de réparation. Connexions fermées explicitement. Avant usage d'un chemin nouveau, schéma, index et plan de requête borné ; jamais de scan non prévu de grosses tables dans le runtime.
5. Conserver dans la réponse : ressource, génération, digest déclaré/vérifié distinct, locale demandée/effective, texte original, normalisation/appariement, identifiants typés, preuve/provenance, statut, droits, borne/troncature ; absence, donnée différée et hors couverture restent distinctes. Ne pas traiter une absence dans un sous-index comme une absence mondiale.
6. Ne pas créer d'index sur une base source, réextraire un dump, reconstruire R4–R7/V5.7, relancer le compilateur, ouvrir réseau, modifier les admissions/crosswalks/canon, activer ou publier sans décision. Pour toute demande nouvelle, commencer par l'accès propriétaire en lecture seule, et proposer uniquement le complément manquant.

## 2. Preuves réellement disponibles

- Inventaire PS7 du 23 décembre : 818 fichiers (639 binaires, 179 bases SQLite), 174 schémas lus et regroupés en 21 schémas distincts, 5 bases différées (WAL), environ 392,83 Go **incluant versions et copies** ; zéro erreur déclarée par cet inventaire, pas un test d'intégrité ni un total de données uniques. 387 fichiers source/document identifiés par recherche de motifs (incluant archives).
- Rapport Alpha7 : statut `selection_complete`, progression source complète; 121 766 444 Q + 13 929 P = 121 780 373; 637 codes de réserve, 82 codes compilés dont nb/mul, registre séparé, 83 SQLite (163 841 671 168 octets). La réserve compte 3 810 423 655 lignes entité/code, pas autant de mots; 2 420 632 153 lignes dans les 82 bases compilées. 638 fichiers de réserve (637 flux + registre). Snapshot Wikidata 2026-09-22, SHA1 source `c5bfd59f16c6cdf906ead1190d99729108e961be`.
- R4 (reçu embarqué dans R6) : 1 675 319 lexèmes, 1 718 678 textes de lemme, 17 671 353 formes, 17 854 856 textes de forme, 895 210 sens, 1 072 089 gloses, 328 632 déclarations P5137; 45 311 problèmes de projection; 261 943 observations de formes Cygnet. Codes exacts de textes : 1 791 pour lemme, 1 253 pour forme, 493 pour glose (inclut variantes/qualifications, pas autant de langues garanties).
- R5 : 452 727 couples de fourniture, 320 484 sens natifs distincts; 320 520 attestations natives classées, 7 643 déclarations à cibles multiples, 13 875 paires externes examinées (12 620 en revue d'équivalence, 1 244 en revue multi-QID, 11 bloquées). Aucune équivalence automatique.
- R6 : `CONSOLIDATION_COMPLETE`, 631 861 lignes de surface distinctes; 651 120 lignes de preuve, 452 727 couples Q/locale; aucune mesure exhaustive des lacunes.
- R7.1 : 364 855 termes natifs, 367 587 preuves natives, 313 726 couples natifs, 4 342 événements de décision; décisions explicites courantes 2 037 APPROVE, 1 881 DEFER, 418 REJECT (les événements ne sont pas des décisions uniques). Portée privée; APPROVE concerne un dossier de preuve, pas une équivalence sémantique globale. Pas de journal privé dans cet update.
- Les rapports R4/R5/R6 et le livre R7.1 existent physiquement sur C:. V5.24.4 est retrouvé (765 235 200 octets, même taille que V5.24.3) ; la présence actualise les notes « installation non confirmée », sans prouver génération active ou contenu conforme. Ne pas remplacer V5.24.3 sans sélection propriétaire.
- Les compteurs sont des mesures des rapports natifs, croisés avec le schéma et la présence du fichier ; aucun nouveau test terrain ou hash physique global n'a été effectué. Les droits restent non qualifiés pour publication.

## 3. Carte de localisation (poste Windows observé)

Les chemins sont des repères documentaires, pas des valeurs à appliquer silencieusement sur une autre machine. Les identifiants complets, tailles et empreintes déclarées sont dans le JSON.

| Ressource | Emplacement | Utilisation |
|---|---|---|
| diK V6 Alpha7 | `W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be` | `manifest.json`, `identities.sqlite3`, `languages/<code>.sqlite3`; direct Q/P |
| Réserve Alpha7 | même racine, `reserve/`, `reserve-catalog.sqlite3`, `reserve-manifest.json`; atelier `%LOCALAPPDATA%\Kristal\diK\v600-alpha7` | données non compilées; **aucune nouvelle compilation par défaut** |
| Compilateur V6 | `C:\mycode\diK\Compilateur_Wikidata_V6` | `reserve_dik.py`, `langclone.py`, `compile_dik.py`; propriétaire, pas runtime lexical inverse |
| V5.24.3 / .4 | `%LOCALAPPDATA%\Kristal\diK\v5243\DIK_V5243_20261128_184905_28a68496\dictionary.sqlite`; `v5244\DIK_V5244_20261128_203955_a9617ce0\dictionary.sqlite` | catalogues locaux, noms/alias indexés; sélectionner la génération exacte |
| V5.7 / V5.8 | `D:\diK\lexical\collection-v57`, `semantic-v58` | 14 SQLite, 27 419 766 observations (inventaire 1er déc.); pont de sens |
| R4 | `%LOCALAPPDATA%\Kristal\diK\federation-r4\r4-0048475cefca73d0-90f7a3653fdbc78f\linguistic.sqlite` | forme/lemme/sens, L/S/F et preuves candidates |
| R5 | `%LOCALAPPDATA%\Kristal\diK\federation-r5\r5-d1334fa30486429299d5375b\qualification.sqlite` | qualification des attestations et conflits |
| R6 | `%LOCALAPPDATA%\Kristal\diK\federation-r6\r6-d1ec1c50383dbfbdbb72c726\consolidation.sqlite` | consolidation QID-first |
| R7.1 | `%LOCALAPPDATA%\Kristal\diK\federation-r7\r7-3ea0461a6b02f98e1f05b449\dictionary.sqlite` | livre privé, ML6; cinq backups à conserver séparés |
| Cygnet | `%LOCALAPPDATA%\Kristal\diK\cygnet-cache\2026.05.12\cygnet.db` + `provenance.db` | forme→entrée→sens→synset/ILI, preuves distinctes |
| Wikidata Lexemes | `D:\EncyKlopedia\30_working\lexical\wikidata\wikidata.lexemes.fr-en-sq.sqlite` | forme/lemme→lexème, traits/sens, QID candidat |
| Skope Compact | `D:\EncyKlopedia\30_working\wikidata\wikidata.compact.sqlite` | 134,155 Go; noms/alias fr/en/mul selon catalogue; graphe agrégé |
| Harvester | `D:\EncyKlopedia\30_working\lexical\harvester\{index-v1/lexical.sqlite3,dik-enrichment-v1/enrichment.sqlite3,dik-reconciliation-v1/reconciliation.sqlite3}` | environ 31 Go; WAL présents; différer ouverture directe |
| Ancien monolithe V6 | `D:\diK\wikidata-base-v6\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be\lexical.sqlite3` | 32,659 Go rapportés; historique q/p/meta, ancien alpha3 signalé corrompu; ne pas sélectionner ni supprimer |
| Sources originales et index documentaires | voir JSON, Skope/EncyK et `10_sources/lexical` | accès documentaire séparé des identités |

V5.7 codes exacts : **af da de en es et fi fr it nl nn no pt sv**. V6 82 codes : voir `compiled_codes` dans JSON ; conserver les distinctions no/nb/nn, variantes d'écriture, langue effective et fallback. ML6 partage fr/en/es/it/fi/de, pas une couverture grammaticale de 82 codes.

## 4. Interfaces existantes : usage en lecture seule

Utiliser la version **du dépôt diK résolu via C0** et l'interpréteur compatible. Vérifier la révision et les paramètres dans `src/dik/cli.py` et les guides courants avant usage. Les exemples ci-dessous décrivent les routes du code observé, ne sont pas un ordre de lancer une campagne. Ne jamais appeler un script de construction sans paramètres de consultation.

```powershell
$diK = 'C:\mycode\diK\diK' # résoudre avec C0
$env:PYTHONPATH = Join-Path $diK 'src'
$V6 = 'W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be'
$R4 = Join-Path $env:LOCALAPPDATA 'Kristal\diK\federation-r4\r4-0048475cefca73d0-90f7a3653fdbc78f'

# Q/P connu -> observation. Jamais un inverse global.
py -3 -B -m dik world v6-lookup --collection $V6 --id Q89 --locale fr en

# Recherche native V5.7 (lemme exact puis forme si aucun lemme)
py -3 -B -m dik world local-lookup --collection-dir 'D:\diK\lexical\collection-v57' --language fr --term 'pomme' --limit 20

# R4: sélectionner l'index explicite et demander un terme.
# Ne PAS appeler capitaliser_dik_r4.py sans requête : il peut construire.
py -3 -B (Join-Path $diK 'scripts\capitaliser_dik_r4.py') --index $R4 --term 'pomme' --lang fr --limit 30
```

R4 : `dik.capitalisation_r4.query(dest, term=..., lang=..., limit=...)`; `lexical_matches` et `possible_sense_links`, normalisation NFKC/strip/casefold; la jointure par LID produit des sens possibles du lexème, jamais un sens attesté de la forme seule. Préserver `truncated`, locale, rang, sid/lid, état et preuve. R5 : `qualification_r5.query(dest, source, qid, lang, limit)`. R6 : `consolidation_r6.consult(dest,src4,src5,paths,qid,locale,...)` et `open_index`; QID connu, pas une API inverse de surface globale. R7 : `admission_r7.open_book(path,generation,write=False)` avec la génération exacte du rapport, `lookup(db,q,l)`, `resolve(db,collection,q,l)`; interface ML6 publique dans le code : `private_lexical.resolve_reference` et `select_observation`. Attention : `developper_dik_r7.py` peut écrire des décisions, même en consultation selon options ; utiliser la bibliothèque en lecture seule, jamais `--apply` pour lire.

Pour un **projet Kristal explicite** : `dik.index.reverse_lookup(project,index,term=...,locale=...,kind=...)` ou `dik index lookup --project <profil> --index <SQLite existant> --term <terme> --locale fr --kind KQ`. L'index natif est NFC exact, namespace/genre obligatoires, refuse les empreintes périmées. Il est implémenté mais aucune base portant la table `terms` n'a été retrouvée dans les chemins inventoriés. Rechercher celle du projet avant même de proposer un build local. Ne pas créer un KQ à partir d'un Q.

Pour V5 opérationnel, `OperationalDictionary` résout par namespace et ID ; les tables inverses ci-dessous existent, mais une API fédérée stricte doit être ajoutée ou reconnue dans le producteur. Pour V5.8/Harvester, `world local-semantic-lookup` et `semantic_evidence_bridge` sont les routes à examiner **une fois le propriétaire ayant fourni une ouverture cohérente**. Pas de `local-semantic-bind14` dans un simple accès, ni `local-build14`.

## 5. Schémas utiles et limites de normalisation

| Schéma existant | Clé de recherche utile | Suite de lecture |
|---|---|---|
| V5.24.4 `preferred`, `alias`, `local_alias`, `lexical`, `external` | `preferred_fold(lang,folded)`, `alias_search(lang,folded)`, `local_alias_search(lang,folded)`, `lexical_label(lang,label COLLATE NOCASE)`, `external_label` | ns/sid/wid + identity ; normalisation exacte du producteur à confirmer, pas d'Unicode NOCASE universel |
| R4 `lexical_text` | `text_search(locale,search_key,kind)` | lid→`sense_link` par `sense_lid`; ne pas propager une preuve du lexème à chaque forme |
| V5.7 | `lexemes_by_lemma(lemma)`, `observations_by_form(form_surface)`, `observations_by_uid(uid)` | conserver UID, ligne source, traits, langue source et nature de external_id |
| Cygnet `forms` | `idx_forms_normalized(normalized_form)`, `idx_forms_lower(LOWER(form),rank,entry_rowid)` | entrée/langue, senses, synsets, ILI, provenance; pas de jointure Q implicite |
| Wikidata Lexemes | `idx_lexeme_lang_lemma(lang,lemma_norm)`, `idx_form_representation(representation_norm)` | confirmer normalisateur natif, lexème parent, sense/sense_item, item_qid candidat |
| Compact `name` | `idx_name_norm(norm)` | label/alias → entity_id puis lecture ponctuelle `entity.wid`; exact locale, surface et name_kind |
| R6/R7 | PK débutant par qid, locale | interfaces directes ; aucune recherche de valeur inverse indexée observée |
| V6 Alpha7 | PRIMARY KEY `id` | aucun index secondaire lexical, payload BLOB `J` JSON ou `Z` zlib, [label,aliases,description]; signe ID pour Q/P, ne pas confondre codage interne Skope |

À noter : `Skope/skope/db.py::find` et `diK/consultation_pivot.py::find_local` utilisent déjà `name INDEXED BY idx_name_norm` en égalité puis préfixe, avec un plafond. Ils ne conservent pas encore tous les témoins exacts de langue et de troncature nécessaires au profil strict. Les égalités antérieures sur `entity.label_fr/en` donnant SCAN n'invalident pas `name`. Voir [proposition d'évolution](../PROPOSITION_COMPLEMENT_INDEX_INVERSE_V6.md).

## 6. Parcours de reprise

Suivre le guide [complément proposé](../PROPOSITION_COMPLEMENT_INDEX_INVERSE_V6.md), commencer par la qualification ciblée Pack27.1 non encore reçue, puis fédérer. Ne pas décider un nouvel index mondial uniquement parce que les bases V6 sont directes. Les archives de compteurs, sources et preuves sont référencées avec hash d'archive dans le JSON; les rapports natifs restent la référence. Les anciennes notes historiques et wikis conservent leur portée et leur date, jamais un statut de production silencieux.
