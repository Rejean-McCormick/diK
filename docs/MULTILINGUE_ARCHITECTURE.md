<!-- koa-sentient-linguistic-20261221:begin -->
> **Cap linguistique — 21 décembre 2026 (cible candidate).** Autorité lexicale; consultation et qualification des identités lexicales, formes, sens, preuves et correspondances. Pas un analyseur de phrases. Consulter [l’intégration et l’état réel](SENTIENT_LINGUISTIC_INTEGRATION.md) et [les routes de navigation IA](ai/SENTIENT_LINGUISTIC_NAVIGATION.md) avant toute nouvelle intervention sur ce sujet. Réutiliser les générations V6/R4–R7 existantes et leurs interfaces de lecture, sans compiler ni transformer automatiquement un Q/P en identité canonique.
<!-- koa-sentient-linguistic-20261221:end -->

> **État de référence — 2 décembre 2026 :** [reprise courante](ai/START_HERE.md). Alpha7 (637 codes en réserve, profil 80 compilé) et fédération R1–R5 en place. R4/R5 construits sur Windows; totaux définitifs à recevoir. Ne pas recompiler. Les observations candidates ne sont pas des admissions; protection physique et intégration production restent des gates distincts.

> **Fédération R1–R5 :** [synthèse opérationnelle](FEDERATION_LINGUISTIQUE_R1_R5.md) · [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md). Les états datés ci-dessous restent historiques; R4/R5 sont des index candidats construits, pas une nouvelle release ni une activation du canon.

# diK — architecture multilingue

**Guide de développement — système cible achevé.** Ce document spécifie le fonctionnement de ce dépôt, indépendamment du niveau d’implémentation actuel. Le registre [CODE_A_METTRE_A_JOUR_MULTILINGUE.md](CODE_A_METTRE_A_JOUR_MULTILINGUE.md) sépare les travaux et vérifications; les preuves et contrats historiques restent valides dans leur périmètre. Référence inter-dépôts : kOA Digital Ecosystem, `docs/2-Technical-Reference/40-integration/multilingual/ARCHITECTURE_MULTILINGUE_REFERENCE.md`.

## Rôle et frontières

**Autorité lexicale partagée.** Possède la réserve lexicale exhaustive Q/P, les dictionnaires matérialisés à la demande, la fédération et la résolution. Fournit libellés, alias, descriptions, provenance, statuts et mesures séparées; maintient L/S/F distincts.

Interfaces et partenaires : Wikidata, EncyKlopedia, Kristals, Framework, Konstellation, SemantiK, Spek. Ces liens sont logiques; aucun couplage réseau ou appel direct à tous les systèmes n’est imposé. Les contrats propriétaires, épinglés et adaptés explicitement, régissent les échanges.


Wikidata est la fondation lexicale universelle, pas un complément à une liste de Kristals. Le référentiel contient toutes les identités Q/P du snapshot, y compris celles sans libellé. Les numéros Wikidata se projettent dans l'espace réservé à cet alignement (`Q5 ↔ KQ5`, `P31 ↔ KP31`), selon le contrat propriétaire; `(namespace_id, semantic_id)` demeure l'identité complète. Un ancien KQ/KP ayant le même numéro dans un autre espace n'est pas automatiquement équivalent. KA/KS, assertions, valeurs et liens restent sous autorité Kristal. Redirections, suppressions et révisions sont des événements versionnés; les correspondances historiques acceptées, exactes et typées sont réutilisées. Une éventuelle migration est explicite et réversible.

Le dump local BZIP2 est extrait **une seule fois par snapshot**, toutes langues, dans une réserve compressée permanente par code exact. Les dictionnaires SQLite sont matérialisés à la demande (un par code plus registre commun), d'abord 6, 14, 80 ou toutes. La réserve subsiste après compilation; aucun nouveau parcours du dump pour une extension après validation complète. L/S/F sont des objets distincts de Q/P, avec liens de sens/lexèmes/formes et provenance. Les enrichissements et préférences natives sont séparés du miroir immuable; les libellés existants ne sont jamais écrasés silencieusement. La fédération réutilise V5.7/V5.8, Wiktionary/Kaikki, UniMorph, GF et les ressources EncyKlopedia attestées; aucun nouvel achat/téléchargement ni modèle IA local par défaut. ChatGPT ne complète que les lacunes et ambiguïtés réelles. Droits de redistribution distincts des preuves lexicales.

