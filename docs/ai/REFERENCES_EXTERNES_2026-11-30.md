<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases. Consulter [l’intégration et l’état réel](../SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Réutiliser les générations V6/R4–R7 existantes et leurs interfaces de lecture, sans compiler ni transformer automatiquement un Q/P en identité canonique.
<!-- koa-sentient-linguistic-20261221:end -->

> **Étude historique du 30 novembre.** Les acquisitions Cygnet et English WordNet ont ensuite été confirmées. Lire [inventaire courant](../inventory/PATRIMOINE_LOCAL_DIK_2026-12-01.md) et [roadmap](../ROADMAP_V6.md). Alpha7 est terminé; ne pas relancer son extraction.

# diK V6 — Qualification initiale des références externes

**Date :** 2026-11-30. **Statut :** analyse statique et essai de jointure local, non intégré au moteur. Source : SmartDump_20261130_081805.zip, issu de `C:\mycode\_references\diK`. Les nombres de fichiers incluent les index embarqués lorsqu'ils sont présents. Le dossier `omw-data` original ne contient qu'un index dans le snapshot; sa copie Windows constitue la source utile. Aucun programme tiers exécuté, aucune acquisition réseau, aucune licence non vérifiée présumée permissive.

## Décision de travail

Conserver alpha7 et son architecture de réserve permanente toutes langues + compilation sélective 6/14/80/toutes. Ne pas modifier un processus actif. Ne pas mélanger la génération Wikidata 2026-09-22 avec une autre révision. Garder le registre Q/P, les codes originaux, `mul` et la provenance. Les identités WordNet/CILI/UKC/PanLex/GF ne sont pas automatiquement des Q/KQ. L/S/F reste un espace distinct. Les ressources externes complètent le socle, ne le remplacent pas silencieusement. Les observations lexicales non réconciliées restent des candidats, jamais des traductions publiées automatiquement. L'anglais n'est pas un pivot sémantique obligatoire.

## Inventaire et qualification

| Dépôt | Fichiers | Éléments inspectés | Licence constatée / réserve | Usage recommandé |
|---|---:|---|---|---|
| wikidata-pq | 791 | `reshape/src/bz2_py.rs`, `reshape/src/terms.rs`, `src/wikidata/dump.py`, `reshape/Cargo.toml`, `docs/dataset_cards/dump/` | Pas de licence de code repérée dans le snapshot; cartes des données CC0-1.0 | Étudier interfaces et performances; pas de copie de code sans autorisation vérifiée |
| wikidata-label-maps-20250820 | 4 | `README.md` | Pas de licence de code repérée | Comparatif historique, aucun moteur exécutable complet vérifié |
| cygnet | 109 | `conversion_scripts/SCHEMA.md`, `wordnets.toml`, `LICENSE` | MIT pour le code, licences propres aux WordNets | Modèle concepts/entrées/formes/sens, import en lecture seule |
| cili | 43 | `ili.ttl`, `ili-map-pwn30.tab`, `LICENSE` | CC BY 4.0 ou ultérieure; vérifier mappings complémentaires | Registre conceptuel externe et preuves d'alignement |
| LiveLanguage | 2282 | `_datasets/`, `README.md`, `LICENSE` | MIT du portail; données UKC majoritairement CC BY-NC-SA 4.0 | Catalogue et recherche, pas d'intégration commerciale par défaut |
| panlex-tools | 309 | `libpython/ben/`, `README.md`, `LICENSE.txt` | MIT au niveau racine; dépendances à qualifier | Normalisation, provenance, variantes linguistiques |
| panlex-api | 69 | `README.md`, `LICENSE.txt`, `package.json` | Texte de type MIT pour le code; base non incluse | Étude API PostgreSQL; pas besoin d'un serveur pour le pilote |
| OMW | 167 | `omw/schemas/omw.sql`, `omw/schemas/admin.sql`, `README.md`, `LICENSE` | MIT pour le code | Validation et modèle de fédération |
| omw-data-Windows | 1426 | `wns/`, `index.toml`, `_DIK_EXPORT_MANIFEST.json` | Licences par ressource; exemples WOLF CeCILL-C, FinnWordNet CC BY 3.0 + PWN, Wiktionary CC BY-SA/GFDL | Ressource locale immédiatement testable, conserver attribution et version |
| wiktextract | 582 | `README.md`, `pyproject.toml`, `LICENSE` | MIT code, fichiers de tests sous licences Wiktionary, données à qualifier | Réutiliser les sorties Kaikki/EncyK existantes avant d'extraire de nouveau |
| gf-wordnet | 505 | `WordNet.gf`, `WordNetFre.gf`, `taxonomy.txt`, `reference.txt`, `python/README.md` | Aucune licence racine repérée; données composites à qualifier | Lien vers SemantiK, identifiants GF et synsets, preuve grammaticale |
| gf-rgl | 3322 | `LICENSE`, `README.md`, `src/` | LGPL/BSD, lexiques externes avec licences propres | Grammaires par API, pas de recopie générale |
| wiktionary-tools | 11 | `README.md`, `LICENSE` | Apache 2.0 | Référence morphologique; scripts ZIM avec annotation manuelle, pas un corpus UniMorph |

## 1. Performance Wikidata

Le moteur alpha7 livré utilise `bz2.BZ2File` et `json.loads` dans `langclone.py::extract`, puis des lots compressés zlib niveau 3 (`pack`). `stage_batch` écrit les lots sur C:, `publish_batch` ajoute chaque trame à son flux sur W: avec flush, fsync, relecture et SHA-256. La reprise relit le préfixe du dump et vérifie son empreinte. Ce sont des garanties utiles, mais elles peuvent coûter du temps. Aucun profilage réel de la machine Windows n'a été fourni pour les départager.

`wikidata-pq` possède un décodeur Rust `Bz2Decoder` (mibz2 0.5.7 dans Cargo.toml), qui expose write/close/readinto/cancel/join, travaille en parallèle, libère le GIL pendant les attentes et vérifie les CRC selon la documentation du code. Son pipeline a aussi un repli lbzip2, des workers, des tables lexicales séparées et des partitions Parquet. Les commentaires de `dump.py` privilégient un maximum de quatre threads par défaut pour éviter la surallocation du CPU. Ce n'est pas un résultat mesuré sur l'ordinateur de l'utilisateur. L'intégration complète exige Python >=3.13 et un environnement Rust/PyO3. La licence de code doit être clarifiée avant réutilisation.

Prochaine expérimentation, après arrêt normal ou fin d'alpha7 : comparer le décodeur standard et un décodeur parallèle autorisé sur le même extrait compressé complet, vérifier SHA-256 des octets décompressés, comparer toutes les lignes/identités/labels/descriptions/alias, puis mesurer débit, CPU, RAM, compression, publication et fsync. Conserver les garanties C:/W: et un repli standard; ne pas changer le format de réserve si cela n'apporte rien. Pas de promesse de vitesse sans benchmark. Pas de parallélisme agressif sur le disque USB instable.

## 2. Acquisition Parquet

Les cartes `docs/dataset_cards/dump/{entities,labels,descriptions,aliases}.md` décrivent une autre voie : téléchargement sélectif des données CC0 déclarées. Les termes portent `id`, `language`, `value`; une ligne par alias, un label/description par couple id/langue. Les entités incluent type, datatype, lastrevid et modified. Les publications scientifiques sont séparées dans `wikidata-scholar-*`. Pour un socle complet, vérifier et réunir les deux partitions de chaque collection, conserver une révision cohérente, contrôler les doublons, les entités sans termes, les alias et les codes de langue. Ne jamais substituer les claims_labels aux labels directs. Les fichiers sont triés lexicalement (Q10 avant Q2), pas numériquement. Les données ne sont pas présentes dans le snapshot. Ne pas télécharger `all` et les sous-ensembles en double sans qualification de leur disposition. Pas de fusion avec la génération de septembre 22 sans procédure de nouvelle génération/diff.

## 3. Pont CILI / OMW : preuve expérimentale

Lecture des fichiers inclus dans le Smart Dump, jointure exacte du premier champ (offset + POS) des lignes lemma / code:lemma vers `ili-map-pwn30.tab`. 117 659 paires dans le mapping, 117 659 offsets et ILI distincts. Aucun doublon dans cette table. Les résultats suivants sont des **correspondances de clés**, pas un audit de qualité ni une confirmation de version pour chaque fichier. Aucun rapprochement `s`/`a` forcé, aucun rapprochement flou.

| Fichier | Lignes lemma | Clé présente dans le mapping |
|---|---:|---:|
| wns/eng/wn-data-eng.tab | 206978 | 186642 |
| wns/fra/wn-data-fra.tab | 102647 | 95762 |
| wns/fin/wn-data-fin.tab | 189226 | 170508 |
| wns/ita/wn-data-ita.tab | 63133 | 61643 |
| wns/mcr/wn-data-spa.tab | 145641 | 133347 |

Exemple : `02121620-n` → `i46593` ; anglais cat/true cat, français chat, finnois kissa/kissaeläin, italien gatto, espagnol felis silvestris catus/gata/gato. Les chaînes sont attestées dans les fichiers, pas nécessairement toutes préférées. L'alignement vers un QID n'est pas démontré par ce test; ne pas attribuer automatiquement KQ146. Le manifeste OMW Windows indique commit `406bf83b3c507a3d1f26e88252d5d66893fd36bf`. Le nom encodé `%3F` est une adaptation de chemin uniquement.

## 4. Modèle lexical et fédération

Cygnet sépare `synsets`, `entries`, `forms`, `senses`, `definitions`, `synset_relations`, `sense_relations`; provenance dans une seconde base. Le code de langue normalisé est une FK entière et les formes normalisées sont des clés de recherche, distinctes de la surface. Les rowid ne sont pas des identités interopérables stables entre versions. `wordnets.toml` épingle des URL sources. La base Cygnet précompilée n'est pas dans le snapshot. L'approche est complémentaire à la réserve diK et ne justifie pas de refaire tous les dictionnaires en une seule SQLite.

Proposition de fédération : conserver les observations sources, identifiant qualifié par namespace/version (pwn30:..., cili:..., gf:..., wikidata:Q..., wikidata:L...-S...), langue originale, forme, catégorie, lien sémantique typé, preuve, licence, statut (candidat/validé/rejeté). S'appuyer d'abord sur les modules diK existants : `world_reconciliation.py`, `local_lexical_library.py`, `semantic_evidence_bridge.py`, `federated_registry.py`, `wikidata_lexemes.py`. Vérifier les contrats et les versions avant d'étendre les schémas. Une chaîne d'alignement ne vaut pas preuve d'équivalence universelle.

## 5. UKC, PanLex, GF et morphologie

LiveLanguage est un portail JKAN, pas le moteur UKC. 2190 fiches Markdown dans `_datasets/`; 2193 champs licence de ressources, dont 2184 CC BY-NC-SA 4.0, 1 CC BY-SA 3.0, 8 vides. Le terme Open Access n'annule pas NC. Le français est annoncé avec 48120 mots, 55578 synsets et 96397 sens dans sa fiche; ces chiffres ne sont pas vérifiés dans une base téléchargée. Garder UKC en référence isolée en attendant qualification des droits.

PanLex Tools contient `IETF_to_panlex.py`, `panlex_lv.py`, `normalize.py`, `panlex_db.py`, `panlexlite.py`. Étudier les variantes et les règles de provenance, ne pas confondre les IDs de sens PanLex avec CILI. L'API est Node.js/PostgreSQL et requiert un snapshot externe. Ne pas installer ce serveur pour un simple lecteur local. Les licences de la base doivent être vérifiées séparément.

GF WordNet contient 184 fichiers `WordNetXXX.gf` à la racine, ce qui ne prouve pas 184 langues complètes. Les fonctions abstraites sont liées à des offsets WordNet, les concrètes portent des règles de linéarisation et des catégories grammaticales. Le fichier français comporte des entrées `--guessed`, à conserver en tant que statut incertain. `taxonomy.txt` et `reference.txt` permettent d'étudier les preuves et exemples. La bibliothèque Python nécessite une grammaire compilée et une base `semantics.db` non attestées ici; ne pas appeler `download()` sans liste de langues (le README annonce ~50 GB pour toutes). Qualifier la version PWN et les licences avant jointure. GF RGL fournit les mécanismes grammaticaux; UniMorph Tools est un outillage historique de tables ZIM annotées, pas les paradigmes eux-mêmes. Wiktextract est le moteur utilisé pour les sorties Kaikki: inventorier celles déjà acquises avant tout téléchargement.

## 6. Plan de réalisation et frontières

1. Ne pas interrompre ni écraser alpha7 pour cette étude. Obtenir son rapport final et ses mesures réelles.
2. Qualifier le décodeur parallèle et les jeux Parquet sur un échantillon isolé; garder les données d'une même génération.
3. Construire un adaptateur CILI/OMW read-only sur les fichiers présents, vérifier les versions PWN et les licences par source, exporter uniquement des preuves candidates. Tester les six puis quatorze langues. Ne pas déclarer l'allemand couvert par ce pilote de cinq fichiers.
4. Vérifier les identités des GF WordNet et les ressources existantes de SemantiK/EncyKlopedia; préparer des liens grammaticaux et morphologiques.
5. PanLex et UKC seulement après inventaire des données déjà acquises et contrôle des droits. Aucun téléchargement massif nécessaire pour le pilote CILI/OMW.
6. Mettre à jour le guide de reprise lorsque les adaptateurs seront réellement implémentés. Ne pas modifier les contrats historiques, ni republier de données automatiquement.

Ce document est une qualification initiale, pas un rapport de benchmarks ni une validation industrielle. Les licences mentionnées sont celles observées dans les fichiers; elles ne constituent pas une validation juridique des dépendances ou des données composites. Les ressources externes restent en lecture seule. Les nouvelles données dérivées restent séparées du patrimoine V5.7 et de la réserve alpha7.
