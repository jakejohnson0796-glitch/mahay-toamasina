from pathlib import Path

from jinja2 import Environment, FileSystemLoader


ROOT = Path(__file__).resolve().parents[1]


def lire(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_inscription_commence_par_une_selection_explicite_du_profil():
    template = lire("app/templates/register.html")
    choix = template.index('id="bloc-choix-profil"')
    compte = template.index('<p class="auth-section-title">2. Votre compte</p>')

    assert choix < compte
    assert 'Quel profil veux-tu créer ?' in template
    assert 'À qui s’adresse ce compte ?' in template
    assert 'name="role" value="etudiant" required' in template
    assert 'name="role" value="professeur" required' in template
    assert 'name="role" value="repetiteur" required' in template
    assert 'name="role" value="sponsor" required' in template
    assert 'Élève / étudiant(e)' in template
    assert 'Professeur / enseignant(e)' in template
    assert 'Répétiteur / répétitrice' in template
    assert 'Sponsor / partenaire' in template
    # Aucun profil ne doit être présélectionné silencieusement.
    assert 'name="role" value="etudiant" checked' not in template
    assert 'value="etudiant" selected' not in template


def test_les_profils_soumis_a_validation_restent_clairement_identifies():
    template = lire("app/templates/register.html")
    route = lire("app/routers/auth_router.py")
    assert "validation-profils-aide" in template
    assert "avant l’accès à l’espace correspondant" in template
    assert 'statut_verification_enseignant=("en_attente" if est_demande_enseignant else "non_concerne")' in route
    assert 'statut_verification_repetiteur=("en_attente" if est_demande_repetiteur else "non_concerne")' in route
    assert 'statut_verification_sponsor=("en_attente" if est_demande_sponsor else "non_concerne")' in route
    assert "profil_validation_requise(utilisateur)" in route


def test_choix_profil_synchronise_les_champs_academiques_et_la_progression():
    template = lire("app/templates/register.html")
    ui = lire("app/static/js/auth-ui.js")
    scolaire = lire("app/static/js/cascade-scolaire.js")

    assert 'id="role" class="auth-profile-sync"' in template
    assert 'roleSelect.value = option.value' in ui
    assert 'roleSelect.dispatchEvent(new Event("change", { bubbles: true }))' in ui
    assert 'const profile = document.getElementById("role")' in scolaire
    assert 'data-step="4"' in template
    # La progression est maintenant pilotée par l'assistant à quatre étapes.
    # Le rôle reste synchronisé avec les cartes et l'étape académique est
    # sautée uniquement lorsque le profil/parcours ne la nécessite pas.
    assert "setEtapeActive(numeroEtape)" in ui
    assert "function profilSelectionne()" in ui
    assert 'const role = profilSelectionne()' in ui
    assert "function actualiserProgression()" in ui
    assert 'element.classList.toggle("is-active", numero === etapeActuelle)' in ui
    assert "function afficherEtape(numero, deplacement)" in ui
    assert "if (numero === 3 && !doitAfficherParcoursAcademique()) numero = 4;" in ui


def test_parent_responsable_reste_un_parcours_distinct_et_valide():
    template = lire("app/templates/register.html")
    ui = lire("app/static/js/auth-ui.js")
    route = lire("app/routers/auth_router.py")

    assert 'id="mode_responsable"' in template
    assert 'modeResponsable.addEventListener("change", actualiser)' in ui
    assert 'roleField.hidden = estResponsable' in ui
    assert 'if est_responsable:' in route
    assert 'profil_demande = "responsable"' in route


def test_template_inscription_compile():
    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"))
    assert env.get_template("register.html") is not None


def test_nouveaux_libelles_inscription_sont_traduits_en_malgache_et_anglais():
    language = lire("app/static/js/langue.js")
    libelles = [
        "Rejoindre MITARIDALA",
        "Les possibilités offertes par MITARIDALA",
        "Un espace adapté à ton rôle dans la communauté éducative.",
        "Élève, étudiant, enseignant, répétiteur ou partenaire : choisis ton profil pour découvrir un parcours d’inscription adapté à tes besoins.",
        "Apprendre, réviser et progresser avec un espace étudiant.",
        "Enseigner ou accompagner les apprenants après validation du profil.",
        "Soutenir la communauté éducative comme partenaire ou sponsor.",
        "Quel profil veux-tu créer ?",
        "Commence par choisir ton rôle. Les informations demandées ensuite s’adapteront à ton choix.",
        "À qui s’adresse ce compte ?",
        "Sélectionne le profil qui correspond à ton utilisation de MITARIDALA.",
        "Élève / étudiant(e)",
        "Professeur / enseignant(e)",
        "Répétiteur / répétitrice",
        "Sponsor / partenaire",
        "Apprendre, réviser, suivre les cours et progresser.",
        "Enseigner, partager des cours et accompagner les apprenants.",
        "Proposer un accompagnement et des séances de soutien.",
        "Soutenir les apprenants ou proposer des services utiles.",
        "Tu pourras compléter ton profil après la création du compte.",
        "L’élève / étudiant peut commencer immédiatement. Les demandes de professeur, enseignant, répétiteur et sponsor sont vérifiées par l’administration avant l’accès à l’espace correspondant. Le choix du profil n’accorde jamais de droits automatiquement.",
        "Parent / responsable légal",
        "Demander un espace famille, soumis à validation administrative et vérification du lien avec chaque enfant.",
        "Chaque compte est protégé par les règles de validation de MITARIDALA. Les accès enseignants, répétiteurs, sponsors et responsables légaux ne sont ouverts qu’après approbation administrative.",
    ]

    for libelle in libelles:
        assert language.count(f'"{libelle}":') == 2, (
            f"Le libellé doit exister dans les dictionnaires malagasy et anglais : {libelle}"
        )



def test_galerie_des_apprenants_malagasy_est_complete_et_accessible():
    template = lire("app/templates/register.html")
    images = [
        ("images/mitaridala-primaire.webp", "Primaire"),
        ("images/mitaridala-college.webp", "Collège"),
        ("images/mitaridala-universite.webp", "Université"),
    ]
    for chemin, niveau in images:
        assert chemin in template
        assert niveau in template
        assert (ROOT / "app" / "static" / chemin).is_file()

    assert 'class="auth-school-gallery"' in template
    assert "Un même chemin, du primaire à l’université." in template


def test_nouveaux_libelles_de_la_galerie_sont_traduits_en_malgache_et_anglais():
    language = lire("app/static/js/langue.js")
    libelles = [
        "Primaire",
        "Collège",
        "Université",
        "Les premiers apprentissages",
        "Grandir et progresser",
        "Construire son avenir",
        "Un même chemin, du primaire à l’université.",
        "Écoliers malagasy du primaire se rendant à l’école avec leurs sacs.",
        "Élèves malagasy du collège allant en cours avec leurs cahiers.",
        "Étudiants malagasy de l’université marchant vers le campus avec leurs livres.",
    ]
    for libelle in libelles:
        assert language.count(f'"{libelle}":') == 2, (
            f"Le libellé doit exister dans les dictionnaires malagasy et anglais : {libelle}"
        )



def test_formation_est_un_espace_de_depart_et_non_un_nouveau_role():
    template = lire("app/templates/register.html")
    route = lire("app/routers/auth_router.py")
    ui = lire("app/static/js/auth-ui.js")

    assert 'id="bloc-choix-parcours"' in template
    assert 'name="parcours_initial" value="academique"' in template
    assert 'name="parcours_initial" value="formation"' in template
    assert "cours particuliers" in template.lower()
    assert "tuteur IA" in template
    assert 'parcours_initial: str = Form("academique")' in route
    assert "normaliser_parcours_initial(" in route
    assert 'profil_demande == "eleve"' in route
    assert 'return RedirectResponse("/formation", status_code=303)' in route
    assert "parcoursOptions" in ui
    assert "blocChoixParcours.hidden = !peutChoisirParcours" in ui
    assert "parcoursFormation" in ui
    # Le choix du Centre de formation ne doit pas introduire un rôle utilisateur.
    assert "FORMATION = " not in lire("app/models.py")


def test_nouveaux_espaces_inscription_sont_traduits_en_malgache_et_anglais():
    language = lire("app/static/js/langue.js")
    libelles = [
        "Quel espace veux-tu découvrir en premier ?",
        "Tu peux utiliser les deux espaces avec le même compte. Choisis simplement celui que tu souhaites ouvrir après ton inscription.",
        "Parcours scolaire et universitaire",
        "Cours, documents, révisions, cercles et classes virtuelles selon ton niveau.",
        "Centre de formation",
        "Cours particuliers, langues et séances individuelles ou en petit groupe, avec accompagnement humain et tuteur IA.",
        "Les deux espaces restent accessibles avec ton compte. Les réservations et séances en direct restent soumises aux contrôles de sécurité et, lorsqu’il le faut, au consentement d’un responsable légal.",
    ]
    for libelle in libelles:
        assert language.count(f'"{libelle}":') == 2, (
            f"Le libellé doit exister dans les dictionnaires malagasy et anglais : {libelle}"
        )
