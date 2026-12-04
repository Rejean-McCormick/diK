# Qualification locale des lecteurs diK V6 et V5.24

2026-12-01 — Candidat de qualification, pas une certification physique ni une admission canonique.

## Pourquoi

Le rapport de compilation atteste une collection Q/P alpha7 scellée (83 SQLite, 82 codes dont 80 langues et nb/mul). Les lecteurs `src/dik/wikidata_v6.py` et `src/dik/operational_v5.py` existent déjà; ne pas les remplacer. Avant de construire une interface ou un connecteur supplémentaire, vérifier les lectures effectives et leurs frontières sur le poste Windows. Le rapport de protection R2 (backup et audit) reste distinct, à recevoir. Lancer cette qualification sur des sources fermées et stables, pas pendant une modification de la collection. Si protection en cours, attendre sa fin pour éviter la concurrence d'E/S.

## Exécution

Python >= 3.11 et dépendance jsonschema>=4.21,<5 déjà requise par diK. Pas d'installation de dépendances implicite. Le script utilise le src du dépôt, pas un paquet diK externe. Aucun réseau.

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_lecteurs_v6.py"
```

Chemins par défaut tirés du bilan et du guide natif : collection W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be; génération explicite `%LOCALAPPDATA%\Kristal\diK\v5243\DIK_V5243_20261128_184905_28a68496\dictionary.sqlite`. Trois profils Kristal sous `C:\mycode\Kristal\locals\Kristal-{Agriculture,Aerospace,AI}`. Les chemins sont proposés d'après la documentation, non vérifiés sur Windows; un chemin absent est signalé. Ne jamais choisir automatiquement une autre génération V5. Options `--collection`, `--v5-db`, `--project` (répétable, répertoire authoring ou manifeste diK), `--output-dir`. Exemple :

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_lecteurs_v6.py" --project "C:\mycode\Kristal\locals\Kristal-Aerospace"
```

## Contrôles réellement réalisés par le script

- Manifeste V6 : génération, compte d'identités et comparaison des entrées (taille, nombre de lignes, SHA-256 déclarée) au fichier de preuve installé. Les empreintes des grandes bases ne sont pas recalculées. L'absence du fichier de preuve est visible par `reference_manifest_match=null` (pas de comparaison).
- Ouverture native du registre et de chaque dictionnaire compilé; vérification native du chemin, taille et métadonnées. Jusqu'à 12 clés de chaque dictionnaire réparties entre ses extrêmes, par accès à la clé primaire. Vérification de l'identité, décodage et lecture native de la ligne; contrôle des statuts. C'est un sondage déterministe, non statistiquement représentatif. Pas de scan du dump, pas de comptage complet des SQLite. 12 identités publiques Q/P × 14 codes, sondages de mul avec/sans autorisation, codes absents et réservés non compilés; contrôler les règles de repli sans exiger qu'un exemple ait un libellé dans chaque langue.
- V5.24 : protocole de génération terminée natif, sondage des premières identités de chaque namespace (jusqu'à huit) et lecture de leurs cellules via `OperationalDictionary.project`. Ne pas présenter le reçu comme une preuve d'intégrité physique nouvelle.
- Pour chaque projet déclaré : résolution intégrale des KQ/KP enregistrés sur 14 langues, catalogue seul, catalogue+V6, catalogue+V6+V5.24. Compteurs par source, statut, locale, correspondances V5, transitions entre les parcours, libellés changés, temps de préparation et de résolution. Les valeurs structurées, libellés réservés à l'affichage, replis et incompatibilités sont distingués. Pas de création de GF, de mapping, de décision de revue ni de publication. Les profils canoniques et manifestes historiques sont lus avec le chargeur diK existant.
- Latences V6 : médiane, p95 empirique et maximum de requêtes sur le poste, après ouverture des bases; le cache OS et les lectures précédentes peuvent accélérer les résultats. Ce ne sont pas des benchmarks à cache froid. Les temps d'ouverture sont mesurés séparément.

## Résultat

`Downloads\DIK_QUALIFICATION_LECTEURS_*_RAPPORT.zip`, un JSON compact. `OK` signifie que les contrôles demandés ont abouti; `PARTIAL` indique une erreur, un projet absent, ou un parcours non exécuté. Une observation absente ou une incompatibilité de mapping ne vaut pas automatiquement erreur de lecture : ce sont des résultats à examiner. Les libellés des Kristals privés ne sont pas inclus, seulement des agrégats et empreintes; les sondages Q/P publics contiennent des observations Wikidata. Les chemins locaux et namespaces sont présents; rapport privé, à contrôler avant transmission. Le script retourne 2 en cas de résultat partiel. Les anomalies ne déclenchent pas de réparation.

## Suite

Analyser le ZIP, mettre à jour les preuves et la roadmap sur la base des résultats réels. Puis décider des adaptations minimales des lecteurs et de l'interface, avant la fédération Cygnet. Ne pas recompiler Wikidata. Le script n'effectue pas la sauvegarde ni l'audit intégral R2; conserver leurs rapports séparément.


## État constaté — 2 décembre 2026

Rapport Windows du 1er décembre reçu : V6 OK (82 codes, 984 sondages), V5 OK (77 namespaces sondés), global PARTIAL : Agriculture et AI bloqués au troisième parcours, Aerospace OK. Voir le bilan du 2 décembre; correctifs Lexical14 ultérieurs séparés. Ne pas confondre avec un audit physique. Voir [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md) et [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md).
