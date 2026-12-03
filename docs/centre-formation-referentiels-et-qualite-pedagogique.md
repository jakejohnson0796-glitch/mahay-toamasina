# Centre de formation — référentiels et qualité pédagogique

## Objet

Ce document décrit les cinq parcours de démarrage du Centre de formation MITARIDALA, leurs repères curriculaires, leurs limites et les contrôles à effectuer avant publication.

Les parcours contiennent maintenant quatre modules et douze leçons chacun. Chaque module comprend une progression de notions et au moins un exercice avec correction ou réponse attendue. Les exercices de langue peuvent aussi comporter une activité orale ou un dialogue.

**Statut commun :** parcours complémentaires en attente de validation éditoriale. La présence d'une référence ministérielle ne transforme pas le contenu MITARIDALA en programme officiel ou en certification.

## Sources institutionnelles consultées

1. **Bibliothèque numérique du Ministère de l'Éducation nationale — ressources FRP T6.** Le catalogue consulté répertorie le français, l'anglais, les mathématiques et les sciences physiques pour T6.  
   https://plateforme.education.mg/bibliotheque-numerique/course/index.php?categoryid=2

2. **Ministère de l'Éducation nationale — Programmes scolaires, classe de 6e.** Le PDF disponible porte explicitement la mention « à partir de l'année scolaire 2015-2016 ». Ses contenus constituent donc un repère documentaire historique ; ils ne doivent pas être présentés comme la version actuellement applicable sans vérification complémentaire.  
   https://www.education.gov.mg/wp-content/uploads/2016/10/Programme-scolaire-6eme.pdf

3. **Ministère de l'Éducation nationale — Répartition annuelle des programmes scolaires.** Cette page répertorie des répartitions par classe. L'équipe pédagogique doit vérifier la répartition correspondant à l'année et au niveau effectivement enseignés.  
   https://www.education.gov.mg/repartition-annuelle-du-programme-scolaire/

Date de consultation des pages : 3 décembre 2026. Les ressources numériques T6 ont été repérées dans le catalogue du ministère ; l'accès direct aux fascicules détaillés de cette bibliothèque n'a pas pu être confirmé pendant cette revue. La cartographie ci-dessous est donc une correspondance de compétences, pas une attestation de conformité exhaustive.

## Cartographie des parcours

| Parcours | Compétences travaillées | Repère institutionnel | Limite à respecter |
|---|---|---|---|
| Français pratique | Prendre contact, questionner et répondre, situer dans le temps et l'espace, comprendre un texte et rédiger un paragraphe | FRP T6 du catalogue MEN ; objectifs du programme de 6e historique, notamment communication orale et écrite | Faire vérifier les séquences et attendus de la classe actuelle |
| English Starter | Greetings, self-introduction, simple questions, classroom instructions, routines, short reading and writing | FRP T6 du catalogue MEN ; programme de 6e historique sur la compréhension et l'expression simples | A1 est une indication pédagogique, jamais une certification |
| Mathématiques essentielles | Fractions, fractions équivalentes, proportionnalité, pourcentages simples, équations, mesures, géométrie et données | FRP T6 du catalogue MEN ; programme de 6e historique sur le raisonnement, les fractions, les mesures et la résolution de problèmes | Les exercices doivent être confrontés à la progression annuelle en vigueur |
| Sciences physiques | Observation et mesure, états de la matière, changements d'état, masse, volume, température, chaleur et schéma d'un circuit simple | FRP T6 du catalogue MEN ; programme de 6e historique, parties « Sciences physiques » | Les manipulations éventuelles nécessitent un enseignant et un matériel scolaire adapté ; aucun travail sur le secteur domestique n'est proposé |
| Culture numérique | Fichiers, recherche et vérification d'information, sécurité des comptes, vie privée, documents et raisonnement par étapes | Parcours transversal conçu par MITARIDALA | Le catalogue T6 consulté ne permet pas d'affirmer qu'il s'agit d'une matière officielle autonome à ce niveau |

## Structure des cinq parcours

### Mathématiques essentielles

1. Fractions et nombres rationnels.
2. Proportionnalité et pourcentages, avec des situations en ariary.
3. Équations et résolution de problèmes.
4. Mesures, géométrie et données.

Les corrections montrent les étapes de calcul et demandent un contrôle du résultat. Les problèmes de prix sont des situations d'apprentissage fictives, pas des tarifs de marché.

### English Starter

1. Greetings and introductions.
2. Questions, classroom language and listening.
3. Daily routines, time and places.
4. Short dialogues and independent practice.

Le contenu des leçons est en anglais. Les dialogues utilisent des personnages fictifs et ne demandent pas de publier des coordonnées ou d'autres données personnelles.

### Français pratique

1. Prendre contact et se présenter.
2. Questionner, demander et répondre.
3. Lire et comprendre un texte.
4. Rédiger et réviser un texte court.

Les activités couvrent compréhension, expression orale et production écrite. Les textes d'exercice sont courts et les réponses attendues sont explicitées.

### Sciences physiques

1. Observer et mesurer.
2. États et changements de la matière.
3. Température, chaleur et évaporation.
4. Circuits électriques simples et transformations.

Les exercices privilégient l'interprétation de tableaux, de situations et de schémas. Une manipulation réelle ne doit être ajoutée qu'après validation par un enseignant et dans un cadre scolaire adapté.

### Culture numérique

1. Appareils, fichiers et dossiers.
2. Rechercher et évaluer une information.
3. Protection des comptes et vie privée.
4. Créer un document et raisonner par étapes.

Le parcours recommande de ne jamais partager ses mots de passe ou codes, de vérifier les informations par des sources fiables et de respecter la vie privée d'autrui.

## Règle de synchronisation des contenus

Le seed s'exécute durant l'initialisation normale de l'application sur Render.

- Les cours absents sont créés avec le statut `en_attente`.
- Les cours existants sont enrichis seulement s'ils sont encore `en_attente` et n'ont pas de validateur.
- Les cours publiés, archivés ou déjà validés ne sont pas modifiés.
- La synchronisation réutilise les modules et leçons selon leur ordre ; elle ajoute les nouveaux éléments sans supprimer les anciens, afin de ne pas casser les lignes de progression.
- Le seed est idempotent : un second passage sans changement ne doit produire aucune nouvelle écriture.
- Aucun parcours n'est publié par le seed.

## Contrôle humain obligatoire avant publication

L'administrateur chargé de la modération et un enseignant de la discipline doivent contrôler, pour chaque parcours :

1. la classe, la série ou le niveau réellement visé ;
2. la version annuelle du programme et la répartition applicables ;
3. la concordance de chaque objectif et de chaque leçon avec ce référentiel ;
4. l'exactitude de chaque exemple, exercice et corrigé ;
5. le vocabulaire, la langue, l'accessibilité et la charge de travail ;
6. la sécurité et la confidentialité des activités destinées aux mineurs.

En cas de divergence avec le fascicule ou la progression annuelle applicable, corriger le contenu avant publication et conserver la référence utilisée pour cette décision. Un parcours ne doit jamais porter un label de conformité nationale uniquement parce qu'il cite un PDF ministériel historique.
