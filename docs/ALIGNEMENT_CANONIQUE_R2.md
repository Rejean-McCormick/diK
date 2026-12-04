# diK — Alignement canonique R2

À reprendre après [Fédération R1](FEDERATION_LOCALE_R1.md) et [Consultation Pivot](CONSULTATION_PIVOT.md). [Décision de chantier](decisions/ADR-DIK-ALIGNEMENT-CANONIQUE-R2.md).

## Bilan attesté et calculé

Le rapport pivot du 2 décembre 00:25 UTC (1er décembre heure locale) contient 16 redirections observées, les destinations présentes dans les deux index et le SHA-256 de la réponse API brute. L'accès au dump original était indisponible. Le rapport R1 et le rapport Cygnet épinglés contiennent 13 887 observations candidates (12 620 + 1 267). Leur regroupement sur QID terminal donne 13 875 couples uniques (12 groupes de deux preuves, 16 observations corrigées). 117 lignes sans ILI valide restent non raccordées. Aucun synset ni licence approuvé. Le calcul a été exécuté sur les rapports réels ; la relecture physique des destinations et la vérification du JSON API original sont effectuées par le programme local.

## Construction locale (sans réseau)

`py -3 -B "C:\mycode\diK\diK\scripts\alignement_canonique_r2.py"`

Lit les rapports existants épinglés (SHA-256), vérifie la réponse API originale dans `reports/consultation-pivot/20261202_002511_69bf81e3/api-redirects.json`, appelle le normalisateur existant et vérifie toutes les destinations dans le registre V6 et l'index compact en lecture seule. Le fichier API brut est indispensable ; `--raw-api CHEMIN` permet de préciser son emplacement exact. Aucune nouvelle acquisition implicite. Si une preuve manque, un hash diffère ou un index ne concorde pas, la génération n'est pas publiée. Ne pas fabriquer la réponse brute à partir du rapport.

Résultat : `reports/federation-r2/20261202_002511_69bf81e3/` avec `manifest.json`, `generation.json`, `report.json`, `api-redirects.json`, `redirect-events.jsonl`. Chaque groupe garde les observations originales complètes et les corrections individuelles. Le reçu fournit aussi un plan de propagation **non exécuté**. Export ZIP dans Downloads ; répétition idempotente avec revalidation. Pas de réécriture des index ou des lecteurs de production. Le manifeste garantit la cohérence des fichiers, pas une signature Wikimedia.

## Consultation directe

`py -3 -B "C:\mycode\diK\diK\scripts\alignement_canonique_r2.py" --qid Q1373245 --lang fr --export`

`py -3 -B "C:\mycode\diK\diK\scripts\alignement_canonique_r2.py" --ili i89760 --lang fr --export`

Ce nouveau point d'entrée utilise le même module pivot et le même moteur R1, mais la génération R2 vérifiée. Il accepte les options `--term`, `--excerpt`, `--full`, `--online`, `--online-entities`, `--online-search` selon le type de requête. Pour un ancien QID, indique explicitement la correction et sort sans faire de redirection implicite. Les commandes R1 existantes restent inchangées pour éviter des conflits avec le chantier production. Les observations Cygnet et tous les liens restent candidats, même si la destination QID est canonique.

## Étapes suivantes

- Qualifier les équivalences, notamment les correspondances multiples, synonymes ambigus et taxons ; récupérer les ILI seulement via des mappings explicites versionnés.
- Proposer la propagation aux consommateurs après examen de leurs crosswalks et autorisations ; aucun fichier aval n'est modifié par R2.
- Raccorder L/S/F, OMW, GF, UniMorph sans reconstruire les sources ; interface graphique ultérieure. Référencer ce document depuis START_HERE lors de la prochaine consolidation commune (non modifié par cet overlay additif).


## État constaté — 2 décembre 2026

Génération R2 effectivement construite et reçue (`DIK_ALIGNEMENT_R2_20261202_004835_27206466_RAPPORT.zip`); quatre empreintes du manifeste concordantes, 13 875 destinations vérifiées, zéro divergence. Les 13 887 preuves demeurent conservées. Aucune admission sémantique ni migration aval. Voir [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md) et [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md).
