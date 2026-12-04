from pathlib import Path

from jinja2 import Environment, FileSystemLoader


ROOT = Path(__file__).resolve().parents[1]


def lire(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_inscription_est_un_vrai_assistant_en_quatre_etapes():
    template = lire("app/templates/register.html")
    wizard = lire("app/static/js/auth-wizard.js")
    for step in range(1, 5):
        assert f'data-wizard-panel="{step}"' in template
        assert f'data-step="{step}"' in template
    assert template.count("data-wizard-next") == 3
    assert template.count("data-wizard-prev") == 3
    assert "form.dataset.wizardStep" in wizard
    assert "etapeValide(currentStep)" in wizard
    assert "reportValidity()" in wizard
    assert template.count('type="submit"') == 1
    assert 'data-wizard-panel="4"' in template


def test_photos_malagasy_sont_visibles_avant_le_formulaire():
    template = lire("app/templates/register.html")
    gallery = template.index('class="auth-school-gallery auth-school-gallery-hero"')
    title = template.index('<div class="auth-showcase-copy">')
    assert gallery < title
    assert "images/mitaridala-primaire.webp" in template
    assert "images/mitaridala-college.webp" in template
    assert "images/mitaridala-universite.webp" in template
    assert "Les visages de l’apprentissage" in template


def test_parcours_formation_et_profils_a_valider_gardent_des_etapes_adaptees():
    template = lire("app/templates/register.html")
    wizard = lire("app/static/js/auth-wizard.js")
    route = lire("app/routers/auth_router.py")
    assert 'id="auth-formation-guide"' in template
    assert 'id="auth-validation-guide"' in template
    assert "parcoursFormationChoisi()" in wizard
    assert "parcoursAcademiqueRequis()" in wizard
    assert 'return RedirectResponse("/formation", status_code=303)' in route
    assert "profil_validation_requise(utilisateur)" in route


def test_refonte_auth_est_chargee_sans_affecter_les_autres_pages():
    base = lire("app/templates/base.html")
    register = lire("app/templates/register.html")
    css = lire("app/static/auth-premium.css")
    assert 'auth-premium.css' in base
    assert 'auth-wizard.js' in register
    assert ".page-auth .auth-page-shell" in css
    assert ".auth-wizard-panel[hidden]" in css


def test_nouveaux_textes_de_l_assistant_sont_traduits():
    language = lire("app/static/js/langue.js")
    labels = [
        "Les visages de l’apprentissage",
        "Créer ton compte MITARIDALA",
        "Un parcours clair en quatre étapes. Tu peux revenir à l’étape précédente à tout moment.",
        "Choisis comment utiliser MITARIDALA",
        "Tes informations de compte",
        "Quelques informations suffisent pour commencer.",
        "Préparons ton espace d’apprentissage",
        "Ton prochain arrêt : le Centre de formation",
        "Une demande vérifiée avant l’accès",
        "Vérifie ton inscription",
        "Profil sélectionné",
        "Espace de départ",
        "Confirmer et créer mon compte",
    ]
    for label in labels:
        assert language.count(f'"{label}":') == 2, label


def test_template_jinja_de_l_inscription_compile():
    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"))
    assert env.get_template("register.html") is not None
