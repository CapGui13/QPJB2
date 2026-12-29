# Nouveau parcours QPJB2 — candidat V4.8

**Ne pas publier ce dossier ni fusionner la branche sans validation explicite de GC.** V100 reste la production ; V107 reste en réserve. La racine V100 est conservée à l'identique sur cette branche. Le nouveau programme ne dépend pas de l'ancien monolithe ni de ses banques.

- 90 des 95 séances du programme V3 (94,7 % du parcours ; niveaux 1 et 2 complets : 25/25 chacun ; niveau 3 : 20/20 ; niveau 4 : 20/25).
- Séances 1–85 de V4.7 exactes ; séances 86–90 nouvelles.
- 1013 questions principales, 361 remédiations. Mode test par défaut, distinct de la progression élève.
- Interface reprise des valeurs QPJB actuelles (tokens, table S/O/N/E, axes, typographie avec polices locales de repli).
- Registre des accords et réserves : [ACCORDS.md](ACCORDS.md). Programme complet : [PROGRAMME.md](PROGRAMME.md). Preuves : [RAPPORT.md](RAPPORT.md), [qa](qa).

## Ouvrir le candidat sans publication
Dans un checkout de la branche, servir uniquement le dossier `nouveau-parcours/` en HTTP local. Il suffit d'ouvrir son `index.html`. Le HTML autonome de test produit par `qa/build-standalone.py` peut aussi être ouvert hors ligne ; les navigateurs peuvent isoler le stockage pour les fichiers locaux. Le candidat ne communique avec aucun service.

Pour une **future** publication après accord, le paquet élève doit contenir exactement `index.html`, `app.js`, `data.js`, `style.css`, `qpjb-design-tokens.css`. Le dossier qa, les documents enseignant et tous les fichiers historiques restent sur le dépôt, pas dans le paquet runtime. Ne pas effacer de fichier historique et ne pas changer les anciens espaces de progression.

## Reproduire les preuves
1. Retrouver l'archive de référence **QPJB2-Encheres-V3.2-source.zip** (26/12/2026, Library), la décompresser en dossier voisin `ench-only-v32-10/`. Son `data.js` vaut SHA-256 `2876fdb31de26bbcda8db814825c3e8109a0dc0b2be3cc518bf612023f97cd29`.
2. `python qa/generate.py ../ench-only-v32-10/data.js /tmp/data-v33-reproduction.js` puis vérifier son SHA-256 contre le candidat. Cette commande regénère aussi le journal de témoins déterministe.
3. `python qa/inspect.py ../ench-only-v32-10/data.js` : vérification distincte.
4. `python qa/fingerprints.py /path/to/checkout-QPJB2-V100` : lecture d'empreintes anonymes seulement, **après** construction indépendante, sur commit `1859d69bcb9904da9f57fd56ac120a7d41bf7199` exact.
5. Avec Playwright local et Chromium headless, `CHROMIUM_BIN=/path/to/chromium node qa/recette.cjs`. Recette HTTP locale, sans appels externes, dont migration réelle depuis V3.2.
6. `python qa/build-standalone.py /tmp/QPJB2-V3.3.html`, puis `CHROMIUM_BIN=/path/to/chromium node qa/standalone.cjs /tmp/QPJB2-V3.3.html`.

Suite : construire le niveau 2 à partir de S26, en gardant les 372 mains et les décisions de V3.5, poursuivre les accords attestés avant chaque lot, avancer par blocs de cinq. Pas de QA fictive, pas de réutilisation des banques QPJB/V100, pas de PDF élèves.

## Lot V3.4 (S16–20)
Le lot précédent V3.4 comptait 20/95 séances, 216 décisions principales +76 remédiations. Les preuves et le rapport V3.3 restent conservés. [RAPPORT-V34.md](RAPPORT-V34.md) et le registre actualisé indiquent les arbitrages indispensables avant toute publication.
Pour reproduire ce lot, récupérer un checkout exact du commit V3.3 `5ca4ad77fa5b894f241bda95fe7ed6a87da2139d` ; placer son dossier `nouveau-parcours/` dans le dossier voisin `candidat/`, puis :
```sh
python qa/generate-v34.py ../candidat/data.js /tmp/data-v34-reproduction.js
python qa/inspect-v34.py ../candidat/data.js
python qa/fingerprints-v34.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v34.cjs
python qa/build-standalone.py /tmp/QPJB2-V3.4.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v34.cjs /tmp/QPJB2-V3.4.html
```
La clé de V3.4 reprenait l'état v33, ou v32 s'il était seul présent ; les originaux ne sont pas effacés. Les tests élève et bêta restent séparés.

