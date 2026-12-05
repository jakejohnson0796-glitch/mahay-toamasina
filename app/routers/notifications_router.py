"""Centre de notifications utilisateur.
Réutilise la table Notification déjà alimentée par les événements du site.
"""
from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from sqlmodel import Session, select

from ..auth import utilisateur_courant
from ..csrf import verifier_csrf
from ..database import get_session
from ..models import Notification, TypeNotification
from ..templating import templates

router = APIRouter()


def _notification_vue(notification: Notification) -> dict:
    type_value = notification.type_notification.value
    type_labels = {
        "reponse_message": "Réponse à ton message",
        "reponse_thread": "Nouvelle réponse",
        "reaction": "Réaction",
        "mention": "Mention",
        "reponse_feedback": "Réponse à ton avis",
        "inactivite_3_jours": "Reprise après une pause",
        "nouvelle_inscription": "Nouvelle inscription",
        "nouveau_document": "Document à modérer",
        "document_approuve": "Document approuvé",
        "document_rejete": "Document refusé",
        "document_supprime": "Document supprimé",
        "fiche_revision_prete": "Fiche de révision prête",
        "fiche_revision_document_prete": "Fiche de cours disponible",
        "nouveau_devoir": "Nouveau devoir",
        "rendu_devoir_recu": "Nouvelle copie reçue",
        "note_publiee": "Nouvelle note publiée",
        "statut_presence": "Mise à jour de présence",
        "rappel_echeance": "Rappel d’échéance",
        "harmonisation_cours": "Nouvelle proposition de cours",
    }
    lien = None
    destination = (getattr(notification, "url_destination", None) or "").strip()
    if destination.startswith("/") and not destination.startswith("//") and "\\" not in destination:
        lien = destination
    if lien:
        pass
    elif notification.cercle_id:
        lien = f"/cercles/{notification.cercle_id}"
    elif type_value == "nouvelle_inscription":
        lien = "/admin/utilisateurs"
    elif type_value == "nouveau_document":
        lien = "/moderation"
    elif type_value in {"document_approuve", "document_rejete", "document_supprime"}:
        lien = "/documents"
    elif type_value == "inactivite_3_jours":
        lien = "/dashboard"
    elif type_value == "reponse_feedback":
        lien = "/feedback"
    elif type_value in {"fiche_revision_prete", "fiche_revision_document_prete"}:
        lien = "/mes-revisions"
    return {
        "notification": notification,
        "lien": lien,
        "type_label": type_labels.get(type_value, type_value.replace("_", " ").capitalize()),
    }


@router.get("/notifications")
def page_notifications(request: Request, session: Session = Depends(get_session)):
    utilisateur = utilisateur_courant(request, session)
    if not utilisateur:
        return RedirectResponse("/connexion", status_code=303)

    notifications = session.exec(
        select(Notification)
        .where(Notification.destinataire_id == utilisateur.id)
        .order_by(Notification.date_creation.desc())
        .limit(50)
    ).all()

    return templates.TemplateResponse(
        request,
        "notifications.html",
        {
            "utilisateur": utilisateur,
            "notifications": [_notification_vue(n) for n in notifications],
            "nb_notifications_non_lues": sum(1 for n in notifications if not n.lu),
        },
    )


@router.post("/notifications/{notification_id}/lire")
def marquer_notification_lue(
    notification_id: int,
    request: Request,
    session: Session = Depends(get_session),
    _csrf: None = Depends(verifier_csrf),
):
    utilisateur = utilisateur_courant(request, session)
    if not utilisateur:
        return RedirectResponse("/connexion", status_code=303)

    notification = session.get(Notification, notification_id)
    if notification and notification.destinataire_id == utilisateur.id:
        notification.lu = True
        session.add(notification)
        session.commit()
        rappel = request.session.get("notification_inactivite")
        if rappel and rappel.get("notification_id") == notification_id:
            request.session.pop("notification_inactivite", None)

    return RedirectResponse("/notifications", status_code=303)


@router.post("/notifications/{notification_id}/ouvrir")
def ouvrir_notification(
    notification_id: int,
    request: Request,
    session: Session = Depends(get_session),
    _csrf: None = Depends(verifier_csrf),
):
    """Ouvre la destination interne d'une notification appartenant à l'utilisateur.

    L'ouverture marque aussi la notification comme lue. La destination est
    calculée côté serveur, jamais acceptée depuis un champ fourni par le client.
    """
    utilisateur = utilisateur_courant(request, session)
    if not utilisateur:
        return RedirectResponse("/connexion", status_code=303)

    notification = session.get(Notification, notification_id)
    if not notification or notification.destinataire_id != utilisateur.id:
        return RedirectResponse("/notifications", status_code=303)

    destination = _notification_vue(notification)["lien"]
    if not destination:
        return RedirectResponse("/notifications", status_code=303)

    notification.lu = True
    session.add(notification)
    session.commit()

    rappel = request.session.get("notification_inactivite")
    if rappel and rappel.get("notification_id") == notification_id:
        request.session.pop("notification_inactivite", None)

    return RedirectResponse(destination, status_code=303)


@router.post("/notifications/lire-toutes")
def marquer_toutes_notifications_lues(
    request: Request,
    session: Session = Depends(get_session),
    _csrf: None = Depends(verifier_csrf),
):
    utilisateur = utilisateur_courant(request, session)
    if not utilisateur:
        return RedirectResponse("/connexion", status_code=303)

    notifications = session.exec(
        select(Notification)
        .where(Notification.destinataire_id == utilisateur.id)
        .where(Notification.lu == False)  # noqa: E712
    ).all()
    for notification in notifications:
        notification.lu = True
        session.add(notification)
    session.commit()
    request.session.pop("notification_inactivite", None)

    return RedirectResponse("/notifications", status_code=303)


@router.post("/notifications/inactivite/lue")
def marquer_notification_inactivite_lue(
    request: Request,
    session: Session = Depends(get_session),
    _csrf: None = Depends(verifier_csrf),
):
    """Marque comme lue la notification de rappel d'inactivité de la session."""
    notification_data = request.session.pop("notification_inactivite", None)
    if notification_data:
        notification_id = notification_data.get("notification_id")
        notification = session.get(Notification, notification_id) if notification_id else None
        if (
            notification
            and notification.destinataire_id == request.session.get("user_id")
            and notification.type_notification == TypeNotification.INACTIVITE_3_JOURS
        ):
            notification.lu = True
            session.add(notification)
            session.commit()
    return RedirectResponse("/", status_code=303)
