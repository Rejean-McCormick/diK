# diK — consommation privée de la résolution par Konstellation Light R6

**20 décembre 2026 — note d'interopérabilité consommateur, aucune nouvelle version de diK.**

Ce document complète le guide maître, le guide d'utilisation C1, le
contrat lexical KU5 et la documentation R7. Les spécifications du Framework
et les contrats des producteurs restent normatifs. La résolution diK
associe les identités du namespace à une forme linguistique, pas une langue
vers une autre. Un Q/P externe n'est pas un KQ/KP local. Toute équivalence
localisée utilisée pour une nouvelle observation exige la crosswalk exacte
acceptée. Ne jamais déduire l'identité d'une homographie.

## Réutilisation des ressources

La résolution existante `ProjectResolver` distingue le catalogue local,
V5 opérationnel, V6 miroir et les extensions R7. Le rapport conserve
namespace, graph/catalog digests, identité, mapping, requested/effective
locale, état, source et provenance. Le lecteur R6 consulte les rapports
historiques locaux déjà scellés ; il ne recompile pas une base, ne change
pas un dictionnaire, ne refait pas les recherches externes, ne modifie
aucune admission et ne détourne pas `private_lexical.resolve_reference`
en autorité canonique. Les nouvelles consultations nécessaires ultérieurement
doivent utiliser les interfaces existantes, la génération explicite V6
et le livre R7 correspondant, et les reçus de preuve.

## Statuts

- `resolved` / `OBSERVED_LABEL` : une forme observée dans le périmètre
  exact. La forme peut être candidate, non qualifiée, et sa source et sa
  locale effective doivent être conservées.
- `DISPLAY_ONLY_LABEL` : représentation éventuelle (gloss, référence,
  affichage historique...), ni nom sémantique ni lexème qualifié.
  Consommer comme représentation marquée, hors index lexical.
- `STRUCTURED_VALUE` : V5 expose `value_type` et `shape_kind` et leur
  provenance ; le rapport de résolution ne contient pas nécessairement la
  valeur littérale. Conserver le type ; ne fabriquer aucun nombre, date,
  dimension ou autre valeur.
- `NO_PREFERRED_LABEL`, mapping absent, ressource non compilée,
  identité non trouvée : situations distinctes, dépendantes de la
  génération et de la portée ; ne pas les fusionner en un seul diagnostic.
- Un repli autorisé est une représentation avec locale effective
  explicite ; ne pas le présenter comme exact dans la locale demandée.
- Un terme R7 interne attesté n'est pas un nouveau libellé préféré
  Wikidata. Les observations restent non autorisées à la publication.

## Retour d'expérience R5

Les 77 rapports historiques ont exactement prouvé les 88 216 cellules
des sidecars. L'absence de 59 690 cellules dans Light R4.1 ne constitue pas
une mesure des traductions manquantes de diK : les représentations et
valeurs structurées en constituent 55 944. La majorité des 4 317 refus
de R4.1 résulte du filtre de forme côté consommateur ; le producteur
n'a pas nécessairement à corriger ses dictionnaires.

R6 produit une projection typée privée auxiliaire, conserve les sidecars
d'origine et limite les exceptions de relations aux observations R3/R4
corroborées, sans qualification. Les métriques R6 et leurs limites
doivent être lues dans le reçu de génération, pas rétroactivement
écrites dans le dictionnaire ou dans le canon. Aucune acquisition
supplémentaire n'est déclenchée par ce parcours.
