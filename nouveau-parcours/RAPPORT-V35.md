# QPJB2 V3.5 — niveau 1 complet, S21 à S25

**Candidat privé, non publié, non fusionné.** Départ strict du commit V3.4 `5be8e3ae854b977e3faadf312b8e71edab410f27`. Aucun changement de QPJB, de PLAY ni de la racine QPJB2 V100. CSS et design tokens préservés à l'identique.

## Création et progrès
- 25/95 séances du programme V3, soit **26,3 %** ; niveau 1 **25/25, 100 % du contenu préparé**, validation enseignante avant diffusion distincte.
- +60 décisions principales (quatre séances à 11 mains, bilan de 16) et +20 remédiations. Total **276 principales +96 remédiations =372 mains distinctes**. Progression par rappel actif, contraste guidé, production autonome, rattrapage distinct, bilan mixte. Enchères uniquement, pas de PDF élève.
- S21 : suites du Texas / choix partielle–proposition–manche, SA ou couleur ; S22 : Stayman et Texas sur 2SA avec rectification fittée ; S23 : premières interventions naturelles au palier 1 ; S24 : soutien compétitif naturel ; S25 : bilan niveau 1, 16 situations mixtes.
- Prompt des nouvelles mains raccourci (« Quelle enchère en Sud ? ») pour éviter la ponctuation seule à la ligne sur petit écran ; anciens prompts conservés.
- Les sources d'accords sont les PR QPJB originales #164, #173, #241, #759, #190/#191/#193. Aucune main ou exercice source n'est repris, seuls les accords documentés. Les frontières de jugement ou conventions non attestées sont exclues des réponses évaluées.

## Correctif historique limité
Le contrôle plus poussé des accords a révélé quatre contradictions V3.4 après Stayman 2SA (deux majeures) : 4♥ direct (deux occurrences), 3♥ direct invitation, 3♠ direct invitation. Corrigés de Cœur remplacés par 4♣ transfert et 3♣ relais invitant selon QPJB #164 ; le cas Pique est remis dans la séquence 1SA–2♣–2♠–3♠, attestée naturelle, sans déduire arbitrairement le code d'invitation Pique après 2SA. Voir liste exacte dans ACCORDS.md et before/after+témoin dans `qa/v35-corrigendum.json`.
- 288/292 objets anciens strictement identiques ; les quatre autres conservent leurs mains, identifiants et provenance d'origine. V3.4 est immuable sur sa branche.
- Migration ciblée : historique original conservé et marqué legacy/non comptabilisé, item corrigé déjà répondu reproposé sans annuler les autres résultats, parcours terminé conservé. Ancienne clé V3.4 ne subit aucune écriture.

## Inspection indépendante
- Graine principale 2912262125, raffinage des témoins uniquement 2912262126 ; source V3.4 SHA256 `93444005b5157765850153583168694cf038fee76e8fb0c116b76f57b5b69434`, candidat V3.5 SHA256 `5599289e3393ddaf799073e9ec54829d1ef39696e7dfd710603e110097798c6c`.
- `qa/inspect-v35.py` indépendant du générateur : **80/80 décisions +4/4 corrections**, 84 témoins à 52 cartes et 40 H exacts, légalité des enchères, H/formes et promesses vérifiés, 372 IDs/mains physiques distincts. Un inspecteur a resserré les témoins compétition : éviter un Passe invraisemblable avec 6–7 H, majeure quatrième libre ou fit mineur ; nouveau témoin seulement, runtime contrôlé identique octet pour octet.
- Quatre contrastes avec une carte remplacée seulement : S21 cinq → six cartes à même force, 3SA →4♠ ; S22 deux → trois atouts à 20 H, 3SA →3♠ ; S23 ajout d'un As à la majeure, Passe →1♠ ; S24 une petite carte extérieure remplacée par l'As d'atout, deux → trois atouts et +4 H, 2♠ →Passe en sens inverse. Deux paramètres dans ce dernier cas, changement explicite, pas de prétention à isoler seulement le fit.
- Réservoir historique lu après génération uniquement sous forme d'empreintes : 0 collision avec 3 593 mains distinctes. Les banques historiques n'ont fourni aucun exercice ni identifiant à ce nouveau parcours.

## Contrôle complémentaire de la correction en mode élève
- `qa/recette-v35-remediation.cjs` : scénario ciblé sur le quatrième item corrigé (remédiation), file de révision initialisée par fixture, réponse 4♥ réellement jouée dans l'ancien navigateur, migration via l'interface actuelle, question réouverte sans feedback ancien, réponse correcte 4♣ réellement jouée, nouvelle preuve séparée, ancien état intact. **8/8 contrôles**.
- HTML autonome privé, SHA-256 `ba975c591bbf6521b22922b3c2a560ef4e29b6109af4b43e7126dab9b23fad57`, 276 070 octets : **6/6 contrôles**, ouverture hors ligne, révélation, rechargement et reprise.

## Recette intégrale
- **2 988/2 988 assertions** Chromium/Playwright sur les quatre fenêtres 320×568, 390×844, 1024×768 et 1366×768 : chaque fenêtre a déroulé les 276 révélations bêta (aucun crédit autonome) puis 289 décisions élève, dont 13 erreurs intentionnelles et autant de remédiations sur des mains nouvelles. 40 décisions guidées n'ont pas donné de crédit autonome. Progression et reprise correctes ; aucun JavaScript en erreur ni requête externe.
- 92 mesures géométriques sans débordement : sur 320×568, choix 467,44 px, clavier d'enchères 510,44 px, révélation 548,44 px, question suivante 518,73 px. Captures relues sur petit et grand écran. Le nouveau prompt ne laisse plus le point d'interrogation seul à la ligne.
- La toute première recette a passé 396 assertions puis a interrogé trop tôt le DOM après changement de mode/rechargement : ajout d'une attente explicite uniquement au test, puis reprise **intégrale** réussie sans changement du runtime. Trace initiale conservée.
- Migration réelle V3.4 : brouillon inchangé sur une question ancienne non corrigée ; dans S18 au huitième exercice, l'ancien 4♥ réellement révélé est archivé et le programme reprend exactement cet exercice, 7 autres résultats conservés. Le nouveau 4♣ est révélé dans la vraie interface ; ancienne sauvegarde intacte. 20 séances et 216 décisions révélées réellement dans V3.4 migrent sans réinitialisation, trois anciennes décisions principales annotées sans crédit et tous les autres enregistrements identiques ; S21 s'ouvre normalement.
- Ajouter les **8/8** assertions de migration ciblée en mode élève et les **6/6** contrôles HTML autonome ci-dessus. Aucune recette physique Safari/iPhone, aucune fusion ni publication. Les tests sont locaux, pas de workflow GitHub Actions déclenché.
- Prochain lot : niveau 2, séances 26–30. L'apprentissage complet du bridge reste un objectif pédagogique, et non une conséquence automatique d'une recette logicielle verte ou du nombre de séances.
