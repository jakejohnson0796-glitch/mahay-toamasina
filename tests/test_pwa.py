from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_service_worker_est_servi_a_la_racine_et_autorise_le_scope_global():
    main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
    assert '@app.get("/sw.js", include_in_schema=False)' in main
    assert '"Service-Worker-Allowed": "/"' in main
    assert 'read_text(encoding="utf-8")' in main


def test_base_enregistre_la_pwa():
    base = (ROOT / "app" / "templates" / "base.html").read_text(encoding="utf-8")
    assert 'href="/static/manifest.json"' in base
    assert '/static/js/pwa.js' in base


def test_service_worker_ne_met_pas_les_pages_dynamiques_en_cache():
    sw = (ROOT / "app" / "static" / "sw.js").read_text(encoding="utf-8")
    assert 'url.pathname.startsWith("/static/")' in sw
    assert 'requete.method !== "GET"' in sw
    assert 'CACHE_NOM = "mahay-static-v5"' in sw
    assert 'self.clients.claim()' in sw



def test_un_seul_service_worker_est_enregistre_a_la_racine():
    base = (ROOT / "app" / "templates" / "base.html").read_text(encoding="utf-8")
    pwa = (ROOT / "app" / "static" / "js" / "pwa.js").read_text(encoding="utf-8")

    # pwa.js utilise l'endpoint sans cache /sw.js avec le scope global.
    # base.html ne doit pas créer en plus une seconde registration /static/.
    assert 'navigator.serviceWorker.register("/sw.js", { scope: "/" })' in pwa
    assert "navigator.serviceWorker.register('/static/sw.js')" not in base


def test_service_worker_rotates_old_static_cache_after_release():
    sw = (ROOT / "app" / "static" / "sw.js").read_text(encoding="utf-8")
    assert 'cle.startsWith("mahay-static-") && cle !== CACHE_NOM' in sw
    assert 'self.clients.claim()' in sw
    assert 'self.skipWaiting()' in sw


def test_brouillon_quiz_est_isole_et_ne_stocke_pas_de_jeton():
    pwa = (ROOT / "app" / "static" / "js" / "pwa.js").read_text(encoding="utf-8")
    quiz = (ROOT / "app" / "templates" / "quiz_passer.html").read_text(encoding="utf-8")

    assert 'data-quiz-owner="{{ tentative.utilisateur_id }}"' in quiz
    assert 'data-quiz-mode-examen="{{ \'1\' if tentative.mode_examen else \'0\' }}"' in quiz
    assert "data-quiz-draft-status" in quiz
    assert "data-quiz-draft-clear" in quiz
    assert "mitaridala:quiz-draft:v1:" in pwa
    assert 'form.dataset.quizAdaptatif === "1"' in pwa
    assert 'form.dataset.quizModeExamen === "1"' in pwa
    assert "_csrf" not in pwa


def test_ci_verifie_la_syntaxe_et_le_comportement_du_brouillon():
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")

    assert "node --check app/static/js/pwa.js" in workflow
    assert "node scripts/smoke_quiz_draft.mjs" in workflow


def test_service_worker_prepare_le_shell_de_lecture_hors_ligne():
    sw = (ROOT / "app" / "static" / "sw.js").read_text(encoding="utf-8")
    assert 'CACHE_NOM = "mahay-static-v5"' in sw
    assert '"/static/offline.html"' in sw
    assert '"/static/offline.css"' in sw
    assert '"/static/js/offline-reader.js"' in sw


def test_packs_hors_ligne_ne_sont_pas_mis_en_cache_par_le_service_worker():
    sw = (ROOT / "app" / "static" / "sw.js").read_text(encoding="utf-8")
    assert 'url.pathname.startsWith("/static/")' in sw
    assert 'requete.method !== "GET"' in sw
    assert 'url.pathname.startsWith("/classe/")' not in sw


def test_quitter_le_compte_nettoie_les_packs_locaux():
    pwa = (ROOT / "app" / "static" / "js" / "pwa.js").read_text(encoding="utf-8")
    assert 'form[action="/deconnexion"]' in pwa
    assert "supprimerTous()" in pwa


