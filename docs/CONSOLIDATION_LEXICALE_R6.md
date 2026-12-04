# diK V6 — Consolidation lexicale R6

## Contrat et état

R6 dérive un index compact de **R4 et R5 déjà construits**, sans extraction ni modification des bases. Les rapports et empreintes R4/R5 sont vérifiés avant construction; la génération R6 porte un manifeste et un SHA-256. R6 conserve le socle Wikidata Q/P comme référentiel et les identités L/S/F, CILI et WordNet distinctes. Aucune mutation de l'identité canonique, approbation de traduction ou autorisation de publication.

R5 s'est exécuté sur le poste Windows selon le journal utilisateur du 2 décembre 2026 (index `r5-d1334fa30486429299d5375b`). Le rapport détaillé R5 n'a pas été reçu à la préparation de R6. R6 le lit et l'embarque dans son rapport; les totaux réels seront donc calculés localement.

### Sources et portée

- Construction : toutes les surfaces des déclarations natives P5137 de R4/R5 qui ont une cible Q canonique, y compris celles en révision, et toutes les formes Cygnet raccordées. Groupement **exact** par QID, code de langue, surface, sans NFKC, changement de casse ni fusion des sens. Les compteurs dénombrent les preuves sources, pas les mots uniques. Les preuves originales restent dans R4/R5 et sont consultables via jointure en lecture seule; elles ne sont pas dupliquées dans R6.
- Priorisation : tous les couples de `supply` R5, avec état du libellé direct V6 et nombres de surfaces par statut. Ne pas assimiler ce périmètre à l'ensemble des Q/P x 80 langues, ni la présence d'un candidat à une traduction approuvée.
- Consultation par Q/P : état et libellé direct V6 vérifiés en direct; affichage de repli V6 séparé. `no` peut afficher `nb` via V6 et consulter les observations `nb` séparément; `nn` est distinct. `mul` opt-in; l'anglais en italique est seulement un repli. Une ressource non compilée ou une identité absente n'est pas une lacune linguistique.
- R4/R5 : preuves P5137 natives, états de qualification, preuves CILI et identifiants Cygnet avec forme et catégorie. Une attestation concerne un sens et le lemme de son lexème, pas tous les sens du lexème ni une traduction homologuée.
- `--context` : réutilise R1 et R3 en lecture seule pour V5.7, V5.8, Harvester (Kaikki/UniMorph/Wikidata), OMW et GF. Les recherches par mot nécessitent une ancre exacte dans la langue demandée (`--term` explicite, libellé direct V6 ou attestation native / forme externe unique comme ancre de recherche, jamais traduction approuvée). Aucun anglais de repli comme pivot. GF est consulté comme source, pas exécuté. Les résultats contextuels restent des observations, pas une preuve d'identité; les plafonds et erreurs restent visibles. La provenance Cygnet est récupérée à partir du cache vérifié R4, sans le reconstruire; la vérification des empreintes peut prendre du temps.
- `--namespace` : lecture optionnelle des observations V5.24 liées à `wid` **explicite** dans ce namespace, via le lecteur existant. La provenance JSON objet ou liste est préservée. Aucune déduction KQ/KP à partir des chiffres, aucun classement universel d'une entrée de projet.
- Les sources OMW, GF, V5.7/V5.8, Harvester et V5.24 sont consultées **à la demande**, pas recopiées ni balayées massivement lors de la construction. Les files ne prouvent pas une lacune mondiale. Aucun accès réseau. Les 613 dossiers multiples et 117 ILI absents restent consultables dans R5. Pas de changement dans les modules de l'autre chantier.

## Exécution

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\consolider_dik_r6.py"
```

Index : `%LOCALAPPDATA%\Kristal\diK\federation-r6\r6-<sha R5 tronqué>` (1 Gio libre minimum, configurable `--output-root`). Réinstallation et réexécution idempotentes; une génération divergente est refusée. Rapport `DIK_CONSOLIDATION_R6_*_RAPPORT.zip` dans Downloads. Il inclut les statistiques R4/R5 exactes, et les manifests R4/R5/R6, pas les grandes bases.

```powershell
py -3 -B "C:\mycode\diK\diK\scripts\consolider_dik_r6.py" --qid Q89 Q1373245 --lang fr fi --context --export
py -3 -B "C:\mycode\diK\diK\scripts\consolider_dik_r6.py" --review-batch --lang fr en es it fi de nl sv da no nn et af pt --priority NATIVE_ATTESTATION_AVAILABLE --limit 100
py -3 -B "C:\mycode\diK\diK\scripts\consolider_dik_r6.py" --review-batch --lang fi --priority EXTERNAL_REVIEW_AVAILABLE --limit 100
```

Les files retournent `next_after` (ordre QID textuel stable), à fournir à `--after` pour la page suivante. Les preuves/surfaces sont plafonnées; si `truncated`, utiliser une consultation ciblée. Les priorités sont `NATIVE_ATTESTATION_AVAILABLE`, `EXTERNAL_REVIEW_AVAILABLE`, `NATIVE_REVIEW_AVAILABLE`, `DIRECT_V6_NOT_COMPARABLE`, `NO_SURFACE_IN_R4_R5`. Une liste de demandes explicites JSON `[ {"qid":"Q89","locale":"fr","term":"pomme"} ]` peut être passée avec `--requests` (100 couples par appel, limite de taille, aucune extraction). Les exports de consultation contiennent des termes et preuves; ne partager que les dossiers autorisés.

Bibliothèque Python : `dik.consolidation_r6.consult`, `review_batch`, `open_index`, `verify`. R6 ne remplace pas le résolveur de production. Aucun choix automatique en cas de conflit. Pour une preuve externe, utiliser les références de ligne et consulter la provenance détaillée; les licences demeurent à qualifier avant publication.

## Étape suivante

Admettre les enrichissements avec décisions traçables, puis fournir une API de consommation partagée et mesurer les besoins dans des périmètres explicites. Compléter par ChatGPT uniquement les dossiers réellement non résolus après consultation des ressources pertinentes. Ne pas redécompresser Wikidata ni reconstruire les index R4/R5. Préserver les contrats existants et coordonner le branchement avec le chantier production.

Tests locaux sous Linux : fixtures R4/R5 et lecteurs existants. La construction intégrale sur les données Windows reste à exécuter. Les tests R6 ne constituent pas une nouvelle qualification physique des 83 bases V6.
