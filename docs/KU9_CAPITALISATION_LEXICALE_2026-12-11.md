# diK — Capitalisation lexicale et consultation privée KU1–KU9

**État :** `DIK_PRIVATE_LEXICAL_CONSULTATION_READY` (KU5-A, 2026-12-08), consommé par la chaîne qualifiée finale KU9 du 11 décembre 2026. Ce document constate une intégration privée ; il ne change ni `SPEC_LOCK.md`, ni la version diK, ni les autorités de ses contrats.

## Module et données

- Module additif `src/dik/ku5_lexical.py`, tests `tests/test_ku5_lexical.py`. Contrat local : [KU5_LEXICAL_CONSULTATION.md](KU5_LEXICAL_CONSULTATION.md). Réutiliser les ressources et le registre de génération épinglé avant toute extraction.
- KU4-B : 46 542 Q ciblés dans l'union des périmètres, 46 541 trouvés, 1 non localisé. Les observations issues du dump et des index locaux sont distinctes d'une validation de correspondance. L'absence dans un dump ne signifie pas absence universelle.
- KU4-C : preuves lexicales attestées et observations/revues, sources WordNet/Cygnet/OMW et contexte Kaikki, conservées séparément. KU4-D2 : extractions Kaikki candidates avec rejets/quarantaines ; KU4-D3 : projections de revue. Une ancre de lemme, un sens ou une observation n'est pas une admission.

| Périmètre KU5-A | Konstellation | Light |
|---|---:|---:|
| Q consultés | 40 098 | 7 584 |
| Observations candidates | 171 858 | 65 329 |
| Entrées brutes référencées | 110 164 | 40 991 |
| Localisateurs en quarantaine | 2 | 3 |

Ces compteurs ne sont pas additifs entre lecteurs : 1 140 Q se recoupent. Les sens, entrées et notions ne doivent pas être confondus. Les sept classes de revue ont été échantillonnées, les fragments KU4-C et SHA-256 SQLite contrôlés, `quick_check` OK pour les deux lecteurs. La chaîne présente les statuts d'origine et les langues réelles, sans créer une définition native à partir d'un glossaire externe ni inventer de traduction. Les six langues prioritaires sont fr/en/es/it/fi/de ; les profils existants de diK et les autres langues ne sont pas remplacés.

## Consommation et maintenance

La consultation privée est explicitement opt-in. Le compositeur du Pack d'intégration utilise le registre diK par référence, sans copier ou muter le dictionnaire natif. Les index privés, fragments, bases et journaux restent hors des artefacts à publier. Réutiliser les générations KU4/KU5-A et leurs preuves ; ne pas relancer l'acquisition pour simplement ouvrir les lecteurs. Le point d'entrée industriel `KOA-PRIVE.ps1 -Action audit` (chemin exact dans le rapport KU9 local) contrôle l'intégrité des dépendances. Un changement de données exige une nouvelle qualification ; l'outil FTS5 ne reconstruit pas automatiquement les projections lexicales en amont. Il ne remplace pas le dictionnaire, le processus d'admission ni les verrous normatifs diK.

**Preuves :** `KOA-KU5A-RAPPORT-20261208-191150-a8e719ac.zip` (SHA-256 JSON `9d91bb0c24fcf29ed124b0e18a0fd555eaadf6977da480ba39621e09320967d9`) ; `KOA-KU9-RAPPORT-20261211-195702-c0b9954f.zip` (SHA-256 JSON `b6cd4764955c775329cf4573cc1d0ed142a0d831680318cd8df35e1b91b711c6`). Aucun droit de redistribution ni équivalence sémantique nouvelle n'est accordé. Ne pas publier les données, rapports bruts ou chemins privés. Aucun changement de rôle d'Arketype ou d'Ariane.
