# Nouveau parcours QPJB2 — candidat V4.9

**Candidat complet à tester, non publié. Aucune fusion ou publication sans visa explicite de GC.** V100 reste la production ; V107 reste en réserve. La racine V100 demeure identique sur cette branche et n'est pas une source de situations d'enseignement.

- Programme V3 : **95/95 séances**, niveaux 1 et 2 : 25/25 chacun, niveau 3 : 20/20, niveau 4 : 25/25.
- 1076 situations principales et 381 remédiations créées indépendamment. Les 1374 situations V4.8 sont inchangées ; 83 nouvelles situations vérifiées dans V4.9.
- Enchères uniquement, progression interactive, corrections, repères, révision ciblée ; bilan final par domaines, jamais assimilé à une maîtrise acquise.
- Identité visuelle QPJB : quatre places, couleurs, mains, boutons et échelle typographique conservés.
- [Accords et limites](ACCORDS.md), [Programme V3](PROGRAMME.md), [rapport final V4.9](RAPPORT-V49.md), [cahier de recette](RECETTE-FINALE.md).

## Ouvrir le candidat sans publication

Dans un checkout du candidat, servir seulement `nouveau-parcours/` en HTTP local. Le chemin `index.html` est le mode **élève**, réponses cachées. Le chemin `index.html?cheat=1` est réservé au test : le bouton de révélation est actif, aucune preuve autonome n'est comptabilisée. Le bouton de mode est explicite et ne modifie pas la sauvegarde de l'autre mode. Le HTML autonome exact est également disponible dans l'archive de recette ; il fonctionne sans réseau. Les navigateurs peuvent isoler la sauvegarde du protocole file: de celle de l'HTTP.

Les sauvegardes JSON sont distinctes et versionnées. L'import vérifie le cursus, le mode et les identifiants ; il ne remplace la progression du mode courant qu'après confirmation et conserve une copie locale de l'état antérieur. L'ancien V100/V107 n'a aucune équivalence par numéro de séance avec ce nouveau parcours : ses données ne sont ni lues pour migrer, ni réécrites. Le lien ancien parcours ouvre la production historique actuelle, à la demande uniquement.

En cas de **future** publication après accord, le runtime à servir reste exclusivement les cinq fichiers `index.html`, `app.js`, `data.js`, `style.css`, `qpjb-design-tokens.css`. Le dossier QA, les témoins complets et le programme enseignant ne doivent pas être servis avec la route élève. Une route test explicite n'est pas une barrière d'authentification : une application statique contient ses corrigés pour fonctionner localement.

## Reproduire les preuves

1. Checkout du candidat V4.8 exact : `e24292dd5b7f4779d246185fdc635154bbe95992`, dossier voisin `candidat-v48/`.
2. `python qa/generate-v49.py ../candidat-v48/data.js /tmp/data-v49-reproduction.js`, comparer SHA-256 ; journal de témoins déterministe.
3. `python qa/inspect-v49.py ../candidat-v48/data.js` ; déduplication après création uniquement : `python qa/fingerprints-v49.py /path/to/checkout-QPJB2-V100`.
4. Playwright local et Chromium headless : `CHROMIUM_BIN=/path/to/chromium node qa/recette-v49.cjs` (parcours intégral depuis zéro, puis reprise V4.8 et recettes de toutes tailles).
5. `CHROMIUM_BIN=/path/to/chromium node qa/sauvegarde-v49.cjs` (véritable reprise, export et import, séparation V100).
6. `CHROMIUM_BIN=/path/to/chromium node qa/standalone-v49.cjs /path/to/QPJB2-Encheres-V4.9-Seances-1-a-95.html`.
7. Après sauvegarde sur GitHub, vérifier les octets et les empreintes des fichiers bruts par commit immuable selon [INTEGRITE-TRANSPORT.md](INTEGRITE-TRANSPORT.md).

L'ancienne preview Sites de dix séances est obsolète. Ce candidat complet est une proposition de validation pédagogique, non un remplacement de V100 déjà publié.
