from pathlib import Path

from jinja2 import Environment, FileSystemLoader


ROOT = Path(__file__).resolve().parents[1]


def lire(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_refonte_globale_est_chargee_apres_les_styles_existants():
    base = lire("app/templates/base.html")
    assert 'responsive-universal.css' in base
    assert 'sitewide-refresh.css' in base
    assert base.index('responsive-universal.css') < base.index('sitewide-refresh.css')
    assert 'sitewide-visuals.js' in base


def test_les_pages_principales_heritent_du_socle_visuel_commun():
    templates_dir = ROOT / "app" / "templates"
    pages = [
        p for p in templates_dir.glob("*.html")
        if p.name != "base.html" and '{% extends "base.html" %}' in p.read_text(encoding="utf-8")
    ]
    assert len(pages) >= 75, f"Nombre de pages héritant du socle commun inattendu : {len(pages)}"
    base = lire("app/templates/base.html")
    assert 'components/visuel_page.html' in base
    assert 'sitewide-refresh.css' in base


def test_banniere_partagee_utilise_photos_malagasy_et_credits_cc():
    component = lire("app/templates/components/visuel_page.html")
    assert "thumb.wikimedia.org" in component
    assert "data-fallback-src" in component
    assert "commons.wikimedia.org/wiki/File:" in component
    assert "CC BY 4.0" in component
    assert "CC BY-SA 3.0" in component
    assert "CC BY-SA 4.0" in component
    assert "visuel-page-credit" in component
    assert 'chemin not in ["/", "/connexion"' in component


def test_accueil_utilise_une_photo_malagasy_avec_credit_et_texte_renove():
    home = lire("app/templates/index.html")
    assert "hero-photo-malagasy" in home
    assert "thumb.wikimedia.org" in home
    assert "Jogopla" in home
    assert "CC BY-SA 4.0" in home
    assert "Apprendre, enseigner et" in home
    assert "à Madagascar" in home


def test_repli_des_images_est_limite_aux_visuels_editoriaux():
    script = lire("app/static/js/sitewide-visuals.js")
    assert ".visuel-page-global img[data-fallback-src]" in script
    assert ".hero-photo-malagasy img[data-fallback-src]" in script
    assert 'image.dataset.fallbackUsed = "true"' in script
    assert "auth-school-scene" not in script


def test_feuilles_visuelles_respectent_les_themes_et_les_petits_ecrans():
    css = lire("app/static/sitewide-refresh.css")
    assert 'html[data-theme="sombre"]' in css
    assert "@media (max-width: 900px)" in css
    assert "@media (max-width: 640px)" in css
    assert "@media (prefers-reduced-motion: reduce)" in css
    assert ".visuel-page-global-illustration" in css
    assert ".hero-photo-malagasy" in css
    assert "min-height: 450px" in css
    assert ".hero-phare > .hero-photo-malagasy" in css
    assert ".table-manifeste-conteneur" in css
    assert "overflow-x: auto" in css


def test_templates_jinja_compilent_apres_la_refonte_globale():
    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"))
    # Compile every page and reusable fragment without executing routes or actions.
    for path in (ROOT / "app" / "templates").glob("*.html"):
        env.get_template(path.name)



def test_bannieres_distinguent_admin_profil_academique_et_opportunites():
    from types import SimpleNamespace

    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"))
    template = env.get_template("components/visuel_page.html")

    def rendre(path: str) -> str:
        request = SimpleNamespace(url=SimpleNamespace(path=path))
        return template.render(request=request)

    admin = rendre("/admin/utilisateurs")
    profil = rendre("/profil/academique")
    opportunites = rendre("/opportunites")

    assert "Qualité, confiance et sécurité" in admin
    assert "Veiller à la qualité de la plateforme" in admin
    assert "Profil académique" in profil
    assert "Construire un profil académique fiable" in profil
    assert "Opportunités" in opportunites
    assert "Préparer la prochaine étape de son parcours" in opportunites


def test_salles_et_tableaux_blancs_utilisent_un_bandeau_compact():
    from types import SimpleNamespace

    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"))
    template = env.get_template("components/visuel_page.html")

    for path in ("/classe/42/salle", "/classe/42/tableau", "/formation/cours/8/salle"):
        request = SimpleNamespace(url=SimpleNamespace(path=path))
        rendered = template.render(request=request)
        assert 'data-bandeau-compact="true"' in rendered

    standard = template.render(
        request=SimpleNamespace(url=SimpleNamespace(path="/documents"))
    )
    assert 'data-bandeau-compact="true"' not in standard


def test_repli_photo_est_aussi_execute_si_erreur_survenue_avant_domcontentloaded():
    script = lire("app/static/js/sitewide-visuals.js")
    assert "image.complete && image.naturalWidth === 0" in script
    assert "utiliserRepli();" in script
    assert 'image.addEventListener("error", utiliserRepli, { once: true })' in script



def test_pages_de_progression_jeux_validation_et_avis_ont_un_titre_adapte():
    from types import SimpleNamespace

    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"))
    template = env.get_template("components/visuel_page.html")

    cas = {
        "/session-apprentissage": "Avancer à son rythme, étape par étape",
        "/mes-revisions": "Avancer à son rythme, étape par étape",
        "/carte-connaissances": "Avancer à son rythme, étape par étape",
        "/mes-notes": "Suivre ses résultats et son assiduité",
        "/mes-presences": "Suivre ses résultats et son assiduité",
        "/demande-validation": "Suivre la validation de son profil",
        "/jeux-classiques": "Jouer, réfléchir et apprendre ensemble",
        "/feedback/mes-avis": "Retrouver les réponses à ses avis",
        "/documents/12/cours-harmonise": "Comprendre les cours harmonisés",
        "/classe/12/rapport-academique": "Suivre son parcours et ses progrès",
    }
    for path, expected_title in cas.items():
        request = SimpleNamespace(url=SimpleNamespace(path=path))
        rendered = template.render(request=request)
        assert expected_title in rendered, f"Le titre de {path} n'est pas adapté."
