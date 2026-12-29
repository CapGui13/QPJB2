# QPJB2 · V4.9 — nouveau cursus terminé (95/95), visa pédagogique restant

**Aucun remplacement de V100, aucune mise en production, aucune publication.** Candidat de travail séparé, exercices d'enchères originaux, progression interactive, interface QPJB. L'objectif initial (95 séances du programme V3) est couvert à 100 % ; l'appropriation pédagogique reste à faire valider par GC, sans assimiler la recette technique à la maîtrise des élèves.

| Niveau | Séances | État |
|---|---:|---|
| Les bases | 1–25 | 25/25 |
| Développer les enchères | 26–50 | 25/25 |
| Enchères compétitives | 51–70 | 20/20 |
| Conventions et jugement | 71–95 | 25/25 |

**Contenu :** 1076 situations principales + 381 remédiations = 1457 situations distinctes. Les 1374 situations précédentes de V4.8 sont strictement conservées.

| Séance | Situations | Objet |
|---|---:|---|
| 91 | 11 | Dame d'atout, arrêt à 5 et Roi annexe après BW 30–41 |
| 92 | 11 | 4SA et 5SA quantitatifs vs interrogation après Blackwood |
| 93 | 11 | Passe forcing, accord explicite et jugement sur marque |
| 94 | 12 | 5 vraies donnes en deux décisions, un contraste d'une carte |
| 95 | 18 | Bilan inédit : bases, naturel, compétitif, conventions et chelem |
| Remédiations | 20 | Nouvelles mains, mêmes notions |

Le lot a été créé sous contraintes de forme et force, avec témoins à quatre mains indépendants de l'affichage élève. Contre-inspection par recalcul séparé : 83/83 témoins valides (52 cartes, quatre mains de 13 et 40 H), séquences et options légales, décisions recomputées, contraste de 2 H sur une carte et 5 paires physiques vérifiées. 0 collision exacte avec les 3593 empreintes historiques contrôlées seulement après création. Sources d'accords précis : [ACCORDS.md](ACCORDS.md). Aucune situation issue des exercices FFB/Bridge Hebdo/Mois et aucun PDF enseignant/élève importé.

**Cahier de recette final :** route élève propre sans paramètre, activation explicite de la route test `?cheat=1`, aucune preuve autonome en test ; V100/V107 isolés sans reprise par ordinal. Exports distincts local JSON, contrôle de compatibilité mode/cursus/identifiants, confirmation avant restitution du mode courant et conservation de l'état ancien. Lien optionnel vers l'ancien V100 ; aucun chargement de ses banques. Bilan final avec cinq domaines et reprises ciblées lorsqu'il y a erreur ou aide. Pas d'authentification du corrigé dans ce client statique.

**Preuves réelles :**
- 6 042/6 042 assertions Chromium, dont les parcours intégraux indépendants S1–95 réellement joués depuis zéro (1076 réponses dans chaque mode). 
- V4.8 rejouée de S86 à S90 à partir du témoin historique authentique, migrations normal et test 90→95 ; 6/6 vérifications supplémentaires d'une séance active : réponse donnée, choix de niveau sauvegardé, reprise au second exercice.
- Quatre dimensions, 528 mesures de géométrie, mains visibles et sans débordement horizontal dans les questions S91–95. 24 erreurs volontaires et 24 remédiations effectivement réalisées. Vérifications de contexte, statut, progression, verrouillage des leçons ultérieures, historique préservé. 0 requête externe et 0 erreur page.
- 17/17 vérifications navigateur d'export/import et reprise réelle après fermeture ; V100 ancien conservé aux véritables clés connues avec valeurs témoin, incompatibilités rejetées et mode croisé refusé.
- 8/8 contrôles hors ligne HTML autonome exact, ouverture élève distincte du test.
- Captures réelles PC et 320 pixels dans qa ; contrôle visuel de la main, enchères, boutons et style QPJB.

Limites : les cas de conventions qui dépendent d'accords différents ou d'une décision de jugement non tranchable ne sont pas corrigés arbitrairement ; les questions de Passe forcing explicitent l'accord. Les points H de chelem SA sont un repère de proposition, jamais une garantie de levées. Aucun test Safari/iOS réel ni groupe d'élèves humains, aucun coût CI ; validation GC avant publication. Le résultat de test ne prouve pas une qualification humaine de chaque cas.

**Référence autonome exacte :** QPJB2-Encheres-V4.9-Seances-1-a-95.html, 1 100 820 octets, SHA256 `3c2c457319c0e534214a594fb6e91f855dc5af6453644cb3bfdc76c771b882b8`, Library `libfile_60c74d4882dc81919a874a8cd1aaa78a`. Le data.js de la branche doit être exactement 1 026 699 octets, SHA256 `7165a662415b68dbf900260e867b7d311db14f0b7af911003ae388cb829144d0`, SHA Git `99aff4350b6f6ef4179a0fac5b1092dcc286cf68`. Contrôler après push sur le commit immuable, puis restituer les preuves d'intégrité dans l'archive.

Ancien V100 main demeure à `1859d69bcb9904da9f57fd56ac120a7d41bf7199` ; aucune modification de PLAY / KOTP / QPJB.
