from datetime import datetime
from types import SimpleNamespace

from app.classe_offline import construire_pack_hors_ligne


def test_pack_hors_ligne_contient_uniquement_le_contenu_pedagogique_partage():
    cours = SimpleNamespace(id=12, nom="Mathématiques", matiere="Algèbre", niveau="L1",
                            description="Introduction", objectifs="Comprendre les matrices")
    seance = SimpleNamespace(id=3, titre="Matrices", description="Cours de base",
                             statut=SimpleNamespace(value="terminee"),
                             date_creation=datetime(2026, 11, 1, 9, 0))
    devoir = SimpleNamespace(id=7, titre="Exercice 1", description="Calculer un déterminant",
                             date_limite=datetime(2026, 11, 20, 12, 0), bareme=20,
                             coefficient=1.5, periode="Semestre 1", est_clos=False)
    pack = construire_pack_hors_ligne(cours, [seance], [devoir])
    assert pack["schema_version"] == 2
    assert pack["cours"]["id"] == 12
    assert pack["cours"]["objectifs"] == "Comprendre les matrices"
    assert pack["seances"][0]["statut"] == "terminee"
    assert pack["devoirs"][0]["bareme"] == 20.0
    assert "notes" not in pack and "rendus" not in pack
    assert "utilisateur" not in pack


def test_pack_hors_ligne_limite_seances_et_devoirs():
    cours = SimpleNamespace(id=1, nom="Cours", matiere="Matière", niveau="N1",
                            description="", objectifs="")
    seance = SimpleNamespace(id=1, titre="Séance", description="", statut="planifiee",
                             date_creation=None)
    devoir = SimpleNamespace(id=1, titre="Devoir", description="", date_limite=None,
                             bareme=10, coefficient=1, periode="", est_clos=False)
    pack = construire_pack_hors_ligne(cours, [seance]*105, [devoir]*107)
    assert len(pack["seances"]) == 100
    assert len(pack["devoirs"]) == 100
    assert pack["limites"] == {"seances_tronquees": True, "devoirs_tronques": True, "fiches_tronquees": False}


def test_pack_hors_ligne_n_expose_aucune_note_presence_ou_information_de_compte():
    cours = SimpleNamespace(id=2, nom="Histoire", matiere="Histoire", niveau="Terminale",
                            description="", objectifs="")
    pack = construire_pack_hors_ligne(cours, [], [])
    contenu = str(pack).lower()
    assert "note" not in contenu
    assert "presence" not in contenu
    assert "mot_de_passe" not in contenu


def test_export_pack_refuse_un_visiteur_non_connecte(monkeypatch):
    from types import SimpleNamespace
    from app.routers import classe_router

    monkeypatch.setattr(classe_router, "utilisateur_courant", lambda _request, _session: None)
    response = classe_router.exporter_pack_cours_hors_ligne(
        SimpleNamespace(), 5, SimpleNamespace()
    )
    assert response.status_code == 401
    assert response.headers["cache-control"] == "private, no-store"


def test_export_pack_refuse_un_apprenant_non_inscrit(monkeypatch):
    from types import SimpleNamespace
    from app.routers import classe_router

    utilisateur = SimpleNamespace(id=42)
    cours = SimpleNamespace(id=5, professeur_id=1)

    class FausseSession:
        def get(self, _model, _identifiant):
            return cours

    monkeypatch.setattr(classe_router, "utilisateur_courant", lambda _request, _session: utilisateur)
    monkeypatch.setattr(classe_router, "_peut_gerer_cours", lambda _cours, _user: False)
    monkeypatch.setattr(classe_router, "_est_inscrit", lambda _session, _cours, _user: False)
    response = classe_router.exporter_pack_cours_hors_ligne(
        SimpleNamespace(), 5, FausseSession()
    )
    assert response.status_code == 403
    assert response.headers["cache-control"] == "private, no-store"