Stockage local : D: sources; W: copie vérifiée du dump, réserve et SQLite fermés; C: NVMe transactions, catalogue et atelier d'une langue à la fois. Contrôles de volumes, lots scellés, SHA-1 source, SHA-256 trames et sorties, reprise, réserve d'espace et audit. Relecture du préfixe compressé si interruption avant extraction complète. Aucun SQLite actif en écriture sur USB. Catalogue et sources sauvegardés; pas de suppression des anciennes données ni garantie de réparation matérielle. La copie W: alpha5 est réutilisée; les dérivés alpha7 sont indépendants des générations antérieures.


## Contrat multilingue commun

**La langue est une représentation, pas une identité.** Les objets, assertions, rôles, règles, références et autorisations gardent les mêmes identifiants et révisions lors d’un changement de langue. Les applications distinguent : (1) locale d’interface et messages, (2) langue des connaissances et termes (diK), (3) langue des textes sources, (4) langue de réalisation grammaticale ou éditoriale (SemantiK/GF/Spek). Ces quatre dimensions peuvent différer. Les libellés d'interface propres à un produit restent dans ses ressources i18n, non dans un dictionnaire sémantique concurrent.

Les profils sont **6 langues** (`fr en es it fi de`), **14 langues** (les six + `nl sv da no nn et af pt`), **80 langues** (sélection configurable) et **Toutes les langues**. Les profils applicatifs sont des engagements explicites par surface, pas des plafonds techniques. Une application peut consommer plus de langues si son contrat, ses ressources et ses gates le permettent. Les profils de compilation de diK ne portent pas les noms des applications. `mul` est hors quota, `nb` est un code auxiliaire de `no` et `nn` reste distinct. Les variantes et systèmes d'écriture sont conservés; le code source exact et la locale normalisée autorisée restent traçables. UTF-8, BCP 47 pour les locales applicatives, gestion du sens d'écriture, formatage des nombres/dates/unités, tri et recherche adaptés; ne jamais utiliser la forme normalisée comme preuve d'identité.

Pour une référence sémantique, l'adaptateur diK résout : libellé exact préféré selon la politique de provenance → variante autorisée (dont `no`→`nb`, `mul` uniquement si générique applicable) → `en` en italique dans un affichage non anglais → absence explicite. Le résultat conserve identité complète, révision, langue demandée, langue effective, mode, type de valeur, provenance, statut et droits. La présence d'un alias ou d'une description ne vaut pas libellé préférentiel. L'anglais de repli n'est jamais stocké comme traduction locale. Une ressource non compilée, un accès refusé, une indisponibilité E/S et une véritable lacune ne sont pas synonymes. Les valeurs structurées (dates, mesures, coordonnées, références, identifiants, `novalue`/`somevalue`) ont leur propre rendu; on ne leur invente pas des mots. Le repli lexical ne s'applique pas aux phrases ou documents entiers : une réalisation absente bloque sa publication ou apparaît explicitement indisponible.

Les textes attestés, curatés, reconstruits, candidats et générés restent distincts; liens exacts de même sens réutilisables sans revue répétitive, homographes non assimilés. Les clés de cache et manifests épinglent identité, révisions, langue, politique, périmètre et version du dictionnaire. En mode public ou hors ligne, utiliser une projection autorisée, minimale, immuable; aucun accès direct à une base privée et aucune publication implicite. Les identifiants d'erreur, les décisions de sécurité et les calculs sont indépendants de leur formulation humaine.

## Critères d’acceptation du dépôt

Tester ajout de langue sans dump, priorités de résolution, collisions namespaces, licence, cache révisionné, absence versus erreur I/O.

Les ressources et tests de qualification de chaque langue sont indépendants; les tests de contrat ne certifient pas à eux seuls une langue ni une release.

## Documents propriétaires à lire

- `AGENTS.md`
- `README.md`
- `docs/ai/AI_CONTEXT.md`
- `docs/ai/INDEX.md`
- `docs/ARCHITECTURE_CIBLE_V6.md`
- `docs/ai/MULTILINGUAL_ALIGNMENT_2026-11-26.md`
- `docs/docs/02_ARCHITECTURE.md`
- `spec/diK-1.0/contracts/README.md`
- `spec/diK-1.0/docs/09_ARCHITECTURE.md`
