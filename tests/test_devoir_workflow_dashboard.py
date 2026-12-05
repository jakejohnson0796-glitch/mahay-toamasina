from datetime import datetime, timedelta

from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app import dashboard
from app.models import (
    Cours,
    Devoir,
    InscriptionCours,
    Notification,
    RenduDevoir,
    RoleUtilisateur,
    TypeNotification,
    Utilisateur,
)
from app.routers.dashboard_router import _construire_actions_a_traiter_enseignant


def _session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    return Session(engine)


def _utilisateur(nom, telephone, role):
    return Utilisateur(
        nom=nom,
        telephone=telephone,
        mot_de_passe_hash="hash-test",
        role=role,
        statut_verification_enseignant=(
            "approuve" if role == RoleUtilisateur.PROFESSEUR else "non_concerne"
        ),
    )


def test_suivi_devoirs_reconnait_les_cinq_etats_et_isole_les_rendus():
    session = _session()
    maintenant = datetime(2026, 12, 5, 12, 0)
    professeur = _utilisateur("Professeur", "+261340000901", RoleUtilisateur.PROFESSEUR)
    etudiant = _utilisateur("Étudiant", "+261340000902", RoleUtilisateur.ETUDIANT)
    autre = _utilisateur("Autre étudiant", "+261340000903", RoleUtilisateur.ETUDIANT)
    session.add_all([professeur, etudiant, autre])
    session.commit()
    session.refresh(professeur)
    session.refresh(etudiant)
    session.refresh(autre)

    cours = Cours(
        nom="Mathématiques", matiere="Mathématiques", niveau="L1",
        professeur_id=professeur.id,
    )
    session.add(cours)
    session.commit()
    session.refresh(cours)
    session.add_all([
        InscriptionCours(cours_id=cours.id, utilisateur_id=etudiant.id),
        InscriptionCours(cours_id=cours.id, utilisateur_id=autre.id),
    ])

    a_rendre = Devoir(
        cours_id=cours.id, titre="Devoir à rendre",
        date_limite=maintenant + timedelta(days=2),
    )
    en_retard = Devoir(
        cours_id=cours.id, titre="Devoir en retard",
        date_limite=maintenant - timedelta(days=1),
    )
    a_corriger = Devoir(cours_id=cours.id, titre="Devoir remis")
    corrige = Devoir(cours_id=cours.id, titre="Devoir corrigé")
    clos = Devoir(cours_id=cours.id, titre="Devoir clôturé", est_clos=True)
    archive = Devoir(
        cours_id=cours.id, titre="Devoir archivé", archive=True,
        date_limite=maintenant + timedelta(days=1),
    )
    session.add_all([a_rendre, en_retard, a_corriger, corrige, clos, archive])
    session.commit()
    for item in [a_rendre, en_retard, a_corriger, corrige, clos, archive]:
        session.refresh(item)
    session.add_all([
        RenduDevoir(
            devoir_id=a_corriger.id, utilisateur_id=etudiant.id,
            chemin_fichier="uploads/remis.pdf", nom_fichier_original="remis.pdf",
        ),
        RenduDevoir(
            devoir_id=corrige.id, utilisateur_id=etudiant.id,
            chemin_fichier="uploads/corrige.pdf", nom_fichier_original="corrige.pdf",
            note=15.0, date_correction=maintenant - timedelta(hours=1),
        ),
        RenduDevoir(
            devoir_id=clos.id, utilisateur_id=autre.id,
            chemin_fichier="uploads/autre.pdf", nom_fichier_original="autre.pdf",
        ),
    ])
    session.commit()

    resultat = dashboard.suivi_devoirs(session, etudiant.id, maintenant=maintenant, limite=20)
    par_titre = {item["devoir"].titre: item for item in resultat["items"]}

    assert resultat["a_rendre"] == 1
    assert resultat["en_retard"] == 1
    assert resultat["a_corriger"] == 1
    assert resultat["corriges"] == 1
    assert resultat["clos"] == 1
    assert "Devoir archivé" not in par_titre
    assert par_titre["Devoir à rendre"]["statut"] == "a_rendre"
    assert par_titre["Devoir en retard"]["statut"] == "en_retard"
    assert par_titre["Devoir remis"]["statut"] == "a_corriger"
    assert par_titre["Devoir corrigé"]["statut"] == "corrige"
    assert par_titre["Devoir corrigé"]["note_sur_20"] == 15.0
    assert par_titre["Devoir clôturé"]["statut"] == "clos"


def test_echeances_a_venir_ignore_les_devoirs_fermes_et_archives():
    session = _session()
    professeur = _utilisateur("Professeur", "+261340000911", RoleUtilisateur.PROFESSEUR)
    etudiant = _utilisateur("Étudiant", "+261340000912", RoleUtilisateur.ETUDIANT)
    session.add_all([professeur, etudiant])
    session.commit()
    session.refresh(professeur)
    session.refresh(etudiant)
    cours = Cours(
        nom="Physique", matiere="Physique", niveau="L1",
        professeur_id=professeur.id,
    )
    session.add(cours)
    session.commit()
    session.refresh(cours)
    session.add(InscriptionCours(cours_id=cours.id, utilisateur_id=etudiant.id))
    session.add_all([
        Devoir(cours_id=cours.id, titre="Ouvert", date_limite=datetime.utcnow() + timedelta(days=1)),
        Devoir(cours_id=cours.id, titre="Fermé", date_limite=datetime.utcnow() + timedelta(days=1), est_clos=True),
        Devoir(cours_id=cours.id, titre="Archivé", date_limite=datetime.utcnow() + timedelta(days=1), archive=True),
    ])
    session.commit()

    resultat = dashboard.echeances_a_venir(session, etudiant.id)

    assert [item["devoir"].titre for item in resultat] == ["Ouvert"]


def test_file_enseignant_compte_aussi_les_corrections_non_finalisees():
    session = _session()
    professeur = _utilisateur("Professeur", "+261340000921", RoleUtilisateur.PROFESSEUR)
    etudiant = _utilisateur("Étudiant", "+261340000922", RoleUtilisateur.ETUDIANT)
    session.add_all([professeur, etudiant])
    session.commit()
    session.refresh(professeur)
    session.refresh(etudiant)
    cours = Cours(
        nom="Chimie", matiere="Chimie", niveau="L1",
        professeur_id=professeur.id,
    )
    session.add(cours)
    session.commit()
    session.refresh(cours)
    devoir = Devoir(cours_id=cours.id, titre="Correction à finaliser")
    session.add(devoir)
    session.commit()
    session.refresh(devoir)
    session.add(RenduDevoir(
        devoir_id=devoir.id, utilisateur_id=etudiant.id,
        chemin_fichier="uploads/copierendu.pdf", nom_fichier_original="copierendu.pdf",
        note=18.0, date_correction=None,
    ))
    session.commit()

    actions = _construire_actions_a_traiter_enseignant(session, professeur, [cours])

    assert actions["nb_copies"] == 1
    assert len(actions["corrections"]) == 1
    assert actions["corrections"][0]["nb_copies"] == 1


def test_modele_notification_contient_le_type_nouvelle_copie_recue():
    assert TypeNotification.RENDU_DEVOIR_RECU.value == "rendu_devoir_recu"
    notification = Notification(
        destinataire_id=1,
        type_notification=TypeNotification.RENDU_DEVOIR_RECU,
        contenu="Une copie est arrivée.",
    )
    assert notification.type_notification == TypeNotification.RENDU_DEVOIR_RECU
