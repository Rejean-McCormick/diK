# diK V6 — Qualification linguistique R5

## Contrat et état

Extension dérivée de R4, sans nouveau registre d'identités. Les règles de
`AGENTS.md`, `spec/diK-1.0/AGENTS.md`, `SPEC_LOCK.md` et les contrats propriétaires
prévalent. Pas de changement des lecteurs V5/V6, du pivot R1–R4, des données
Wikidata/Cygnet, des Kristals ni des registres KQ/KP. Aucun accès réseau,
reconstruction du dump, exactMatch, admission ou publication automatique.
Le résultat est un index de **qualification structurelle des observations**,
pas une qualification sémantique ou éditoriale signée.

L'exécution Windows R4 du 2 décembre 2026 a atteint 1 670 000 lexèmes,
250 000 formes candidates Cygnet et 450 000 couples Q/langue (seuils de
progression, pas totaux). Le rapport complet R4 sera lu depuis la génération
locale : `r4-0048475cefca73d0-90f7a3653fdbc78f`. R5 l'inclut dans son rapport.

## Construction et consultation

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py"
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py" --qid Q89 Q1373245 --lang fr --export
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py" --review-batch --lang fi --limit 100
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py" --identity-reviews
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py" --ili i89760
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py" --verify --export
```

R5 vérifie le reçu et le SHA-256 complet de R4 avant construction. Les sources
SQLite sont attachées en lecture seule. La projection est construite dans un
répertoire temporaire, soumise à `quick_check`, scellée par manifeste et
renommée à la fin. En cas d'échec aucune génération partielle n'est servie.
Le rapport compact `DIK_QUALIFICATION_R5_*_RAPPORT.zip` contient les reçus et les
compteurs. La base dérivée est locale dans `%LOCALAPPDATA%\Kristal\diK\federation-r5\r5-<hash index R4>`.
`--r4-index` et `--output-root` permettent d'autres chemins. Si l'index R4 est
copié ou modifié (y compris mtime), la consultation R5 refuse la génération :
vérifier et construire dans un autre répertoire de sortie. Pas de reconstruction
R4, ni modification de la génération existante. Les consultations rapides
vérifient les reçus, tailles et l'empreinte temporelle R4 ; `--verify` relit
les deux SHA-256 complets. Ne pas confondre empreinte locale et signature amont.

## Exploitation

- `NATIVE_SENSE_ATTESTATION` : déclaration P5137 active, structurée, non
  qualifiée (sans qualifiers), cible canonique vérifiée par R4, un seul Q actif
  par S et aucun autre lien actif non résolu pour ce S. Les rangs normal et
  preferred sont conservés ; tout conflit actif est envoyé en revue, même
  si un rang est préféré. Les lemmes restent ceux du parent L, pas des synonymes
  certifiés du Q. Les autres sens de L ne sont pas fusionnés. Les références et
  identifiants originaux sont consultables par jointure sur R4. Une absence
  de résultats n'est pas une preuve d'absence dans les sources.
- `native_review` conserve les états déprécié, non résolu, multiple, scoped ;
  `cili_review` conserve toutes les correspondances externes, sans approbation,
  avec signal taxonomique seulement lorsque R3 le contient. Le statut multiple
  prime sur le blocage source, lequel demeure dans la preuve R4.
- `supply` compare la présence directe V6 à l'offre candidate R4, en distinguant
  l'offre native structurellement qualifiée. Les comptes de lemmes distincts
  sont par L et langue, pas par nombre de déclarations. Une langue non compilée
  n'est pas une lacune. `--review-batch --priority` accepte
  `NATIVE_ATTESTATION_AVAILABLE`, `EXTERNAL_REVIEW_AVAILABLE`,
  `NATIVE_REVIEW_AVAILABLE`, `DIRECT_V6_NOT_COMPARABLE`, et `--offset` permet
  de paginer. Les profils 14 et tous les codes observés sont dans le rapport.
- `--identity-reviews` produit les dossiers collectifs avec preuves R2 et
  contextes R3 (613 groupes multiples, 117 cas sans ILI selon les sources
  vérifiées). `--ili` permet le dossier d'un seul ILI. Le contexte taxonomique
  ne justifie aucune fusion. Les 117 identités restent sans ILI attribué.
- `qualification_r5.query(dest, source, qid, lang, limit)` fournit un contrat
  Python en lecture seule aux futurs consommateurs. Aucun branchement automatique
  sur le résolveur de production, aucun remplacement des libellés V6 et aucun
  repli implicite. Le pivot R4 reste la consultation des autres ressources et
  des fiches natives L/S/F, et fournit les acquisitions explicites API.

La licence et la portée sémantique des observations restent à examiner. R5
ne mesure PAS les véritables lacunes toutes sources confondues : V5, V5.7/V5.8,
Harvester, OMW, GF, UniMorph et les replis doivent encore être comparés avant
une sollicitation de ChatGPT. Aucune correction de GF ou migration d'identités.

## Validation de livraison

71 tests ciblés exécutés sous Linux (12 R5, 59 existants). Sur une projection
partielle construite avec les rapports réels R2/R3 : 13 875 couples, 13 887
preuves, 613 dossiers multiples/1 244 couples, 117 dossiers sans ILI. Les
compteurs des déclarations P5137 et des offres lexicales de l'index intégral R4
restent à confirmer sur Windows. Tests synthétiques pour l'index natif, les
qualifications, la lecture seule et les cas négatifs. Le rapport R5 conserve
la distinction entre preuve source et décision sémantique. Lire ce document
avec `docs/ai/START_HERE.md`, `docs/CAPITALISATION_LINGUISTIQUE_R4.md` et
`docs/FEDERATION_LINGUISTIQUE_R3.md`. START_HERE non remplacé pour éviter un
conflit avec le chantier de production en parallèle.


## État constaté — 2 décembre 2026

Installation (4 fichiers) et construction Windows terminées selon console. Index `%LOCALAPPDATA%/Kristal/diK/federation-r5/r5-d1334fa30486429299d5375b`, rapport `DIK_QUALIFICATION_R5_20261202_165546_7ba99586_RAPPORT.zip` non encore transmis. Les statistiques exactes et l’intégrité finale ne sont pas contrôlées indépendamment. Consulter par QID ou lots; R6 reste à développer. Voir [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md) et [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md).
