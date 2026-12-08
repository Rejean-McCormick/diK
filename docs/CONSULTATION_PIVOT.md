# diK — Consultation pivot 1.0 (observations)

Réutilise Fédération locale R1, installée avant ce lot. Aucun changement des lecteurs de production, de Skope, d'EncyK ni des bases originales. Le rapport R1 réel du 1 décembre est conservé dans `pivot-generation-r1.zip` ; il fournit les liens supplémentaires candidats, jamais une autorité. L'inventaire et les surcharges de chemins restent ceux de R1.

## Commandes PowerShell 7

```powershell
$P='C:\mycode\diK\diK\scripts\consultation_pivot.py'
py -3 -B $P --qid Q89 P31 --lang fr
py -3 -B $P --term pomme --lang fr
py -3 -B $P --ili i42257 --lang fi
py -3 -B $P --qid Q89 --excerpt --full --export
py -3 -B $P --anomalies-r1 --full --online --export
py -3 -B $P --qid Q89 --online-entities
py -3 -B $P --term pomme --lang fr --online-search
```

`--inventory` : catalogue R1. `--config` : JSON de chemins absolus R1. `--generation` : rapport JSON R1 compatible (profil, SHA1 de génération, commit OEWN, candidats sans approbation). En l'absence de ce paramètre, utilisation du rapport R1 inclus. `--reader-python` : interpréteur CPython doté du backend indexed_bzip2 et compatible avec le lecteur EncyK. `--full` Q uniquement, lecteur EncyK isolé, maximum 120 s, pas de lecture séquentielle de secours ; ne pas recréer d'index pour cette commande. Les sidecars doivent être locaux et de confiance (le lecteur natif charge un index de compression pickle). Le fichier compressé de preuves produit est conservé et son empreinte contrôlée.

## Politique de consultation

Local par défaut. Q/P et ILI ne sont pas fusionnés. Recherche par nom sur `idx_name_norm` (égalité puis préfixe, normalisation Skope, 50 maximum), sur le périmètre indexé par EncyK (fr/en/mul), pas une recherche de toutes les langues ni une résolution sémantique automatique. V6 et R1 complètent selon la langue ; les 82 dictionnaires ne sont pas interrogés en texte intégral. Les formes et sens Cygnet restent candidats. Le cache Cygnet R1 peut être préparé si absent, hors des sources. L'accès aux articles repose sur signature et révision de l'index V21. Une indisponibilité ne signifie pas absence. Les relations compactes ne remplacent pas les déclarations originales.

`--online` acquiert explicitement les redirections MediaWiki Action API ; `--online-entities` acquiert les fiches Wikibase actuelles ; `--online-search` envoie explicitement le terme demandé à Wikidata (ne pas utiliser pour des termes privés). Aucun réseau par défaut ni repli implicite. HTTPS officiel, contrôle des URL redirigées repris de `wikidata_probe.py`, 25 identités maximum, délai HTTP 30 s, réponse plafonnée 32 Mio, temporisation entre actions, maxlag 5. Pas d'authentification nécessaire en lecture publique. User-Agent configurable par `--user-agent` (indiquer l'application et un contact opérateur conforme à la politique Wikimedia). En cas de limitation ou d'erreur, aucune boucle de reprise automatique. Les résultats de recherche distants sont des candidats. Les réponses API brutes, URL, date UTC et SHA256 sont archivées séparément ; l'empreinte n'est pas une certification d'origine. Les événements normalisés utilisent le contrat `redirect_sources.py` ; une absence de redirection ou page manquante ne prouve pas une suppression. Aucune modification KQ/KP ou activation.

Sorties `reports/consultation-pivot/<session>/`. ZIP vers Downloads uniquement sur `--export` (peut inclure termes privés, extraits Wikipédia, fiches et chemins locaux : vérifier avant partage). Statut `OBSERVATIONS_ONLY` signifie que le rapport a été produit, pas que toutes les sources ont réussi ; consulter les statuts individuels. Les erreurs sont conservées. Pas d'interface graphique ou de serveur supplémentaire dans cette version. Les tests sont des fixtures locales et API simulée ; Windows, backend compressé et API réelle à qualifier. Ce lot ne développe pas les adaptateurs L/S/F, GF et UniMorph restants.

Références : https://www.mediawiki.org/wiki/API:Query ; https://www.mediawiki.org/wiki/Wikibase/API ; https://www.mediawiki.org/wiki/API:Etiquette ; `FEDERATION_LOCALE_R1.md` ; `docs/23_EXTRACTION_REDIRECTIONS_MEDIAWIKI_v1-alpha6.md` (sous docs/docs/).


## État constaté — 2 décembre 2026

Le pivot a interrogé l’API réelle pour les 16 QID historiques et retrouvé les 16 destinations dans V6 et EncyK. L’accès au dump original compressé est resté indisponible lors de cet essai. Utiliser le QID canonique R2 en consultation courante. Voir [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md) et [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md).

## KU4-A — Raccordement local au lecteur EncyK actuel (candidat)

`--full` utilise désormais `encyk_v9/reader/wikidata_reader_worker.py` et le localisateur retourné par `fast_access_status`, jamais l'index compact SQLite comme localisateur. L'adaptateur isolé exige un index BZIP2 existant, vérifie les identités retournées et leur cardinalité, les empreintes et l'état des fichiers avant/après. L'index de compression est lu avec un désérialiseur limité aux mappings d'entiers (aucun objet global pickle). Pas de repli séquentiel ni création d'index. L'absence du localisateur pour un Q n'est pas une preuve d'absence du Q dans le dump. Les preuves complètes restent locales; aucun lien n'est admis ni publié. `--reader-python` reste utilisable pour choisir un CPython local doté de `indexed_bzip2`. La qualification KU4-A est bornée et ne certifie pas les sources intégrales.
