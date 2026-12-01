> **Archive historique — non prescriptive pour la reprise actuelle.** Consulter [le point d’entrée courant](../ai/START_HERE.md). Le contenu daté ci-dessous est conservé comme preuve de son époque.

# Patrimoine local — ne pas reconstruire ni télécharger sans besoin

Inventaire du 29 novembre 2026. Les tailles sont physiques et peuvent se recouper. Les chemins sont ceux observés ; réutiliser avant toute acquisition.

## Emplacements et ressources

- Dépôt diK : `C:\mycode\diK\diK` ; EncyKlopedia actif : `C:\mycode\EncyKlopedia\EncyKlopedia`. Le dépôt kOA est aussi imbriqué. Ne pas confondre racine Git et dossier de données.
- Dump : `D:\EncyKlopedia\10_sources\wikidata\dumps\current\wikidata-20260922-all.json.bz2`, 103 222 517 992 octets, SHA-1 déclaré `c5bfd59f16c6cdf906ead1190d99729108e961be`. Preuve `20_evidence/manifests/wikidata-dump-verified.json`.
- Index `D:\EncyKlopedia\30_working\wikidata\wikidata.compact.sqlite` : 134 155 157 504 octets ; `encyklopedia-wikidata-compact-index/v1`, `complete=1`, `processed_entities=121780373`, `languages=fr,en,mul`. Ne contient pas les 80 langues. Tables entity/name/claim_presence/entity_edge/chronology. Les compteurs historiques sont des attentes à confronter au dump, pas un audit.
- Localisateur `D:\EncyKlopedia\30_working\wikidata-fast\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be\qid-locator.bin` : 2 264 725 264 octets ; manifeste et index de compression existants, 121 766 444 Q déclarés. Ne pas reconstruire sans raison.
- `D:\diK\lexical\collection-v57` : 14 SQLite et rapports `semantic-v58`, environ 8,95 Go ; 27 419 766 observations importées, non équivalences de sens certifiées. Les fichiers utilisent `no` et `nn` ; `nb` est une forme source distincte.
- Sous `D:\EncyKlopedia\30_working\lexical\harvester` : `index-v1\lexical.sqlite3` (14 026 338 304 octets), `dik-enrichment-v1\enrichment.sqlite3` (12 690 755 584), `dik-reconciliation-v1\reconciliation.sqlite3` (4 296 568 832). 591 JSONL `dik-enrichment-v1\evidence` (8 166 318 179 octets) et 591 JSONL `dik-reconciliation-v1\candidates` (3 064 281 217). Données de provenance/candidats, pas miroir Q/P exhaustif.
- `D:\EncyKlopedia\10_sources\lexical\wikidata\lexemes\dumps\current\latest-lexemes.json.bz2` : 475 051 424 octets. Index `30_working\lexical\wikidata\wikidata.lexemes.fr-en-sq.sqlite` : 158 396 416 octets, 1 675 319 traités, 112 085 retenus (en 75 278, fr 31 489, sq 5 318), 521 572 formes, 101 953 sens. Réutiliser le dump pour les langues futures. Ne pas convertir L/S/F en Q/P.
- Kaikki/Wiktionary, UniMorph, UNESCO et ressources GF : captures, exports et connecteurs existent ; vérifier acquisition et droits par source, une piste cataloguée n'est pas un fichier acquis.

## Stockage et incident

| Volume | Observations du 29 novembre | Rôle |
|---|---|---|
| C: | Samsung 9100 PRO NVMe 1 To, 117,06 Go libres au lancement | Transactions SQLite, catalogue et atelier |
| D: | Micron CT2000X10PROSSD9, X10 Pro USB 2 To NTFS, ~1,35 To libres | Source originale et patrimoine |
| W: | Intel SSD USB 511 Go, nvme_extn, 407,07 Go libres après copie au relevé | Copie de travail et sorties fermées |

75 avertissements Windows disk 153 recensés ; messages détaillés confirment disque 1 (D:). Le propriétaire signale des déconnexions/reconnexions spontanées. La corruption SQLite alpha3 est confirmée ; le lien causal exact ne l'est pas. `Healthy` ne garantit pas la fiabilité USB. Sauvegarder l'irremplaçable sur support sain ; aucune réparation destructive ou formatage automatique.

- Alpha3 corrompu : `D:\diK\wikidata-base-v6\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be\lexical.sqlite3`.
- Alpha5 : `W:\diK\wikidata-base-v6-alpha5\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be` ; atelier `%LOCALAPPDATA%\Kristal\diK\v600-alpha5`, catalogue `language-catalog.sqlite3`. Flux `temporary`, sorties `languages`. Copie du dump : vérifier le chemin réel `mirror\source.json.bz2` ou la copie alpha4 `W:\diK\wikidata-base-v6-alpha4\sha1-...\source.json.bz2` (le code sait privilégier cette dernière). Ne pas copier à nouveau si une copie locale vérifiée existe. Ne pas effacer alpha5.

## Limites

Rapport recherche : 28 740 fichiers, 82 bases recensées/examinées, 300 manifestes échantillonnés ; 0 erreur signalée, limite atteinte pour Kristal, W: non inventorié utilement, bases actives/limites d'échantillonnage. Les quatre index Smart Dumper sont sélectifs. Aucun JSON intégral décompressé ni autre miroir Q/P multilingue exhaustif retrouvé ; ce n'est pas une preuve universelle d'absence. Les traitements passés ont décompressé en flux sans nécessairement persister les octets.
