# Nouveau parcours QPJB2 — candidat V3.3

**Ne pas publier ce dossier ni fusionner la branche sans validation explicite de GC.** V100 reste la production ; V107 reste en réserve. La racine V100 est conservée à l'identique sur cette branche. Le nouveau programme ne dépend pas de l'ancien monolithe ni de ses banques.

- 15 des 95 séances du programme V3 (15,8 % du parcours ; 15/25 du niveau 1).
- Séances 1–10 exactes de V3.2 ; séances 11–15 nouvellement construites.
- 160 questions principales, 56 remédiations. Mode test par défaut, distinct de la progression élève.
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

Suite : construire S16–20 en gardant les 216 situations existantes à l'identique, clarifier le domaine du changement de couleur et des artificielles avant les nouveaux lots, avancer par blocs de cinq. Pas de QA fictive, pas de réutilisation des banques QPJB/V100, pas de PDF élèves.
