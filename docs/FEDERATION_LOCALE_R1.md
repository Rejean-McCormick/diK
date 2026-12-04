# diK — Fédération locale R1 (candidat, 2026-12-01)

Complément de `ai/START_HERE.md`, `inventory/PATRIMOINE_LOCAL_DIK_2026-12-01.md`, `FEDERATION_CYGNET_CILI_OEWN_V6.md` et du contrat V5.9. Lot exclusivement additif : aucune modification de V5/V6, du résolveur de production, du registre canonique, de la documentation active existante, ni des données originales. Les contrats propriétaires prévalent. R1 n'est pas une admission sémantique et n'autorise aucune publication. Les composants de production sont réservés à l'autre chantier.

## Lancer une fois (PS7)

```powershell
py -3 -B 'C:\mycode\diK\diK\scripts\federation_locale_r1.py'
```

L'inventaire ciblé couvre les chemins déclarés dans le snapshot diK, EncyK V32 (`encyk_v32/config.py`, `gestionnaire_e012/ressources.py`, `encyk_v32/sources.py`), le compilateur alpha7 et les ressources externes. Pas de scan récursif des disques, ni de hash massif. Un fichier présent n'est pas une preuve d'intégrité ou de licence. Un chemin manquant reste absent. Aucun montage automatique. `--config` accepte un JSON de chemins absolus, clés définies dans `local_federation_r1.py`. Le rapport local daté dans `reports/federation-r1/` est conservé sans écrasement et un ZIP `DIK_FEDERATION_R1_*_RAPPORT.zip` est créé dans Downloads. Deux consultations témoins publiques (Q89/pomme/fr, i42257/fi) testent aussi les adaptateurs ; leurs statuts restent séparés. Un état PARTIAL signifie que l'extraction des exceptions a échoué; consulter le détail. Une dépendance PyYAML est requise uniquement pour la relecture OEWN (déjà requise par le pont précédent).

## Consultation

```powershell
py -3 -B 'C:\mycode\diK\diK\scripts\federation_locale_r1.py' --qid Q89 --term pomme --lang fr --excerpt
py -3 -B 'C:\mycode\diK\diK\scripts\federation_locale_r1.py' --ili i42257 --lang fi
```

Les résultats restent locaux (JSON affiché et enregistré, pas de ZIP d'export automatique). L'option `--excerpt` vérifie la signature historique tête/queue, la révision et le page_id avant une lecture bornée du XML. Les extraits de wikitexte anglais ne sont ni une traduction ni une preuve d'équivalence. Les arêtes compactes sont agrégées et non des déclarations Wikidata originales. `--term` interroge les V5.7 et V5.8 existants; une homographie n'est jamais une correspondance sémantique. `--qid` utilise le lecteur V6 et son propre contrat de repli. `--allow-mul` explicite. Les formes Cygnet utilisent le code source exact; pas de repli caché. Le cache existant est vérifié via `cygnet_bridge.prepare`. Il peut être créé en dehors des sources si absent. `--registry` permet de consulter un registre V5.9 existant; pour KQ/KP, fournir conjointement `--namespace` et `--semantic-id`, jamais un KQ/KP nu. Les erreurs par source sont séparées des absences de termes. Pas de recherche inverse globale dans les bases V6 (indexation par identités).

## Registre candidat et anomalies

`evidence/CYGNET_PONT_20261201_RAPPORT.zip` est le rapport réel reçu, intact (12 620 liens; 12 616 REVIEW_REQUIRED, quatre BLOCKED_FOR_REVIEW; zéro accepté). R1 relit les blobs Git du commit OEWN précis, vérifie leurs SHA256 et reconstruit les 627 + 114 rejets avec valeur brute, chemin, synset, ILI et empreinte. Toute liste de QID explicites reste un ensemble de candidats bloqués, pas une équivalence. Les valeurs inconnues restent brutes. Aucun offset PWN n'est assimilé à un offset OEWN pour inventer un ILI. Les QID absents sont sondés dans V6 et le compact EncyK (même dump, pas preuve historique indépendante). Les générations R1 peuvent être consultées par `--generation <report.json>`; les nouveaux liens restent bloqués. Les trois hypothèses de remplacement évoquées en conversation ne constituent pas des preuves et ne sont pas codées. Aucun remplacement automatique.

Pour les quatre QID, acquérir explicitement une réponse officielle (dans PS7, hors mode de lecture) :

```powershell
$raw=Join-Path $env:USERPROFILE ('Downloads\DIK_REDIRECTS_'+[guid]::NewGuid().ToString()+'.json'); Invoke-WebRequest -Uri 'https://www.wikidata.org/w/api.php?action=query&redirects=1&format=json&titles=Q4210000%7CQ2775569%7CQ12547146%7CQ2909080' -MaximumRedirection 0 -OutFile $raw; py -3 -B 'C:\mycode\diK\diK\scripts\federation_locale_r1.py' --redirect-response $raw
```

Le programme réutilise `redirect_sources.extract_api_redirects`, conserve les octets bruts et JSONL, rejette cycles, vérifie la cible terminale dans V6, sans changer aucun identifiant. Réponse actuelle et snapshot de septembre 2026 ne sont pas la même génération; absence de redirection ne signifie ni suppression ni fusion. Aucune requête réseau implicite. Le hash local n'authentifie pas seul l'origine.

## Limites et suites

R1 fournit une couche candidate réutilisable et une CLI, pas un résolveur global de production ni une nouvelle UI graphique. L/S/F, OMW, GF, UniMorph, Kaikki bruts, V5.24, UNESCO et autres index sont localisés mais leurs adaptateurs de consultation spécialisés ne sont pas tous raccordés. Aucune fusion ou admission de licence/sens. Les fichiers d'inventaire déclarés n'ont pas été ouverts sur Windows par les tests Linux; tests synthétiques positifs/négatifs et relecture du rapport réel. La protection physique et la qualification de bout en bout restent à confirmer. Intégrer les résultats à `START_HERE.md` après exécution et synchronisation avec la production, sans écraser les modifications concurrentes.


## État constaté — 2 décembre 2026

Rapport R1 reçu : 49 ressources présentes (métadonnées), 741 exceptions détaillées, 1 267 nouvelles observations. R2 les a regroupées avec les 12 620 observations initiales. Ne pas relancer R1 par défaut. Voir [synthèse R1–R5](FEDERATION_LINGUISTIQUE_R1_R5.md) et [bilan courant](ETAT_OPERATIONNEL_2026-12-02.md).
