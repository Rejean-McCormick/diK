# ADR — 80 langues, une base par langue, résilience

Date : 29 novembre 2026. Statut : orientation propriétaire décidée, implémentation future. Succède à l'ADR du 28 novembre pour le périmètre matériel, pas pour l'identité.

- Exhaustivité Q/P pour tout le snapshot, indépendamment des Kristals. Miroir lexical fidèle limité à 80 langues sélectionnées + `mul` ; le dump intégral reste la source pour toute extension. Les profils Light (6) et Konstellation (14) ne changent pas. Liste précise des 80 non encore validée ; décider explicitement du comptage des variantes (`no`, `nb`, `nn`, écritures chinoises, etc.).
- Une base SQLite définitive par langue et un registre commun. Lots temporaires de reprise seulement. Pas de multiplication préventive des partitions. Pas de copie de relations ni de réinterprétation du sens ; les Q/P et révisions d'origine restent intacts. L/S/F distincts, intégration ultérieure.
- D: source originale, W: copie vérifiée/sorties, C: atelier et transactions. Les deux disques externes sont USB ; le statut Healthy ne suffit pas. Vérifier volumes, empreintes, espace, reprise et non-écrasement. Ne pas transformer une déconnexion en absence lexicale.
- Repartir sur une extraction propre sélectionnée dès le départ ; les 22,9 M d'entités alpha5 restent en réserve et ne sont pas reprises directement. Réutiliser le miroir existant, les moteurs et les ressources historiques ; ne pas supprimer les sources.
- Standardiser le format sur les contrats diK existants après inspection du code, pas inventer une nouvelle API concurrente. Enrichissements distincts, preuves et droits séparés.

Alternatives rejetées : 600 bases actives, base SQLite monolithique sur D:, partitions permanentes multiples par langue sans mesure, reprise complexe des flux alpha5, reconstruction des sources déjà disponibles.

Acceptation : liste versionnée, format et lecteur compatibles, pilote réel mesuré, interruptions simulées et réelles documentées, intégrité des données, comptage Q/P complet et couverture des langues retenues. Pas de promotion sans validation propriétaire.

## Amendement alpha7 — séparation réserve / dictionnaires

Les 80 langues limitent le profil actif, non la réserve source. Tous les codes Q/P sont conservés en flux compressés permanents, puis les bases SQLite sont matérialisées seulement à la demande. Les profils du compilateur sont désignés par leur nombre de langues (6, 14, 80), sans noms d'applications. L'identité, les contrats des consommateurs et les ressources historiques restent inchangés. Redémarrage propre en alpha7, sans migration de données dérivées. Réutiliser le dump existant. Cet amendement prévaut sur les passages d'extraction sélective du présent ADR.
