# QPJB2 — V3.3, séances 11 à 15 et identité graphique QPJB

## Résultat (29/12/2026)
Candidate privée, **aucune publication**. Point de départ : archive source originale V3.2 du 26/12. 15/95 séances prêtes en candidat = 15,8 % de la construction du programme, 60 % du niveau 1. Les 10 premières sont strictement conservées (104 questions et 36 remédiations).

| Séance | Objectif | Situations principales |
|---|---|---:|
| 11 | Fit majeur, réévaluation HLD, soutien approprié | 11 |
| 12 | Soutien simple ou proposition, acceptation/refus de la manche par l'ouvreur | 11 |
| 13 | Réponse sans fit sur une majeure, 1♠ ou 1SA de recours | 11 |
| 14 | Réponse à une mineure, priorité majeure et SA naturel | 11 |
| 15 | Révision cumulative sans nouvelle notion | 12 |
| **Nouveau lot** | **Décisions principales + 20 remédiations** | **56 + 20** |

Chaque séance d'apprentissage comporte un rappel actif inédit, deux exemples guidés contrastés par déplacement d'une seule petite carte (points H identiques) et huit décisions autonomes. Aucun exercice autonome de comptage, de carte ou de vocabulaire. Les réponses se produisent au clavier lorsqu'elles ne sont pas guidées. Les 12 questions S15 mélangent anciennes et nouvelles notions. Remédiations inédites et explicatives, historique intact ; priorité au même contraste et à la même réponse si possible.

## Inspection pédagogique et corrections
- Un constructeur déterministe, seed 2912261135, a construit 76 mains inédites sans lire de banque d'exercices historique. Pour 71 décisions avec enchère(s) déjà faite(s), il construit également une donne complète compatible : 52 cartes distinctes, zones du partenaire et Passes plausibles. Les 5 ouvertures directes n'ont pas besoin de témoin de partenaire.
- L'inspecteur indépendant ne réutilise pas les fonctions du constructeur. Il recalcule les 76 réponses depuis la main et l'enchère, H, forme, HLD selon le domaine noté, légalité et chronologie, vérifie les quatre contrastes et les témoins. 76/76 corrects. 216 identifiants et 216 mains uniques ; 140 anciennes situations exactement égales à V3.2. Un conflit d'identifiants de remédiation détecté en inspection a été corrigé (nouveau préfixe V33/E98). Les minimums de refus de manche ont été resserrés pour exclure les mains avec trop de contrôles ou un beau jeu d'atout.
- Après génération : 3 593 empreintes historiques exactes de V100 (catalogue, fondamentaux, tables training-data et fixed-data) ont été comparées **uniquement pour déduplication**. Zéro collision avec les 76 nouvelles. Aucun de ces textes/mains historiques n'est copié dans le nouveau dossier, et aucun contenu FFB n'a été sollicité.
- La proposition de soutien à saut avec quatre atouts et 11–12 HLD est un **accord de travail candidat** explicite, à confirmer par GC avant publication. 2SA fitté, soutien barrage, limites de jugement, autres conventions ne sont pas arbitrairement consommés. Le résultat d'un contrat n'est pas assimilé à une norme absolue d'enchère. Voir ACCORDS.

## Interface
Reprise ciblée de QPJB original (lecture seule) : `qpjb-design-tokens.css` blob source `98b9d975ff1d88e8b67c1b6129448cc0ebf37708` (valeurs identiques, saut de ligne final local), palette et tableau d'enchères de `qpjb-bridge-ui.css` blob `de5773c74769ee92a4dff3a16f33d0a121dc2428`. Accueil lavande, violet, entraînement sombre, axes réels NS en bleu / EO en brun, case à jouer seule violette, ordre Sud/Ouest/Nord/Est, main avant enchères. Typographies locales de repli (aucune requête Google Fonts). Aucun import de la banque ni de la logique de quiz du QPJB original. Un seul point d'entrée ; 15 séances disponibles sur 95 affichées distinctement. Compactage ciblé des interlignes du diagramme sur iPhone SE sans raccourcir les boutons de décision : deux défauts de cadrage détectés et corrigés en recette.

## Recette réelle
Chromium headless 158.0.1, quatre dimensions : 320×568, 390×844, 1024×768, 1366×768. **1 812/1 812 assertions**. Chaque format traverse toutes les 160 questions en bêta (révélation, aucun crédit autonome) puis 165 en élève (160 de base + cinq erreurs choisies/remédiations nouvelles, aucun accès bêta). 24 décisions guidées effectivement enregistrées comme aidées. Les 15 séances et les 165 tentatives de chaque parcours élève restent après rechargement. Zéro exception JavaScript ou requête externe. 76 mesures de visibilité incluant clavier, guidé, corrections : sur le 320×568, le bas le plus bas du clavier/choix mesuré vaut y=502,81, révélation y=540,81, suite y=518,73. Tous sont dans le premier écran des états mesurés.

Migration **réelle** sur la même origine : lancement et utilisation du vieux candidat V3.2, réponse à deux questions et choix de niveau conservé dans le brouillon, puis V3.3. Égalité de l'état importé, ancien stockage intact, reprise exacte de la troisième question et protection de la séance active. Autre parcours V3.2 complet réel (104 révélations) → V3.3 : 10 séances terminées conservées, accès direct à la séance 11. Nouveau namespace v33 par mode, ancien v32 intact.

HTML autonome reproduit les cinq fichiers runtime sans dépendance distante. **6 contrôles réels supplémentaires réussis** : ouverture file:, disponibilité des 15 séances, tableau, révélation, rechargement/reprise, absence d'exception et de réseau. SHA-256 `995d99ab868c94cd62be315766828fae5041c507a7d40fc460deee208739aad6` ; data.js `a07b5e9843cff4d0f46d7ce45cb65b8f782b3a403a236a86da39dc42a504144a`. Les preuves JSON et scripts sont dans qa. Ce n'est pas un test physique Safari/iPhone ni une validation humaine de tous les accords ; le rendu UI réel reste à apprécier par GC. Le cadrage 320×568 est un test Chromium à cette dimension.

## Livraison et suite
Aucun fichier de la production V100 ou du dépôt QPJB original modifié. Dossier candidat ajouté sur branche, le paquet futur sera limité aux cinq fichiers runtime. Poursuivre S16–20 (changement de couleur / forcing un tour, Stayman, suites, Texas majeurs et bilan) puis S21–25 (suites Texas et premiers compétitifs). Le programme complet est en PROGRAMME.md, les accords à confirmer dans ACCORDS.md. Pour 95 séances, envisager une navigation par blocs de cinq sans rajouter une porte d'entrée.
