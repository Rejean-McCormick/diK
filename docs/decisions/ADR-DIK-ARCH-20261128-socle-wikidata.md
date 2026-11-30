# ADR-DIK-ARCH-20261128 — Socle Wikidata universel et alignement numérique

> Décision historique : le périmètre linguistique matériel « toutes langues » est remplacé par [l’ADR du 29 novembre](ADR-DIK-ARCH-20261129-80-langues-resilience.md). Les règles d’identité et de séparation des sources restent valides.

Statut : orientation cible décidée par le propriétaire ; adoption normative Framework/Kit et réalisation technique à effectuer. Ne modifie pas les schémas épinglés ni les graphes existants.

Décision : le miroir lexical exhaustif Q/P, toutes langues, fonde diK ; les enrichissements privés sont des couches distinctes. Le périmètre de référence applicatif est de 14 codes (6 prioritaires pour Light), sans limite pour le socle. Le futur espace de noms aligné conserve la partie numérique de Q/P pour KQ/KP, avec clé complète typée. Les anciennes identités et crosswalks restent lisibles et inchangés jusqu'à une migration propriétaire explicite. Les rapprochements de libellés ne créent pas d'équivalence canonique.

Cette décision remplace pour la cible les passages de `ADR-DIK-FEDERATION-01-identites-wikidata.md` qui limitaient le périmètre à 13 langues et excluaient l'alignement numérique. Elle maintient ses protections sur le canon, les preuves, les collisions, les statuts et les permissions. `no`, `nb` et `nn` ne sont pas fusionnés ; le repli `no` vers `nb` est une décision d'affichage distincte. Aucun contrat de transport ou de publication n'est modifié ici.

Alternatives rejetées : importer uniquement les Q/P déjà présents dans les Kristals ; renuméroter silencieusement les identités historiques ; fusionner des homographes ; reconstruire une base concurrente quand l'index global existant peut servir de miroir.

Critères et responsabilités : [architecture cible](../ARCHITECTURE_CIBLE_V6.md). Adoption avec les propriétaires Framework/Kit, EncyKlopedia, Konstellation et chaîne linguistique avant activation.
