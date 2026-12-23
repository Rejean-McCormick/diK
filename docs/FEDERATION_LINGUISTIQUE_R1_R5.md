<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Les bases R4–R7, V5.24.4 et V6 Alpha7 sont physiquement retrouvées; ne pas les recompiler. Le rapport R6/R7 apporte les compteurs réels; seule la couverture inverse V6 exhaustive reste à compléter sous conditions. Lire [l’actualisation et les instructions de reprise](ai/RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases. Consulter [l’intégration et l’état réel](SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Réutiliser les générations V6/R4–R7 existantes et leurs interfaces de lecture, sans compiler ni transformer automatiquement un Q/P en identité canonique.
<!-- koa-sentient-linguistic-20261221:end -->

# diK — Fédération linguistique R1 à R5

**Synthèse opérationnelle — 2 décembre 2026.** Les guides détaillés et les preuves existantes restent les références de chaque contrat. Cette page ne crée aucune permission d'admission, d'activation ou de publication.

## Architecture réellement livrée

```mermaid
flowchart TD
  A[Socle Q/P alpha7 et réserve] --> R1[Consultation locale R1]
  B[EncyK V5.7/V5.8 et Wikidata compact] --> R1
  C[Cygnet CILI OEWN] --> R1
  R1 --> P[Pivot local et API explicite]
  P --> R2[Alignement canonique candidat R2]
  R2 --> R3[Fédération linguistique R3]
  D[OMW GF Harvester UniMorph] --> R3
  E[Dump Lexemes L/S/F] --> R3
  R2 --> R4[Index persistant R4]
  R3 --> R4
  E --> R4
  C --> R4
  R4 --> R5[Qualification structurelle R5]
  R5 -. intégration future .-> X[Consolidation multisource R6]
```

R4 capitalise les L/S/F, P5137, formes Cygnet et contextes R2/R3; OMW, GF, UniMorph et V5.7/V5.8 restent consultés via les adaptateurs existants, pas intégralement recopiés. R5 est une projection liée à l'empreinte R4. Le résolveur opérationnel des Kristals demeure séparé : aucune dépendance implicite aux index candidats. Les Q/P externes, L/S/F, ILI, synsets versionnés et KQ/KP namespacés sont des espaces distincts.

| Jalon | Guide | Module / script |
|---|---|---|
| R1 | [Fédération locale](FEDERATION_LOCALE_R1.md) | `local_federation_r1.py` / `federation_locale_r1.py` |
| Pivot | [Consultation](CONSULTATION_PIVOT.md) | `consultation_pivot.py` / `consultation_pivot.py` |
| R2 | [Alignement](ALIGNEMENT_CANONIQUE_R2.md) | `canonical_alignment_r2.py` / `alignement_canonique_r2.py` |
| R3 | [Fédération linguistique](FEDERATION_LINGUISTIQUE_R3.md) | `linguistic_federation_r3.py` / `federation_linguistique_r3.py` |
| R4 | [Capitalisation](CAPITALISATION_LINGUISTIQUE_R4.md) | `capitalisation_r4.py` / `capitaliser_dik_r4.py` |
| R5 | [Qualification](QUALIFICATION_LINGUISTIQUE_R5.md) | `qualification_r5.py` / `qualifier_dik_r5.py` |

Modules sous `src/dik/`, commandes sous `scripts/`. Voir [ADR R2](decisions/ADR-DIK-ALIGNEMENT-CANONIQUE-R2.md). R2 utilise directement les QID terminaux; les anciens QID sont des preuves historiques, pas des redirections implicites dans la lecture R2.

## Générations existantes et preuves

Racine dépôt : `C:\mycode\diK\diK`. Les générations ne sont pas dans Git; elles restent scellées sur le poste.

| Génération | Emplacement |
|---|---|
| R2 | `reports/federation-r2/20261202_002511_69bf81e3` (relatif au dépôt) |
| R3 | `reports/federation-r3/20261202_011917_ac97a685/report.json` |
| R4 | `%LOCALAPPDATA%\Kristal\diK\federation-r4\r4-0048475cefca73d0-90f7a3653fdbc78f` |
| R5 | `%LOCALAPPDATA%\Kristal\diK\federation-r5\r5-d1334fa30486429299d5375b` |

R4 : `linguistic.sqlite`; R5 : `qualification.sqlite`. Chaque génération porte son `report.json` et manifeste. Le suffixe du dossier R5 est un préfixe du hash R4, pas le hash complet R5. R4 et R5 ont été construits selon les journaux Windows du 2 décembre. Archives : `DIK_CAPITALISATION_R4_20261202_143813_82ce65d2_RAPPORT.zip` et `DIK_QUALIFICATION_R5_20261202_165546_7ba99586_RAPPORT.zip`. Le second contient le bilan R4; aucun besoin de transmettre la base. [Bilan actuel](ETAT_OPERATIONNEL_2026-12-02.md).

## Consulter plutôt que reconstruire

```powershell
$S = 'C:\mycode\diK\diK\scripts'
py -3 -B "$S\qualifier_dik_r5.py" --qid Q89 Q1373245 --lang fr --export
py -3 -B "$S\qualifier_dik_r5.py" --review-batch --lang fi --limit 100
py -3 -B "$S\qualifier_dik_r5.py" --identity-reviews
py -3 -B "$S\capitaliser_dik_r4.py" --lexeme L15282-S1 --native
py -3 -B "$S\capitaliser_dik_r4.py" --qid Q89 --lang fr --context --export
pyw -3 "$S\consulter_dik_r4.pyw"
```

Acquisition actuelle explicite : `capitaliser_dik_r4.py --qid Q89 --context --online-entities --export`. Le réseau n'est pas implicite. Les sorties sont privées; vérifier avant partage. R5 `qualification_r5.query(dest, source, qid, lang, limit)` est un contrat de lecture de preuves, pas un résolveur de libellé canonique. Les vérifications rapides ne recalculent pas tous les hashes; `--verify --export` les relit. Ne pas exécuter les commandes de construction sans nécessité.

## Qualification et prochaine étape

`NATIVE_SENSE_ATTESTATION` = P5137 actif, un seul Q actif par S, pas d'autre cible active irrésolue, déclaration sans qualificatifs, cible V6 vérifiée. Ce n'est pas une traduction homologuée; le lemme et les formes appartiennent au lexème L, possiblement polysémique. Les rangs dépréciés ou conflictuels et les correspondances CILI externes restent distincts. Exemple réellement observé : L15282-S1 → Q89, lexème « pomme » et formes natives. Pour Q1373245, Cygnet/OMW proposent aussi « ingénieur », et une déclaration GF est marquée `unchecked`. Ne pas assimiler ces formes au libellé préféré.

R2 a vérifié les 13 875 destinations. R3/R5 conservent 613 groupes multiples (1 244 couples), 117 synsets sans ILI, 994 Q avec contexte taxonomique dans les dossiers R3. Aucun numéro d'offset OEWN ne suffit à déduire un ILI PWN. Les contextes P31/P279 agrégés ne sont pas les déclarations originales. Les 117 cas restent non résolus. La qualification taxonomique doit conserver les niveaux et versions distincts.

R6 est un chantier proposé, non livré : lecture multisource à partir d'une demande sémantique réelle, comparaison des observations directes et formes, conservation des droits et provenances, qualification d'une équivalence et séparation des vraies lacunes. Les décisions propriétaires restent nécessaires avant admission; ChatGPT intervient seulement sur les lacunes documentées. Les 127 Kristals de la chaîne de production ne sont pas une mesure de couverture mondiale. Aucune migration KQ/KP, GF validée ou publication n'est attestée par R1–R5.
