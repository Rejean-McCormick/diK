<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Les bases R4–R7, V5.24.4 et V6 Alpha7 sont physiquement retrouvées; ne pas les recompiler. Le rapport R6/R7 apporte les compteurs réels; seule la couverture inverse V6 exhaustive reste à compléter sous conditions. Lire [l’actualisation et les instructions de reprise](../ai/RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

# Patrimoine diK — 1 décembre 2026

> Inventaire daté; le snapshot courant et les chemins des générations R2–R5 figurent dans [la synthèse R1–R5](../FEDERATION_LINGUISTIQUE_R1_R5.md). Ne pas refaire un inventaire global.


Référentiel courant des chemins et états. Les valeurs numériques de stockage sont des octets ou Go décimaux sauf mention Gio. Ne pas additionner des exports recouvrant les mêmes observations. Lire l'[inventaire historique](PATRIMOINE_LOCAL_DIK_2026-11-29.md) pour les détails antérieurs et incidents, sans relancer les diagnostics globalement.

| Ressource | Emplacement / preuve | État |
|---|---|---|
| Code diK | `C:\mycode\diK\diK` | snapshot 1 déc. 14:03; lecteurs V6/V5.24 présents |
| Compilateur et protection | `C:\mycode\diK\Compilateur_Wikidata_V6` | hors racine Git; overlay R2 installé; à rattacher officiellement dans C0 |
| Dump original | `D:\EncyKlopedia\10_sources\wikidata\dumps\current\wikidata-20260922-all.json.bz2` | 103 222 517 992 octets; SHA1 c5bfd59f16c6cdf906ead1190d99729108e961be |
| Miroir dump | `W:\diK\wikidata-base-v6-alpha5\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be\mirror\source.json.bz2` | réutilisé; ne pas effacer le dossier alpha5 en bloc |
| Réserve alpha7 et SQLite | `W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be` | 29 744 695 246 octets de flux + catalogue; 163 841 671 168 octets de SQLite; 83 fichiers |
| Atelier alpha7 | `%LOCALAPPDATA%\Kristal\diK\v600-alpha7` | catalogue transactionnel; ne pas supprimer |
| Sauvegarde | `D:\diK\sauvegardes\v600-alpha7` | destination prévue, succès non attesté |
| Index EncyK Q/P compact | `D:\EncyKlopedia\30_working\wikidata\wikidata.compact.sqlite` | 134 155 157 504 octets, fr/en/mul; non substituable à alpha7 |
| Localisateur Q | `D:\EncyKlopedia\30_working\wikidata-fast` | index historique, lecteur aléatoire Windows non qualifié |
| V5.24 opérationnel | `%LOCALAPPDATA%\Kristal\diK\v5243\DIK_V5243_20261128_184905_28a68496\dictionary.sqlite` | 40 668 identités, 792 024 cellules; V5.24.4 non confirmé |
| V5.7 / V5.8 | `D:\diK\lexical\collection-v57` et rapports semantic-v58 | 14 bases, 27 419 766 observations, ~8,95 Go; candidats à fédérer |
| Harvester EncyK | `D:\EncyKlopedia\30_working\lexical\harvester` | index, enrichissement, réconciliation ~31 Go; 591 exports evidence et 591 candidates; pas miroir Q/P exhaustif |
| Wikidata L/S/F | `D:\EncyKlopedia\10_sources\lexical\wikidata\lexemes\dumps\current\latest-lexemes.json.bz2` | 475 051 424 octets; index fr/en/sq historique; traiter distinct de Q/P |
| Kaikki / UniMorph / GF | EncyKlopedia, voir inventaire historique et [étude externe](../ai/REFERENCES_EXTERNES_2026-11-30.md) | ressources existantes; 21 éditions Kaikki et 187 archives UniMorph signalées dans l'inventaire antérieur; vérifier chaque version et licence avant nouvelle acquisition |
| Cygnet | `D:\EncyKlopedia\10_sources\lexical\cygnet\2026.05.12` | `cygnet.db.gz` et `provenance.db.gz` téléchargés et SHA256 conformes; [audit](../evidence/DIK_CYGNET_20260512_AUDIT.json); emplacement décompressé sur Windows non confirmé |
| Références externes | `C:\mycode\_references\diK` | 14 dépôts dont English WordNet; OMW Data export Windows 1425 blobs vérifiés, `?` encodé `%3F`; hors périmètre applicatif C0 |
| PanLex / UKC / Permutans | catalogue/étude externe | données complètes non attestées; qualifier avant télécharger |

## Cygnet
50 codes, 189 568 synsets dont 117 659 avec CILI, 2 492 424 sens, 66 ressources. Quick check OK pour les deux bases fournies à l’analyse; 161 737 références de provenance orphelines constatées par rapprochement. Ne pas modifier les sources; traiter les références manquantes et licences à l'adaptateur. Les licences sont par ressource, incluant du non commercial. Les 71 909 synsets sans CILI gardent leur espace propre. English WordNet cloné, contenu de ses alignements Wikidata à qualifier sur la révision locale. L'étude externe couvre 13 projets avant ce dernier clone.

## Stockage et preuves
C: transactions locales; W: réserve et SQLite scellés; D: sources et sauvegarde envisagée. D: a connu des déconnexions et 75 événements disk 153; ne pas y écrire des bases transactionnelles actives. Le dernier relevé libre (267,67 Gio W:, 92,26 Gio C:, 1253,34 Gio D:) précède la fin de l'assemblage; ne pas l'utiliser comme capacité actuelle. Mesurer seulement au besoin. Aucune suppression physique, nouvelle compilation, ni nouvelle acquisition dans cette mise à jour documentaire.

[Rapport alpha7 dérivé](../evidence/alpha7-20261201-summary.json), [état opérationnel](../ETAT_OPERATIONNEL_2026-12-01.md).
