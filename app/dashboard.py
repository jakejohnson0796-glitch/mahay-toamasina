"""
Agregation des donnees du tableau de bord etudiant. Separe du router pour
garder celui-ci fin (responsabilite unique : le router orchestre la
requete HTTP, ce module sait comment lire les donnees).
"""
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from sqlmodel import Session, select

from .models import (
    ActionGamification,
    CercleEtude,
    MembreCercle,
    ConsultationDocument,
    Cours,
    Devoir,
    Document,
    InscriptionCours,
    Notification,
    RenduDevoir,
    TypeNotification,
    SessionTuteur,
    StatutDocument,
    TentativeQuiz,
    Utilisateur,
)
from . import subscription
from . import quiz as quiz_module
from . import gamification
from . import onboarding

NB_DOCUMENTS_RECENTS = 5
NB_ACTIVITES_RECENTES = 5
NB_RESSOURCES_POPULAIRES = 4
NB_RECOMMANDATIONS = 4
NB_ECHEANCES = 4
NB_PROGRESSIONS = 8

# Les routines quotidiennes suivent le jour civil de Madagascar.
_FUSEAU_ROUTINE = timezone(timedelta(hours=3))


def cercles_rejoints(session: Session, utilisateur_id: int) -> List[dict]:
    """Cercles dont l'etudiant est membre, les plus recemment rejoints
    d'abord, avec le nombre reel de membres de chaque cercle (donnee
    deja en base, jamais remontee jusqu'ici)."""
    resultats = session.exec(
        select(MembreCercle, CercleEtude)
        .join(CercleEtude, MembreCercle.cercle_id == CercleEtude.id)
        .where(MembreCercle.utilisateur_id == utilisateur_id)
        .order_by(MembreCercle.date_adhesion.desc())
    ).all()

    infos = []
    for membre, cercle in resultats:
        nb_membres = len(
            session.exec(select(MembreCercle).where(MembreCercle.cercle_id == cercle.id)).all()
        )
        infos.append({"cercle": cercle, "date_adhesion": membre.date_adhesion, "nb_membres": nb_membres})
    return infos


def documents_consultes_recemment(session: Session, utilisateur_id: int) -> List[dict]:
    """Les derniers documents consultes par l'etudiant, un seul par
    document (la consultation la plus recente), les plus recents
    d'abord."""
    consultations = session.exec(
        select(ConsultationDocument)
        .where(ConsultationDocument.utilisateur_id == utilisateur_id)
        .order_by(ConsultationDocument.date_consultation.desc())
    ).all()

    vus = set()
    resultats = []
    for c in consultations:
        if c.document_id in vus:
            continue
        vus.add(c.document_id)
        document = session.get(Document, c.document_id)
        if document:
            resultats.append({"document": document, "date_consultation": c.date_consultation})
        if len(resultats) >= NB_DOCUMENTS_RECENTS:
            break
    return resultats


def quiz_completes(session: Session, utilisateur_id: int) -> List[TentativeQuiz]:
    """Tentatives de quiz deja soumises (score != None), les plus
    recentes d'abord."""
    return session.exec(
        select(TentativeQuiz)
        .where(TentativeQuiz.utilisateur_id == utilisateur_id)
        .where(TentativeQuiz.date_soumission != None)  # noqa: E711 (SQLAlchemy exige != None, pas "is not None")
        .order_by(TentativeQuiz.date_soumission.desc())
    ).all()


def quiz_en_cours(session: Session, utilisateur_id: int) -> Optional[TentativeQuiz]:
    """Derniere tentative non soumise, pour reprendre un quiz interrompu."""
    return session.exec(
        select(TentativeQuiz)
        .where(
            TentativeQuiz.utilisateur_id == utilisateur_id,
            TentativeQuiz.date_soumission == None,  # noqa: E711
        )
        .order_by(TentativeQuiz.date_creation.desc())
        .limit(1)
    ).first()


