<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Les bases R4–R7, V5.24.4 et V6 Alpha7 sont physiquement retrouvées; ne pas les recompiler. Le rapport R6/R7 apporte les compteurs réels; seule la couverture inverse V6 exhaustive reste à compléter sous conditions. Lire [l’actualisation et les instructions de reprise](ai/RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

# diK V6 — État opérationnel du 2 décembre 2026

Le nouveau snapshot `znapshot_diK_12021747.zip` contient les modules, scripts et guides R1–R5. Ce bilan remplace le **point d'état courant** du 1er décembre, dont les chiffres alpha7 et preuves restent valides. Il ne modifie ni le canon ni la distribution `1.0.0a16`.

## Socle et protection

Voir [bilan alpha7](ETAT_OPERATIONNEL_2026-12-01.md) et [reçu détaillé](evidence/alpha7-20261201-summary.json). 121 780 373 Q/P, 637 codes en réserve, 82 codes compilés dont `nb`/`mul` hors quota, 83 SQLite. 3 810 423 655 lignes entité/langue en réserve (pas mots uniques). Aucune nouvelle compilation nécessaire pour R6. Rapport de sauvegarde physique non reçu; le succès des lectures et des couches candidates n'en tient pas lieu.

## Lecteurs et chantier parallèle

Le rapport `DIK_QUALIFICATION_LECTEURS_20261201_143353_775764_RAPPORT.zip` indique `PARTIAL`, V6 `OK` (82 codes, 984 sondages, concordance du manifeste déclaré), V5.24.3 `OK` (77 namespaces sondés). Aerospace : trois parcours OK, 4 648 cellules demandées, dont 4 204 `OBSERVED_LABEL`, 262 `resolved`, 182 `DISPLAY_ONLY_LABEL` au troisième parcours. Agriculture et AI : deux premiers parcours OK, troisième bloqué par `AttributeError: 'list' object has no attribute 'get'`. Rapport daté antérieur aux correctifs Lexical14. Le snapshot contient les correctifs et leur [qualification locale](QUALIFICATION_COMPAT_LEXICAL14_R2_2026-12-01.md) : ne pas déduire que les 77 profils ont désormais tous été traités sur Windows. Ne pas relancer la campagne de production sans coordination. Le socle Q/P, le dictionnaire lexical, les réalisations grammaticales et les publications ont des dénominateurs différents.

## Fédération et capitalisation

| Jalon | État attesté | Résultat et limite |
|---|---|---|
| R1 + pont Cygnet | Rapport réel | 49 ressources présentes (métadonnées), 12 620 liens initiaux + 1 267 extraits, 741 exceptions détaillées |
| Pivot | Rapport réel | 16 redirections API; lecture du dump original compressé indisponible lors du test |
| R2 | Archive réelle vérifiée | 13 875 couples et QID distincts, 13 244 ILI distincts, 13 887 preuves; 16 corrections et 12 doublons; zéro divergence, zéro équivalence approuvée |
| R3 | Rapport JSON réel | Sept sections `OBSERVED`; UniMorph accessible via Harvester mais zéro ligne pour « pomme »; 1 244 contextes Q, 994 avec signal taxon, 730 fiches OEWN; 613 groupes multiples et 117 ILI non résolus |
| R4 | Journal Windows + code | Index construit; seuils affichés ≥1 670 000 lexèmes, ≥250 000 observations Cygnet, ≥450 000 couples Q/langue comparés; totaux et empreinte complète non reçus |
| R5 | Journal Windows + code | Vérification R4, classement et index dérivé terminés sans erreur affichée; statistiques détaillées non reçues; qualification structurelle, aucune admission |

Pour les commandes, modèles, limites et chemins : [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md). Les compteurs de R2 et R3 sont recalculés à partir des rapports transmis; [reçu de synthèse](evidence/etat-r1-r5-20261202.json). Les journaux de R4/R5 ne sont pas des manifestes vérifiés indépendamment.

## Prochaine priorité

R6 : exploitation des sources déjà raccordées, par besoin Q/locale/sens réel, avec dédoublonnage de l'affichage seulement et conservation des preuves. Une offre R5, un alias, une forme fléchie ou un repli ne constituent pas nécessairement un libellé approuvé. Les lacunes doivent distinguer absence, langue non compilée, panne, couverture inconnue et ambiguïté. Les données GF restent des déclarations sources, pas des réalisations homologuées. Consulter la [roadmap](ROADMAP_V6.md) et le [registre technique](CODE_A_METTRE_A_JOUR_MULTILINGUE.md).