def test_export_pack_autorise_un_inscrit_et_ne_cache_pas_la_reponse(monkeypatch):
    from types import SimpleNamespace
    from app.routers import classe_router

    utilisateur = SimpleNamespace(id=42)
    cours = SimpleNamespace(
        id=5, professeur_id=1, nom="Maths", matiere="Algèbre", niveau="L1",
        description="", objectifs="",
    )

    class Resultat:
        def all(self):
            return []

    class FausseSession:
        def get(self, _model, _identifiant):
            return cours

        def exec(self, _requete):
            return Resultat()

    monkeypatch.setattr(classe_router, "utilisateur_courant", lambda _request, _session: utilisateur)
    monkeypatch.setattr(classe_router, "_peut_gerer_cours", lambda _cours, _user: False)
    monkeypatch.setattr(classe_router, "_est_inscrit", lambda _session, _cours, _user: True)
    response = classe_router.exporter_pack_cours_hors_ligne(
        SimpleNamespace(), 5, FausseSession()
    )
    assert response.status_code == 200
    assert response.headers["cache-control"] == "private, no-store"
    assert response.headers["vary"] == "Cookie"
    assert b'"schema_version":2' in response.body


def test_pack_hors_ligne_inclut_uniquement_la_fiche_personnelle_simplifiee():
    import json
    from types import SimpleNamespace

    cours = SimpleNamespace(
        id=12, nom="Mathématiques", matiere="Algèbre", niveau="L1",
        description="Introduction", objectifs="Comprendre les matrices",
    )
    seance = SimpleNamespace(
        id=3, titre="Matrices", description="", statut="terminee",
        date_creation=datetime(2026, 11, 1, 9, 0),
    )
    contenu = {
        "resume": "Une matrice est un tableau de nombres.",
        "objectifs": ["Identifier une matrice", "Calculer un déterminant"],
        "notions": [{"titre": "Matrice", "explication": "Tableau rectangulaire.", "exemple": "2 × 2"}],
        "exercices": [{"enonce": "Calcule det(A).", "difficulte": "Facile", "indice": "ad - bc", "correction": "5", "notion": "Déterminant"}],
        "plan_revision": [{"moment": "Demain", "action": "Refaire un exercice."}],
        "auto_evaluation": [{"question": "Que représente A ?", "reponse": "Une matrice."}],
        "erreurs_frequentes": [{"erreur": "Confondre lignes et colonnes", "pourquoi": "Les dimensions changent.", "comment_eviter": "Les compter séparément."}],
        "outils_a_retenir": [{"titre": "Déterminant", "contenu": "ad - bc", "explication": "Pour une matrice 2 × 2."}],
        "points_a_retravailler": ["Vérifier les dimensions."],
        "limites_sources": "Basée sur les supports approuvés.",
        "notes_individuelles": "NE PAS EXPORTER",
        "nom_etudiant": "NE PAS EXPORTER",
        "sources_json": "NE PAS EXPORTER",
        "prompt_systeme": "NE PAS EXPORTER",
    }
    fiche = SimpleNamespace(
        seance_id=3, utilisateur_id=42, cours_id=12, langue="mg",
        statut=SimpleNamespace(value="terminee"),
        date_generation=datetime(2026, 11, 2, 9, 0),
        contenu_json=json.dumps(contenu, ensure_ascii=False),
    )

    pack = construire_pack_hors_ligne(cours, [seance], [], [fiche], langue="mg")

    assert pack["schema_version"] == 2
    assert pack["langue"] == "mg"
    assert len(pack["fiches_revision"]) == 1
    fiche_exportee = pack["fiches_revision"][0]
    assert fiche_exportee["langue"] == "mg"
    assert fiche_exportee["titre_seance"] == "Matrices"
    assert fiche_exportee["notions"][0]["titre"] == "Matrice"
    assert fiche_exportee["exercices"][0]["correction"] == "5"
    assert "utilisateur_id" not in fiche_exportee
    assert "notes_individuelles" not in str(fiche_exportee)
    assert "NE PAS EXPORTER" not in str(pack)
    assert "prompt_systeme" not in str(fiche_exportee)


def test_pack_hors_ligne_ignore_les_fiches_non_terminees_et_mal_formees():
    import json
    from types import SimpleNamespace

    cours = SimpleNamespace(id=1, nom="Cours", matiere="M", niveau="N", description="", objectifs="")
    fiche_en_cours = SimpleNamespace(
        seance_id=1, statut=SimpleNamespace(value="en_cours"),
        contenu_json=json.dumps({"resume": "En cours", "notions": [{"titre": "A"}]}),
    )
    fiche_mal_formee = SimpleNamespace(
        seance_id=2, statut=SimpleNamespace(value="terminee"), contenu_json="{",
    )
    fiche_incomplete = SimpleNamespace(
        seance_id=3, statut=SimpleNamespace(value="terminee"),
        contenu_json=json.dumps({"resume": "", "notions": []}),
    )

    pack = construire_pack_hors_ligne(
        cours, [], [], [fiche_en_cours, fiche_mal_formee, fiche_incomplete]
    )
    assert pack["fiches_revision"] == []