def test_les_packs_hors_ligne_expirent_et_sont_verifies_a_ouverture():
    pwa = (ROOT / "app" / "static" / "js" / "pwa.js").read_text(encoding="utf-8")
    lecteur = (ROOT / "app" / "static" / "js" / "offline-reader.js").read_text(encoding="utf-8")
    assert "DUREE_PACK_MS=14*24*60*60*1000" in pwa
    assert "LIMITE_OCTETS=4*1024*1024" in pwa
    assert "LIMITE_STOCKAGE_COMPTE=20*1024*1024" in pwa
    assert "fiches_revision:Array.isArray(data.fiches_revision)" in pwa
    assert "expires_le:" in pwa
    assert "Date.parse(pack.expires_le" in lecteur
    # Le lecteur supprime les packs expirés de la bibliothèque et à leur ouverture.
    assert 'expired.forEach(function (key) { deletePack(key).catch(function () {}); });' in lecteur
    assert 'deletePack(userId + ":" + courseId)' in lecteur


def test_la_bibliotheque_hors_ligne_liste_les_packs_du_dernier_compte():
    lecteur = (ROOT / "app" / "static" / "js" / "offline-reader.js").read_text(encoding="utf-8")
    pwa = (ROOT / "app" / "static" / "js" / "pwa.js").read_text(encoding="utf-8")
    assert "mitaridala:offline:last-user" in lecteur
    assert "mitaridala:offline:last-user" in pwa
    assert "mitaridala:offline:last-language" in pwa
    assert "readAllPacks()" in lecteur
    assert "Mes cours hors connexion" in lecteur


def test_la_deconnexion_efface_aussi_le_dernier_compte_hors_ligne():
    pwa = (ROOT / "app" / "static" / "js" / "pwa.js").read_text(encoding="utf-8")
    assert 'localStorage.removeItem("mitaridala:offline:last-user")' in pwa
    assert 'localStorage.removeItem("mitaridala:offline:last-language")' in pwa


def test_lecteur_hors_ligne_affiche_fiches_revision_et_respecte_langue_pack():
    lecteur = (ROOT / "app" / "static" / "js" / "offline-reader.js").read_text(encoding="utf-8")
    page = (ROOT / "app" / "static" / "offline.html").read_text(encoding="utf-8")
    classe = (ROOT / "app" / "templates" / "classe_detail.html").read_text(encoding="utf-8")

    assert "renderRevisionSheets(pack.fiches_revision)" in lecteur
    assert "appliquerLanguePage(fiche.langue || languePack)" in lecteur
    assert 'data-language="{{ langue_interface }}"' in classe
    assert "katex.min.js" in page and "katex.min.css" in page
    assert "textContent" in lecteur


def test_service_worker_cache_les_assets_du_rendu_math_local():
    sw = (ROOT / "app" / "static" / "sw.js").read_text(encoding="utf-8")
    assert '"/static/vendor/katex/katex.min.css"' in sw
    assert '"/static/vendor/katex/katex.min.js"' in sw
    assert '"/static/vendor/katex/contrib/mhchem.min.js"' in sw


def test_hors_ligne_utilise_les_locales_fr_mg_en_avec_repli_webview():
    lecteur = (ROOT / "app" / "static" / "js" / "offline-reader.js").read_text(encoding="utf-8")
    assert 'langueCourante === "mg" ? "mg-MG"' in lecteur
    assert 'new Intl.DateTimeFormat("fr-FR"' in lecteur
    assert 'document.documentElement.lang = langueCourante' in lecteur


def test_quota_hors_ligne_fonctionne_sans_text_encoder():
    pwa = (ROOT / "app" / "static" / "js" / "pwa.js").read_text(encoding="utf-8")
    assert 'if(typeof TextEncoder!=="undefined")' in pwa
    assert 'return new Blob([texte]).size' in pwa
    assert 'tailleUtf8(JSON.stringify(pack))' in pwa