def jours_actifs_consecutifs(
    session: Session,
    utilisateur_id: int,
    tentatives_quiz: List[TentativeQuiz],
) -> int:
    """Calcule une regularite a partir d'activites reellement enregistrees."""
    dates = {
        consultation.date_consultation.date()
        for consultation in session.exec(
            select(ConsultationDocument).where(
                ConsultationDocument.utilisateur_id == utilisateur_id
            )
        ).all()
    }
    dates.update(
        tentative.date_soumission.date()
        for tentative in tentatives_quiz
        if tentative.date_soumission
    )

    if not dates:
        return 0

    jour = datetime.utcnow().date()
    if jour not in dates:
        jour = max(dates)

    total = 0
    while jour in dates:
        total += 1
        jour -= timedelta(days=1)
    return total



def routine_du_jour(
    session: Session,
    utilisateur_id: int,
    maintenant: Optional[datetime] = None,
) -> dict:
    """Construit la routine à partir d'activités réelles du jour local.

    Les dates naïves du modèle sont interprétées comme UTC (convention de
    stockage historique). Le jour est calculé dans le fuseau de Madagascar,
    puis converti en bornes UTC naïves pour les requêtes SQL.
    """
    maintenant = maintenant or datetime.now(timezone.utc)
    if maintenant.tzinfo is None:
        instant_utc = maintenant.replace(tzinfo=timezone.utc)
    else:
        instant_utc = maintenant.astimezone(timezone.utc)

    debut_local = instant_utc.astimezone(_FUSEAU_ROUTINE).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    fin_local = debut_local + timedelta(days=1)
    debut_jour = debut_local.astimezone(timezone.utc).replace(tzinfo=None)
    fin_jour_calendaire = fin_local.astimezone(timezone.utc).replace(tzinfo=None)
    # Une activité horodatée dans le futur ne doit pas valider la routine.
    fin_jour = min(fin_jour_calendaire, instant_utc.replace(tzinfo=None))

    quiz_termine = session.exec(
        select(TentativeQuiz.id).where(
            TentativeQuiz.utilisateur_id == utilisateur_id,
            TentativeQuiz.date_soumission != None,  # noqa: E711
            TentativeQuiz.date_soumission >= debut_jour,
            TentativeQuiz.date_soumission < fin_jour,
        ).limit(1)
    ).first() is not None

    document_consulte = session.exec(
        select(ConsultationDocument.id)
        .join(Document, Document.id == ConsultationDocument.document_id)
        .where(
            ConsultationDocument.utilisateur_id == utilisateur_id,
            ConsultationDocument.date_consultation >= debut_jour,
            ConsultationDocument.date_consultation < fin_jour,
            Document.statut == StatutDocument.APPROUVE,
        )
        .limit(1)
    ).first() is not None

    echange_tuteur = session.exec(
        select(SessionTuteur.id).where(
            SessionTuteur.utilisateur_id == utilisateur_id,
            SessionTuteur.date_creation >= debut_jour,
            SessionTuteur.date_creation < fin_jour,
        ).limit(1)
    ).first() is not None

    message_cercle = session.exec(
        select(ActionGamification.id).where(
            ActionGamification.utilisateur_id == utilisateur_id,
            ActionGamification.action == "cercle",
            ActionGamification.date_creation >= debut_jour,
            ActionGamification.date_creation < fin_jour,
        ).limit(1)
    ).first() is not None

    etapes = [
        {
            "id": "quiz",
            "titre": "Un mini-quiz",
            "description": "Termine un quiz pour vérifier ce que tu sais déjà.",
            "lien": "/quiz",
            "lien_label": "Faire un quiz",
            "terminee": quiz_termine,
        },
        {
            "id": "document",
            "titre": "Une ressource de cours",
            "description": "Télécharge un cours, une fiche ou une annale approuvée.",
            "lien": "/documents",
            "lien_label": "Explorer les ressources",
            "terminee": document_consulte,
        },
        {
            "id": "interaction",
            "titre": "Un échange utile",
            "description": "Pose une question au Tuteur IA ou envoie un message dans un cercle.",
            "lien": "/tuteur",
            "lien_label": "Ouvrir le Tuteur IA",
            "terminee": echange_tuteur or message_cercle,
        },
    ]
    terminees = sum(1 for etape in etapes if etape["terminee"])
    total = len(etapes)
    return {
        "etapes": etapes,
        "terminees": terminees,
        "total": total,
        "pourcentage": round(terminees * 100 / total) if total else 0,
        "complete": total > 0 and terminees == total,
    }