## Lot V3.5 (S21–25)
Niveau 1 complet, 25/95 séances, 276 décisions principales et 96 remédiations. Les 292 anciennes mains sont intactes ; quatre corrigés S18/S20 ont un delta traçable, les 288 autres objets restant strictement identiques. Voir [RAPPORT-V35.md](RAPPORT-V35.md) et [ACCORDS.md](ACCORDS.md). Le nouveau stockage V3.5 archive sans crédit les anciennes décisions corrigées ; le stockage V3.4 reste inchangé.

Pour reproduire, placer le dossier `nouveau-parcours/` du commit V3.4 `5be8e3ae854b977e3faadf312b8e71edab410f27` dans le dossier voisin `candidat-v34/`, puis :
```sh
python qa/generate-v35.py ../candidat-v34/data.js /tmp/data-v35-reproduction.js
python qa/inspect-v35.py ../candidat-v34/data.js
python qa/fingerprints-v35.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v35.cjs
CHROMIUM_BIN=/path/to/chromium node qa/recette-v35-remediation.cjs
python qa/build-standalone.py /tmp/QPJB2-V3.5.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v35.cjs /tmp/QPJB2-V3.5.html
```
Ne pas publier sans accord explicite de GC.

## Lot V3.6 (S26–30)
30/95 séances, 332 questions principales +116 remédiations. Les 372 décisions V3.5 sont intégralement conservées. Regroupement du programme par niveau à l'accueil : le niveau actif s'ouvre automatiquement, les niveaux suivants restent non lançables tant que les précédents ne sont pas terminés ; l'ancien niveau se déplie pour revoir les séances. CSS d'exercice et design tokens préservés (seulement un ajout de style pour le programme à l'accueil).

Les réserves et sources sont dans [ACCORDS.md](ACCORDS.md) ; [RAPPORT-V36.md](RAPPORT-V36.md) distingue inspection, recette, et arbitrages à valider avant diffusion.
Reproduire à partir du dossier `nouveau-parcours/` du commit V3.5 `ce18f27734ad92e2e360b3af35b05d76083f0cba`, placé dans le dossier voisin `candidat-v35/` :
```sh
python qa/generate-v36.py ../candidat-v35/data.js /tmp/data-v36-reproduction.js
python qa/inspect-v36.py ../candidat-v35/data.js
python qa/fingerprints-v36.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v36.cjs
python qa/build-standalone.py /tmp/QPJB2-V3.6.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v36.cjs /tmp/QPJB2-V3.6.html
```
Aucune publication sans accord explicite de GC.

## Lot V3.7 (S31–35)
35/95 séances, 388 décisions principales +136 remédiations. Les 448 mains/décisions V3.6 sont intactes. L'interface et les styles V3.6 restent identiques. Voir [ACCORDS.md](ACCORDS.md) pour les domaines exacts et [RAPPORT-V37.md](RAPPORT-V37.md) pour les preuves et limites.
Reproduire à partir du candidat V3.6 `b3f973004bd99ecc8f10ae0ea87c3ab50b0aed7c` placé en dossier voisin `candidat-v36/` :
```sh
python qa/generate-v37.py ../candidat-v36/data.js /tmp/data-v37-reproduction.js
python qa/inspect-v37.py ../candidat-v36/data.js
python qa/fingerprints-v37.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v37.cjs
python qa/build-standalone.py /tmp/QPJB2-V3.7.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v37.cjs /tmp/QPJB2-V3.7.html
```
Ne pas publier sans accord explicite de GC.

## V3.8 · S36–40

Voir [RAPPORT-V38.md](RAPPORT-V38.md).

```sh
python qa/generate-v38.py ../candidat-v37/data.js /tmp/data-v38-reproduction.js
python qa/inspect-v38.py ../candidat-v37/data.js
python qa/fingerprints-v38.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v38.cjs
python qa/build-standalone.py /tmp/QPJB2-V3.8.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v38.cjs /tmp/QPJB2-V3.8.html
```

## V3.9 · S41–45

Voir [RAPPORT-V39.md](RAPPORT-V39.md). La recette réutilise le véritable état de V3.7 créé par la recette complète V3.8, puis joue réellement S36–40 avant la migration V3.9.

```sh
python qa/generate-v39.py ../candidat-v38/data.js /tmp/data-v39-reproduction.js
python qa/inspect-v39.py ../candidat-v38/data.js
python qa/fingerprints-v39.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v39.cjs
python qa/build-standalone.py /tmp/QPJB2-V3.9.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v39.cjs /tmp/QPJB2-V3.9.html
```

## V4.0 · S46–50, fin du niveau 2

Voir [RAPPORT-V40.md](RAPPORT-V40.md). La recette réutilise l’état authentique de V3.8 issu de la vraie recette V3.9, joue réellement S41–45 puis migre vers V4.0.

```sh
python qa/generate-v40.py ../candidat-v39/data.js /tmp/data-v40-reproduction.js
python qa/inspect-v40.py ../candidat-v39/data.js
python qa/fingerprints-v40.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v40.cjs
python qa/build-standalone.py /tmp/QPJB2-V4.0.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v40.cjs /tmp/QPJB2-V4.0.html
```

## V4.4 · S66–70, fin du niveau 3

Voir [RAPPORT-V44.md](RAPPORT-V44.md). La recette réutilise l’état authentique créé par V4.3 puis joue réellement S61–65 avant la migration V4.4.

```sh
python qa/generate-v44.py ../candidat-v43/data.js /tmp/data-v44-reproduction.js
python qa/inspect-v44.py ../candidat-v43/data.js
python qa/fingerprints-v44.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v44.cjs
python qa/build-standalone.py /tmp/QPJB2-V4.4.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v44.cjs /tmp/QPJB2-V4.4.html
```

## V4.5 · S71–75, ouverture du niveau 4

Voir [RAPPORT-V45.md](RAPPORT-V45.md) et les accords documentés. Les 1070 situations précédentes sont inchangées. La recette rejoue réellement S66–70 sous V4.4 à partir de la fixture précédemment sauvegardée, puis migre vers V4.5 et teste le niveau 4.

```sh
python qa/generate-v45.py ../candidat-v44/data.js /tmp/data-v45-reproduction.js
python qa/inspect-v45.py ../candidat-v44/data.js
python qa/fingerprints-v45.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v45.cjs
python qa/build-standalone.py /tmp/QPJB2-V4.5.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v45.cjs /tmp/QPJB2-V4.5.html
```

## V4.6 · S76–80, niveau 4

Voir [RAPPORT-V46.md](RAPPORT-V46.md) et les accords documentés. Les 1146 situations précédentes sont inchangées. La recette rejoue réellement S71–75 sous V4.5 à partir de la fixture précédemment sauvegardée, puis migre vers V4.6.

```sh
python qa/generate-v46.py ../candidat-v45/data.js /tmp/data-v46-reproduction.js
python qa/inspect-v46.py ../candidat-v45/data.js
python qa/fingerprints-v46.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v46.cjs
python qa/build-standalone.py /tmp/QPJB2-V4.6.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v46.cjs /tmp/QPJB2-V4.6.html
```

## V4.7 · S81–85, niveau 4

Voir [RAPPORT-V47.md](RAPPORT-V47.md) et les accords documentés. Les 1222 situations précédentes sont inchangées. La recette rejoue réellement S76–80 sous V4.6 à partir de la fixture précédemment sauvegardée, puis migre vers V4.7.

```sh
python qa/generate-v47.py ../candidat-v46/data.js /tmp/data-v47-reproduction.js
python qa/inspect-v47.py ../candidat-v46/data.js
python qa/fingerprints-v47.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v47.cjs
python qa/build-standalone.py /tmp/QPJB2-V4.7.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v47.cjs /tmp/QPJB2-V4.7.html
```

[Recette de livraison finale](RECETTE-FINALE.md) : exigences de la fin de cursus, à réaliser avant toute diffusion, non des contrôles déjà réussis.

## V4.8 · S86–90, niveau 4

Voir [RAPPORT-V48.md](RAPPORT-V48.md), les accords documentés et [INTEGRITE-TRANSPORT.md](INTEGRITE-TRANSPORT.md). Les 1298 situations précédentes sont inchangées. La recette rejoue réellement S81–85 sous V4.7 à partir de la fixture précédemment sauvegardée, puis migre vers V4.8. Pour reproduire la base de V4.7 utiliser la version locale exacte ou l'HTML autonome identifié ci-dessous, pas le blob data.js transporté de manière tronquée sur la branche historique.

```sh
python qa/generate-v48.py ../candidat-v47/data.js /tmp/data-v48-reproduction.js
python qa/inspect-v48.py ../candidat-v47/data.js
python qa/fingerprints-v48.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v48.cjs
python qa/build-standalone.py /tmp/QPJB2-V4.8.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v48.cjs /tmp/QPJB2-V4.8.html
```

[Recette de livraison finale](RECETTE-FINALE.md) reste à réaliser après la dernière série S91–95.
