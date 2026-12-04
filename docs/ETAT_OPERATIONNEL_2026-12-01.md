# diK V6 — État opérationnel du 1 décembre 2026

> Bilan historique alpha7 du 1er décembre. Pour l’état courant R1–R5, voir [2 décembre](ETAT_OPERATIONNEL_2026-12-02.md). Les chiffres et preuves ci-dessous sont conservés.


Ce bilan supplante les anciens plans d'extraction alpha5/6/7. Source : rapport `DIK_V600_ALPHA7_20261201_075315_704066_RAPPORT.zip`, `report.json`, statut `selection_complete`, `error: null`, `active: null`, aucun code demandé absent. Ne pas recommencer l'extraction pour compléter la même version de Wikidata.

## Résultat constaté dans le rapport

- Dump du 22 septembre 2026, SHA1 `c5bfd59f16c6cdf906ead1190d99729108e961be`, 103 222 517 992 octets.
- 121 780 373 entités : 121 766 444 Q et 13 929 P, 6 090 lots, extraction complète.
- 637 codes linguistiques en réserve, plus le flux `@registry`. 3 810 423 655 lignes entité/langue (une ligne peut porter un label, plusieurs alias et une description ; ce ne sont pas des mots uniques). 29 744 695 246 octets pour les 638 flux, catalogue non compris.
- Profil 80 terminé : 82 codes (`mul` et `nb` hors quota) et registre, 83 fichiers, 2 420 632 153 lignes entité/langue compilées. 163 841 671 168 octets avec registre. 555 codes supplémentaires disponibles en réserve.
- Extraction mesurée : 75 615,95 s (~21 h), dont staging 5 157,18 s, publication 6 419,36 s. Le rapport ne donne pas la durée isolée de l'assemblage. Comptes des fichiers concordants avec les flux.
- Chemin W: `W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be`. Atelier `%LOCALAPPDATA%\Kristal\diK\v600-alpha7`. Moteur hors dépôt Git : `C:\mycode\diK\Compilateur_Wikidata_V6` ; à déclarer dans C0 pour les exports DocServer, sans inventer une liste parallèle.

## Contrat de lecture réel

`identities.sqlite3`: table `identities(id INTEGER PRIMARY KEY,revision INTEGER,datatype TEXT)`. Les Q sont positifs, les P négatifs. `languages/<code>.sqlite3`: table `lexical(id INTEGER PRIMARY KEY,payload BLOB NOT NULL)`. Le payload est `J` + JSON ou `Z` + JSON compressé zlib, tableau `[label, aliases, description]`; utiliser `langclone.decode_payload`. Métadonnées `meta`. `manifest.json` donne chemins, tailles, SHA-256, lignes et source. `reserve-manifest.json` épingle `reserve-catalog.sqlite3`; les flux binaires concatènent les trames compressées, référencées par `(k,batch,offset,bytes,sha256,rows)`. Préserver la langue source et les namespaces. Le lecteur `compile_dik.lookup` illustre le repli langue demandée, `nb` pour `no`, `mul`, puis anglais italique. Pas de requalification canonique ni fusion automatique.

## Protection et suite

L'outil `proteger_alpha7.py` est livré en complément du moteur pour sauvegarder la réserve et les catalogues sur D: et auditer physiquement W:. Les résultats de cette protection restent **à confirmer sur Windows**. Ne pas confondre les validations du rapport avec un audit indépendant des octets. Les bases SQLite dérivées ne sont pas incluses par défaut dans la sauvegarde. Procédure de restauration sur nouveau volume encore à développer et tester. D: a subi des déconnexions auparavant ; une seconde copie indépendante ou hors site reste souhaitable.

Puis : interface commune de consultation en lecture seule, qualification et fédération V5.7/EncyKlopedia, Cygnet/CILI/OMW et alignements English WordNet, L/S/F, GF et UniMorph. Conserver les provenances/licences ; aucune activation automatique des correspondances ni IA locale. Cygnet acquis (50 codes, 189 568 synsets, 117 659 CILI), audit précédent signale 161 737 références de provenance orphelines ; à traiter par le connecteur, pas à supprimer. Les 80 langues constituent le profil actif, non un plafond structurel. Optimiser les bases dérivées après mesure, sans reconstruire le dump.


## Mise à jour de reprise — snapshot du 1 décembre 14 h 03

Installation R2 confirmée par `DIK_ALPHA7_PROTECTION_INSTALL_20261201_102945_775474_RAPPORT.zip` (8 fichiers, aucun échec). Pas de rapport de protection physique reçu. Le dépôt contient `src/dik/wikidata_v6.py`, `src/dik/operational_v5.py` et leurs tests; ne pas reconstruire ces lecteurs. Le numéro de distribution Python dans `pyproject.toml` est `1.0.0a16`, distinct de la génération de données `6.0-alpha7`. Voir [lecture](LECTURE_ALPHA7_DIK.md).

Codes effectivement compilés (82, dont nb et mul hors quota) : `fr, en, es, it, fi, de, mul, nl, sv, da, no, nn, et, af, pt, nb, uk, bn, ar, sq, ru, zh, pl, ca, cs, ja, ro, vi, gl, bg, tr, eo, ko, hy, sr, sk, ga, he, id, hu, el, sl, th, ka, eu, fa, tl, lt, la, ml, ur, cy, hr, hi, mk, lv, ms, ta, bs, sw, gu, yo, mr, ne, mn, az, ig, te, my, is, uz, zu, kk, kn, pa, ha, xh, sa, am, km, so, grc`.

[Reçu détaillé dérivé du rapport](evidence/alpha7-20261201-summary.json) : tailles, lignes, hashes, liste complète des flux. [Patrimoine actualisé](inventory/PATRIMOINE_LOCAL_DIK_2026-12-01.md), [roadmap](ROADMAP_V6.md), [point d’entrée](ai/START_HERE.md).
