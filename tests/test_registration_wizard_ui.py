from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = (ROOT / "app" / "templates" / "register.html").read_text(encoding="utf-8")
AUTH_UI = (ROOT / "app" / "static" / "js" / "auth-ui.js").read_text(encoding="utf-8")
LANGUAGE_UI = (ROOT / "app" / "static" / "js" / "langue.js").read_text(encoding="utf-8")
SECURITY_HEADERS = (ROOT / "app" / "security_headers.py").read_text(encoding="utf-8")


def test_registration_uses_four_real_wizard_panels():
    for step in range(1, 5):
        assert f'data-auth-panel="{step}"' in REGISTER
    assert REGISTER.count('data-auth-panel="') == 4
    assert 'data-auth-next' in REGISTER
    assert 'data-auth-back' in REGISTER
    assert 'data-auth-step-status' in REGISTER


def test_registration_wizard_validates_each_step_before_advancing():
    assert "function validerPanneau(panneau)" in AUTH_UI
    assert "champ.checkValidity()" in AUTH_UI
    assert "champ.reportValidity()" in AUTH_UI
    assert "function avancer()" in AUTH_UI
    assert 'formulaire.addEventListener("submit"' in AUTH_UI
    assert "if (etapeActuelle !== 4)" in AUTH_UI


def test_training_path_skips_academic_fields_but_preserves_academic_path():
    assert 'input[name="parcours_initial"]:checked' in AUTH_UI
    assert 'parcoursDemande() === "formation"' in AUTH_UI
    assert 'role === "etudiant" || role === "professeur"' in AUTH_UI
    assert 'name="cycle_education"' in REGISTER
    assert 'name="universite_id"' in REGISTER


def test_malagasy_photo_gallery_has_visible_license_attribution():
    required = (
        "thumb.wikimedia.org/wikipedia/commons/thumb/2/28/",
        "thumb.wikimedia.org/wikipedia/commons/thumb/a/a7/",
        "thumb.wikimedia.org/wikipedia/commons/thumb/3/33/",
        "Photo Lalinah",
        "CC BY 4.0",
        "Photo Lemurbaby",
        "CC BY-SA 3.0",
        "Photo Jogopla",
        "CC BY-SA 4.0",
        "commons.wikimedia.org/wiki/File:",
    )
    for fragment in required:
        assert fragment in REGISTER


def test_signup_keeps_csrf_and_password_strength_feedback():
    assert 'name="_csrf"' in REGISTER
    assert 'action="/inscription"' in REGISTER
    assert "data-password-strength" in REGISTER
    assert "data-password-meter" in REGISTER
    assert "data-password-label" in REGISTER
    assert "data-password-label" in AUTH_UI


def test_signup_wizard_dynamic_texts_have_malagasy_and_english_translations():
    dynamic_labels = (
        "Créons ton compte.",
        "Précisons ton parcours.",
        "Ton espace est presque prêt.",
        "Étape 1 sur 4 · Profil",
        "Étape 2 sur 4 · Compte",
        "Étape 3 sur 4 · Études",
        "Étape 4 sur 4 · Validation",
    )
    for label in dynamic_labels:
        assert '"' + label + '":' in LANGUAGE_UI
    assert "var TRADUCTIONS_MG = Object.freeze" in LANGUAGE_UI
    assert "var TRADUCTIONS_EN = Object.freeze" in LANGUAGE_UI


def test_remote_malagasy_photos_have_local_fallbacks():
    assert REGISTER.count("data-fallback-src=") == 3
    assert "function initialiserGaleriePhotos()" in AUTH_UI
    assert 'image.dataset.fallbackUsed = "true"' in AUTH_UI
    assert "thumb.wikimedia.org" in SECURITY_HEADERS
