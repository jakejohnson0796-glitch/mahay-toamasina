"""Parcours de démarrage du Centre de formation.

Ces supports sont des bases éditoriales générales : ils ne sont pas présentés
comme des programmes officiels malgaches et restent en attente de revue admin.
Le seed est idempotent grâce à FormationCours.code_catalogue.
"""
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from .models import RoleUtilisateur, Utilisateur
from .models_formation import FormationCours, FormationModule, FormationLecon


CATALOGUE_INITIAL = (
    {
        "code": "demarrage-mathematiques-fondamentaux-v1",
        "categorie": "matiere",
        "titre": "Mathématiques essentielles : fractions, proportions et équations",
        "matiere": "Mathématiques",
        "niveau": "Collège / début lycée",
        "description": (
            "Parcours de démarrage général pour consolider les fractions, les proportions "
            "et les équations simples. Support pédagogique de base, non présenté comme "
            "un programme officiel ; publication après relecture humaine."
        ),
        "objectifs": "Calculer avec des fractions, raisonner sur des proportions et résoudre des équations simples.",
        "modules": (
            {
                "titre": "Fractions et nombres rationnels",
                "description": "Comprendre, simplifier et calculer avec des fractions.",
                "lecons": (
                    ("Comprendre une fraction", "Une fraction représente une ou plusieurs parts égales d'un tout. Le numérateur indique le nombre de parts considérées ; le dénominateur indique en combien de parts égales le tout est partagé. Exemple : 3/4 signifie trois parts sur quatre parts égales. Deux fractions peuvent représenter la même valeur, par exemple 1/2 et 2/4. Pour simplifier une fraction, on divise le numérateur et le dénominateur par un même diviseur non nul.", "cours", 20),
                    ("Additionner et comparer des fractions", "Pour additionner des fractions, commence par chercher un dénominateur commun. Par exemple : 1/4 + 2/4 = 3/4. Si les dénominateurs sont différents, transforme les fractions en fractions équivalentes avant d'additionner. Pour comparer deux fractions positives, utilise un dénominateur commun ou compare leurs produits en croix. Vérifie toujours que le résultat est cohérent avec les valeurs de départ.", "exercice", 25),
                ),
            },
            {
                "titre": "Proportions et équations simples",
                "description": "Passer d'une situation concrète à un calcul.",
                "lecons": (
                    ("Reconnaître une situation proportionnelle", "Deux grandeurs sont proportionnelles lorsque l'une s'obtient en multipliant l'autre par un même nombre. Exemple : si un cahier coûte 2 000 ariary, trois cahiers identiques coûtent 3 × 2 000 ariary. Présente les unités à chaque étape et vérifie que le résultat répond à la question.", "cours", 20),
                    ("Résoudre une équation du premier degré", "Une équation est une égalité qui contient une inconnue. Pour résoudre x + 5 = 12, on soustrait 5 des deux côtés : x = 7. La règle essentielle est de réaliser la même opération sur les deux membres. Termine en remplaçant x par la valeur trouvée dans l'équation initiale.", "exercice", 25),
                ),
            },
        ),
    },
    {
        "code": "demarrage-anglais-conversation-v1",
        "categorie": "langue",
        "titre": "English Starter : premières conversations du quotidien",
        "langue": "Anglais",
        "niveau": "Débutant (repère A1 indicatif)",
        "description": (
            "Parcours d'initiation à l'anglais oral : se présenter, poser des questions simples "
            "et échanger dans des situations quotidiennes. Le niveau A1 est un repère indicatif, "
            "pas une certification."
        ),
        "objectifs": "Se présenter, comprendre des questions courantes et construire des phrases simples.",
        "modules": (
            {
                "titre": "Se présenter et saluer",
                "description": "Vocabulaire et phrases courtes pour démarrer une conversation.",
                "lecons": (
                    ("Greetings and introductions", "Useful expressions: Hello. Good morning. Good afternoon. My name is ____. I am from Madagascar. Nice to meet you. Practice saying your name, where you are from and one thing you enjoy. Speak slowly and leave space for the other person to answer.", "conversation", 20),
                    ("Asking simple questions", "Useful questions: What is your name? Where are you from? How are you? What do you study? Use a question mark in writing and a rising intonation for many yes/no questions. Example: Where are you from? — I am from Toamasina.", "exercice", 20),
                ),
            },
            {
                "titre": "Parler de sa journée",
                "description": "Décrire des activités habituelles avec des phrases simples.",
                "lecons": (
                    ("Daily routines", "Use the present simple for routines: I study in the morning. I go to class. I practise English. For he, she and it, the verb often takes -s: She studies. Add time expressions such as every day, in the morning and after school.", "cours", 25),
                    ("A short everyday dialogue", "Practise a short dialogue about a normal day. Ask: What time do you start? What do you do after class? Answer with one or two complete sentences. Then change one detail and repeat the dialogue using your own information.", "conversation", 20),
                ),
            },
        ),
    },
    {
        "code": "demarrage-francais-expression-v1",
        "categorie": "langue",
        "titre": "Français pratique : comprendre et s'exprimer clairement",
        "langue": "Français",
        "niveau": "Débutant / intermédiaire",
        "description": (
            "Parcours général pour améliorer la compréhension d'un court texte, enrichir "
            "son vocabulaire et organiser une réponse écrite. Publication après revue humaine."
        ),
        "objectifs": "Identifier l'idée principale, construire des phrases claires et organiser un paragraphe.",
        "modules": (
            {
                "titre": "Comprendre un texte court",
                "description": "Lire avec méthode et distinguer l'essentiel des détails.",
                "lecons": (
                    ("Repérer l'idée principale", "Lis d'abord le titre et la première phrase. Demande-toi de quoi parle le texte et quelle information l'auteur veut transmettre. Repère ensuite les mots qui reviennent et les connecteurs comme parce que, cependant, donc et enfin. Reformule l'idée principale avec tes propres mots sans recopier tout le texte.", "cours", 20),
                    ("Distinguer fait et opinion", "Un fait peut être vérifié à l'aide d'éléments observables. Une opinion exprime un jugement ou un point de vue. Des expressions comme je pense que, à mon avis ou il me semble signalent souvent une opinion. Pour chaque phrase, demande-toi si elle peut être vérifiée ou si elle exprime une appréciation.", "exercice", 20),
                ),
            },
            {
                "titre": "Construire un paragraphe",
                "description": "Organiser une idée, des explications et une conclusion.",
                "lecons": (
                    ("La structure d'un paragraphe", "Un paragraphe clair présente une idée principale, la développe avec une explication ou un exemple, puis se termine par une phrase qui relie les éléments. Utilise des connecteurs adaptés : d'abord, ensuite, par exemple, en revanche et enfin. Une phrase doit porter une idée compréhensible.", "cours", 25),
                    ("Réviser son écrit", "Relis ton texte en trois passages. D'abord, vérifie que chaque phrase est compréhensible. Ensuite, contrôle les accords, les verbes et la ponctuation. Enfin, supprime les répétitions inutiles et vérifie que chaque exemple soutient bien l'idée principale.", "exercice", 20),
                ),
            },
        ),
    },
    {
        "code": "demarrage-physique-mesures-v1",
        "categorie": "matiere",
        "titre": "Physique : mesures, unités et conversions",
        "matiere": "Physique",
        "niveau": "Collège / lycée",
        "description": (
            "Parcours de base consacré aux grandeurs physiques, aux unités du système "
            "international et aux conversions simples. Les exercices sont généraux et "
            "doivent être rapprochés du cours suivi par l'apprenant."
        ),
        "objectifs": "Identifier une grandeur, choisir une unité cohérente et convertir sans perdre le sens physique.",
        "modules": (
            {
                "titre": "Grandeurs et unités",
                "description": "Comprendre ce qu'une mesure représente.",
                "lecons": (
                    ("Grandeur, valeur et unité", "Une mesure associe une valeur numérique à une unité. Par exemple, 2,5 m représente une longueur. Le nombre seul ne suffit pas : 2,5 mètres et 2,5 secondes ne décrivent pas la même grandeur. Avant un calcul, note les grandeurs et leurs unités.", "cours", 20),
                    ("Les unités courantes", "La longueur se mesure notamment en mètre (m), la masse en kilogramme (kg) et la durée en seconde (s). La vitesse s'exprime souvent en m/s. Vérifie que l'unité correspond bien à la grandeur mesurée et conserve les unités dans les étapes du calcul.", "exercice", 20),
                ),
            },
            {
                "titre": "Conversions et cohérence",
                "description": "Convertir les unités et vérifier les résultats.",
                "lecons": (
                    ("Préfixes du système international", "Les préfixes indiquent des multiples ou des sous-multiples : kilo signifie mille fois l'unité, centi signifie un centième et milli signifie un millième. Ainsi, 1 km = 1 000 m et 1 m = 100 cm. Écris le facteur de conversion avant de calculer.", "cours", 20),
                    ("Vérifier une conversion", "Exemple : 250 cm = 2,5 m, car 100 cm correspondent à 1 m. Pour vérifier, demande-toi si le nombre doit augmenter ou diminuer lorsque tu changes d'unité. Un résultat numérique plausible mais avec une unité erronée reste une mauvaise réponse.", "exercice", 20),
                ),
            },
        ),
    },
    {
        "code": "demarrage-informatique-usages-numeriques-v1",
        "categorie": "matiere",
        "titre": "Informatique : premiers pas et usages numériques sûrs",
        "matiere": "Informatique",
        "niveau": "Débutant",
        "description": (
            "Initiation aux fichiers, à la recherche d'information et aux habitudes de "
            "sécurité numérique. Ce parcours ne demande aucun partage de mot de passe "
            "ni l'installation d'un logiciel inconnu."
        ),
        "objectifs": "Organiser ses fichiers, évaluer une source et protéger ses accès numériques.",
        "modules": (
            {
                "titre": "Comprendre son environnement numérique",
                "description": "Se repérer dans les fichiers, dossiers et applications.",
                "lecons": (
                    ("Fichiers et dossiers", "Un fichier contient une information ; un dossier sert à organiser des fichiers. Utilise des noms clairs, par exemple Cours_Mathematiques_2026. Garde une copie de travail et une sauvegarde dans un espace approuvé. Vérifie le format avant de partager un document.", "cours", 20),
                    ("Rechercher et vérifier une information", "Lis le titre, l'auteur, la date et l'organisation qui publie une page. Compare les affirmations importantes avec une autre source fiable. Une page bien présentée n'est pas automatiquement exacte. Ne partage pas les données privées d'une autre personne.", "exercice", 20),
                ),
            },
            {
                "titre": "Protéger ses comptes",
                "description": "Adopter des réflexes simples de sécurité.",
                "lecons": (
                    ("Mots de passe et codes", "Choisis un mot de passe unique et difficile à deviner. Ne le communique jamais à un camarade, à un formateur ou à un prétendu support. Un code de validation est aussi privé qu'un mot de passe. Active la double authentification lorsqu'elle est disponible.", "cours", 20),
                    ("Reconnaître une demande suspecte", "Méfie-toi d'un message urgent qui demande un mot de passe, un code, de l'argent ou des informations personnelles. Ne clique pas sur un lien inattendu. Ouvre toi-même le site officiel ou demande l'avis d'un adulte de confiance ou du support de la plateforme.", "exercice", 20),
                ),
            },
        ),
    },
)


