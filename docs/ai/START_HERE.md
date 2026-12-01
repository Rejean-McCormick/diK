# diK — START HERE / Reprise courante

**État au 1 décembre 2026**, basé sur `znapshot_diK_12011403.zip`, le rapport final alpha7 et le rapport d'installation R2. Cette page est la porte d'entrée unique du contexte courant, non un nouveau contrat normatif. Les règles propriétaires, Framework pins et locks prévalent.

## Situation à retenir avant toute intervention

- diK est un dictionnaire sémantique universel local, indépendant des Kristals et des langues. Wikidata Q/P est son socle lexical; les KQ/KP des graphes restent namespacés et autorisés. Le numéro peut correspondre dans l'espace réservé; aucune fusion ni réécriture d'identités historiques. L/S/F distincts.
- Alpha7 a terminé : 121 780 373 Q/P, 637 codes en réserve, 80 langues + `nb` et `mul` compilées, 83 fichiers avec registre. Réserve 29,74 Go, SQLite 163,84 Go (décimal). 3,81 milliards de lignes entité/langue en réserve, pas de mots uniques. Aucune relance du dump pour ajouter une langue de cette génération.
- Les profils sont 6, 14, 80, Toutes et sélection libre; pas de nom d'application. Une base par code, registre commun, réserve permanente. Les 555 codes non compilés sont disponibles. La langue demandée est première, `no` peut utiliser `nb`, `nn` distinct, `mul` si applicable, anglais en italique en repli (jamais une traduction locale). Les valeurs structurées et display-only sont distinguées.
- Le package Python est `1.0.0a16` dans ce snapshot; génération de données `6.0-alpha7`. Les lecteurs `wikidata_v6.py`, `operational_v5.py` et le résolveur collectif existent. Les tests documentés sont ciblés; la qualification sur les bases réelles Windows reste ouverte.
- Protection R2 installée (8 fichiers). Aucun rapport d'exécution backup/audit reçu. Fermer le compilateur avant protection. Ne pas annoncer sauvegarde ou intégrité globale sans reçu. C: atelier transactionnel, W: réserve et fichiers fermés, D: sources et destination de sauvegarde (déconnexions historiques).
- Cygnet acquis et audité (50 codes); ses références de provenance orphelines et droits individuels doivent être traités. English WordNet cloné; mappings à vérifier sur la révision locale. Pas de nouvelle extraction ou téléchargement massif si une ressource existe déjà.

## Ordre de lecture

1. [AGENTS](../../AGENTS.md), [contrats propriétaires](../../spec/diK-1.0/AGENTS.md), [FRAMEWORK-PIN](../../FRAMEWORK-PIN.md) : impératifs, namespace, preuves et autorité.
2. [État opérationnel](../ETAT_OPERATIONNEL_2026-12-01.md) et [rapport détaillé](../evidence/alpha7-20261201-summary.json) : chiffres et fichiers réellement déclarés.
3. [Architecture cible](../ARCHITECTURE_CIBLE_V6.md) et [architecture multilingue](../MULTILINGUE_ARCHITECTURE.md) : vision et frontières.
4. [Patrimoine courant](../inventory/PATRIMOINE_LOCAL_DIK_2026-12-01.md) et [étude des références](REFERENCES_EXTERNES_2026-11-30.md) : chemins, versions, droits, provenance, limites.
5. [Lecteurs V6 et V5.24](../LECTURE_ALPHA7_DIK.md), [registre de travaux](../CODE_A_METTRE_A_JOUR_MULTILINGUE.md), [roadmap courante](../ROADMAP_V6.md) : reprendre le code existant.

## Première intervention utile

Si aucun rapport de protection n'est disponible, lancer après fermeture du compilateur (une seule instance) :

```powershell
py -3 -B "C:\mycode\diK\Compilateur_Wikidata_V6\proteger_alpha7.py" --mode both
```

Puis qualifier la lecture réelle, sans modifier les bases :

```powershell
$env:PYTHONPATH = 'C:\mycode\diK\diK\src'
$V6 = 'W:\diK\wikidata-base-v6-alpha7\sha1-c5bfd59f16c6cdf906ead1190d99729108e961be'
py -3 -m dik world v6-lookup --collection $V6 --id Q5 Q2 P31 --locale fr en es it fi de
```

Pour les KQ/KP, utiliser les profils d'authoring ou manifests projet explicites et `dictionaries resolve-batch --v5-db ... --v6-collection ...` selon [la recette native](../LECTURE_ALPHA7_DIK.md). Ne jamais traiter un Q/P externe comme KQ/KP sans contrat/mapping accepté.

## Continuité

Mettre à jour l'état opérationnel, les preuves et la roadmap après chaque jalon; faire pointer START_HERE et AGENTS vers le dernier état. Les ADR, specs, preuves, anciens plans et locks sont historiques ou normatifs selon leur statut; ne pas les réécrire pour faire disparaître un écart. Les anciens points d'entrée sont des redirections; leurs copies exactes sont dans `archive/2026-12-01/`. DocServer lit C0 et exporte les dépôts déclarés; les projets tiers sont des références, pas des applications kOA. Ne pas transmettre de secrets ou données privées.

Aucune opération réseau implicite, aucun LLM local, aucune publication automatique. Distinguer rapport utilisateur, code observé, tests synthétiques et qualification réelle. Livrer des overlays vérifiés avec sauvegardes, commande PS7 et limites explicites.

## Qualification des lecteurs sur Windows

Le protocole [QUALIFICATION_LECTEURS_V6](../QUALIFICATION_LECTEURS_V6.md) et `scripts/qualifier_lecteurs_v6.py` exercent les lecteurs existants sans mutation ni reconstruction. Rapport d'exécution réelle attendu; ne pas assimiler cette qualification par sondage à l'audit physique ni annoncer une couverture exhaustive des langues. Les agrégats de trois parcours sur des Kristals permettent de mesurer l'apport V6 et V5.24 avant toute interface de consommation ou extension fédérée.