def _delai_relatif(moment: datetime) -> str:
    """'il y a X minutes/heures/jours', pour affichage humain dans le
    fil d'activite."""
    ecart = datetime.utcnow() - moment
    secondes = ecart.total_seconds()
    if secondes < 60:
        return "a l'instant"
    minutes = int(secondes // 60)
    if minutes < 60:
        return f"il y a {minutes} min"
    heures = minutes // 60
    if heures < 24:
        return f"il y a {heures} h"
    jours = heures // 24
    return f"il y a {jours} j"


def activite_recente(
    session: Session,
    utilisateur_id: int,
    documents_recents: List[dict],
    tentatives_quiz: List[TentativeQuiz],
) -> List[dict]:
    """Fusionne les vraies sources d'activite deja disponibles
    (consultations de documents + quiz soumis), triees par date
    decroissante. Aucune activite n'est inventee : si aucune des deux
    sources n'a de donnees, la liste est vide et le template affiche un
    etat vide."""
    evenements = []
    for info in documents_recents:
        evenements.append({
            "type": "document",
            "titre": info["document"].titre,
            "detail": "Consulte",
            "date": info["date_consultation"],
        })
    for tentative in tentatives_quiz:
        evenements.append({
            "type": "quiz",
            "titre": f"Quiz — {tentative.matiere}",
            "detail": f"Score : {tentative.score}/{tentative.nb_questions}",
            "date": tentative.date_soumission,
        })
    evenements.sort(key=lambda e: e["date"], reverse=True)
    for e in evenements[:NB_ACTIVITES_RECENTES]:
        e["delai"] = _delai_relatif(e["date"])
    return evenements[:NB_ACTIVITES_RECENTES]


def ressources_populaires(session: Session, utilisateur: Utilisateur) -> List[Document]:
    """Documents approuves les plus telecharges (Document.nb_telechargements,
    deja incremente a chaque telechargement reel -- voir
    documents_router.py, aucun compteur invente ici). Priorite a la
    filiere de l'etudiant ; complete avec les documents populaires
    toutes filieres si besoin (filiere non renseignee, ou pas assez de
    documents populaires dans sa propre filiere)."""
    requete_base = select(Document).where(Document.statut == StatutDocument.APPROUVE)

    resultats: List[Document] = []
    if utilisateur.filiere_id:
        resultats = list(
            session.exec(
                requete_base.where(Document.filiere_id == utilisateur.filiere_id)
                .order_by(Document.nb_telechargements.desc())
                .limit(NB_RESSOURCES_POPULAIRES)
            ).all()
        )

    if len(resultats) < NB_RESSOURCES_POPULAIRES:
        deja_vus = {d.id for d in resultats}
        complement = session.exec(
            requete_base.order_by(Document.nb_telechargements.desc()).limit(
                NB_RESSOURCES_POPULAIRES + len(deja_vus)
            )
        ).all()
        for document in complement:
            if document.id in deja_vus:
                continue
            resultats.append(document)
            if len(resultats) >= NB_RESSOURCES_POPULAIRES:
                break

    return resultats[:NB_RESSOURCES_POPULAIRES]


def recommandations(session: Session, utilisateur: Utilisateur) -> List[Document]:
    """Documents approuves de la filiere de l'etudiant qu'il n'a pas
    encore consultes (jamais telecharges par lui, toutes consultations
    confondues -- pas seulement les NB_DOCUMENTS_RECENTS derniers).
    Rien d'invente : sans filiere renseignee, ou si tout est deja vu,
    la liste est simplement vide (etat vide cote template)."""
    if not utilisateur.filiere_id:
        return []

    ids_consultes = set(
        session.exec(
            select(ConsultationDocument.document_id).where(
                ConsultationDocument.utilisateur_id == utilisateur.id
            )
        ).all()
    )

    candidats = session.exec(
        select(Document)
        .where(Document.statut == StatutDocument.APPROUVE)
        .where(Document.filiere_id == utilisateur.filiere_id)
        .order_by(Document.date_upload.desc())
    ).all()

    return [d for d in candidats if d.id not in ids_consultes][:NB_RECOMMANDATIONS]


def echeances_a_venir(session: Session, utilisateur_id: int) -> List[dict]:
    """Devoirs a rendre (date_limite pas encore passee) pour les cours
    ou l'etudiant est inscrit, qu'il n'a pas encore rendus. C'est la
    SEULE source d'echeance reelle disponible aujourd'hui dans le
    modele de donnees : les seances de classe virtuelle n'ont pas de
    date planifiee a l'avance (Seance.date_debut_reelle n'est
    renseignee qu'au moment ou le professeur demarre reellement la
    session -- voir models.py), donc ce widget ne montre jamais de
    fausse seance a venir."""
    cours_ids = session.exec(
        select(InscriptionCours.cours_id).where(InscriptionCours.utilisateur_id == utilisateur_id)
    ).all()
    if not cours_ids:
        return []

    devoirs = session.exec(
        select(Devoir)
        .where(Devoir.cours_id.in_(cours_ids))
        .where(Devoir.date_limite != None)  # noqa: E711
        .where(Devoir.date_limite > datetime.utcnow())
        .where(Devoir.est_clos == False)  # noqa: E712
        .where(Devoir.archive == False)  # noqa: E712
        .order_by(Devoir.date_limite.asc())
    ).all()

    resultats = []
    for devoir in devoirs:
        deja_rendu = session.exec(
            select(RenduDevoir)
            .where(RenduDevoir.devoir_id == devoir.id)
            .where(RenduDevoir.utilisateur_id == utilisateur_id)
        ).first()
        if deja_rendu:
            continue
        cours = session.get(Cours, devoir.cours_id)
        if not cours:
            continue
        resultats.append({"devoir": devoir, "cours": cours})
        if len(resultats) >= NB_ECHEANCES:
            break
    return resultats


def suivi_devoirs(
    session: Session,
    utilisateur_id: int,
    maintenant: Optional[datetime] = None,
    limite: int = 8,
) -> dict:
    """Expose le cycle de vie réel des devoirs inscrits par l'apprenant.

    Un devoir est « corrigé » seulement si une note ET sa date de correction
    sont enregistrées. Les suggestions IA seules ne deviennent jamais des
    notes officielles. Les éléments archivés restent hors du tableau actif.
    """
    maintenant = maintenant or datetime.utcnow()
    cours_ids = session.exec(
        select(InscriptionCours.cours_id).where(
            InscriptionCours.utilisateur_id == utilisateur_id
        )
    ).all()
    if not cours_ids:
        return {
            "items": [], "a_rendre": 0, "en_retard": 0,
            "a_corriger": 0, "corriges": 0, "clos": 0,
        }

    devoirs = session.exec(
        select(Devoir)
        .where(Devoir.cours_id.in_(cours_ids))
        .where(Devoir.archive == False)  # noqa: E712
        .order_by(Devoir.date_limite.asc(), Devoir.date_creation.desc())
        .limit(40)
    ).all()
    if not devoirs:
        return {
            "items": [], "a_rendre": 0, "en_retard": 0,
            "a_corriger": 0, "corriges": 0, "clos": 0,
        }

    devoir_ids = [devoir.id for devoir in devoirs if devoir.id is not None]
    rendus = session.exec(
        select(RenduDevoir).where(
            RenduDevoir.utilisateur_id == utilisateur_id,
            RenduDevoir.devoir_id.in_(devoir_ids),
        )
    ).all() if devoir_ids else []
    rendu_par_devoir = {rendu.devoir_id: rendu for rendu in rendus}
    cours = session.exec(select(Cours).where(Cours.id.in_(cours_ids))).all()
    cours_par_id = {item.id: item for item in cours}

    compteurs = {
        "a_rendre": 0, "en_retard": 0, "a_corriger": 0,
        "corriges": 0, "clos": 0,
    }
    priorite = {"a_rendre": 0, "en_retard": 1, "a_corriger": 2, "corrige": 3, "clos": 4}
    libelles = {
        "a_rendre": "À rendre",
        "en_retard": "En retard",
        "a_corriger": "Remis · en attente de correction",
        "corrige": "Correction publiée",
        "clos": "Dépôts clôturés",
    }
    items = []
    for devoir in devoirs:
        rendu = rendu_par_devoir.get(devoir.id)
        if rendu is not None:
            if rendu.note is not None and rendu.date_correction is not None:
                statut = "corrige"
                compteurs["corriges"] += 1
            else:
                statut = "a_corriger"
                compteurs["a_corriger"] += 1
        elif devoir.est_clos:
            statut = "clos"
            compteurs["clos"] += 1
        elif devoir.date_limite is not None and devoir.date_limite < maintenant:
            statut = "en_retard"
            compteurs["en_retard"] += 1
        else:
            statut = "a_rendre"
            compteurs["a_rendre"] += 1

        cours_item = cours_par_id.get(devoir.cours_id)
        if not cours_item:
            continue
        note_sur_20 = None
        if rendu is not None and rendu.note is not None and devoir.bareme > 0:
            note_sur_20 = round(float(rendu.note) / float(devoir.bareme) * 20, 2)
        items.append({
            "devoir": devoir,
            "cours": cours_item,
            "rendu": rendu,
            "statut": statut,
            "libelle": libelles[statut],
            "note_sur_20": note_sur_20,
        })

    items.sort(key=lambda item: (
        priorite[item["statut"]],
        item["devoir"].date_limite or datetime.max,
        item["devoir"].date_creation,
    ))
    return {"items": items[:max(1, min(int(limite), 20))], **compteurs}


def progression_matieres(session: Session, utilisateur: Utilisateur) -> List[dict]:
    """Performances réellement enregistrées par matière, sans estimation."""
    tentatives = quiz_completes(session, utilisateur.id)
    groupes: dict[str, list[tuple[int, datetime]]] = {}
    for tentative in tentatives:
        if tentative.score is None or not tentative.nb_questions:
            continue
        matiere = (tentative.matiere or "Matière non précisée").strip() or "Matière non précisée"
        groupes.setdefault(matiere, []).append(
            (tentative.score * 100 // tentative.nb_questions, tentative.date_soumission or tentative.date_creation)
        )

    resultat = []
    for matiere, valeurs in groupes.items():
        moyenne = round(sum(v[0] for v in valeurs) / len(valeurs))
        dernier = max(v[1] for v in valeurs)
        resultat.append({
            "matiere": matiere,
            "moyenne": max(0, min(100, moyenne)),
            "nb_quiz": len(valeurs),
            "dernier": dernier,
        })

    resultat.sort(key=lambda item: item["dernier"], reverse=True)
    return resultat[:NB_PROGRESSIONS]


def donnees_dashboard(session: Session, utilisateur: Utilisateur) -> dict:
    """Tout ce qu'il faut pour afficher le tableau de bord etudiant en un
    seul appel depuis le router."""
    abonnement = subscription.obtenir_abonnement(session, utilisateur.id)
    if abonnement:
        abonnement = subscription.synchroniser_expiration(session, abonnement)

    cercles = cercles_rejoints(session, utilisateur.id)
    documents = documents_consultes_recemment(session, utilisateur.id)
    tentatives = quiz_completes(session, utilisateur.id)
    tentative_en_cours = quiz_en_cours(session, utilisateur.id)

    dernier_document: Optional[dict] = documents[0] if documents else None
    dernier_quiz: Optional[TentativeQuiz] = tentatives[0] if tentatives else None
    scores_valides = [
        (t.score / t.nb_questions * 100)
        for t in tentatives
        if t.score is not None and t.nb_questions
    ]
    score_moyen_quiz = round(sum(scores_valides) / len(scores_valides)) if scores_valides else 0
    streak_jours = jours_actifs_consecutifs(session, utilisateur.id, tentatives)

    gam = gamification.resume(session, utilisateur)
    parcours_demarrage = onboarding.donnees_onboarding(session, utilisateur)
    prochaine_revision = quiz_module.plan_revision_du_jour(session, utilisateur.id, limit=1)

    return {
        "parcours_demarrage": parcours_demarrage,
        "routine_du_jour": routine_du_jour(session, utilisateur.id),
        "gamification": gam,
        "abonnement": abonnement,
        "acces_premium": subscription.acces_premium_valide(abonnement),
        "jours_restants": subscription.jours_restants(abonnement),
        "cercles": cercles,
        "documents_recents": documents,
        "dernier_document": dernier_document,
        "dernier_document_delai": _delai_relatif(dernier_document["date_consultation"]) if dernier_document else None,
        "nb_cercles_rejoints": len(cercles),
        "nb_documents_consultes": len(
            session.exec(
                select(ConsultationDocument).where(ConsultationDocument.utilisateur_id == utilisateur.id)
            ).all()
        ),
        "nb_quiz_completes": len(tentatives),
        "dernier_quiz": dernier_quiz,
        "tentative_quiz_en_cours": tentative_en_cours,
        "score_moyen_quiz": score_moyen_quiz,
        "jours_actifs_consecutifs": streak_jours,
        "activite_recente": activite_recente(session, utilisateur.id, documents, tentatives),
        "ressources_populaires": ressources_populaires(session, utilisateur),
        "recommandations": recommandations(session, utilisateur),
        "echeances_a_venir": echeances_a_venir(session, utilisateur.id),
        "suivi_devoirs": suivi_devoirs(session, utilisateur.id),
        "progression_matieres": progression_matieres(session, utilisateur),
        "notions_a_revoir": quiz_module.plan_revision_du_jour(session, utilisateur.id, limit=6),
        "prochaine_revision": prochaine_revision,
    }

def notifier_echeances_proches(
    session: Session,
    utilisateur_id: int,
    maintenant: Optional[datetime] = None,
    delai_heures: int = 24,
) -> int:
    """Crée au plus un rappel par devoir et par date limite, à l'ouverture du dashboard."""
    maintenant = maintenant or datetime.utcnow()
    borne = maintenant + timedelta(hours=max(1, min(int(delai_heures), 72)))
    cours_ids = session.exec(
        select(InscriptionCours.cours_id).where(InscriptionCours.utilisateur_id == utilisateur_id)
    ).all()
    if not cours_ids:
        return 0

    devoirs = session.exec(
        select(Devoir)
        .where(Devoir.cours_id.in_(cours_ids))
        .where(Devoir.date_limite.is_not(None))
        .where(Devoir.date_limite > maintenant)
        .where(Devoir.date_limite <= borne)
        .where(Devoir.est_clos == False)  # noqa: E712
        .where(Devoir.archive == False)  # noqa: E712
        .order_by(Devoir.date_limite)
    ).all()
    if not devoirs:
        return 0

    ids_devoirs = [devoir.id for devoir in devoirs]
    rendus = session.exec(
        select(RenduDevoir.devoir_id)
        .where(RenduDevoir.utilisateur_id == utilisateur_id)
        .where(RenduDevoir.devoir_id.in_(ids_devoirs))
    ).all()
    devoirs_deja_rendus = set(rendus)

    existantes = session.exec(
        select(Notification.url_destination)
        .where(Notification.destinataire_id == utilisateur_id)
        .where(Notification.type_notification == TypeNotification.RAPPEL_ECHEANCE)
    ).all()
    destinations_existantes = {value for value in existantes if value}

    cours = session.exec(select(Cours).where(Cours.id.in_(cours_ids))).all()
    cours_par_id = {item.id: item for item in cours}
    creees = 0
    for devoir in devoirs:
        if devoir.id in devoirs_deja_rendus:
            continue
        date_cible = devoir.date_limite.replace(microsecond=0).isoformat()
        destination = f"/classe/devoirs/{devoir.id}?rappel={date_cible}"
        if destination in destinations_existantes:
            continue
        cours_item = cours_par_id.get(devoir.cours_id)
        nom_cours = cours_item.nom if cours_item else "ton cours"
        session.add(Notification(
            destinataire_id=utilisateur_id,
            type_notification=TypeNotification.RAPPEL_ECHEANCE,
            contenu=(
                f"Le devoir « {devoir.titre} » dans « {nom_cours} » "
                f"arrive à échéance le {devoir.date_limite.strftime('%d/%m/%Y à %H:%M')}."
            ),
            url_destination=destination,
        ))
        destinations_existantes.add(destination)
        creees += 1
    if creees:
        session.commit()
    return creees