def semer_catalogue_initial(session: Session) -> int:
    """Ajoute une fois les parcours de démarrage, tous en attente de validation."""
    administrateur = session.exec(
        select(Utilisateur)
        .where(Utilisateur.role == RoleUtilisateur.ADMIN, Utilisateur.banni.is_(False))
        .order_by(Utilisateur.id)
    ).first()
    if not administrateur:
        return 0

    # Sérialise le seed entre les deux services Render qui partagent la base.
    # Le verrou de ligne est gardé jusqu'au commit du catalogue.
    session.exec(
        select(Utilisateur)
        .where(Utilisateur.id == administrateur.id)
        .with_for_update()
    ).one()

    ajoutes = 0
    for definition in CATALOGUE_INITIAL:
        existant = session.exec(
            select(FormationCours).where(
                FormationCours.code_catalogue == definition["code"]
            )
        ).first()
        if existant:
            continue

        cours = FormationCours(
            code_catalogue=definition["code"],
            categorie=definition["categorie"],
            titre=definition["titre"],
            matiere=definition.get("matiere"),
            langue=definition.get("langue"),
            niveau=definition["niveau"],
            description=definition["description"],
            objectifs=definition["objectifs"],
            mode_accompagnement="mixte",
            statut="en_attente",
            createur_id=administrateur.id,
        )
        session.add(cours)
        session.flush()

        for ordre_module, definition_module in enumerate(definition["modules"], start=1):
            module = FormationModule(
                cours_id=cours.id,
                titre=definition_module["titre"],
                description=definition_module["description"],
                ordre=ordre_module,
            )
            session.add(module)
            session.flush()
            for ordre_lecon, (titre, contenu, type_activite, duree) in enumerate(
                definition_module["lecons"], start=1
            ):
                session.add(
                    FormationLecon(
                        module_id=module.id,
                        titre=titre,
                        contenu=contenu,
                        type_activite=type_activite,
                        duree_minutes=duree,
                        ordre=ordre_lecon,
                    )
                )
        ajoutes += 1

    if ajoutes:
        try:
            session.commit()
        except IntegrityError:
            # Les deux services Render peuvent initialiser la même base au
            # même moment. L'index unique code_catalogue arbitre la course ;
            # la seconde initialisation ne doit pas faire échouer /ready.
            session.rollback()
            return 0
    return ajoutes
