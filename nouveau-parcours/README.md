# Nouveau parcours QPJB2 — candidat V3.4

**Ne pas publier ce dossier ni fusionner la branche sans validation explicite de GC.** V100 reste la production ; V107 reste en réserve. La racine V100 est conservée à l'identique sur cette branche. Le nouveau programme ne dépend pas de l'ancien monolithe ni de ses banques.

- 20 des 95 séances du programme V3 (21,1 % du parcours ; 20/25 du niveau 1).
- Séances 1–15 exactes de V3.3 ; séances 16–20 nouvellement construites.
- 216 questions principales, 76 remédiations. Mode test par défaut, distinct de la progression élève.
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

Suite : construire S21–25 en gardant les 292 situations existantes à l’identique, clarifier le domaine du changement de couleur et des artificielles avant les nouveaux lots, avancer par blocs de cinq. Pas de QA fictive, pas de réutilisation des banques QPJB/V100, pas de PDF élèves.

## Lot V3.4 (S16–20)
Le présent dossier est désormais candidat V3.4 : 20/95 séances, 216 décisions principales +76 remédiations. Les preuves et le rapport V3.3 restent conservés. [RAPPORT-V34.md](RAPPORT-V34.md) et le registre actualisé indiquent les arbitrages indispensables avant toute publication.
Pour reproduire ce lot, récupérer un checkout exact du commit V3.3 `5ca4ad77fa5b894f241bda95fe7ed6a87da2139d` ; placer son dossier `nouveau-parcours/` dans le dossier voisin `candidat/`, puis :
```sh
python qa/generate-v34.py ../candidat/data.js /tmp/data-v34-reproduction.js
python qa/inspect-v34.py ../candidat/data.js
python qa/fingerprints-v34.py /path/to/checkout-QPJB2-V100
CHROMIUM_BIN=/path/to/chromium node qa/recette-v34.cjs
python qa/build-standalone.py /tmp/QPJB2-V3.4.html
CHROMIUM_BIN=/path/to/chromium node qa/standalone-v34.cjs /tmp/QPJB2-V3.4.html
```
La nouvelle clé v34 reprend l'état v33, ou v32 s'il est seul présent ; les originaux ne sont pas effacés. Les tests élève et bêta restent séparés.
