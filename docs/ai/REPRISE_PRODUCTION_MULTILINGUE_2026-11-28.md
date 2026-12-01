> **Archive historique — non prescriptive pour la reprise actuelle.** Consulter [le point d’entrée courant](START_HERE.md). Le contenu daté ci-dessous est conservé comme preuve de son époque.

# diK — Reprise production multilingue (28 novembre 2026)

> **Cible V6 actualisée le 29 novembre 2026.** Toutes les identités Q/P, 80 langues à sélectionner + `mul`, une base par langue, extraction locale résiliente. Lire [architecture](../ARCHITECTURE_CIBLE_V6.md), [reprise IA](../ai/REPRISE_DIK_V6_2026-11-29.md) et [état opérationnel](../ETAT_OPERATIONNEL_2026-11-29.md) avant de développer. Les 6/14 langues restent les profils applicatifs ; les contrats propriétaires en vigueur restent applicables. Les états antérieurs sont historiques.


## Reprise obligatoire / Required starting point

Avant de proposer du code, lire la fiche C0 de reprise de la production multilingue, puis les points d'entrée propriétaires ci-dessous. Rechercher les recettes, registres, profils, adaptateurs et preuves existants; exécuter le parcours natif pertinent sur une copie privée; ne modifier que la lacune démontrée. Ne pas recréer un moteur, une bibliothèque de templates, un lexique ou un orchestrateur. Distinguer existence, exécution technique, fidélité sémantique, qualification linguistique et autorisation de publication. Les résultats datés ne prouvent pas l'état du checkout courant. Les contrats propriétaires restent applicables; ne pas ajouter de verrouillage de versions/empreintes ou de validation exhaustive au développement quotidien.

C0 (coordination, pas autorité runtime) : `C:\mycode\kOA_Digital_Ecosystem\kOA_Digital_Ecosystem\docs\2-Technical-Reference\40-integration\multilingual\RESUME_PRODUCTION_2026-11-28.md`.

## Parcours existants

- `docs/docs/30_SEMANTIK_GF_HANDOFF_V09.md`, `src/dik/gf_handoff.py`, `src/dik/semantik_handoff.py`. Chaîne native `world lexemes-import`, `lexemes-audit`, `gf-handoff`, `gf-audit`, `semantik-knowledge`, `semantik-knowledge-audit`. L'export knowledge-only ne constitue pas un lexique GF approuvé.
- Defluens possède déjà l'atelier de transfert lexical (`docs/DEFLUENS_v0.9.0_DIK_LEXICAL_INTEGRATION.md` dans son dépôt). Spek possède `scripts/pont_dik_semantik.py`. Rechercher les lexèmes/observations existants dans le World avant d'en créer ou traduire. Ne pas convertir un label en identité L/S/F ou KQ/KP/KA par inférence.
- Agriculture : 58/58 libellés historiques FR/EN réconciliés via les référents v8 et migration v11; 96 KA conservées. Les couches candidates ont résolu 71/205 FR et 58/205 EN dans la vue (labels, non lexèmes diK). Les entrées grammaticales privées ont permis 192 réalisations, mais le raccordement réel des L/S/F et des paradigmes reste ouvert. Utiliser les exports natifs; ne pas remplacer le catalogue actif sans revue.
