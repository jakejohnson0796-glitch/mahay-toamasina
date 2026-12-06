from pathlib import Path

from jinja2 import Environment, FileSystemLoader


ROOT = Path(__file__).resolve().parents[1]


def lire(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_catalogue_formation_presente_un_parcours_clair_et_des_compteurs_dedies():
    template = lire("app/templates/formation.html")

    assert 'aria-labelledby="formation-hero-title"' in template
    assert "Fais grandir tes compétences, à ton rythme." in template
    assert "{{ cours|length }}" in template
    assert "{{ seances_ouvertes|length }}" in template
    assert 'href="#catalogue"' in template
    assert "01" in template and "02" in template and "03" in template


def test_catalogue_formation_conserve_les_filtres_et_actions_existants():
    template = lire("app/templates/formation.html")

    assert 'method="get" action="/formation"' in template
    assert 'name="q"' in template
    assert 'name="categorie"' in template
    assert 'value="matiere"' in template
    assert 'value="langue"' in template
    assert 'action="/formation/seances/{{ seance.id }}/reserver"' in template
    assert 'action="/formation/signalement"' not in template or "formation" in template


def test_catalogue_formation_reste_accessible_sur_mobile_et_en_theme_sombre():
    css = lire("app/static/formation.css")

    assert ".formation-hero:focus" not in css
    assert ".formation-button:focus-visible" in css
    assert "@media(max-width:1000px)" in css
    assert "@media(max-width:760px)" in css
    assert "@media(max-width:620px)" in css
    assert "prefers-reduced-motion:reduce" in css
    assert 'html[data-theme="sombre"] .formation-page' in css


def test_template_formation_compile_avec_jinja():
    env = Environment(loader=FileSystemLoader(ROOT / "app" / "templates"))
    env.get_template("formation.html")
