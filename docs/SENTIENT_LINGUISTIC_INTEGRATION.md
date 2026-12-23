<!-- koa-lexical-patrimony-20261223:begin -->
> **Actualisation linguistique — 23 décembre 2026.** Les bases R4–R7, V5.24.4 et V6 Alpha7 sont physiquement retrouvées; ne pas les recompiler. Le rapport R6/R7 apporte les compteurs réels; seule la couverture inverse V6 exhaustive reste à compléter sous conditions. Lire [le guide du patrimoine lexical et des compléments](ai/RESSOURCES_LEXICALES_LOCALISATION_ET_USAGE.md) avant ce chantier. Les contrats propriétaires, verrous, pins et décisions explicites restent prioritaires. Aucun build, test terrain, admission, activation ou publication n’est déclenché par cette note.
<!-- koa-lexical-patrimony-20261223:end -->

# diK — intégration du système linguistique kOA

**Statut : orientation candidate de reprise, 21 décembre 2026.** Cette page complète les documents existants; elle ne remplace ni les contrats propriétaires, ni les pins, ni les preuves et états historiques. Aucun nouveau runtime, contrat wire ou admission livré ici.

## Responsabilité

Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases.

## État documenté

V6 alpha7 : 121 766 444 Q + 13 929 P (snapshot du 22 septembre 2026), 637 codes en réserve, 82 codes compilés dont mul/nb, 83 SQLite avec registre. Rapports documentaires, pas relecture physique. V6/R7 ML6 et R4 terme→formes/sens implémentés; aucun raccord SenTient opérationnel attesté.

## Travaux et frontière de consommation

Réutiliser `dik.wikidata_v6.Collection` pour Q/P explicites; `dik.capitalisation_r4.query(dest, term=..., lang=..., limit=...)` pour forme/lemme et liens de sens possibles. Le rapprochement par lexème conserve les sens candidats, pas un sens de forme prouvé. Respecter le plafond et `truncated`. R5 qualifie les attestations par sens, R6 consolide, R7 consulte, `dik.private_lexical.resolve_reference` + `select_observation` expose les observations ML6 (fr/en/es/it/fi/de). `dik.admission_r7.open_book` par défaut lecture seule, générations vérifiées. Le CLI `developper_dik_r7.py` peut initialiser/insérer des décisions même en consultation : ne pas l'utiliser comme moteur strict en lecture seule.

GF : `dik.linguistic_federation_r3.gf` documente les déclarations sources GF WordNet, offsets WN3.1 versionnés; ce n'est pas une compilation. `dik.gf_handoff` et `dik.semantik_handoff` exportent des observations candidates sans liaison GF automatique. WordBench qualifie les fonctions et paradigmes. KU5-A/KAikki/UniMorph/Harvester/Cygnet : préserver statut, source, droits, langue, portée; aucune admission automatique. Les références Q/P ne deviennent pas des identités canoniques Kristal par préfixage; la projection KQ/KP du compilateur est dans le namespace réservé wikidata. Ne jamais réextraire ni recompiler par défaut.

## Invariants de reprise

- **Cap :** texte → interprétation sémantique candidate (SenTient) → validation par les propriétaires → Kristal → plan et réalisation (SemantiK Architect / GF). Le parcours direct Skope/Kristalizer et les voies EncyK assistées par IA restent distincts et valables. SenTient est facultatif pour une source déjà structurée.
- **Profil strict candidat :** aucune inférence par modèle entraîné à l'exécution (pas de LLM, embeddings, classifieur neuronal, classement appris). Ressources externes produites par des méthodes statistiques : observations avec provenance et politique explicite, jamais vérité ni sélection implicite; leur admission reste à décider. IA de développement et moteur d'exécution sont distincts.
- Une forme, un lexème, un sens, une fonction GF, un synset/ILI et un Q/P sont des identités distinctes. KQ/KP exige son namespace et le contrat autorisé; l'espace projeté `wikidata` ne crée aucune équivalence dans un autre namespace. KA/KS et valeurs demeurent sous autorité Framework/producteur. Aucun rapprochement par chiffres, similarité, score ou traduction seul.
- Ne pas masquer ambiguïtés, absence, recherche tronquée, déclarations non vérifiées, fallback affichage, modalité, négation, temporalité ou provenance. Un repli anglais de diK n'est pas une traduction grammaticale de la langue demandée.
- Réutiliser ressources et reçus existants. Ni appel réseau implicite, ni recompilation globale de diK, ni nouveau dump, ni activation RuntimeSet, ni écriture canonique, ni publication/push. Une action autorisée suit les contrats et tests du propriétaire.
- Ne jamais annoncer une capacité opérationnelle ou une certification depuis un plan, une fixture ou une sélection de langues. Conserver les anciens contrats, preuves, historiques et versions dans leur périmètre; toute évolution incompatible nécessite une décision du propriétaire.

## Consulter les autorités

- Vue d'ensemble : `kOA-Digital-Ecosystem : docs/2-Technical-Reference/40-integration/multilingual/SENTIENT_LINGUISTIC_ARCHITECTURE.md` (résoudre le dépôt via C0; ne pas supposer un chemin Git/branche).
- Navigation IA locale : [guide de reprise IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md).
- Dépôts partenaires : SenTient, GF_Wordbench, EncyKlopedia, Skope, SemantiK-Architect. Leurs guides `docs/SENTIENT_LINGUISTIC_INTEGRATION.md` (`Docs/` pour SenTient) décrivent leur propre frontière.

### Sources locales (documents existants, contrats propriétaires conservés)

- [docs/ai/USAGE_C1.md](ai/USAGE_C1.md)
- [docs/ai/START_HERE.md](ai/START_HERE.md)
- [docs/ARCHITECTURE_CIBLE_V6.md](ARCHITECTURE_CIBLE_V6.md)
- [docs/MULTILINGUE_ARCHITECTURE.md](MULTILINGUE_ARCHITECTURE.md)
- [docs/DIK_GUIDE_MAITRE_RESOLUTION_LOCALE.md](DIK_GUIDE_MAITRE_RESOLUTION_LOCALE.md)
- [docs/LECTURE_ALPHA7_DIK.md](LECTURE_ALPHA7_DIK.md)
- [docs/FEDERATION_LINGUISTIQUE_R1_R5.md](FEDERATION_LINGUISTIQUE_R1_R5.md)
- [docs/DICTIONNAIRE_R7.md](DICTIONNAIRE_R7.md)
- [docs/docs/30_SEMANTIK_GF_HANDOFF_V09.md](docs/30_SEMANTIK_GF_HANDOFF_V09.md)
- [docs/ai/REFERENCES_EXTERNES_2026-11-30.md](ai/REFERENCES_EXTERNES_2026-11-30.md)
