# Intégrité des fichiers historiques et du candidat V4.8

Un transport de gros fichiers base64 via une sortie de commande plafonnée a altéré la copie GitHub de data.js sur trois branches historiques. Les recettes ont exécuté les fichiers locaux intacts, et les HTML autonomes Library sont exacts. La preview publique V4.7 a été réparée séparément par le coordinateur. Ne pas réécrire les anciennes branches ni main ; remplacer le blob défectueux dans le nouveau candidat V4.8.

| Version | Octets exacts locaux | SHA-256 exacte data.js | Git SHA local exact | SHA Git de la branche historique |
|---|---:|---|---|---|
| V4.4 | 747131 | 385f6a57bf9383f19e4e18fa68310a85b02ee01245e315f42eb7af0e0ab77c55 | b90958377eb199ed6d1f13d74e96c2bde88de067 | **identique** |
| V4.5 | 802420 | cc2194d40dc80f1cccb7401b905b8bb98fa555c699c861bf7d756a066789443a | 657d2c489852f75992d1281e8e7b5b2ac221ef70 | 1ba2ef0e147c9830d16f0a04b45a864a991c872e (différent) |
| V4.6 | 856153 | eb09974eb62287e134a28244a975e906616ef13450ef88810836ae7a13749961 | ee55191abe0226b0b0d2745700a5141b7bdb6447 | ab4e8a8999db2c03984593a6115e0bdb0692e8fa (différent) |
| V4.7 | 911087 | 21eb8676f85e750a2896494ca9e76d6ad43fef478183898da2bc8bc5ec1694ab | 26499393f60ee49244521387150726d14ce3ded6 | e7fea7036549d6d7da3b470a1c0fb49716ff2ade (différent) |

Les références des HTML autonomes exacts :
- V4.5 : libfile_8da3903721548191b85218b8751dae22, SHA a592e449dd87351d09b76afc6b9e2d79792b85b877895d39047a71fc1fb2bcfb.
- V4.6 : libfile_19c4bc3b6b6c819189ea28dfd8b4f11f, SHA 3133f55f0f85681bb25baffbb912a54be82b76a74557478d9d8a6533daa4f80f.
- V4.7 : libfile_cdb3e6408dc481919e6a663c302b1571, SHA e296ed26c925a9cef064a4326701f3f68ec5e80551dfce357e069058c6e696a7.

Méthode V4.8 : pour **tous** les nouveaux fichiers, transporter base64 par blocs de 45000 octets (multiples de 3), vérifier longueur exacte de chaque bloc, taille totale et SHA Git du blob créé contre git hash-object local avant création de l'arbre. Après création du candidat, récupérer sur GitHub les fichiers runtime et vérifier les octets et la syntaxe JS avant de déclarer le candidat sauvegardé. Aucun coût de CI ni modification des branches précédentes.

V4.8 correctement préservée : e24292dd5b7f4779d246185fdc635154bbe95992, data.js 964282 octets, SHA256 460eab56f86dbc79dd17457eadabd5a557a40cfa62d3f3f46ace1219efa7904d, SHA Git 4e0c64d2b1a8394b3eff096304cb0b4152e31563, récupération brute et syntaxe validées. 
V4.9 : nouveau data.js 1026699 octets, SHA256 7165a662415b68dbf900260e867b7d311db14f0b7af911003ae388cb829144d0, SHA Git 99aff4350b6f6ef4179a0fac5b1092dcc286cf68. Même procédure, taille et hash exacts de chaque blob avant écriture du commit ; preuve après-push archivée avec le paquet source, hors historique pour ne pas modifier la référence testée.
