<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Les bases R4–R7, V5.24.4 et V6 Alpha7 sont physiquement retrouvées; ne pas les recompiler. Le rapport R6/R7 apporte les compteurs réels; seule la couverture inverse V6 exhaustive reste à compléter sous conditions. Lire [l’actualisation et les instructions de reprise](ai/RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases. Consulter [l’intégration et l’état réel](SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Réutiliser les générations V6/R4–R7 existantes et leurs interfaces de lecture, sans compiler ni transformer automatiquement un Q/P en identité canonique.
<!-- koa-sentient-linguistic-20261221:end -->

<!-- koa-c1-docs-20261207:begin -->
> **Actualisation opérationnelle — 7 décembre 2026 :** V6/R7 consultables par le contrat lexical ML6 commun ; les observations externes privées restent distinctes de la résolution canonique.  
> **Point d’entrée actuel :** [Guide d’utilisation pour les humains et les IA](ai/USAGE_C1.md) — commandes, interfaces, choix du périmètre, preuves et limites. Lire ce guide avant de suivre une procédure ancienne. Les états datés, anciens bilans et consignes de reprise ci-dessous restent des archives lorsqu’ils décrivent une situation antérieure ; les contrats, pins, verrous et preuves propriétaires restent applicables. Cette actualisation ne confère aucune qualification indépendante ni autorisation de publication.
<!-- koa-c1-docs-20261207:end -->

# diK R7 — Dictionnaire complémentaire et décisions linguistiques

## Politique (décision de ChatGPT, mandat explicite de l'utilisateur)

Les attestations natives Wikidata P5137 classées `NATIVE_SENSE_ATTESTATION` par R5 et dont la cible est vérifiée dans R4 sont admises comme **termes attestés internes**. Le classement R5 exige une cible active unique au niveau du sens, sans déclaration active non résolue, ni qualificatifs restreignant la déclaration admise. Les preuves originales restent dans R4/R5 et le nombre de preuves dans R7. L'admission en bloc n'est pas une relecture humaine ou IA individuelle des centaines de milliers de sens et ne crée pas de `exactMatch` entre concepts. Aucun nouveau libellé préféré n'est créé automatiquement. Les formes concurrentes sont présentées séparément.

Un libellé direct V6 reste prioritaire. En son absence, le terme admis unique de la langue demandée peut être proposé en consultation interne; les formes multiples n'ont pas de préférence automatique. `no` peut consulter `nb`, `nn` reste distinct, le repli anglais garde son italique. Les observations non compilées ne sont pas comptées comme lacunes. Un terme rejeté d'une source externe n'invalide pas une preuve native indépendante.

Les correspondances CILI/Q restent candidates. ChatGPT décide de l'admission terminologique (APPROVE), du rejet (REJECT) ou du report (DEFER) **par QID, langue et forme exacte**, non par homographie, ni sur le seul nombre de sources. Les deux premières décisions sont documentées dans `docs/evidence/R7_DECISIONS_INITIALES.json`, avec les observations V6, OEWN, OMW et GF. Elles concernent exclusivement Q1373245 en français. Aucune publication, fusion d'identités, modification de KQ/KP, réécriture de Wikidata ou activation automatique dans le pipeline de production. Licences à qualifier avant diffusion.

## Installation et usage

`py -3 -B scripts/developper_dik_r7.py` vérifie R4/R5/R6, construit le dictionnaire complémentaire une fois, inscrit les deux décisions initiales si elles correspondent exactement à la génération réelle, exporte les premiers dossiers externes (jusqu'à cinq QID par langue du profil 14) et le rapport ZIP dans Downloads. Les exécutions suivantes réutilisent le journal. Aucun réseau. Aucune lecture du dump original. Le chemin par défaut est `%LOCALAPPDATA%/Kristal/diK/federation-r7/r7-<empreinte R6>/dictionary.sqlite`.

`--qid Q89 Q1373245 --lang fr en fi --export` consulte les termes admis et la sélection proposée en respectant V6.

`--review-batch --lang fi fr --limit 20 --after Q...` exporte une page par langue de dossiers externes non décidés et leurs preuves, avec contexte Wikidata compact et gloses du commit OEWN exact lorsqu'il est disponible. `--context` ajoute la consultation R6 multisource (plus coûteuse). Le curseur est lexical et propre à chaque langue. Pour revoir une décision déjà inscrite : `--qid Q1373245 --lang fr --context --export`. Les exports contiennent les dossiers, l'empreinte et le numéro de décision antérieur, s'il existe.

Après analyse par ChatGPT, importer le JSON fourni avec `--apply <fichier.json>`. Format : objet `generation` (exactement celui du rapport), `decisions` (liste d'objets `qid`, `locale`, `value`, `evidence_hash`, `decision`, `reason`, `previous_id` null ou numéro). L'import reconstitue les preuves depuis R4/R5/R6, vérifie les empreintes des bases et des dossiers, refuse les décisions périmées et traite les décisions en une transaction. Réimporter un événement identique est idempotent. Une décision importée est attribuée à ChatGPT par convention locale, pas par signature cryptographique. Aucun import n'est implicitement déclenché. Le journal exporté conserve les motifs et preuves; sauvegarder aussi `dictionary.sqlite` à l'arrêt du programme. La génération est liée à R6; une nouvelle génération requiert une reprise contrôlée des décisions, pas de migration implicite.

## API Python

`dik.admission_r7.open_book(path, generation)` ouvre en lecture seule. `lookup(db, qid, locale)` fournit termes admis et décisions. `resolve(db, collection, qid, locale)` combine la collection V6 et les termes admis. Les preuves natives sont consultables avec `qualification_r5.query` et les preuves externes avec `dossier`. L'API est additive; les consommateurs existants doivent la raccorder explicitement. Le résolveur V5/V6 de production n'est pas modifié.

## Limites

La règle ne récupère pas les 45 311 projections L/S/F partielles, ne résout pas les 133 cibles P5137 absentes, les 117 ILI manquants ni les 613 groupes multiples. Elle ne mesure pas la couverture complète de 121 millions d'identités × 80 langues. Les dossiers externes sont des occasions d'enrichissement, pas des lacunes toutes sources confirmées. L'ajout d'un terme nouveau absent des observations nécessitera une voie d'admission distincte, avec preuve ou justification linguistique. Pas de nouvelle interface graphique dans ce lot; R4 reste disponible. Les tests de R7 utilisent des fixtures, pas la base physique Windows.
