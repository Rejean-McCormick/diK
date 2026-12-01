> **Archive historique — non prescriptive pour la reprise actuelle.** Consulter [le point d’entrée courant](ai/START_HERE.md). Le contenu daté ci-dessous est conservé comme preuve de son époque.

# État opérationnel — 29 novembre 2026

État à la dernière réception de rapports, non audit direct du poste. La cible V6 n'est pas un produit livré.

| Étape | Résultat observé | Décision |
|---|---|---|
| V5.24.3 | 792 024 libellés, 40 668 identités, 35 523 lexicales, 35 519 avec affichage anglais | Préserver, voir [bilan du 28](ETAT_OPERATIONNEL_2026-11-28.md) |
| V5.24.4 | Lot Aerospace 820 traductions préparé, installation non confirmée | Ne pas déclarer installé |
| V6 alpha1 | 5 tests, aucune lecture Q réelle, backend sans accès aléatoire | Ne pas relancer |
| V6 alpha2 | Runtime spécialisé trouvé ; 0/5 Q complets ; délai Q2, arrêts natifs Q5/Q283/Q42, Q100000000 non retrouvé ; 6/7 lectures compactes, dont 2 P | Le lecteur aléatoire n'est pas qualifié ; ne pas confondre avec manque lexical |
| V6 alpha3 | 100 000 Q/P pilote, puis 24 095 000 au point déclaré ; SQLite 32 659 410 944 octets corrompu (`database disk image is malformed`, quick_check arbre 4) | Conserver, ne pas importer aveuglément |
| V6 alpha4 | Prototype lots résilients multilingues, 9 tests synthétiques rapportés ; pas de validation complète réelle | Remplacé par alpha5 |
| V6 alpha5 pilote | 100 000 identités, 571 codes, 4 877 394 lignes linguistiques, 5 lots ; 13 tests réussis en PS7 lors du lancement complet | Validation extraction, pas d'assemblage mondial |
| V6 alpha5 arrêt volontaire | 22 900 000 identités (22 897 415 Q + 2 585 P), 1 145 lots, 607 codes ; 798 925 922 lignes linguistiques hors registre ; 6 151 404 474 octets flux registre inclus ; `complete=false`, `finished=[]`, `KeyboardInterrupt` | Ne pas relancer ; garder en réserve ; nouveau départ sélectif décidé |
| V6 prochaine version | Aucune liste de 80 validée ni nouvelle compilation qualifiée | À préparer après documentation |

Les lignes linguistiques ne sont pas des traductions certifiées ni des concepts distincts. Aucun audit exhaustif des flux alpha5 n'a été réalisé dans le rapport d'arrêt. Estimation d'environ 25 h pour l'extraction alpha5 au premier rythme, non une obligation ni un benchmark alpha6.

## Pièces de preuve (rapports privés, non à publier)

- `DIK_V600_SOCLE_20261129_023205_987885_RAPPORT.zip` ; `DIK_V600_ALPHA2_20261129_024629_649051_RAPPORT.zip`
- `DIK_V600_ALPHA3_20261129_025656_708601_RAPPORT.zip` ; `DIK_V600_ALPHA3_20261129_063550_603911_RAPPORT.zip` ; `DIK_V600_INTEGRITE_20261129_141230_112012_RAPPORT.zip`
- `DIK_V600_ALPHA5_20261129_150906_735879_RAPPORT.zip` ; `DIK_V600_ALPHA5_20261129_213119_897368_RAPPORT.zip` (dernier arrêt)
- `DIK_RECHERCHE_RESSOURCES_20261129_162248_027762_RAPPORT.zip` ; quatre Smart Dumper index_only du 29 novembre (C:/D: diK et EncyKlopedia).

Voir [patrimoine](inventory/PATRIMOINE_LOCAL_DIK_2026-11-29.md) et [reprise IA](ai/REPRISE_DIK_V6_2026-11-29.md).

## Évolution après alpha5

Alpha6 : outil sélectif permanent installé, arrêté volontairement (720 000 entités dans le rapport alpha6 ; aucun dictionnaire final). L'approche imposait un nouveau scan du BZIP2 à chaque ajout de langues. Alpha7 : réserve permanente toutes langues, compilation à la demande, UI `.pyw`, profils numériques 6/14/80/Toutes, chemins alpha7 distincts. 32 tests synthétiques réussis, dont extension sans dump, arrêts simulés, empreintes inchangées, démarrage GUI. La livraison ne prouve pas l'installation locale ni la compilation mondiale. L/S/F et fédération historique non réalisés.
