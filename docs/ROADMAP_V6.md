# diK V6 — Feuille de route courante (1 décembre 2026)

| Priorité | État | Travail / critère de sortie |
|---|---|---|
| P0 | Terminé par rapport | Extraction Q/P, réserve toutes langues, profil 80; ne pas répéter |
| P0 | Outil installé, résultat attendu | `proteger_alpha7.py --mode both` : copie vérifiée réserve et catalogues, audit 83 SQLite; recevoir rapport, traiter anomalies sans toucher aux originaux |
| P0 | Code présent, qualification locale ouverte | Exercer `world v6-lookup`, `dictionaries resolve` et `resolve-batch` avec V6 + V5.24 réels; échantillons Q/P, namespace, replis, absence vs erreur, structured/display-only, provenance. Ne pas redévelopper les lecteurs |
| P1 | À faire | Consultation commune en lecture seule réutilisant ces résolveurs, tests consommateurs et droits |
| P1 | À faire | Cygnet/CILI/OMW : lire sources en place, gérer orphelins et droits; qualifier English WordNet et ses mappings versionnés Wikidata; aucun exactMatch sur le mot |
| P1 | À faire | Fédérer V5.7/V5.8 et EncyKlopedia en observations sourcées; réutiliser adaptateurs natifs |
| P1 | À faire | Tester restauration sur volume distinct; copie indépendante supplémentaire pour la réserve si possible |
| P2 | À faire | Wikidata L/S/F, GF et UniMorph, avec transferts existants et RuntimeSets qualifiés; pas de substitution de Q/P aux lexèmes |
| P2 | À qualifier | Acquisition PanLex/UKC/Permutans seulement après inventaire ciblé et droits; pas de relance des extracteurs Kaikki/UniMorph déjà acquis |
| P2 | À mesurer | Réduire coût SQLite (schéma/index/compression, débit de requête), mesurer sur une langue en copie; pas de nouveau parcours du dump |
| P3 | À faire | Enrichir les lacunes et ambiguïtés réelles via ChatGPT, revue propriétaire, jamais publication automatique |

Les 555 codes non matérialisés restent disponibles; ne pas les compiler par défaut. Pour une nouvelle version Wikidata, concevoir un diff/version isolée et qualifier l'acquisition avant remplacement. C0 est l'autorité des applications DocServer, pas la liste des références linguistiques; déclarer le compilateur hors Git via le mécanisme officiel C0, ne pas inventer de liste parallèle. Les exports de reprise doivent contenir les documents courants et preuves compactes, pas les grandes bases.

Les priorités ci-dessus organisent le travail; ne constituent pas des décisions d'admission ou de publication. Voir [registre technique](CODE_A_METTRE_A_JOUR_MULTILINGUE.md) et [contrats](../AGENTS.md).
