from types import SimpleNamespace

from app.routers import classe_router


def test_radar_ne_compte_quune_fois_la_maitrise_confirmee_par_etudiant(monkeypatch):
    diagnostics = {
        (1, "Matrice"): {"score": 92, "maitrise_confirmee": True},
        (1, "MATRICE"): {"score": 60, "maitrise_confirmee": False},
        (2, "Matrice"): {"score": 70, "maitrise_confirmee": False},
        (3, "Matrice"): {"score": 95, "maitrise_confirmee": True},
    }

    monkeypatch.setattr(
        classe_router.quiz_module,
        "diagnostiquer_maitrise",
        lambda progression: diagnostics[
            (progression.utilisateur_id, progression.notion)
        ],
    )
    progressions = [
        SimpleNamespace(utilisateur_id=1, notion="Matrice"),
        SimpleNamespace(utilisateur_id=1, notion="MATRICE"),
        SimpleNamespace(utilisateur_id=2, notion="Matrice"),
        SimpleNamespace(utilisateur_id=3, notion="Matrice"),
    ]

    radar = classe_router.construire_radar_pedagogique(progressions, effectif_inscrit=3)

    assert radar["effectif_observe"] == 3
    assert len(radar["notions"]) == 1
    assert radar["notions"][0]["effectif_observe"] == 3
    assert radar["notions"][0]["maitrises_prouvees"] == 1


def test_radar_ne_publie_pas_une_notion_avec_moins_de_trois_etudiants(monkeypatch):
    monkeypatch.setattr(
        classe_router.quiz_module,
        "diagnostiquer_maitrise",
        lambda _progression: {"score": 40, "maitrise_confirmee": False},
    )
    progressions = [
        SimpleNamespace(utilisateur_id=1, notion="Matrice"),
        SimpleNamespace(utilisateur_id=2, notion="Matrice"),
    ]

    radar = classe_router.construire_radar_pedagogique(progressions, effectif_inscrit=2)

    assert radar["notions"] == []
    assert radar["seuil_confidentialite"] == 3
    assert radar["nb_notions_mesurees"] == 1
