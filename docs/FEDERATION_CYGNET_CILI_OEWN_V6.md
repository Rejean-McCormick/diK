# diK V6 — Pont Cygnet / CILI / OEWN / Wikidata (candidat 0.1)

Date : 2026-12-01. Module isolé `src/dik/cygnet_bridge.py`. Ne change ni `wikidata_v6.py`, ni `operational_v5.py`, ni la résolution collective, ni les contrats canoniques. Les corrections de production Lexical14 appartiennent à un chantier distinct.

## Contrat et sources

- Cygnet 2026.05.12 et sa provenance : `D:\EncyKlopedia\10_sources\lexical\cygnet\2026.05.12`. Deux archives gzip épinglées par les SHA-256 déjà vérifiés lors de leur acquisition. Les bases décompressées sont des caches reconstruisibles, environ 726 Mo, dans `%LOCALAPPDATA%\Kristal\diK\cygnet-cache\2026.05.12`. Elles ne sont jamais écrites par le lecteur. Le reçu local vérifie la taille et SHA-256 ; `quick_check` lors de la création. Une copie divergente est refusée, non écrasée. Il faut disposer d'environ 1 Gio libre sur C:.
- OEWN et CILI : `C:\mycode\_references\diK\english-wordnet` et `...\cili`. Lecture des blobs Git du commit HEAD, sans exécuter les programmes des projets tiers, sans réseau, sans considérer les modifications non commitées. Les commits et SHA-256 des blobs consommés sont enregistrés. Le format OEWN est confirmé par `scripts/from_yaml.py` et `src/yaml/noun.animal.yaml` du dépôt public. Il faut PyYAML dans l'interpréteur qui lance le script. Aucun téléchargement de dépendance automatique.
- Le socle V6 est celui publié sur W: (source SHA1 du 22 septembre 2026) ; le lecteur natif existant vérifie le manifeste et les métadonnées. La qualification utilise les accès par Q et les observations directes, sans scan intégral des 164 Go, sans fallback anglais et sans extraction du dump.
- La paire explicite OEWN `ili` / `wikidata` est une observation externe, pas une preuve d'équivalence canonique. Les ILI sont associés aux synsets de Cygnet. Les offsets PWN 3.0 et 3.1 de CILI restent versionnés et séparés. Leur absence ne signifie pas que l'ILI est invalide ; le statut de cycle de vie CILI n'est pas qualifié par ces deux tables.
- Les conflits plusieurs Q pour un ILI, plusieurs ILI pour un Q, ILI manquant/ambigu et Q absent du registre sont isolés. Un résultat `REVIEW_REQUIRED` n'est pas un `exactMatch`. Les formes conservent leur rang, leur code original, leurs identifiants de sens/entrée/synset spécifiques à la release. `no` et `nb` sont mesurés séparément. Les preuves synset/entrée/sens sont conservées sous forme de listes et les métadonnées sont rapprochées par code ET version. La provenance d'une forme n'est pas présumée identique à celle d'un sens. Les références orphelines ne produisent aucune observation : on part des objets présents, sans supprimer les preuves historiques.
- Aucune licence n'est automatiquement approuvée. Les droits des ressources composites, la provenance précise et l'équivalence de sens restent à qualifier. Pas de création KQ/KP, aucune publication, aucune modification de V5, V6, EncyKlopedia ni des Kristals. Les candidats ne sont pas ajoutés à la résolution active.

## Usage

Depuis PowerShell 7 :

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_cygnet.py"
```

Si PyYAML manque, installer explicitement dans le même environnement Python : `py -3 -m pip install "PyYAML>=6,<7"`. Aucun package tiers exécuté depuis les clones. Les options `--source`, `--cache`, `--oewn`, `--cili`, `--collection`, `--out` permettent d'adapter les chemins. Ne pas écrire les sorties dans les sources. Laisser finir l'audit physique alpha7 avant de lancer cette opération si celui-ci est encore actif.

Le rapport ZIP (Downloads, `DIK_CYGNET_PONT_*_RAPPORT.zip`) donne les alignements candidats, les sources et empreintes, les comptes par code original et une comparaison avec les labels directs V6 des 14 langues + nb. Les comptes de sens ne sont pas des mots uniques ; un label V6 absent avec une forme Cygnet présente signale une piste, pas une lacune validée. Le rapport ne couvre pas encore les autres sources V5, les replis, les lexèmes L/S/F, les graphes historiques ou les licences en profondeur. Les requêtes facultatives `--qid Q587698 --ili i42257 --languages fr,en,es,it,fi,de` incluent des observations et leurs preuves ; le rapport par défaut ne recopie pas les formes. Limite par requête : 2000 observations, indicateur de troncature. Le cache est réutilisable mais un appel CLI réévalue la cartographie ; le module permet des requêtes réutilisant une connexion déjà ouverte.

## Validation de développement

- Archive principale Cygnet reçue : SHA-256 conforme à l'acquisition. Requête réelle en lecture seule sur i42257 : formes présentes en en, fr, es, fi ; pas de forme de ni it pour cet exemple. Source OEWN publique : synset `01318072-n`, ILI `i42257`, Q587698. Dans les deux fichiers CILI reçus : PWN 3.0 `01315581-n`, PWN 3.1 `01318072-n`. Ces offsets ne sont pas interchangeables. Exemple illustrant la chaîne, non une validation du sens ni de la présence de Q dans la base locale V6.
- Les tables CILI reçues comportent 117659 et 117587 lignes conformes à la syntaxe attendue.
- 8 tests du nouveau module et 11 tests existants du lecteur V6, réussis sous Linux. Les tests du pont utilisent des fixtures pour la provenance, OEWN et le registre V6 ; la base de provenance réelle et le clone OEWN local ne sont pas accessibles dans l'environnement de test courant. L'audit Cygnet antérieur reste une preuve séparée, pas une validation de bout en bout du pont. Première qualification Windows à effectuer.
- Prochaine étape : examiner le rapport réel, les ambiguïtés, les droits et la présence de formes utiles ; établir une interface d'admission compatible avec le lecteur opérationnel commun après stabilisation du chantier Lexical14. Ne pas activer automatiquement les observations.
