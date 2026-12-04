# diK V6 — Capitalisation linguistique R4 (candidat)

## État et contrat

Ce lot ajoute un **index dérivé consultable**, pas un nouveau registre canonique.
R1, R2, R3, le registre KQ/KP V5.9 et les résolveurs de production sont inchangés.
Le SHA-1 du socle Q/P reste `c5bfd59f16c6cdf906ead1190d99729108e961be`.
L'alignement R2 exact est épinglé par son SHA-256, ainsi que le contenu JSON
normalisé du rapport R3 du 2 décembre UTC. Aucune admission, migration de
Kristal, correction GF, traduction, publication ou modification des sources.

## Exécution sur Windows

Depuis PS7 :

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\capitaliser_dik_r4.py"
```

La commande réutilise les chemins R1, la génération R2 vérifiée et le rapport
R3 existants. Elle lit le dump **Lexemes** complet, pas le dump Q/P. Source
attendue : `D:\EncyKlopedia\10_sources\lexical\wikidata\lexemes\dumps\current\latest-lexemes.json.bz2` ; taille observée 475051424 octets, SHA-256 local
`0048475cefca73d0bdc3bb030cba5ddc0ddb4ca6075b53bb06da3985ac3c3f2f`.
Ce hash identifie les octets de la source R3 ; il n'est pas une signature amont.
Le cache Cygnet et les archives sont revérifiés via `cygnet_bridge.prepare`.
R2 : `reports/federation-r2/20261202_002511_69bf81e3`.
R3 : `reports/federation-r3/20261202_011917_ac97a685/report.json`.
`--config`, `--generation`, `--review-report`, `--output-root` permettent de
localiser les mêmes sources autrement. `--lexeme-sha256` permet une nouvelle
version du dump explicitement désignée ; R2/R3 restent épinglés.

La sortie par défaut est `%LOCALAPPDATA%\Kristal\diK\federation-r4\r4-<hashL>-<hashR2>`.
Au minimum 8 Gio libres sont exigés avant construction (seuil prudent, non une
estimation du volume final). Les transactions sont locales, par lots ; le
répertoire temporaire n'est jamais servi comme génération. L'arrêt entraîne
une reconstruction du seul index R4 au prochain essai, sans modification du
patrimoine. Un arrêt forcé peut laisser `.r4-building-*` à inspecter puis
supprimer manuellement lorsque le processus est arrêté. La génération finale
n'est publiée qu'après fin d'array, contrôle SQLite et SHA-256. Pas de reprise
arbitraire dans BZIP2. La réexécution vérifie le SHA de l'index existant.
L'export compact `DIK_CAPITALISATION_R4_*_RAPPORT.zip` ne contient pas la base.

## Modèle

- `lexeme` : enregistrement JSON natif (compressé par enregistrement), SHA,
  ordinal, langue et catégorie Q ; accès direct par L.
- `child`, `lexical_text` : F/S, traits Q, lemmes, représentations et gloses,
  recherche exacte normalisée par langue. Une projection incompatible conserve
  l'enregistrement natif en `RAW_ONLY_REVIEW` et son erreur. Elle n'est pas
  comptée comme projection réussie et ses P5137 ne sont pas extraites.
- `sense_link` : déclaration P5137 native au niveau S, rang et état. La cible
  Q doit exister dans V6. Les 16 corrections R2 documentées sont réutilisées,
  jamais supposées par similitude. Les rangs deprecated, non-valeurs et cibles
  absentes restent hors des candidats raccordés. Les qualifiers et références
  sont conservés. Une forme appartient au lexème, pas à tous ses sens par preuve
  indépendante. Une correspondance n'est pas une traduction homologuée.
- `cili_link` : projection des 13875 couples R2 et 13887 preuves, inchangés.
  Les 613 groupes et 117 cas sans ILI sont en `review_queue` ; les 1244 contextes
  Q et 730 fiches OEWN de R3 en `review_qid` / `review_synset`. Le signal
  `taxon_context` indique P31=Q16521 observé (994 Q), pas une identité de taxon.
- `cygnet_form` : toutes les formes non vides rattachées aux ILI R2, toutes
  langues disponibles ; rowids natifs, POS et rang. Les sources et licences
  individuelles restent dans le cache de provenance vérifié, consultable via
  le pivot. Aucune licence ni provenance indépendante de forme déduite.
- `candidate_gap` : couples Q/code possédant une offre candidate L/S/F ou
  Cygnet ; comparaison avec le **libellé direct** V6. Pas de repli implicite.
  Ce n'est pas la mesure des véritables lacunes : il reste à examiner V5,
  EncyK, OMW, les droits et les équivalences avant toute demande à ChatGPT.

## Consultation, API et interface

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\capitaliser_dik_r4.py" --qid Q89 --lang fr --context --export
py -3 -B "C:\mycode\diK\diK\scripts\capitaliser_dik_r4.py" --lexeme L15282-S1 --native
py -3 -B "C:\mycode\diK\diK\scripts\capitaliser_dik_r4.py" --term pommes --lang fr
py -3 -B "C:\mycode\diK\diK\scripts\capitaliser_dik_r4.py" --ili i89760 --lang fr --context
py -3 -B "C:\mycode\diK\diK\scripts\capitaliser_dik_r4.py" --qid Q89 --context --online-entities --export
py -3 -B "C:\mycode\diK\diK\scripts\capitaliser_dik_r4.py" --verify --export
pyw -3 "C:\mycode\diK\diK\scripts\consulter_dik_r4.pyw"
```

`--context` réutilise le pivot existant, les adaptateurs R3 OMW/GF et la
consultation Harvester pour une requête par mot. Le réseau est interdit par
défaut ; `--online`, `--online-entities`, `--online-search` sont explicites et
les preuves API restent dans le dossier de contexte et l'export. Pas de scan
Lexemes pour une consultation R4, pas d'exécution GF. Les résultats sont bornés
et la recherche par mot n'établit aucune équivalence. Pour la lecture, la
vérification rapide contrôle le manifeste et la taille ; `--verify` recalcule
le hash complet. La fenêtre Tk est une première vue autonome **lecture seule**
de l'index, sans réseau et sans modification de l'atelier Web existant. Elle
nécessite Tkinter ; non testée sous Windows.

## Suite / limites

La qualification sémantique et des licences, le rapprochement taxonomique
spécialisé (P225/P171, rang et références originales), la récupération des ILI
par preuve explicite, l'admission d'enrichissements, la correction GF vérifiée
et la résolution des lacunes après consultation de toutes les sources restent
à réaliser. UniMorph et OMW/GF restent fédérés à la demande via R3, pas
réimportés dans un second dictionnaire. R4 ne remplace ni la sauvegarde du socle
ni l'audit physique intégral. La source entière L/S/F et les bases V6 Windows ne
sont pas présentes dans l'environnement de développement ; les tests ciblés et
les véritables extraits R2/R3/Cygnet ne constituent pas une validation massive.


## État constaté — 2 décembre 2026

Construction Windows terminée sans erreur affichée le 2 décembre (archive DIK_CAPITALISATION_R4_20261202_143813_82ce65d2_RAPPORT.zip). Seuils ≥1 670 000 lexèmes, ≥250 000 formes candidates Cygnet, ≥450 000 couples Q/langue; totaux non reçus. R5 a ensuite construit sa projection. Ne pas reconstruire R4. Voir [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md) et [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md).
