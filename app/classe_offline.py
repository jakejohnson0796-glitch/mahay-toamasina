"""Construction de packs de cours lisibles hors connexion.

Les packs ne contiennent que le contenu pédagogique auquel l'utilisateur
connecté a déjà accès. Les fiches de révision sont strictement personnelles :
seules celles du compte courant peuvent être ajoutées à son propre pack.
Aucune note, copie, présence, jeton ou donnée personnelle d'un tiers n'est exportée.
"""
from __future__ import annotations

import json
from datetime import datetime
from typing import Any

MAX_SEANCES_HORS_LIGNE = 100
MAX_DEVOIRS_HORS_LIGNE = 100
MAX_FICHES_HORS_LIGNE = 100
MAX_TEXTE_HORS_LIGNE = 5000


def _texte(valeur: Any, maximum: int = MAX_TEXTE_HORS_LIGNE) -> str:
    return str(valeur or "").strip()[:maximum]


def _date_iso(valeur: Any) -> str | None:
    return valeur.isoformat() if isinstance(valeur, datetime) else None


def _valeur_enum(valeur: Any) -> str:
    return str(getattr(valeur, "value", valeur or ""))


def _liste_textes(valeur: Any, limite: int, longueur: int) -> list[str]:
    if not isinstance(valeur, list):
        return []
    return [
        texte
        for item in valeur[:limite]
        if (texte := _texte(item, longueur))
    ]


def _liste_objets(
    valeur: Any,
    champs: tuple[str, ...],
    limite: int,
    longueur: int,
) -> list[dict[str, str]]:
    if not isinstance(valeur, list):
        return []
    resultat = []
    for brut in valeur[:limite]:
        if not isinstance(brut, dict):
            continue
        item = {champ: _texte(brut.get(champ), longueur) for champ in champs}
        if any(item.values()):
            resultat.append(item)
    return resultat


def _fiche_revision_hors_ligne(fiche: Any, titre_seance: str) -> dict | None:
    """Copie un sous-ensemble borné de la fiche personnelle, sans métadonnées privées."""
    try:
        brut = json.loads(getattr(fiche, "contenu_json", "{}") or "{}")
    except (TypeError, ValueError, json.JSONDecodeError):
        return None
    if not isinstance(brut, dict):
        return None

    resume = _texte(brut.get("resume"), 3800)
    notions = _liste_objets(
        brut.get("notions"), ("titre", "explication", "exemple"), 5, 1000
    )
    if not resume or not notions:
        return None

    return {
        "seance_id": int(fiche.seance_id),
        "titre_seance": _texte(titre_seance, 240),
        "langue": _texte(getattr(fiche, "langue", "fr"), 5) or "fr",
        "generee_le": _date_iso(getattr(fiche, "date_generation", None)),
        "resume": resume,
        "objectifs": _liste_textes(brut.get("objectifs"), 4, 280),
        "notions": notions,
        "erreurs_frequentes": _liste_objets(
            brut.get("erreurs_frequentes"),
            ("erreur", "pourquoi", "comment_eviter"),
            6,
            700,
        ),
        "outils_a_retenir": _liste_objets(
            brut.get("outils_a_retenir"), ("titre", "contenu", "explication"), 4, 700
        ),
        "exercices": _liste_objets(
            brut.get("exercices"),
            ("enonce", "difficulte", "indice", "correction", "notion"),
            6,
            800,
        ),
        "points_a_retravailler": _liste_textes(
            brut.get("points_a_retravailler"), 6, 300
        ),
        "plan_revision": _liste_objets(
            brut.get("plan_revision"), ("moment", "action"), 7, 350
        ),
        "auto_evaluation": _liste_objets(
            brut.get("auto_evaluation"), ("question", "reponse"), 6, 350
        ),
        "limites_sources": _texte(brut.get("limites_sources"), 700),
    }


def construire_pack_hors_ligne(
    cours: Any,
    seances: list[Any],
    devoirs: list[Any],
    fiches_revision: list[Any] | None = None,
    *,
    langue: str = "fr",
) -> dict:
    """Retourne une structure v2 bornée, personnelle et sans données de tiers."""
    toutes_seances = list(seances or [])
    tous_devoirs = list(devoirs or [])
    toutes_fiches = list(fiches_revision or [])
    selection_seances = toutes_seances[:MAX_SEANCES_HORS_LIGNE]
    selection_devoirs = tous_devoirs[:MAX_DEVOIRS_HORS_LIGNE]
    selection_fiches = toutes_fiches[:MAX_FICHES_HORS_LIGNE]
    titres_seances = {
        int(item.id): _texte(item.titre, 240)
        for item in selection_seances
        if getattr(item, "id", None) is not None
    }
    fiches_sans_doublons = []
    seances_incluses = set()
    for fiche in selection_fiches:
        fiche_seance_id = getattr(fiche, "seance_id", None)
        if fiche_seance_id is None or int(fiche_seance_id) in seances_incluses:
            continue
        if getattr(getattr(fiche, "statut", None), "value", getattr(fiche, "statut", None)) != "terminee":
            continue
        contenu = _fiche_revision_hors_ligne(
            fiche, titres_seances.get(int(fiche_seance_id), "")
        )
        if contenu:
            fiches_sans_doublons.append(contenu)
            seances_incluses.add(int(fiche_seance_id))

    return {
        "schema_version": 2,
        "langue": _texte(langue, 5) or "fr",
        "genere_le": datetime.utcnow().isoformat() + "Z",
        "cours": {
            "id": int(cours.id),
            "nom": _texte(cours.nom, 240),
            "matiere": _texte(cours.matiere, 160),
            "niveau": _texte(cours.niveau, 100),
            "description": _texte(cours.description, 3000),
            "objectifs": _texte(cours.objectifs, 3000),
        },
        "seances": [
            {
                "id": int(item.id),
                "titre": _texte(item.titre, 240),
                "description": _texte(item.description),
                "statut": _valeur_enum(item.statut),
                "cree_le": _date_iso(item.date_creation),
            }
            for item in selection_seances
        ],
        "devoirs": [
            {
                "id": int(item.id),
                "titre": _texte(item.titre, 240),
                "description": _texte(item.description),
                "date_limite": _date_iso(item.date_limite),
                "bareme": float(item.bareme or 0),
                "coefficient": float(item.coefficient or 1),
                "periode": _texte(item.periode, 80),
                "clos": bool(item.est_clos),
            }
            for item in selection_devoirs
        ],
        "fiches_revision": fiches_sans_doublons,
        "limites": {
            "seances_tronquees": len(toutes_seances) > len(selection_seances),
            "devoirs_tronques": len(tous_devoirs) > len(selection_devoirs),
            "fiches_tronquees": len(toutes_fiches) > len(selection_fiches),
        },
    }
