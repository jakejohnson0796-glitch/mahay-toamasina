"""Catalogue pédagogique de démarrage du Centre de formation MITARIDALA.

Les parcours sont des ressources complémentaires, non des programmes officiels
ni des certifications. Les repères ministériels cités sont datés et doivent être
revus par un enseignant avant toute publication.
"""

MEN_BIBLIOTHEQUE_T6 = (
    "Bibliothèque numérique du Ministère de l'Éducation nationale — ressources "
    "FRP T6 : https://plateforme.education.mg/bibliotheque-numerique/course/index.php?categoryid=2"
)
MEN_PROGRAMME_6E = (
    "Programme scolaire MEN, classe de 6e, document annoncé à partir de "
    "l'année scolaire 2015-2016 (référence historique, non garantie comme "
    "version actuellement applicable) : "
    "https://www.education.gov.mg/wp-content/uploads/2016/10/Programme-scolaire-6eme.pdf"
)
MEN_RAPE = (
    "Répartition annuelle des programmes scolaires publiée par le MEN : "
    "https://www.education.gov.mg/repartition-annuelle-du-programme-scolaire/"
)

REPERE_MATHS = (
    "Références de travail : " + MEN_BIBLIOTHEQUE_T6 + " ; " + MEN_PROGRAMME_6E
    + " (mathématiques, pp. 111–146) ; " + MEN_RAPE
    + ". Le document détaillé disponible est daté de 2015-2016 : un enseignant "
    "doit confirmer la progression et les attendus de l'année scolaire visée."
)
REPERE_FRANCAIS = (
    "Références de travail : " + MEN_BIBLIOTHEQUE_T6 + " ; " + MEN_PROGRAMME_6E
    + " (français, pp. 31–55) ; " + MEN_RAPE
    + ". Le document détaillé disponible est daté de 2015-2016 : un enseignant "
    "doit confirmer la progression et les attendus de l'année scolaire visée."
)
REPERE_ANGLAIS = (
    "Références de travail : " + MEN_BIBLIOTHEQUE_T6 + " ; " + MEN_PROGRAMME_6E
    + " (anglais, pp. 57–76) ; " + MEN_RAPE
    + ". Le document détaillé disponible est daté de 2015-2016 : un enseignant "
    "doit confirmer la progression et les attendus de l'année scolaire visée. "
    "Le repère A1 est indicatif et ne constitue pas une certification."
)
REPERE_PHYSIQUE = (
    "Références de travail : " + MEN_BIBLIOTHEQUE_T6 + " ; " + MEN_PROGRAMME_6E
    + " (sciences physiques, pp. 147–160) ; " + MEN_RAPE
    + ". Le document détaillé disponible est daté de 2015-2016 : un enseignant "
    "doit confirmer la progression et les attendus de l'année scolaire visée."
)
REPERE_NUMERIQUE = (
    "Statut du parcours : complément transversal de culture numérique conçu "
    "par MITARIDALA. La consultation du catalogue FRP T6 du MEN ne permet pas "
    "de confirmer ici un programme officiel autonome d'informatique pour ce "
    "niveau. Ne pas le présenter comme une matière ou une certification "
    "officielle. Les objectifs doivent être revus par l'équipe pédagogique."
)

