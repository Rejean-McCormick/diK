<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases. Consulter [l’intégration et l’état réel](SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Réutiliser les générations V6/R4–R7 existantes et leurs interfaces de lecture, sans compiler ni transformer automatiquement un Q/P en identité canonique.
<!-- koa-sentient-linguistic-20261221:end -->

# Lecture des dictionnaires alpha7 depuis diK — candidat fonctionnel

Le module `src/dik/wikidata_v6.py` consomme le manifeste publié par
`Compilateur_Wikidata_V6/reserve_dik.py` (`6.0-alpha7`). Aucun accès au dump,
au catalogue transactionnel C:, au compilateur, ni au réseau. Il réutilise les
SQLite fermés publiés par le compilateur. Il ne crée pas de dictionnaire.

> **Actualisation du 1 décembre :** la collection mondiale alpha7 est compilée selon le [rapport final](ETAT_OPERATIONNEL_2026-12-01.md). Les résultats de tests ci-dessous restent historiques et synthétiques pour le miroir; la qualification native Windows reste à faire. La fédération V5.24 est implémentée (voir dernière section), pas à réécrire.

## Commandes natives

Depuis le repo diK (Python avec les dépendances diK et `src` dans PYTHONPATH) :

```powershell
$V6 = 'W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be'
py -3 -m dik world v6-lookup --collection $V6 --id Q5 Q2 P31 --locale fr en es it fi de
```

L'identifiant est explicitement Wikidata Q/P; KQ/KP sans namespace est refusé.
La commande existante `dik dictionaries resolve --project ... --id KQ... --locale ...`
accepte désormais l'option `--v6-collection $V6`. Elle vérifie le projet et les
correspondances exactes acceptées avec les outils Framework existants.
Un libellé local exact a priorité sur le miroir exact; celui-ci a priorité sur
les replis. Les variantes déclarées dans le catalogue sont conservées, `no`
peut utiliser `nb`, `nn` reste distinct. `mul` est utilisé seulement si le
catalogue le permet ou si `--allow-mul` indique son applicabilité. Le repli
anglais porte son code effectif et le drapeau `italic`; l'application l'affiche
en italique, et ne l'enregistre pas comme traduction locale. Les aliases et
descriptions ne sont pas promus en libellés préférentiels.

Les statuts distinguent identité absente, registre non compilé, code réservé
non compilé, code absent du snapshot, absence de libellé et observation trouvée.
Un fichier publié absent, une incohérence de métadonnées ou une erreur SQLite
produit une erreur, pas une lacune lexicale. Le lecteur fait confiance au
processus de publication du compilateur pour l'intégrité globale des fichiers
fermés; il vérifie le chemin, la taille et les métadonnées à l'ouverture, sans
recalculer leurs empreintes intégrales à chaque requête. Les résultats restent
privés et n'autorisent aucune publication ou admission. La lecture ne transforme
pas des Q/P en lexèmes L/S/F ni en fonctions GF.

## Qualification réellement effectuée

- 32 tests ciblés réussis sous Linux: `test_wikidata_v6`, `test_dik`,
  `test_world_cli`, `test_semantik_handoff_v09` (8 nouveaux, 24 existants).
- Exécution réelle du compilateur alpha7 avec sa fixture de cinq identités:
  compilation des six langues, lecture par diK, suppression du dump de test,
  compilation supplémentaire `zh-hans` et `nb`, lecture des nouveaux fichiers
  et conservation des entrées publiées précédentes. Pas de nouveau scan.
- Aucun test sur le disque W: réel, aucune affirmation de compilation mondiale.

Ce travail couvre seulement la lecture Q/P alpha7 et le raccordement aux
catalogues Kristal existants. La fédération du dictionnaire opérationnel V5.24.3,
des observations V5.7/V5.8 et des lexèmes L/S/F reste à exercer; les bases réelles
ne figurent pas dans les snapshots de code. Ne pas remplacer les lecteurs
historiques, les contrats ou les RuntimeSets. Ne pas faire dépendre les
applications de la structure SQLite alpha7: passer par diK, puis les contrats
lexicaux et grammaticaux existants. Aucun changement du compilateur, du
Framework ou de Spek dans cette livraison.

## Résolution collective — 30 novembre 2026

`dik dictionaries resolve-batch` réutilise le préindexage natif de `scan14`
(`_preindexed_layers`), une fois par lot après l'inspection diK existante.
Aucun index persistant supplémentaire. Une collection alpha7 ouverte est
réutilisée pour toutes les identités et locales du lot. Le résolveur unitaire
V6 utilise désormais la même implémentation. L'ancienne commande de résolution
sans V6 reste inchangée.

```powershell
$env:PYTHONPATH = 'C:\mycode\diK\diK\src'
py -3 -m dik dictionaries resolve-batch `
    --kristal 'C:\mycode\Kristal\locals\Kristal-Agriculture' `
    --locale fr en es it fi de `
    --output "$HOME\Documents\Agriculture-labels.json"
```

`--project` accepte le manifeste diK historique à la place de `--kristal`.
`--kristal` consomme le profil `.kristal/v11/authoring.json` déclaré par le Kit,
avec les quatre chemins explicitement enregistrés dans `canon/state.index.json`.
Aucune recherche de révision alternative. `--id` sélectionne les KQ/KP; sans
cette option, tous les KQ/KP du registre sont consultés. `--locale` accepte
les codes explicites; aucun plafond 6/14/80. `--v6-collection` est facultatif :
s'il est fourni, le manifeste alpha7 doit être publié et complet. S'il est
absent, on peut déjà lire les catalogues, mais pas prétendre mesurer une lacune
mondiale. Les résultats portent la source effective, les identités et la langue
réellement utilisée, `operational_v5_included=false`, et restent privés. Le
rapport indique notamment `RESOURCE_NOT_CONFIGURED` pour un miroir non fourni
et `NO_ACCEPTED_WIKIDATA_MAPPING` pour un concept non raccordé; ces états ne
signifient pas absence d'un libellé dans le diK opérationnel.

Qualification Linux : 43 tests pytest réussis (résolveur V6, diK, scan14,
CLI mondiale et transfert SemantiK); 3 nouveaux cas. Lecture réelle des
profils explicitement déclarés dans OPTIMIZATION_TOOLS.zip : Agriculture
205 KQ/KP, Aerospace 332, AI 296, chacun dans 14 langues (11 662 cellules
consultées, et non 11 662 traductions disponibles). Les profils déclarés
Aging et Accounting sont absents de cette copie. La CLI a aussi produit
un rapport Agriculture dans les six langues. Le corpus de test alpha7
est synthétique; aucun accès à W: ni au dictionnaire opérationnel V5.24.3.

**Suite fonctionnelle historique (résolue par le lot V5.24 ci-dessous) :** récupérer le lecteur/export V5 effectivement en
service (format et emplacement exacts), puis fédérer ses libellés avec cette
résolution, en préservant leurs statuts et provenances. Les transferts natifs
`world gf-handoff` et `world semantik-knowledge` traitent les observations L/S/F,
pas les Q/P. Les conserver; aucun lexème ou mapping GF n'est créé par ce lot.

## Fédération du dictionnaire opérationnel V5.24 — 30 novembre

Le producteur privé `DIK_V5243_INTEGRATION_LEXICALE_PS7` et le rapport de
`DIK_V5243_20261128_184905_28a68496` ont été retrouvés. Ils attestent 40 668
identités, 5 145 valeurs structurées, 792 024 cellules préférentielles et
35 519 identités avec affichage anglais (4 lacunes). V5.24.4 prépare 820
compléments Aerospace (24 cellules différées), installation non attestée.
Le dictionnaire opérationnel est sous `%LOCALAPPDATA%\Kristal\diK\v5243\DIK_V5243_20261128_184905_28a68496\dictionary.sqlite`, pas sur D:.

`dictionaries resolve` et `dictionaries resolve-batch` acceptent maintenant
`--v5-db CHEMIN/dictionary.sqlite`. `--v6-collection` reste indépendant et
facultatif. Le module `src/dik/operational_v5.py` ouvre une génération explicite
terminée, en lecture seule, sans recalculer son empreinte intégrale. Il utilise
les tables du véritable producteur V5.22/V5.24 : `identity`, `preferred`,
`structured_value_v5222`, `lexical` et `meta`. Les libellés de la génération
choisie sont lus directement; aucun ancien compilateur n'est importé ou relancé.
Le reçu existant est comparé aux métadonnées embarquées; ce n'est pas une nouvelle
certification de l'intégrité globale de la base.

Pour chaque langue, l'ordre candidat est catalogue Kristal exact, cellule
opérationnelle V5 non réservée à l'affichage, observation miroir V6, puis
cellule V5 réservée à l'affichage; ensuite seulement les variantes autorisées
et l'anglais. `no -> nb` est conservé, `nn` reste distinct. Le choix est une
règle de consommation privée, pas une admission canonique. La liaison V5 est
par `(namespace, sid, kind)`; une ancienne correspondance Wikidata devenue
incompatible avec celle acceptée par le projet est signalée (`MAPPING_MISMATCH`)
et les cellules de cette identité ne sont pas utilisées. Les identités locales
sans correspondance Wikidata restent exploitables. Aucun rapprochement par
orthographe ou slug. `operational_v5_identity_states` expose les raccordements.
Les provenances sont conservées; les valeurs structurées sont séparées du
périmètre lexical (`STRUCTURED_VALUE`). Les libellés explicitement ou historiquement
réservés à l'affichage portent `DISPLAY_ONLY_LABEL` et des compteurs distincts
`DISPLAY_ONLY_*`; ils ne deviennent pas des lexèmes GF. Les indices d'origine
hors chaîne de repli sont conservés séparément des libellés résolus.

```powershell
$env:PYTHONPATH = 'C:\mycode\diK\diK\src'
$V5 = Join-Path $env:LOCALAPPDATA 'Kristal\diK\v5243\DIK_V5243_20261128_184905_28a68496\dictionary.sqlite'
py -3 -m dik dictionaries resolve-batch `
    --kristal 'C:\mycode\Kristal\locals\Kristal-Aerospace' `
    --v5-db $V5 --locale en fr es it fi de nl sv da no nn et af pt `
    --output "$HOME\Documents\Aerospace-lexical-v5.json"
```

Qualification Linux : 47 tests ciblés (43 existants + 4 de fédération V5).
Le lot réel de 200 identités du rapport V5.24.3 correspond exactement à 200
identités du profil déclaré Aerospace (332 KQ/KP). La base de contrôle a été
créée avec la fixture du véritable producteur V5.24.4 à partir des libellés du
lot. L'application des 820 décisions fournies par ce producteur puis la
résolution native donnent 820/820 cellules retrouvées avec leur provenance;
aucune installation V5.24.4 ni compilation globale Windows n'a été effectuée.
La base Windows complète reste à interroger. Les observations V5.7/V5.8 et
les transferts L/S/F ont déjà des commandes natives et ne sont pas remplacés.
Le dictionnaire opérationnel n'est pas en lui-même un inventaire des fonctions GF.
