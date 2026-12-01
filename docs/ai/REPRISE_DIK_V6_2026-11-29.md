# Reprise diK V6 — point d’entrée

Lire [architecture cible](../ARCHITECTURE_CIBLE_V6.md), [patrimoine](../inventory/PATRIMOINE_LOCAL_DIK_2026-11-29.md), [bilan opérationnel](../ETAT_OPERATIONNEL_2026-11-29.md) et [travaux code](../CODE_A_METTRE_A_JOUR_MULTILINGUE.md). La règle alpha7 prévaut : toutes langues dans la réserve, une base par langue à la demande. Aucun nouveau scan après extraction complète. Le compilateur est dans `C:\mycode\diK\Compilateur_Wikidata_V6`; réutiliser la copie W: alpha5, conserver les sources et les dictionnaires V5.7. Profils 6/14/80/Toutes, sélection libre. Ne pas relancer les anciens compilateurs, ne pas reconstruire EncyKlopedia. Le rapport de compilation réelle est à vérifier avant toute déclaration de couverture mondiale.

Les documents historiques, `AGENTS.md`, les contrats Framework et le pin restent à lire; les adaptations de code sont isolées dans le registre dédié.

**Avancement code :** [lecteur alpha7 natif diK](../LECTURE_ALPHA7_DIK.md), testé avec les dictionnaires du compilateur synthétique. Ne pas recréer de lecteurs dans les applications. La fédération des ressources historiques et la qualification sur W: restent à réaliser.

**Avancement 30 novembre :** la [résolution collective](../LECTURE_ALPHA7_DIK.md#résolution-collective--30-novembre-2026)
consomme les profils d'authoring v11 explicites et réutilise scan14 en mémoire.
Ne pas réinventer un index de catalogue ou effectuer une inspection par KQ/KP.
L'absence de V5 opérationnel ou du miroir dans un lot ne prouve pas une lacune
lexicale. Les transferts L/S/F natifs restent inchangés.

**Fédération V5.24 (30 novembre) :** [lecture du dictionnaire opérationnel](../LECTURE_ALPHA7_DIK.md#fédération-du-dictionnaire-opérationnel-v524--30-novembre).
`dictionaries resolve-batch --v5-db ...` exploite directement les cellules du
producteur privé V5.24, avec provenance, valeurs structurées et display-only
séparés. Chemin confirmé par le producteur : `%LOCALAPPDATA%\Kristal\diK\v5243\DIK_V5243_20261128_184905_28a68496\dictionary.sqlite`.
47 tests ciblés réussis et 820/820 compléments Aerospace retrouvés en base de
contrôle à partir du véritable lot. Ne pas relancer les compilateurs historiques.
Qualification de la base complète Windows et fédération V5.7/V5.8/L/S/F encore
à exercer. Aucun lexème GF, aucune admission ou publication créée par cette lecture.


<!-- DIK-PROTECTION-ALPHA7-20261201:BEGIN -->
## Priorité de reprise — 1 décembre 2026

Lire [../ETAT_OPERATIONNEL_2026-12-01.md](../ETAT_OPERATIONNEL_2026-12-01.md) avant les anciens plans. Alpha7 a terminé le profil 80 et sa réserve mondiale. Ne pas relancer le dump. Protection et audit physique à confirmer, puis fédération.
<!-- DIK-PROTECTION-ALPHA7-20261201:END -->
