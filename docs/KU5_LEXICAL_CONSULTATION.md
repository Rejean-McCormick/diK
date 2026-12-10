# diK — consultation lexicale privée KU5-A

Statut : interface additive candidate, pas une évolution normative du Framework ni une admission R7. Aucune activation réseau, publication, traduction inventée ou mutation du canon. Les générations KU4-C, KU4-D2 et KU4-D3 restent à leur emplacement. Aucun nouveau dictionnaire ou import massif. Les droits de redistribution demeurent non qualifiés. Le registre privé, hors Git, fixe les empreintes des rapports et des index. Ces empreintes attestent la cohérence locale, pas une authentification indépendante de Wiktionary.

## Contrat consommateur

Le consommateur doit déjà avoir autorisé la consultation privée du lecteur et résolu l'identité locale (`namespace_id` + KQ/KP) selon son propre contrat. Une référence Q n'est pas une identité canonique. Le périmètre Light exige des correspondances exactes acceptées ; Kon ne possède ici que des références candidates. Ne pas partager les résultats entre lecteurs. Le module ne fait aucune vérification d'autorisation utilisateur ou résolution KQ, et n'est pas un serveur HTTP. Il ne remplace pas les interfaces existantes R4–R7.

```python
from dik.ku5_lexical import LexicalBook
with LexicalBook(registry_path, registry_sha256, 'light') as book:
    result = book.consult('Q1', 'fr', limit=10, offset=0)
    # Exemple de Q seulement; résultat dépend du périmètre réel.
```

`registry_path` et `registry_sha256` proviennent du rapport KU5-A, à fournir explicitement par l'appelant. Un livre par lecteur/session; ne pas partager les connexions SQLite entre threads. `consult` renvoie les observations KU4-C toutes langues (sans repli inventé), la situation de l'ancre Kaikki pour la langue du mot, et une page de sens KU4-D3 avec preuve originale KU4-D2. `review` permet un filtre exact; `next_offset` permet de continuer. Les champs d'entrée non assignés à un sens restent séparés. Les gloses Kaikki sont de langue non vérifiée même si l'édition ou la langue du mot est connue. `OUTSIDE_PINNED_SCOPE` ne signifie pas absence de connaissance. Une ancre absente signifie que le périmètre ciblé KU4-D2 ne l'a pas interrogée. Les cinq localisateurs en quarantaine restent exclus. Les conflits sont des preuves pour revue, jamais des définitions recommandées. Ne pas afficher les textes candidates comme définitions métier, et ne pas indexer les conflits comme synonymes approuvés.

Le registre est vérifié à l'ouverture, les bases sont hachées intégralement à chaque ouverture (garder le livre ouvert pour les consultations répétées); les shards sont vérifiés avant mise en cache; les pointeurs de sens et preuves d'enrichissement sont vérifiés à chaque lecture. Les bases SQLite sont lues en mode `ro`, `query_only`, avec transaction. Toute WAL ou journal non vide bloque la lecture. Les sources doivent rester stables; les empreintes sont des contrôles de cohérence, non une frontière d'autorisation face à un processus local malveillant. Le module ne déplace pas les bases et ne les recopie pas. Pour une nouvelle génération, créer un nouveau registre et fournir son hash; ne pas modifier l'ancien registre.

L'activation de la génération vérifie intégralement les shards, quatre bases SQLite et périmètres, puis teste une consultation représentative de chaque classe présente par lecteur. Elle ne réexécute pas les 237 187 rapprochements. KU5-B doit composer ces observations avec les définitions métier, descriptions et références; KU5-C doit encore vérifier la résolution locale; KU5-D doit intégrer la recherche; aucun lecteur n'est modifié par KU5-A.