CATALOGUE_INITIAL = (
    {
        "code": "demarrage-mathematiques-fondamentaux-v1",
        "categorie": "matiere",
        "titre": "Mathématiques essentielles : fractions, proportions et problèmes",
        "matiere": "Mathématiques",
        "niveau": "Collège · repère T6 / 6e à confirmer",
        "description": (
            "Parcours progressif de mathématiques pour consolider les fractions, "
            "la proportionnalité, les équations simples, les mesures et la lecture "
            "de données. Les exemples utilisent des situations familières à "
            "Madagascar, notamment les prix en ariary et les mesures du quotidien. "
            "Le niveau T6 / 6e est un repère de départ, pas une équivalence "
            "administrative automatique.\n\n" + REPERE_MATHS
            + "\n\nStatut éditorial : support complémentaire ; validation d'un "
            "enseignant et vérification du programme de l'année concernée "
            "obligatoires avant publication."
        ),
        "objectifs": (
            "À la fin du parcours, l'apprenant doit pouvoir représenter et "
            "simplifier une fraction, effectuer des opérations simples, reconnaître "
            "une situation proportionnelle, calculer un pourcentage simple, "
            "résoudre une équation du premier degré et présenter un raisonnement "
            "avec les unités adaptées."
        ),
        "modules": (
            {
                "titre": "Fractions et nombres rationnels",
                "description": "Comprendre une fraction, produire des fractions équivalentes et calculer en justifiant chaque étape.",
                "lecons": (
                    ("Lire et représenter une fraction", """Objectif : comprendre ce que représentent le numérateur et le dénominateur.
Une fraction a/b désigne a parts lorsque l'unité est partagée en b parts égales. Le dénominateur ne peut pas être nul. Le numérateur indique le nombre de parts retenues ; il peut être supérieur au dénominateur.
Exemple : 3/4 signifie trois parts sur quatre parts égales. Sur une bande divisée en 4 parties identiques, on colorie 3 parties.
Méthode : 1) identifier l'unité ; 2) vérifier que les parts sont égales ; 3) compter les parts prises ; 4) écrire numérateur puis dénominateur.
À retenir : 1/2 et 2/4 représentent la même quantité parce que les parts sont partagées différemment, mais couvrent la même longueur.""", "cours", 20),
                    ("Fractions équivalentes et simplification", """Objectif : reconnaître et simplifier une fraction sans changer sa valeur.
Multiplier ou diviser le numérateur et le dénominateur par un même nombre non nul produit une fraction équivalente. Pour simplifier, chercher un diviseur commun.
Exemple : 12/18. Le numérateur et le dénominateur sont divisibles par 6 : 12 ÷ 6 = 2 et 18 ÷ 6 = 3. Donc 12/18 = 2/3.
Exercice :
1) Simplifier 8/12.
2) Simplifier 15/25.
3) Dire si 3/5 et 9/15 sont équivalentes.
Correction :
1) 8/12 = 2/3 en divisant par 4.
2) 15/25 = 3/5 en divisant par 5.
3) Oui, car 3 × 3 = 9 et 5 × 3 = 15.
Vérification : la fraction simplifiée doit représenter la même quantité que la fraction initiale.""", "exercice", 25),
                    ("Additionner et comparer des fractions", """Objectif : additionner des fractions et expliquer pourquoi un dénominateur commun est nécessaire.
Si les dénominateurs sont identiques, on additionne les numérateurs : 1/7 + 3/7 = 4/7. Si les dénominateurs diffèrent, on transforme les fractions en fractions équivalentes de même dénominateur.
Exemple : 1/2 + 1/4 = 2/4 + 1/4 = 3/4.
Exercice :
A) Calculer 2/9 + 4/9.
B) Calculer 1/3 + 1/6.
C) Comparer 3/4 et 2/3.
Correction :
A) 6/9, soit 2/3 après simplification.
B) 2/6 + 1/6 = 3/6 = 1/2.
C) 3/4 = 9/12 et 2/3 = 8/12 ; donc 3/4 est plus grand.
Erreur fréquente : additionner les dénominateurs. On ne fait pas 1/3 + 1/6 = 2/9.""", "exercice", 25),
                ),
            },
            {
                "titre": "Proportionnalité et pourcentages",
                "description": "Passer d'une situation concrète à un tableau, un coefficient ou un pourcentage simple.",
                "lecons": (
                    ("Reconnaître une situation proportionnelle", """Objectif : repérer deux grandeurs liées par un même coefficient.
Deux grandeurs sont proportionnelles lorsque l'on multiplie toujours l'une par le même nombre pour obtenir l'autre. Ce coefficient est appelé coefficient de proportionnalité.
Exemple : si un cahier identique coûte 2 000 Ar, alors 2 cahiers coûtent 4 000 Ar et 5 cahiers coûtent 10 000 Ar. Le prix unitaire reste 2 000 Ar.
Contre-exemple : une course de transport peut comporter un tarif fixe ; le prix total n'est alors pas toujours proportionnel à la distance.
Méthode : calculer le quotient entre les deux grandeurs sur plusieurs lignes et vérifier qu'il reste identique.
À retenir : avant d'utiliser une règle de trois, vérifier que la situation est réellement proportionnelle.""", "cours", 20),
                    ("Construire et compléter un tableau", """Objectif : utiliser un tableau de proportionnalité pour trouver une valeur manquante.
Exemple : 3 cahiers coûtent 6 000 Ar. Le prix d'un cahier est 6 000 ÷ 3 = 2 000 Ar. Pour 7 cahiers : 7 × 2 000 = 14 000 Ar.
Exercice : 4 kg de riz coûtent 12 800 Ar au même tarif au kilogramme.
1) Quel est le prix d'un kilogramme ?
2) Combien coûtent 2,5 kg ?
3) Combien de kilogrammes peut-on acheter avec 32 000 Ar ?
Correction :
1) 12 800 ÷ 4 = 3 200 Ar/kg.
2) 2,5 × 3 200 = 8 000 Ar.
3) 32 000 ÷ 3 200 = 10 kg.
Présenter les calculs avec l'unité Ar ou kg à chaque étape.""", "exercice", 25),
                    ("Comprendre un pourcentage simple", """Objectif : interpréter un pourcentage comme une fraction de dénominateur 100.
10 % signifie 10/100, soit un dixième. 25 % signifie 25/100, soit un quart. Pour calculer 10 % d'une quantité, on peut la diviser par 10 ; pour 25 %, on peut la diviser par 4.
Exemple : 25 % de 20 000 Ar = 20 000 ÷ 4 = 5 000 Ar.
Exercice :
A) Calculer 10 % de 35 000 Ar.
B) Calculer 25 % de 16 000 Ar.
C) Une somme de 40 000 Ar augmente de 10 %. Quel est le nouveau montant ?
Correction :
A) 3 500 Ar.
B) 4 000 Ar.
C) 10 % de 40 000 = 4 000 ; nouveau montant = 44 000 Ar.
Attention : une augmentation de 10 % et une diminution de 10 % ne ramènent pas toujours au montant de départ lorsqu'elles se suivent.""", "exercice", 25),
                ),
            },
            {
                "titre": "Équations et résolution de problèmes",
                "description": "Traduire une situation en égalité, isoler une inconnue et contrôler la solution.",
                "lecons": (
                    ("Comprendre une égalité et une inconnue", """Objectif : reconnaître une équation et préserver l'égalité pendant les transformations.
Une équation est une égalité contenant une ou plusieurs inconnues. Résoudre une équation consiste à trouver la valeur qui rend l'égalité vraie.
Exemple : x + 5 = 12. On cherche le nombre qui, augmenté de 5, donne 12.
Règle fondamentale : on effectue la même opération sur les deux membres d'une égalité. En soustrayant 5 des deux côtés, on obtient x = 7.
Contrôle : remplacer x par 7 dans l'égalité de départ : 7 + 5 = 12. L'égalité est vraie.
Ne pas confondre le signe égal avec une flèche : les deux membres doivent toujours avoir la même valeur.""", "cours", 20),
                    ("Résoudre une équation du premier degré", """Objectif : résoudre des équations simples à une inconnue.
Méthode : regrouper les termes en x d'un côté, les nombres de l'autre, puis diviser par le coefficient de x s'il est non nul.
Exemple : 3x + 4 = 19. Soustraire 4 : 3x = 15. Diviser par 3 : x = 5. Contrôle : 3 × 5 + 4 = 19.
Exercice :
A) x - 6 = 9.
B) 2x = 18.
C) 4x + 3 = 23.
Correction :
A) x = 15.
B) x = 9.
C) 4x = 20, donc x = 5.
Pour chaque réponse, effectuer le contrôle dans l'équation de départ.""", "exercice", 25),
                    ("Traduire un problème en équation", """Objectif : choisir une inconnue, traduire les informations et interpréter le résultat.
Énoncé : un élève achète 3 cahiers au même prix et un stylo à 2 000 Ar. Il paie 11 000 Ar. Quel est le prix d'un cahier ?
Résolution : poser x = prix d'un cahier en ariary. L'équation est 3x + 2 000 = 11 000. Donc 3x = 9 000 et x = 3 000.
Contrôle : 3 × 3 000 + 2 000 = 11 000.
Exercice : trois tickets identiques et un frais fixe de 1 500 Ar coûtent ensemble 10 500 Ar. Trouver le prix d'un ticket.
Correction : 3x + 1 500 = 10 500 ; 3x = 9 000 ; x = 3 000 Ar.
Barème indicatif sur 4 points : inconnue définie (1), équation correcte (1), calculs (1), unité et contrôle (1).""", "exercice", 25),
                ),
            },
            {
                "titre": "Mesures, géométrie et données",
                "description": "Utiliser les unités, calculer un périmètre ou une aire simple et interpréter une petite série de données.",
                "lecons": (
                    ("Choisir une unité et convertir", """Objectif : choisir une unité adaptée et convertir sans perdre le sens de la mesure.
La longueur s'exprime en mm, cm, m ou km ; la masse en g ou kg ; la durée en secondes, minutes ou heures. Une conversion doit respecter l'équivalence entre unités.
Repères : 1 m = 100 cm ; 1 km = 1 000 m ; 1 kg = 1 000 g ; 1 h = 60 min.
Exercice :
A) Convertir 2,4 m en cm.
B) Convertir 3 500 g en kg.
C) Convertir 2 h 15 min en minutes.
Correction :
A) 240 cm.
B) 3,5 kg.
C) 2 × 60 + 15 = 135 min.
Toujours écrire l'unité après le résultat.""", "exercice", 20),
                    ("Périmètre et aire de figures simples", """Objectif : distinguer la longueur du contour et la mesure de la surface.
Le périmètre est la longueur totale du contour. L'aire mesure la surface intérieure.
Rectangle de longueur L et de largeur l : périmètre P = 2 × (L + l) ; aire A = L × l.
Exemple : un rectangle de 8 m sur 5 m a P = 2 × (8 + 5) = 26 m et A = 8 × 5 = 40 m².
Exercice : un jardin rectangulaire mesure 12 m sur 7 m. Calculer son périmètre et son aire.
Correction : P = 2 × (12 + 7) = 38 m ; A = 12 × 7 = 84 m².
Attention : le périmètre s'exprime en unités de longueur, l'aire en unités carrées.""", "exercice", 25),
                    ("Lire un tableau de données et vérifier un résultat", """Objectif : extraire une information d'un tableau et calculer une moyenne simple.
Exemple de cahiers vendus : lundi 4, mardi 6, mercredi 5. Total = 4 + 6 + 5 = 15 cahiers ; moyenne par jour = 15 ÷ 3 = 5.
Exercice : une classe compte 12 élèves ayant lu 1 livre, 8 élèves ayant lu 2 livres et 5 élèves ayant lu 3 livres. Combien de livres ont été lus au total ?
Correction : 12 × 1 + 8 × 2 + 5 × 3 = 12 + 16 + 15 = 43 livres.
Pour une moyenne par élève, diviser 43 par le nombre total d'élèves : 12 + 8 + 5 = 25 ; moyenne = 43/25 = 1,72 livre par élève.
Une moyenne décrit le groupe ; elle ne signifie pas que chaque élève a lu exactement 1,72 livre.""", "exercice", 25),
                ),
            },
        ),
    },
    {
        "code": "demarrage-anglais-conversation-v1",
        "categorie": "langue",
        "titre": "English Starter: everyday communication",
        "langue": "Anglais",
        "niveau": "Débutant · repère A1 indicatif, non certifiant",
        "description": (
            "A practical beginner pathway for listening, speaking, reading and "
            "writing in familiar situations: introductions, classroom life, "
            "daily routines, places and short messages. The A1 label is only a "
            "learning reference and is not a language certificate.\n\n"
            + REPERE_ANGLAIS
            + "\n\nEditorial status: supplementary learning material. A teacher "
            "must check the current school-year objectives and approve the "
            "content before publication."
        ),
        "objectifs": (
            "Learners practise understanding simple instructions, greeting and "
            "introducing themselves, asking and answering basic questions, "
            "describing routines and familiar places, and writing a short clear "
            "dialogue or paragraph."
        ),
        "modules": (
            {
                "titre": "Greetings and introductions",
                "description": "Start, continue and close a short polite conversation.",
                "lecons": (
                    ("Greetings and polite expressions", """Goal: use common greetings in the right situation.
Useful expressions:
- Hello. / Hi.
- Good morning. / Good afternoon. / Good evening.
- How are you? — I am fine, thank you. And you?
- Nice to meet you.
Use Good morning in the morning and Good afternoon after midday. Hello and Hi are more general. Please and Thank you make a request polite.
Mini-dialogue:
A: Good morning.
B: Good morning. How are you?
A: I am fine, thank you. And you?
B: I am fine too.
Speaking practice: say the dialogue slowly, then change the greeting and response. Listen to the other person before answering.""", "conversation", 20),
                    ("Introducing yourself and another person", """Goal: give basic personal information with complete sentences.
Useful patterns:
- My name is Aina.
- I am from Madagascar.
- I live in Toamasina.
- I am a student.
- This is my friend, Hery.
- He is my friend. / She is my friend.
Use I am before a noun or adjective. Use My before a noun that belongs to you or identifies something connected to you.
Practice: introduce yourself using your first name, town and one subject you enjoy. Do not share private information such as a home address, phone number or password in a public exercise.
Self-check: can you say three complete sentences without reading?""", "cours", 20),
                    ("Practice: a first conversation", """Task: complete and practise the dialogue.
A: Hello. What is your name?
B: My name is ______.
A: Where are you from?
B: I am from ______.
A: What do you study?
B: I study ______.
A: Nice to meet you.
B: Nice to meet you too.
Written exercise: write four lines introducing an imaginary student from Madagascar. Use a name, a town and a school subject.
Correction (modèle de réponse possible):
Hello. My name is Lova. I am from Toamasina. I study English and mathematics. Nice to meet you.
Assessment guide (4 points): greeting (1), name and origin (1), study sentence (1), clear punctuation and polite ending (1). Answers may vary; other correct answers are accepted.""", "exercice", 25),
                ),
            },
            {
                "titre": "Questions, classroom language and listening",
                "description": "Understand short instructions and ask simple questions.",
                "lecons": (
                    ("Ask and answer basic questions", """Goal: form and answer simple questions.
Common questions:
- What is your name? — My name is Tiana.
- Where are you from? — I am from Madagascar.
- How are you? — I am well, thank you.
- What do you study? — I study English.
- Do you like reading? — Yes, I do. / No, I do not.
Question words: What asks about a thing or information; Where asks about a place; Who asks about a person; When asks about time.
For many questions with do, use the base form of the main verb: Do you study? not Do you studies?
Read the question carefully and answer with a complete sentence when possible.""", "cours", 20),
                    ("Understand classroom instructions", """Goal: react to short instructions used in a lesson.
Common instructions:
- Listen and repeat.
- Read the text.
- Open your notebook.
- Work in pairs.
- Write one sentence.
- Choose the correct answer.
- Please speak slowly.
Exercise: match each instruction to its action.
1) Read the text.
2) Listen and repeat.
3) Work in pairs.
4) Write one sentence.
Correction:
1) Look at the words and understand the text.
2) Hear the words, then say them again.
3) Work with one other learner.
4) Put one complete sentence in writing.
Learning tip: identify the action verb first: read, listen, work, write.""", "exercice", 20),
                    ("Short listening and reading check", """Goal: identify key information in a short everyday text.
Text:
"Hello. My name is Miora. I live in Toamasina. I go to school in the morning. My favourite subject is English. After school, I read a book."
Questions:
1) What is the student's name?
2) Where does the student live?
3) When does the student go to school?
4) What is the favourite subject?
Correction:
1) The student's name is Miora.
2) The student lives in Toamasina.
3) The student goes to school in the morning.
4) The favourite subject is English.
Extension: underline the place, circle the time expression and copy the sentence about the favourite subject. This task checks reading comprehension; it does not require personal information.""", "exercice", 25),
                ),
            },
            {
                "titre": "Daily routines, time and places",
                "description": "Describe a usual day and familiar places using short sentences.",
                "lecons": (
                    ("Talk about daily routines", """Goal: use the present simple to describe habits.
Examples:
- I wake up early.
- I go to school in the morning.
- I study English.
- I read after class.
For he, she and it, the verb often takes -s: She studies. He reads. With I, you, we and they, use the base form: They study.
Time expressions: every day, in the morning, in the afternoon, after school, on Monday.
A routine describes what usually happens, not an action happening only now.
Read the subject before choosing the verb form.""", "cours", 20),
                    ("Describe time and familiar places", """Goal: give simple information about when and where something happens.
Time examples: at 7 o'clock; in the morning; on Friday.
Place examples: at school; in the classroom; near the library; in Toamasina.
Useful sentences:
- The lesson starts at eight o'clock.
- The library is near the classroom.
- I study in the afternoon.
Do not confuse at, in and on: at is common for a clock time, in for a period or an enclosed place, and on for a day or date.
Use a simple map or classroom drawing to practise place words.""", "cours", 20),
                    ("Exercise: correct routine sentences", """Task: choose the correct form.
1) She (study / studies) English every day.
2) They (go / goes) to school in the morning.
3) He (read / reads) after class.
4) I (like / likes) mathematics.
Correction:
1) She studies English every day.
2) They go to school in the morning.
3) He reads after class.
4) I like mathematics.
Writing task: write five sentences about an imaginary learner's routine. Include two time expressions and one place expression.
Model:
Lina goes to school in the morning. She studies English at school. She reads after class. She plays a board game in the afternoon. She prepares her books in the evening.
Assessment guide: correct present simple (2), time and place expressions (2), clear sentences (1).""", "exercice", 25),
                ),
            },
            {
                "titre": "Short dialogues and independent practice",
                "description": "Combine speaking, reading and writing in a short everyday exchange.",
                "lecons": (
                    ("Build a short dialogue", """Goal: organise a conversation with a beginning, questions and a polite ending.
A useful dialogue has:
1) a greeting;
2) one or two questions;
3) clear answers;
4) a closing expression.
Example:
A: Good afternoon. Are you in the English club?
B: Yes, I am.
A: What do you practise?
B: We practise speaking and reading.
A: That sounds interesting. See you later.
B: See you.
Speak slowly, take turns and listen without interrupting. A dialogue should sound natural, not like a list of unrelated sentences.""", "conversation", 20),
                    ("Write a short paragraph", """Goal: write a connected paragraph about a familiar topic.
A paragraph begins with a main idea. The next sentences add details. Use and, but, because and then to connect ideas.
Example:
"My school day is busy but enjoyable. I study English in the morning. I work with classmates because we learn by practising together. After class, I read a short story."
Check: capital letter at the beginning, full stop at the end, correct subject and verb, and ideas in a logical order.
Avoid adding private details such as your exact home address or personal contact information.""", "cours", 20),
                    ("End-of-pathway practice", """Reading text:
"Rina is a student. She lives in Madagascar. She studies in the morning and reads in the afternoon. On Friday, she practises English with a classmate."
Questions:
1) Is Rina a student?
2) When does she study?
3) What does she do in the afternoon?
4) Who practises English with her?
Writing task: write a four-line dialogue between two imaginary learners who greet each other and talk about a school subject.
Correction:
1) Yes, she is.
2) She studies in the morning.
3) She reads in the afternoon.
4) A classmate practises English with her.
Model dialogue:
A: Hello! What subject do you like?
B: I like English. What about you?
A: I like mathematics.
B: Great. See you in class.
Indicative assessment / 10: comprehension (4), relevant questions and answers (2), grammar (2), clarity and punctuation (2).""", "exercice", 30),
                ),
            },
        ),
    },
    {
        "code": "demarrage-francais-expression-v1",
        "categorie": "langue",
        "titre": "Français pratique : comprendre, dialoguer et rédiger",
        "langue": "Français",
        "niveau": "Collège · repère T6 / 6e à confirmer",
        "description": (
            "Parcours de français centré sur les situations familières : prendre "
            "contact, poser une question, formuler une demande, se situer dans le "
            "temps et l'espace, lire un texte court et rédiger un paragraphe. "
            "L'oral et l'écrit sont travaillés ensemble.\n\n" + REPERE_FRANCAIS
            + "\n\nStatut éditorial : ressource complémentaire ; validation "
            "d'un enseignant et vérification du programme de l'année concernée "
            "obligatoires avant publication."
        ),
        "objectifs": (
            "À la fin du parcours, l'apprenant doit pouvoir comprendre l'idée "
            "principale d'un texte court, participer à un échange poli, poser "
            "des questions, distinguer fait et opinion, organiser un paragraphe "
            "et relire ses productions."
        ),
        "modules": (
            {
                "titre": "Prendre contact et se présenter",
                "description": "Établir une communication simple à l'oral et à l'écrit.",
                "lecons": (
                    ("Saluer et prendre contact", """Objectif : choisir une formule adaptée à la situation.
On peut dire « Bonjour », « Bonsoir », « Salut » ou « Bonjour Madame / Monsieur ». Le choix dépend du moment, du contexte et du degré de familiarité. Dans un échange scolaire ou administratif, privilégier une formule polie.
Exemple :
A : Bonjour, comment allez-vous ?
B : Très bien, merci. Et vous ?
A : Je vais bien, merci.
Repères : regarder son interlocuteur sans insister, écouter la réponse et laisser la personne terminer.
Exercice oral : proposer une formule pour rencontrer un enseignant, un camarade et une personne que l'on ne connaît pas.
Correction indicative : « Bonjour Madame / Monsieur » pour l'enseignant ou l'inconnu ; « Salut » peut convenir à un camarade selon le contexte.""", "cours", 20),
                    ("Se présenter et présenter quelqu'un", """Objectif : donner des informations simples avec des phrases complètes.
Formes utiles : « Je m'appelle… », « Je suis élève… », « J'habite à… » (sans donner une adresse privée), « Voici mon camarade… », « Je vous présente… ».
Les verbes être et avoir :
je suis, tu es, il/elle est ;
j'ai, tu as, il/elle a.
Exercice :
1) Compléter : Je ___ élève.
2) Compléter : Elle ___ un cahier.
3) Transformer « Il s'appelle Lova » pour parler de plusieurs personnes.
Correction :
1) Je suis élève.
2) Elle a un cahier.
3) Ils s'appellent Lova et Tovo.
Vérifier l'accord entre le sujet et le verbe.""", "exercice", 20),
                    ("Dialogue de présentation", """Consigne : lire le dialogue puis répondre.
A : Bonjour, je m'appelle Fara. Et vous ?
B : Bonjour, je suis Hery. Enchanté.
A : Vous êtes dans quelle classe ?
B : Je suis en sixième. Et vous ?
A : Moi aussi.
Questions :
1) Qui parle en premier ?
2) Quel est le prénom de la deuxième personne ?
3) Quelle information les deux personnes ont-elles en commun ?
Correction :
1) Fara parle en premier.
2) La deuxième personne s'appelle Hery.
3) Les deux personnes sont en sixième.
Production : écrire un dialogue de quatre à six répliques entre deux personnages fictifs. Utiliser une salutation, une présentation et une formule de politesse.
Critères / 5 : échange compréhensible (2), phrases correctes (2), politesse et ponctuation (1).""", "exercice", 25),
                ),
            },
            {
                "titre": "Questionner, demander et répondre",
                "description": "Construire des questions et exprimer une demande avec tact.",
                "lecons": (
                    ("Poser une question et formuler une réponse", """Objectif : utiliser les mots interrogatifs et la ponctuation.
Qui concerne une personne ; où un lieu ; quand un moment ; pourquoi une raison ; comment une manière ; combien une quantité.
Exemples :
- Où se trouve la bibliothèque ?
- Quand commence le cours ?
- Pourquoi lis-tu ce texte ?
Une question directe se termine par un point d'interrogation. Une réponse claire reprend les informations utiles.
Exercice : choisir le mot interrogatif.
1) ___ habites-tu ? (lieu)
2) ___ arrive le bus ? (moment)
3) ___ as-tu choisi ce livre ? (raison)
Correction : 1) Où ; 2) Quand ; 3) Pourquoi.
À l'oral, l'intonation peut aider à faire comprendre qu'il s'agit d'une question.""", "exercice", 20),
                    ("Demander, accepter et refuser poliment", """Objectif : formuler une demande et répondre avec respect.
Demander : « Pourriez-vous m'aider, s'il vous plaît ? », « Est-ce que je peux emprunter ce livre ? »
Accepter : « Oui, bien sûr », « Avec plaisir ».
Refuser : « Je suis désolé, je ne peux pas maintenant », « Non, merci ».
Un refus poli est clair et ne doit pas humilier l'autre personne. On peut donner une raison brève lorsqu'elle est utile.
Activité : jouer trois scènes courtes : demander un renseignement, accepter une aide, refuser une invitation sans blesser.
Auto-évaluation : la demande est-elle claire ? La réponse est-elle respectueuse ?""", "cours", 20),
                    ("Se situer dans le temps et l'espace", """Objectif : employer des repères temporels et spatiaux.
Temps : aujourd'hui, hier, demain, le matin, l'après-midi, lundi prochain.
Espace : devant, derrière, près de, à côté de, entre, à gauche de, à droite de.
Exercice :
1) Compléter : La bibliothèque est ___ de la salle de classe (à côté).
2) Compléter : Nous avons cours ___ matin.
3) Remettre dans l'ordre : « demain / nous / réviserons ».
Correction :
1) à côté.
2) le.
3) Nous réviserons demain.
Production : décrire en trois phrases le trajet entre deux lieux publics d'une ville, sans mentionner une adresse personnelle.""", "exercice", 25),
                ),
            },
            {
                "titre": "Lire et comprendre un texte",
                "description": "Repérer le thème, les informations, les connecteurs et le point de vue.",
                "lecons": (
                    ("Identifier le thème et l'idée principale", """Objectif : distinguer le sujet général de l'idée principale.
Le titre donne souvent un indice, mais il faut lire le texte entier. Repérer les mots répétés, les personnages, les lieux et les connecteurs : d'abord, ensuite, cependant, parce que, donc, enfin.
Méthode :
1) lire le titre ;
2) lire le texte une première fois sans s'arrêter ;
3) relever les mots clés ;
4) formuler en une phrase ce que le texte veut faire comprendre.
Une bonne reformulation conserve le sens sans recopier toutes les phrases.
Exercice : résumer chaque paragraphe d'un texte de classe en une phrase.""", "cours", 20),
                    ("Distinguer un fait et une opinion", """Objectif : savoir si une phrase décrit une information vérifiable ou un jugement.
Un fait peut être contrôlé par des observations ou des sources. Une opinion exprime un avis : « je pense que », « à mon avis », « c'est magnifique ».
Exercice : classer les phrases.
A) Toamasina se trouve à Madagascar.
B) Ce livre est le plus intéressant.
C) La phrase contient huit mots.
D) Les mathématiques sont la meilleure matière.
Correction :
A) Fait vérifiable.
B) Opinion.
C) Fait vérifiable en comptant les mots.
D) Opinion.
Important : une opinion peut être argumentée ; elle ne devient pas automatiquement un fait.""", "exercice", 20),
                    ("Répondre à des questions de compréhension", """Texte :
"Le club de lecture se réunit chaque vendredi à la bibliothèque de l'établissement. Les élèves choisissent un texte court, lisent silencieusement, puis partagent une idée qu'ils ont retenue. Le but est d'apprendre à écouter les autres et à expliquer son point de vue."
Questions :
1) Quand le club se réunit-il ?
2) Où se déroule la rencontre ?
3) Que font les élèves après la lecture ?
4) Quelle est l'idée principale du texte ?
Correction :
1) Chaque vendredi.
2) À la bibliothèque de l'établissement.
3) Ils partagent une idée retenue.
4) Le club aide les élèves à lire, écouter et exprimer leur point de vue.
Barème / 8 : une réponse précise vaut 2 points. Une réponse personnelle doit s'appuyer sur des éléments du texte.""", "exercice", 25),
                ),
            },
            {
                "titre": "Rédiger et réviser un texte court",
                "description": "Construire un paragraphe cohérent et relire son travail avec méthode.",
                "lecons": (
                    ("Organiser un paragraphe", """Objectif : construire un paragraphe autour d'une idée principale.
Un paragraphe comprend généralement :
- une phrase qui annonce l'idée ;
- une ou plusieurs phrases qui expliquent ou donnent un exemple ;
- une phrase qui conclut ou relie l'idée à la suite.
Les connecteurs organisent le texte : d'abord, ensuite, par exemple, cependant, enfin.
Exemple :
"Lire régulièrement aide à enrichir le vocabulaire. En découvrant de nouveaux mots, on apprend à les employer dans différentes phrases. Par exemple, un court récit peut présenter des expressions inconnues. La lecture développe donc la compréhension."
Chaque phrase doit contribuer à l'idée principale.""", "cours", 20),
                    ("Raconter un fait dans l'ordre", """Objectif : présenter un événement de façon compréhensible.
Utiliser des marqueurs temporels : au début, ensuite, pendant ce temps, puis, enfin. Employer les temps de manière cohérente et préciser les personnes ou les objets importants.
Exercice : remettre ces étapes dans l'ordre :
A) Enfin, nous avons rangé les livres.
B) D'abord, le groupe a choisi un texte.
C) Ensuite, chacun a lu un passage.
Correction : B, C, A.
Production : rédiger cinq phrases racontant une activité scolaire fictive. Ne pas ajouter de renseignements privés sur des camarades réels.""", "exercice", 25),
                    ("Réviser et corriger sa production", """Objectif : améliorer un texte en trois relectures.
Première lecture : vérifier que le texte répond au sujet et que les idées sont dans l'ordre.
Deuxième lecture : vérifier les verbes, les accords sujet-verbe et les accords dans le groupe nominal.
Troisième lecture : vérifier majuscules, ponctuation, répétitions et lisibilité.
Exercice : corriger « les élèves lit un texte puis il partage leur idée ».
Correction possible : « Les élèves lisent un texte puis ils partagent leurs idées. »
Pourquoi ? « Les élèves » est pluriel : le verbe est « lisent » ; le pronom est « ils » ; « leurs idées » s'accorde avec le sens pluriel.
Auto-évaluation / 5 : sujet respecté (1), idées organisées (1), accords (1), ponctuation (1), vocabulaire clair (1).""", "exercice", 25),
                ),
            },
        ),
    },
    {
        "code": "demarrage-physique-mesures-v1",
        "categorie": "matiere",
        "titre": "Sciences physiques : matière, mesures et circuits simples",
        "matiere": "Sciences physiques",
        "niveau": "Collège · repère T6 / 6e à confirmer",
        "description": (
            "Parcours d'initiation à la démarche scientifique et aux notions "
            "de sciences physiques : observer et mesurer, décrire les états "
            "de la matière, distinguer chaleur et température, comprendre "
            "quelques changements d'état et lire le schéma d'un circuit simple.\n\n"
            + REPERE_PHYSIQUE
            + "\n\nSécurité pédagogique : les activités sont d'abord des observations, "
            "des schémas et des analyses. Toute manipulation éventuelle relève "
            "d'un enseignant et d'un matériel scolaire adapté ; aucune activité "
            "sur le secteur électrique domestique n'est proposée.\n\n"
            "Statut éditorial : support complémentaire ; validation d'un "
            "enseignant et vérification du programme de l'année concernée "
            "obligatoires avant publication."
        ),
        "objectifs": (
            "À la fin du parcours, l'apprenant doit pouvoir décrire les états "
            "de la matière, distinguer masse et volume, choisir une unité, "
            "différencier chaleur et température, expliquer un changement "
            "d'état et interpréter le schéma d'un circuit électrique très simple."
        ),
        "modules": (
            {
                "titre": "Observer et mesurer",
                "description": "Employer un vocabulaire scientifique précis et associer une mesure à une unité.",
                "lecons": (
                    ("Démarche d'observation", """Objectif : distinguer observation, question, hypothèse et conclusion.
Une démarche scientifique commence par une observation précise. On formule ensuite une question, propose une hypothèse vérifiable, recueille des observations ou mesures, puis compare les résultats à l'hypothèse.
Exemple : on observe que l'ombre d'un objet change au cours de la journée. Question : sa longueur reste-t-elle identique ? On note l'heure et la longueur dans un tableau. La conclusion doit se limiter à ce que les observations permettent de dire.
Vocabulaire : observer = décrire ce qui est constaté ; mesurer = associer une valeur et une unité ; hypothèse = explication provisoire ; conclusion = réponse appuyée par les résultats.
La conclusion n'est pas une opinion : elle doit être justifiée.""", "cours", 20),
                    ("Grandeur, valeur et unité", """Objectif : associer chaque mesure à la grandeur et à l'unité adaptées.
Une mesure comporte une valeur numérique et une unité. 2,5 m correspond à une longueur ; 2,5 s correspond à une durée. Le nombre seul ne suffit donc pas.
Repères : longueur — mètre (m) ; masse — kilogramme (kg) ; durée — seconde (s) ; volume — litre (L) ou mètre cube (m³) selon le contexte ; température — degré Celsius (°C) pour les usages courants.
Exercice : choisir la grandeur.
1) 3 kg de riz : longueur, masse ou durée ?
2) 20 min : masse, durée ou volume ?
3) 1,5 L d'eau : volume, température ou longueur ?
Correction : 1) masse ; 2) durée ; 3) volume.
Toujours écrire l'unité et vérifier qu'elle correspond à la grandeur.""", "exercice", 20),
                    ("Lire une mesure et estimer sa cohérence", """Objectif : interpréter une mesure sans confondre précision et exactitude.
Une lecture doit respecter l'échelle et l'unité de l'instrument. Une valeur précise n'est pas nécessairement exacte si l'instrument est mal utilisé ou mal réglé.
Exercice :
A) Une bouteille contient 1,5 L. Est-ce une mesure de masse ou de volume ?
B) Un trajet dure 30 min. Quelle est la grandeur ?
C) Une table mesure 1,2 m. Combien cela représente-t-il en centimètres ?
Correction :
A) Volume.
B) Durée.
C) 1,2 × 100 = 120 cm.
Question de réflexion : pourquoi faut-il noter l'unité dans un compte rendu ? Parce que l'unité donne le sens physique du nombre et permet de comparer des mesures.""", "exercice", 20),
                ),
            },
            {
                "titre": "États et changements de la matière",
                "description": "Décrire les solides, les liquides et les gaz puis nommer les changements d'état.",
                "lecons": (
                    ("Solides, liquides et gaz", """Objectif : distinguer les trois états physiques à partir de leurs propriétés.
Un solide compact conserve généralement sa forme propre. Un liquide prend la forme du récipient et présente une surface libre horizontale au repos. Un gaz occupe l'espace disponible et peut être comprimé.
Exemples quotidiens : une pierre est un solide ; l'eau dans un verre est un liquide ; l'air est un gaz.
Un solide pulvérisé est constitué de petits grains : il peut s'écouler, mais chaque grain reste solide. Ne pas le confondre avec un liquide.
Exercice : classer le glaçon, l'eau dans une bouteille, l'air dans un ballon et le sable.
Correction : glaçon = solide ; eau = liquide ; air = gaz ; sable = solide pulvérisé.""", "cours", 20),
                    ("Nommer les changements d'état", """Objectif : utiliser les noms corrects pour décrire un changement d'état.
Fusion : solide vers liquide. Solidification : liquide vers solide. Vaporisation : liquide vers gaz (évaporation ou ébullition). Condensation ou liquéfaction : gaz vers liquide. Sublimation : solide vers gaz.
Exemples : un glaçon qui fond subit une fusion ; l'eau qui devient glace se solidifie ; des gouttelettes se forment sur une surface froide par condensation de la vapeur d'eau.
Exercice : associer chaque situation au changement d'état.
1) Un glaçon devient de l'eau.
2) L'eau devient de la glace.
3) De la vapeur forme des gouttelettes.
Correction : 1) fusion ; 2) solidification ; 3) condensation.""", "exercice", 20),
                    ("Conservation de la masse et variation du volume", """Objectif : distinguer ce qui se conserve et ce qui peut changer lors d'un changement d'état.
Dans un système fermé, la masse totale se conserve lors d'un changement d'état. Le volume peut, lui, varier. L'exemple de l'eau qui gèle montre que le volume peut augmenter même si la masse demeure la même.
Exercice de raisonnement : un échantillon d'eau de masse 200 g devient de la glace dans un récipient fermé. Quelle masse totale attend-on après solidification ? Peut-on affirmer que le volume reste identique ?
Correction : la masse totale attendue est 200 g si rien n'est perdu ni ajouté ; le volume n'est pas nécessairement identique.
Le raisonnement doit préciser la condition du système fermé.""", "exercice", 25),
                ),
            },
            {
                "titre": "Température, chaleur et évaporation",
                "description": "Ne pas confondre une grandeur mesurée et un transfert thermique.",
                "lecons": (
                    ("Distinguer température et chaleur", """Objectif : employer correctement les mots température et chaleur.
La température caractérise l'état thermique d'un corps et se mesure avec un thermomètre. La chaleur désigne un transfert d'énergie thermique entre des systèmes en raison d'une différence de température.
Dire qu'un objet a une température de 25 °C est une mesure. Dire que de la chaleur est transférée décrit un échange d'énergie.
Exercice : classer les affirmations.
A) « La température de l'eau est de 20 °C. »
B) « De l'énergie thermique passe du corps le plus chaud vers le corps le plus froid. »
Correction : A décrit une température ; B décrit un transfert thermique.
Ne pas utiliser les deux mots comme s'ils avaient le même sens.""", "cours", 20),
                    ("Évaporation et ébullition", """Objectif : différencier deux formes de vaporisation.
L'évaporation peut se produire à la surface d'un liquide et à différentes températures. Elle est favorisée notamment par une surface exposée plus grande, un air plus sec et un mouvement d'air plus important.
L'ébullition se produit dans tout le liquide lorsque les conditions de pression et de température permettent la formation de bulles de vapeur.
Exercice : une flaque disparaît progressivement sans bouillir. Quel phénomène explique surtout cette disparition ?
Correction : l'évaporation.
Question : une casserole d'eau qui forme des bulles dans tout le liquide est-elle en évaporation ou en ébullition ?
Correction : en ébullition.
Ces phénomènes sont étudiés ici par observation et schémas, sans expérience domestique demandée.""", "exercice", 20),
                    ("Lire un tableau de température", """Objectif : interpréter une série de mesures et décrire une tendance.
Exemple de mesures prises à différents moments dans un relevé fictif : 8 h : 22 °C ; 10 h : 25 °C ; 12 h : 28 °C ; 14 h : 27 °C.
Questions :
1) À quel moment la température mesurée est-elle la plus élevée ?
2) Entre quelles heures la valeur diminue-t-elle ?
3) Quelle est la différence entre la valeur maximale et la valeur minimale ?
Correction :
1) À 12 h, avec 28 °C.
2) Entre 12 h et 14 h.
3) 28 - 22 = 6 °C.
Conclusion : les mesures montent puis diminuent légèrement. Une série fictive permet de s'entraîner à lire un tableau ; elle ne représente pas une prévision météo réelle.""", "exercice", 25),
                ),
            },
            {
                "titre": "Circuits électriques simples et transformations",
                "description": "Lire un circuit simple sur schéma et distinguer transformation physique et transformation chimique.",
                "lecons": (
                    ("Les éléments d'un circuit simple", """Objectif : reconnaître les éléments d'un circuit électrique représenté.
Un circuit scolaire très simple peut comporter une pile, des fils, un interrupteur et une lampe adaptée à une basse tension. Pour que la lampe soit allumée, le circuit doit former une boucle fermée. Un interrupteur ouvert interrompt le circuit.
Vocabulaire : générateur = source électrique ; récepteur = élément qui utilise l'énergie ; conducteur = élément permettant le passage du courant dans le circuit étudié.
Sécurité : cette leçon porte sur des symboles et des schémas. Ne jamais manipuler une prise, un fil secteur ou une installation domestique. Toute démonstration matérielle relève d'un enseignant avec un kit scolaire adapté.""", "cours", 20),
                    ("Lire et compléter un schéma", """Objectif : suivre le trajet représenté et repérer une interruption.
Situation A : le schéma représente une pile, des fils, un interrupteur fermé et une lampe dans une boucle complète.
Situation B : le même schéma présente un interrupteur ouvert.
Questions :
1) Dans quelle situation la boucle est-elle fermée ?
2) Dans quelle situation la lampe peut-elle être alimentée selon le schéma scolaire ?
3) Quel élément commande l'ouverture ou la fermeture du circuit ?
Correction :
1) Situation A.
2) Situation A.
3) L'interrupteur.
Dessiner uniquement les symboles normalisés vus en classe et légender chaque élément.""", "exercice", 20),
                    ("Transformation physique ou chimique", """Objectif : distinguer une transformation qui change l'état ou l'aspect d'une substance d'une réaction qui forme de nouvelles substances.
Une transformation physique modifie l'état, la forme ou l'aspect sans créer une nouvelle substance (exemple : l'eau liquide qui gèle).
Une transformation chimique produit une ou plusieurs nouvelles substances. Elle peut être décrite par des réactifs et des produits. Les observations doivent être interprétées avec prudence : un seul indice ne suffit pas toujours.
Exercice :
A) L'eau devient de la glace.
B) Un morceau de papier est déchiré.
C) Une réaction chimique étudiée en classe forme de nouvelles substances.
Correction :
A) Transformation physique.
B) Transformation physique.
C) Transformation chimique.
Bilan / 5 : définition d'une transformation physique (2), définition d'une transformation chimique (2), classement justifié d'un exemple (1). Toute expérience de chimie doit être conçue et encadrée par l'enseignant ; aucune manipulation à domicile n'est demandée.""", "exercice", 25),
                ),
            },
        ),
    },
    {
        "code": "demarrage-informatique-usages-numeriques-v1",
        "categorie": "matiere",
        "titre": "Culture numérique : fichiers, recherche et sécurité",
        "matiere": "Culture numérique",
        "niveau": "Débutant · collège et lycée",
        "description": (
            "Parcours transversal de culture numérique : comprendre les "
            "appareils et les fichiers, rechercher et vérifier une information, "
            "protéger ses comptes, rédiger un document et raisonner par étapes. "
            "Les exemples privilégient les usages scolaires accessibles sur "
            "ordinateur ou téléphone.\n\n" + REPERE_NUMERIQUE
            + "\n\nStatut éditorial : support complémentaire conçu par "
            "MITARIDALA ; il ne remplace pas un programme officiel de technologie, "
            "d'informatique ou de sciences numériques."
        ),
        "objectifs": (
            "À la fin du parcours, l'apprenant doit pouvoir organiser des fichiers, "
            "identifier le type d'un document, vérifier une information en ligne, "
            "adopter des réflexes de protection de compte, produire un document "
            "clair et décomposer une tâche en étapes."
        ),
        "modules": (
            {
                "titre": "Appareils, fichiers et dossiers",
                "description": "Comprendre les éléments de base et organiser les ressources scolaires.",
                "lecons": (
                    ("Appareil, application et fichier", """Objectif : distinguer le matériel, le programme et les données.
Un appareil est un équipement physique (ordinateur, tablette ou téléphone). Une application est un programme qui aide à réaliser une tâche. Un fichier contient des données : texte, image, tableau ou présentation.
Un système d'exploitation gère les ressources de l'appareil et permet d'ouvrir les applications. Une connexion Internet n'est pas nécessaire pour ouvrir tous les fichiers : certains sont stockés localement.
Exercice : classer « téléphone », « application de traitement de texte », « document de cours PDF ».
Correction : téléphone = appareil ; application = programme ; document PDF = fichier.
Vocabulaire : ne pas confondre l'icône d'une application et le document créé avec cette application.""", "cours", 20),
                    ("Organiser les fichiers et les dossiers", """Objectif : ranger des fichiers pour les retrouver facilement.
Un dossier rassemble des fichiers ou d'autres dossiers. Choisir un nom descriptif : Maths_Fractions, Français_Lecture ou Physique_Mesures. Ajouter une date lorsque cela aide à distinguer les versions, par exemple 2026-12-03.
Éviter les noms comme « nouveau document final final ». Conserver une copie de travail et utiliser uniquement les espaces de sauvegarde approuvés par l'établissement.
Exercice : proposer une arborescence de dossiers pour trois matières et deux types de documents.
Correction possible :
Cours/
  Mathematiques/
    Lecons/
    Exercices/
  Francais/
    Lecons/
    Exercices/
  Physique/
    Lecons/
    Exercices/
Plusieurs organisations sont correctes si elles sont cohérentes et faciles à parcourir.""", "exercice", 20),
                    ("Formats et partage de documents", """Objectif : reconnaître qu'un format influence l'usage d'un fichier.
Un fichier .pdf conserve souvent la mise en page ; .odt ou .docx sert à modifier un document texte ; .jpg ou .png contient une image ; .csv présente des données sous forme de valeurs séparées.
Avant le partage : vérifier le nom, le format, la version et les informations personnelles contenues dans le document. Ne pas envoyer le fichier d'une autre personne sans autorisation.
Exercice : choisir un format adapté pour (1) distribuer une fiche qui ne doit pas changer de mise en page ; (2) collaborer sur un texte modifiable.
Correction : (1) PDF ; (2) un format de document modifiable partagé dans l'espace autorisé.
Un format ne garantit pas à lui seul la qualité ou la sécurité du contenu.""", "exercice", 20),
                ),
            },
            {
                "titre": "Rechercher et évaluer une information",
                "description": "Élaborer une recherche claire et vérifier l'origine d'une information.",
                "lecons": (
                    ("Formuler une recherche efficace", """Objectif : transformer une question en mots clés précis.
Une recherche utile contient les mots importants, le lieu ou la période si nécessaire et le type de document attendu. Éviter une phrase trop longue si quelques termes précis suffisent.
Exemple : au lieu de « je veux tout savoir sur la pluie », essayer « cycle de l'eau cours collège ».
Lire le titre et l'extrait avant d'ouvrir un résultat. Comparer plusieurs sources indépendantes pour les informations importantes.
Exercice : proposer deux recherches pour trouver une explication scolaire sur les états de l'eau.
Correction possible : « états de la matière eau cours collège » ; « changements d'état de l'eau sciences physiques ».
Une recherche doit servir une question claire, pas collecter des pages sans objectif.""", "cours", 20),
                    ("Vérifier une source", """Objectif : examiner l'auteur, la date, l'organisation et les preuves.
Questions à poser :
- Qui a publié l'information ?
- À quelle date ?
- Quelle organisation est responsable ?
- L'affirmation est-elle appuyée par un document, une donnée ou une référence ?
- Une autre source fiable confirme-t-elle le point important ?
Un site officiel peut être une source primaire pour ses propres programmes ou décisions. Un billet anonyme peut servir de piste, mais pas de preuve suffisante.
Exercice : comparer une page du ministère et un message sans auteur qui affirme qu'un examen est annulé.
Correction : consulter l'annonce datée du ministère ou de l'établissement ; ne pas partager le message anonyme comme un fait.""", "exercice", 25),
                    ("Citer une source et éviter le copier-coller", """Objectif : identifier l'origine d'une information et reformuler honnêtement.
Une citation indique la source d'une idée, d'un chiffre ou d'un extrait. Une référence utile contient au minimum le titre, l'organisme ou l'auteur, la date lorsqu'elle est disponible et le lien ou le nom du document.
Reformuler ne signifie pas remplacer quelques mots : il faut comprendre l'idée puis l'expliquer avec ses propres phrases. Les citations exactes doivent rester courtes et être signalées.
Exercice : rédiger une référence pour une page intitulée « Programme scolaire de 6e », publiée par le Ministère de l'Éducation nationale, consultée le 3 décembre 2026.
Correction possible : Ministère de l'Éducation nationale, « Programme scolaire — classe de 6e », document annoncé à partir de 2015-2016, consulté le 03/12/2026, URL du document.
La date de consultation ne doit pas être confondue avec la date de publication.""", "exercice", 25),
                ),
            },
            {
                "titre": "Protection des comptes et vie privée",
                "description": "Reconnaître les informations à protéger et les demandes suspectes.",
                "lecons": (
                    ("Protéger ses accès", """Objectif : comprendre pourquoi les identifiants et codes sont confidentiels.
Un mot de passe est personnel. Ne pas le communiquer à un camarade, à un formateur ou à une personne qui prétend aider. Un code de validation ou de récupération est également privé.
Utiliser des mots de passe différents pour les services importants et activer une validation supplémentaire lorsque l'établissement ou le service le propose. Se déconnecter sur un appareil partagé.
L'équipe d'assistance sérieuse ne doit pas demander de révéler un mot de passe ou un code à usage unique.
Exercice : un message demande ton code de connexion pour « vérifier ton compte ». Quelle est la bonne réaction ?
Correction : ne pas transmettre le code ; ne pas répondre au message ; ouvrir soi-même le service officiel ou demander conseil au support vérifié ou à un adulte de confiance.""", "cours", 20),
                    ("Reconnaître un message suspect", """Objectif : repérer les signaux d'alerte d'un message trompeur.
Signaux possibles : urgence inhabituelle, promesse trop belle, menace de fermeture immédiate, demande d'argent, de mot de passe ou de code, lien inattendu, expéditeur incohérent.
Ne pas cliquer sur un lien douteux et ne pas télécharger une pièce jointe inattendue. Vérifier l'information par un canal officiel déjà connu.
Exercice : « Ton compte sera supprimé dans 10 minutes. Envoie ton code pour le garder. » Identifier deux signaux d'alerte et proposer une réponse sûre.
Correction : pression temporelle et demande de code. Ne pas répondre ; consulter directement le site ou le support officiel.""", "exercice", 20),
                    ("Respecter la vie privée et les droits", """Objectif : partager des informations de façon responsable.
Une donnée personnelle peut identifier une personne ou révéler sa situation : coordonnées, identifiants, photos, résultats, localisation. Avant de publier, vérifier le consentement des personnes concernées et les règles de l'établissement.
Ne pas publier la photo, le travail ou le numéro d'un camarade sans autorisation. Utiliser des exemples fictifs dans les exercices.
Exercice : un élève veut publier une photo de groupe prise en classe. Que doit-il vérifier ?
Correction : demander l'autorisation des personnes concernées, respecter les règles de l'établissement et éviter de révéler des informations sensibles. Si une personne refuse, ne pas publier son image.
Règle : être respectueux en ligne comme dans une conversation en face à face.""", "exercice", 25),
                ),
            },
            {
                "titre": "Créer un document et raisonner par étapes",
                "description": "Produire un document lisible, traiter des données simples et décomposer une tâche.",
                "lecons": (
                    ("Créer un document clair", """Objectif : structurer une page destinée à être lue.
Un document scolaire comprend un titre explicite, des sous-titres, des paragraphes courts et des listes lorsque cela clarifie les informations. Employer une police lisible, un contraste suffisant et des noms cohérents pour les fichiers.
Relire le document avant de l'envoyer : orthographe, ordre des idées, sources, date et informations personnelles.
Exercice : proposer la structure d'une fiche de révision sur les fractions.
Correction possible : titre ; objectif ; définition ; méthode ; exemple résolu ; exercices ; corrigés ; références.
Une mise en page simple et cohérente est préférable à une décoration qui gêne la lecture.""", "cours", 20),
                    ("Lire un petit tableau de données", """Objectif : lire les lignes, colonnes, unités et totaux d'un tableau.
Exemple :
Matière | Exercices terminés
Mathématiques | 4
Français | 3
Physique | 2
Total | 9
Questions :
1) Quelle matière comporte le plus d'exercices terminés ?
2) Combien y en a-t-il au total ?
Correction :
1) Mathématiques, avec 4.
2) 4 + 3 + 2 = 9.
Dans un tableur, une formule de somme permet d'additionner une plage de cellules. Toujours vérifier les cellules incluses et les unités.""", "exercice", 20),
                    ("Décomposer une tâche en étapes", """Objectif : représenter un algorithme comme une suite d'instructions ordonnées.
Un algorithme décrit une méthode pour résoudre un problème. Il peut être écrit en langage courant, sans connaître un langage de programmation.
Exemple : préparer une fiche de révision.
1) choisir le sujet ;
2) lister les notions ;
3) sélectionner un exemple ;
4) écrire un exercice ;
5) vérifier le corrigé ;
6) enregistrer le document.
Exercice : écrire les étapes pour calculer la moyenne de trois notes.
Correction :
1) lire les trois notes ;
2) les additionner ;
3) diviser la somme par 3 ;
4) afficher le résultat.
Vérifier que chaque étape est claire et que l'ordre permet d'obtenir le résultat.""", "exercice", 25),
                ),
            },
        ),
    },
)
