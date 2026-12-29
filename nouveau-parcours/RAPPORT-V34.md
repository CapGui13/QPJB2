# QPJB2 V3.4 — S16 à 20, lot candidat du 29 décembre 2026

**Non publié, non fusionné.** Départ strict de V3.3, commit candidat `5ca4ad77fa5b894f241bda95fe7ed6a87da2139d`. Les 216 situations existantes et l'identité visuelle sont conservées exactement ; la racine V100 et QPJB ne sont pas modifiées.

## Fabrication pédagogique
- 20/95 séances du programme V3 (21,1 % global ; 20/25 =80 % du premier niveau).
- 216 questions principales (160 +56) et 76 remédiations (56 +20), total **292 décisions originales distinctes**.
- S16 : changement de couleur naturel au palier 2, nécessité de reparler sur un forcing ; S17 : Stayman à quatre réponses ; S18 : choix entre proposition et manche avec/sans fit ; S19 : Texas majeurs, rectification fittée, arrêt faible à la partielle ; S20 : révision cumulative mêlant les quatre familles et une réponse SA antérieure.
- Quatre leçons à 11 mains, bilan à 12 ; rappel actif en première position, deux contrastes guidés, production autonome au clavier virtuel, révision ciblée sur de nouvelles mains, sans PDF ni question de jeu de la carte.
- Contrastes guidés réellement construits : S16 remplace une petite carte par l'As (+4 H) sans modifier la distribution ; S17 déplace une petite carte sans modifier les H et fait apparaître la majeure quatrième ; S18 remplace une petite carte neutre et change la réponse du partenaire, donc le fit ; S19 déplace deux cartes basses entre majeures à force identique. Les mains sont toutes différentes. Aucune banque source lue pour générer les exercices.

## Contre-inspection indépendante
- Génération déterministe `qa/generate-v34.py`, graine 2912261620. SHA-256 du data.js V3.3 : `a07b5e9843cff4d0f46d7ce45cb65b8f782b3a403a236a86da39dc42a504144a` ; candidat V3.4 : `93444005b5157765850153583168694cf038fee76e8fb0c116b76f57b5b69434`.
- `qa/inspect-v34.py` sans import du générateur : 76/76 réponses recomputées, 76/76 témoins à 52 cartes distinctes et 40 H, positions/enchères légales, H/formes, correctifs de Passe plausible après SA, 4 contrastes contrôlés, 292 identifiants/mains exactes distincts, 216 objets existants inchangés. Voir `qa/inspection-v34.json`.
- `qa/fingerprints-v34.py` compare uniquement les empreintes des 76 nouvelles mains **après** écriture. 0 collision sur 3 593 empreintes historiques, vérifiées sur V100 immuable (voir `qa/fingerprints-v34.json`).
- Accord Stayman quatre réponses et auto-forcing 2/1 attesté dans l'arbitrage QPJB2 V100. Pas de postulat arbitraire sur les frontières du 2/1 ou la rectification sans fit. Les témoins représentent des donnes plausibles, pas une preuve que tout adversaire doive passer.
- Le premier filtre de témoins exigeait les deux adversaires ≤10 H ; après correction, une main régulière de ≤13 H peut passer de façon plausible sur 1SA. Les témoins sont jamais affichés à l'élève.
- Voir le registre `ACCORDS.md` pour les réserves à valider avant publication.

## Recette utilisateur réelle
- Chromium / Playwright, quatre fenêtres 320×568, 390×844, 1024×768 et 1366×768 : **2 412/2 412 assertions** passées. Chaque fenêtre a déroulé les 216 réponses révélées (aucun crédit autonome) puis le mode élève (225 décisions, dont 9 erreurs intentionnelles et 9 remédiations sur des mains nouvelles). 32 décisions guidées n'ont pas donné de crédit autonome. Progression persistante, deux modes isolés, reprise correcte.
- 92 mesures de géométrie : aucune largeur débordante ; sur le petit écran 320×568, bas des choix 486,25 px, saisie clavier 510,44 px, révélation 548,44 px, bouton suivant 526,59 px. Captures relues sur petit et grand écran. Le libellé générique laisse parfois le point d'interrogation seul sur une seconde ligne à 320 px ; sans gêne fonctionnelle, amélioration de finition possible au lot suivant.
- Migré depuis l'application V3.3 réellement parcourue, pas un état inventé : brouillon, deux réponses, palier sélectionné, sauvegarde exacte V3.3 intacte. 160 révélations et 15 séances terminées réellement dans V3.3 migrent sans réinitialisation et S16 est immédiatement la prochaine séance. 
- Aucune erreur JavaScript ni requête externe sur les quatre écrans. HTML autonome hors ligne : 6/6 contrôles (ouverture, enchères, révélation, rechargement, reprise hors ligne).
- Aperçu autonome : SHA-256 `ed7fc2cac0e7701f01e5e1deb13dbb54a7b686dc2e72065082804ad03ccc36ff`, 222 073 octets.
- Preuves : `qa/recette-v34.json`, `qa/mesures-v34.json`, `qa/recette-v34.log`, scripts de reproduction, captures dans l'archive privée. Pas de test physique Safari/iPhone, pas de publication, pas de workflow GitHub Actions déclenché. 
- Prochain lot : S21–25 (suites Texas, transpositions 2SA, intervention naturelle, premier soutien compétitif, bilan N1). Garder exactement les 292 décisions et documenter les accords supplémentaires avant notation.
