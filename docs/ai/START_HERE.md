<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Les bases R4–R7, V5.24.4 et V6 Alpha7 sont physiquement retrouvées; ne pas les recompiler. Le rapport R6/R7 apporte les compteurs réels; seule la couverture inverse V6 exhaustive reste à compléter sous conditions. Lire [l’actualisation et les instructions de reprise](RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases. Consulter [l’intégration et l’état réel](../SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Réutiliser les générations V6/R4–R7 existantes et leurs interfaces de lecture, sans compiler ni transformer automatiquement un Q/P en identité canonique.
<!-- koa-sentient-linguistic-20261221:end -->

<!-- koa-c1-docs-20261207:begin -->
> **Actualisation opérationnelle — 7 décembre 2026 :** V6/R7 consultables par le contrat lexical ML6 commun ; les observations externes privées restent distinctes de la résolution canonique.  
> **Point d’entrée actuel :** [Guide d’utilisation pour les humains et les IA](USAGE_C1.md) — commandes, interfaces, choix du périmètre, preuves et limites. Lire ce guide avant de suivre une procédure ancienne. Les états datés, anciens bilans et consignes de reprise ci-dessous restent des archives lorsqu’ils décrivent une situation antérieure ; les contrats, pins, verrous et preuves propriétaires restent applicables. Cette actualisation ne confère aucune qualification indépendante ni autorisation de publication.
<!-- koa-c1-docs-20261207:end -->

# diK — START HERE / Reprise courante

<!-- koa-knowledge-update-ku9-20261211:begin -->
> **Reprise KU9 — 11 décembre 2026:** Consultation lexicale privée KU5-A consommée par KU9 ; observations, candidats et revue distincts, aucune admission automatique. [Lire la référence](../KU9_CAPITALISATION_LEXICALE_2026-12-11.md). Réutiliser les générations qualifiées ; ne pas recompiler ou publier automatiquement. Les contrats propriétaires restent prioritaires.
<!-- koa-knowledge-update-ku9-20261211:end -->


**État au 2 décembre 2026 (snapshot `znapshot_diK_12021747.zip`, 17 h 47 locale).** Point d'entrée unique, non normatif. Les contrats propriétaires, Framework pins et locks prévalent. Distribution Python `1.0.0a16`; données `6.0-alpha7`; R1–R5 sont des jalons de fédération linguistique, non de nouvelles versions de distribution.

## Situation à retenir

- Socle Wikidata Q/P du 22 septembre 2026 : 121 780 373 identités, 637 codes en réserve, 80 langues + `nb` et `mul` compilées, 83 SQLite avec registre. 29,74 Go de flux de réserve, 163,84 Go SQLite (décimal). Ne pas relire le dump pour ajouter une langue; 555 codes restent matérialisables à partir de la réserve.
- Les KQ/KP sont namespacés; Q/P référence externe, L/S/F, CILI, WordNet et GF gardent leur identité native. Alignement canonique externe ≠ fusion KQ/KP. Priorités linguistiques et modes de repli du résolveur restent inchangés.
- Lecteurs V6/V5.24 exercés sur Windows : sondages V6 et V5 OK; rapport global du 1er décembre `PARTIAL` (deux parcours historiques en erreur). Les correctifs Lexical14 existent, leur dernière campagne Windows n'est pas attestée dans ce dossier. Ne pas confondre le R2 de reprise Lexical14, le lot de protection alpha7 et l'alignement canonique R2.
- R1 : 49 ressources présentes (métadonnées), fédération locale. Pivot : consultation locale et API Wikidata explicite. R2 : 13 875 couples CILI–QID candidats vérifiés, 13 887 preuves, 16 corrections, 12 doublons regroupés, zéro divergence des index. R3 : accès aux lexèmes natifs L/S/F, OMW, GF et Harvester; 613 groupes multiples et 117 ILI absents restent à qualifier.
- R4 et R5 construits avec succès apparent sur Windows (journaux console). R4 indexe les lexèmes, formes, sens, P5137 et observations Cygnet; R5 classe les attestations natives et les conflits. Les compteurs exacts des deux générations et leurs reçus ne sont pas encore transmis. Aucune admission sémantique ou éditoriale automatique, ni modification des sources ni raccordement implicite au résolveur de production.
- Protection alpha7 : outil installé, rapport de sauvegarde/audit physique non reçu. Ne pas affirmer que la sauvegarde est terminée. Le lecteur du dump original Q/P compressé reste indisponible lors du test pivot; ne pas relancer une décompression massive pour le contourner.

## Ordre de lecture

1. [AGENTS](../../AGENTS.md), [contrats propriétaires](../../spec/diK-1.0/AGENTS.md), [FRAMEWORK-PIN](../../FRAMEWORK-PIN.md).
2. [Bilan courant du 2 décembre](../ETAT_OPERATIONNEL_2026-12-02.md), [synthèse R1–R5](../FEDERATION_LINGUISTIQUE_R1_R5.md), [synthèse des preuves de reprise](../evidence/etat-r1-r5-20261202.json) (synthèse de rapports réels et journaux, pas un test synthétique).
3. [Architecture cible](../ARCHITECTURE_CIBLE_V6.md), [architecture multilingue](../MULTILINGUE_ARCHITECTURE.md), [patrimoine historique alpha7](../inventory/PATRIMOINE_LOCAL_DIK_2026-12-01.md), [références externes](REFERENCES_EXTERNES_2026-11-30.md).
4. [Roadmap courante](../ROADMAP_V6.md), [registre des travaux](../CODE_A_METTRE_A_JOUR_MULTILINGUE.md), [lecteurs](../LECTURE_ALPHA7_DIK.md), [reprise Lexical14](../QUALIFICATION_COMPAT_LEXICAL14_R2_2026-12-01.md).

## Première intervention utile : exploiter R5, pas reconstruire

Les index sont déjà construits. Récupérer `Downloads\DIK_QUALIFICATION_R5_20261202_165546_7ba99586_RAPPORT.zip` pour lire les statistiques R4/R5. Si ce rapport est perdu, lire les reçus `report.json` locaux, ou exécuter explicitement `--verify --export` (relecture complète des SHA-256, pas reconstruction).

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py" --qid Q89 Q1373245 --lang fr --export
py -3 -B "C:\mycode\diK\diK\scripts\qualifier_dik_r5.py" --review-batch --lang fr --limit 100
pyw -3 "C:\mycode\diK\diK\scripts\consulter_dik_r4.pyw"
```

La fenêtre R4 est une vue locale de l'index, non une interface définitive ni une preuve de fonctionnement Windows. Les acquisitions Wikidata restent explicites dans le pivot; aucun réseau implicite. Le prochain chantier est R6 : consolider les offres multisources pour les demandes réelles, qualifier droits/sens/formes et isoler les véritables lacunes. Réutiliser R5 et les lecteurs existants avant d'ajouter une couche ou une base.

## Continuité et frontières

Le chantier production des 127 Kristals et Lexical14 est distinct. Garder ses profils, catalogues et résultats existants; ne pas annoncer 127 productions achevées, ni modifier les résolveurs ou les contrats propriétaires sans coordination. R1–R5 sont des couches privées candidates; pas d'activation automatique des correspondances, de publication, de LLM local ou de fusion de KQ/KP. Distinguer données observées, décisions de revue, droits, replis et réalisation grammaticale. C0 définit le périmètre des applications DocServer; références externes hors catalogue applicatif. Les grandes bases restent locales; transmettre rapports compacts et snapshots filtrés.

Les anciens guides datés et ADR conservent leur portée historique/normative. Le présent point d'entrée supersède leur ordre de travail, pas leurs preuves. Enregistrer les résultats après chaque jalon; éviter diagnostics et reconstructions redondants. Pour la protection physique, consulter le [bilan alpha7](../ETAT_OPERATIONNEL_2026-12-01.md) et n'exécuter l'outil qu'en l'absence de reçu et sur sources stables.
