# diK — Fédération linguistique R3 (observations privées)

R3 est une extension additive du pivot R2, sans modification des lecteurs V5/V6 ni du résolveur opérationnel. Voir `ALIGNEMENT_CANONIQUE_R2.md`, `FEDERATION_LOCALE_R1.md`, `CONSULTATION_PIVOT.md`, `AGENTS.md` et `ai/START_HERE.md`. Les contrats propriétaires prévalent. Ce document constitue un jalon additionnel ; le point d'entrée partagé n'est pas écrasé pendant les travaux parallèles.

## État vérifié avant R3

Archive utilisateur `DIK_ALIGNEMENT_R2_20261202_004835_27206466_RAPPORT.zip` : les quatre fichiers du manifeste correspondent à leurs SHA-256. Le reçu original est reproduit dans `evidence/ALIGNEMENT_R2_20261202_REPORT.json`. Génération R2 : 13 887 preuves, 13 875 couples CILI–QID, 16 corrections d'identités, 12 doublons regroupés, 613 ILI à plusieurs QID, 117 synsets sans ILI. Aucun exactMatch ni publication approuvés. Les identités Q/P, KQ/KP et L/S/F restent distinctes.

## Installation et première exécution

Nécessite Python 3.11+, les modules R1/Pivot/R2 déjà installés, PyYAML pour la lecture du contexte OEWN, les dépôts CILI, OEWN, OMW Windows exporté et GF WordNet locaux. R2 doit avoir sa génération vérifiée sous `reports/federation-r2/20261202_002511_69bf81e3` (modifiable par `--generation`).

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\federation_linguistique_r3.py" --lexeme-from-term
```

Sans requête explicite : Q1373245, terme pomme, fr, file de revue complète et export ZIP. `--lexeme-from-term` ajoute au plus deux lexèmes L de l'index Harvester et déclenche une lecture ciblée, séquentielle du **dump Lexemes** seulement. Le fichier compressé est également haché. Pas de décompression du dump Q/P, pas de reconstruction d'index. Sans ce drapeau, seuls les index sont interrogés. Le dump Lexemes peut être lu jusqu'à sa fin si les L demandés ne sont pas retrouvés. La présence d'un ID dans un index ne garantit pas sa présence dans une autre révision du dump.

### Autres consultations

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\federation_linguistique_r3.py" --ili i89760 --lang fr --export
py -3 -B "C:\mycode\diK\diK\scripts\federation_linguistique_r3.py" --term pomme --lang fr --lexeme-from-term --export
py -3 -B "C:\mycode\diK\diK\scripts\federation_linguistique_r3.py" --qid Q1373245 --lang fr --online-entities --export
```

`--lexeme` accepte 1–10 identifiants L/L-S/L-F exacts et lit leurs fiches parentes (exemples d'identifiants à prendre dans les résultats réels Harvester). `--review-all` génère la file de revue complète sur une requête explicite. Les options `--online`, `--online-entities`, `--online-search`, `--full`, `--excerpt` sont déléguées au pivot existant ; réseau désactivé par défaut. Les chemins absolus peuvent être fournis via `--config` JSON suivant les clés R1. Les anciens QID sont refusés avec proposition de référence canonique, jamais remplacés silencieusement.

## Contrats de lecture

- CILI : tables PWN30 et PWN31 du commit local, SHA-256 et version séparés. Pour les 117 synsets sans ILI, aucune correspondance n'est déduite de la seule similitude des offsets OEWN. Un chevauchement observé `12649340-n` / `i103245` reste une hypothèse de numéro, pas une preuve d'identité. Revue par contexte des sources OEWN épinglées, SHA-256 d'origine vérifiés. Les 613 groupes multiples sont conservés, avec libellés, descriptions et relations P31/P279 agrégées de l'index compact. Aucune sélection automatique, aucun ILI inventé. Les 117 restent ouverts jusqu'à preuve explicite suffisante.
- OMW : export Windows et manifeste existant, catalogue `index.toml`, packages de langue exacte dépendant de `omw-en 2.0` (PWN30), lignes originales et empreintes des fichiers, licences et citations déclarées. Les fichiers absents, autres dépendances et langues sans package restent distincts des résultats positifs. Pas de réindexation complète.
- GF WordNet : annotations explicites PWN31 dans `WordNet.gf` selon son README. Déclarations `fun` et première ligne `lin` de la syntaxe concrète pour les codes pris en charge, avec localisation, SHA-256 et marqueur `unchecked`. Une ligne n'est pas une linéarisation compilée. Aucune exécution GF ni génération de paradigmes. Les syntaxes non mappées, variantes norvégiennes et ressources GF/RGL supplémentaires ne sont pas assimilées à une traduction. Les licences restent à qualifier.
- UniMorph/Kaikki/Wikidata : lecture indexée sur (language_code, lemma_key) dans le Harvester, statut et chemin de la source, ligne, caractéristiques, formes et identifiants L lorsque présents. L'index Harvester ne contient pas les objets S/F complets. On ne traite pas le nombre de sens comme une liste de sens. Requête par lemme normalisé uniquement (pas recherche exhaustive par surface). Aucun parcours intégral de la base de 14 Go ; plan sans index refusé.
- L/S/F : lecture ciblée des objets natifs, réutilisation du projecteur diK existant, conservation de toutes les déclarations originales dans `native_record` (dont les claims de sens). Aucune fusion L/S/F–Q/P ni approbation grammaticale. Lecture par passes bornées sur les enregistrements sélectionnés, pas un accès aléatoire au dump. Le SHA-256 local ne vaut pas preuve d'origine indépendante.

## Rapport et sécurité

Chaque exécution crée un nouveau dossier `reports/federation-r3/<run>` et, sur demande, `Downloads/DIK_FEDERATION_R3_*_RAPPORT.zip`. `report.json`, `review-candidates.json` si revue complète, réponses brutes du pivot si acquisition, et manifeste SHA-256. La réussite du programme ne signifie pas la réussite de chaque adaptateur : lire `source_statuses`, les statuts imbriqués, erreurs et troncatures. Les résultats sont des observations privées. Les exports peuvent contenir des textes et chemins locaux : examiner avant partage. Aucune publication ni migration des Kristals, pas de modification des bases originales, aucune écriture dans les lecteurs de production. R3 n'est pas un registre approuvé ni une interface graphique.

## Validation de développement

Tests ciblés sous Linux (65 réussis avant emballage), dont fixtures de L/S/F et Harvester, et régression R1/R2/pivot. Tests complémentaires sur les vrais snapshots CILI/OMW/GF : i89760 / PWN30 10057714-n / PWN31 10077522-n ; trois observations WOLF en français, deux fonctions GF abstraites. Une linéarisation française « ingénieur » est marquée `unchecked`. Ce constat ne valide ni traduction ni équivalence. L'exécution réelle Windows et les données locales complètes restent à vérifier.


## État constaté — 2 décembre 2026

Rapport réel reçu : sept sections OBSERVED, 1 244 Q contextualisés, 730 fiches OEWN. UniMorph accessible via Harvester mais aucune ligne pour pomme. Le lexème natif L15282 et P5137 vers Q89 sont observés. 117 ILI toujours non résolus; pas d’exécution GF. Voir [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md) et [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md).