def test_pack_hors_ligne_borne_le_nombre_de_fiches_revision():
    import json
    from types import SimpleNamespace

    cours = SimpleNamespace(id=1, nom="Cours", matiere="M", niveau="N", description="", objectifs="")
    fiche = SimpleNamespace(
        seance_id=1, statut=SimpleNamespace(value="terminee"), langue="fr",
        contenu_json=json.dumps({"resume": "Résumé", "notions": [{"titre": "Notion"}]}),
    )
    pack = construire_pack_hors_ligne(cours, [], [], [fiche] * 105)

    assert len(pack["fiches_revision"]) == 1  # Une seule fiche par séance.
    assert pack["limites"]["fiches_tronquees"] is True


def test_export_pack_ajoute_uniquement_les_fiches_de_lapprenant_connecte(monkeypatch):
    import json
    from types import SimpleNamespace
    from app.routers import classe_router

    utilisateur = SimpleNamespace(id=42)
    cours = SimpleNamespace(
        id=5, professeur_id=1, nom="Maths", matiere="Algèbre", niveau="L1",
        description="", objectifs="",
    )
    fiche = SimpleNamespace(
        cours_id=5, seance_id=7, utilisateur_id=42, langue="fr",
        statut=classe_router.StatutFicheRevisionCours.TERMINEE,
        date_generation=datetime(2026, 11, 2),
        contenu_json=json.dumps({"resume": "Résumé privé", "notions": [{"titre": "Matrice"}]}),
    )

    class Resultat:
        def __init__(self, lignes):
            self.lignes = lignes

        def all(self):
            return self.lignes

    class FausseSession:
        def __init__(self):
            self.requetes = []

        def get(self, _model, _identifiant):
            return cours

        def exec(self, requete):
            self.requetes.append(requete)
            sql = str(requete).lower()
            if "ficherevisioncours" in sql:
                compilation = requete.compile()
                assert 42 in compilation.params.values()
                return Resultat([fiche])
            return Resultat([])

    session = FausseSession()
    monkeypatch.setattr(classe_router, "utilisateur_courant", lambda _request, _session: utilisateur)
    monkeypatch.setattr(classe_router, "_peut_gerer_cours", lambda _cours, _user: False)
    monkeypatch.setattr(classe_router, "_est_inscrit", lambda _session, _cours, _user: True)

    response = classe_router.exporter_pack_cours_hors_ligne(
        SimpleNamespace(), 5, session
    )

    assert response.status_code == 200
    import json
    donnees = json.loads(response.body.decode("utf-8"))
    assert donnees["fiches_revision"][0]["resume"] == "Résumé privé"
    assert any("ficherevisioncours" in str(req).lower() for req in session.requetes)


def test_export_pack_enseignant_ninterroge_pas_les_fiches_personnelles(monkeypatch):
    from types import SimpleNamespace
    from app.routers import classe_router

    utilisateur = SimpleNamespace(id=1)
    cours = SimpleNamespace(
        id=5, professeur_id=1, nom="Maths", matiere="Algèbre", niveau="L1",
        description="", objectifs="",
    )

    class Resultat:
        def all(self):
            return []

    class FausseSession:
        def __init__(self):
            self.requetes = []

        def get(self, _model, _identifiant):
            return cours

        def exec(self, requete):
            self.requetes.append(requete)
            return Resultat()

    session = FausseSession()
    monkeypatch.setattr(classe_router, "utilisateur_courant", lambda _request, _session: utilisateur)
    monkeypatch.setattr(classe_router, "_peut_gerer_cours", lambda _cours, _user: True)

    response = classe_router.exporter_pack_cours_hors_ligne(
        SimpleNamespace(), 5, session
    )

    assert response.status_code == 200
    assert b'"fiches_revision":[]' in response.body
    assert not any("ficherevisioncours" in str(req).lower() for req in session.requetes)
