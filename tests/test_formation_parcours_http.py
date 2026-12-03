"""Tests HTTP de bout en bout du parcours de protection et de réservation Formation.

Ces tests utilisent une base SQLite jetable, les vraies routes FastAPI, les
sessions de connexion et les jetons CSRF. Aucun compte ni aucune donnée de
production n'est utilisé. LiveKit est simulé uniquement au niveau de la
signature du jeton : les règles d'autorisation de la route restent réelles.
"""
import os
import re
import secrets
import tempfile
import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from unittest.mock import patch

# La base doit être choisie avant le premier import de app.*.
_DB_FICHIER = tempfile.NamedTemporaryFile(suffix=".db", delete=False).name
os.environ["DATABASE_URL"] = f"sqlite:///{_DB_FICHIER}"
os.environ.setdefault(
    "SESSION_SECRET_KEY",
    "cle-de-test-formation-http-uniquement",
)

import pyotp  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402
from sqlmodel import Session, select  # noqa: E402

from app.auth import hacher_mot_de_passe  # noqa: E402
from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models import LienResponsableEleve, RoleUtilisateur, Utilisateur  # noqa: E402
from app.permissions import responsable_approuve  # noqa: E402
from app.models_formation import (  # noqa: E402
    FormationConsentementResponsable,
    FormationCours,
    FormationEvenementSecurite,
    FormationInscription,
    FormationLecon,
    FormationModule,
    FormationParticipant,
    FormationProfilSecurite,
    FormationSeance,
)
from app.totp_2fa import generer_secret_totp  # noqa: E402


MOT_DE_PASSE = "MotDePasseTest123!"
ZONE_MADAGASCAR = ZoneInfo("Indian/Antananarivo")


def _jeton_csrf(client: TestClient) -> str:
    """Récupère un jeton frais dans le vrai formulaire de connexion."""
    page = client.get("/connexion")
    assert page.status_code == 200
    match = re.search(r'name="_csrf" value="([^"]+)"', page.text)
    assert match, "Le formulaire de connexion ne contient pas de jeton CSRF."
    return match.group(1)


def _poster(client: TestClient, chemin: str, donnees: dict) :
    payload = dict(donnees)
    payload["_csrf"] = _jeton_csrf(client)
    return client.post(chemin, data=payload, follow_redirects=False)


def _creer_client_connecte(
    nom: str,
    role: RoleUtilisateur = RoleUtilisateur.ETUDIANT,
    **champs,
) -> TestClient:
    """Crée un compte jetable puis ouvre une vraie session HTTP."""
    telephone = "034" + str(secrets.randbelow(9_000_000) + 1_000_000)
    secret_totp = None
    attributs = dict(champs)

    if role == RoleUtilisateur.ETUDIANT:
        attributs.setdefault("profil_souhaite", "eleve")
    elif role == RoleUtilisateur.PROFESSEUR:
        attributs.setdefault("profil_souhaite", "professeur")
        attributs.setdefault("statut_verification_enseignant", "approuve")
    elif role == RoleUtilisateur.REPETITEUR:
        attributs.setdefault("profil_souhaite", "repetiteur")
        attributs.setdefault("statut_verification_repetiteur", "approuve")
    elif role == RoleUtilisateur.RESPONSABLE:
        attributs.setdefault("profil_souhaite", "responsable")
        attributs.setdefault("statut_verification_responsable", "approuve")
    elif role == RoleUtilisateur.ADMIN:
        attributs.setdefault("profil_souhaite", "admin")
        secret_totp = generer_secret_totp()
        attributs["totp_secret"] = secret_totp
        attributs["totp_active"] = True

    with Session(engine) as session:
        utilisateur = Utilisateur(
            nom=nom,
            telephone=telephone,
            mot_de_passe_hash=hacher_mot_de_passe(MOT_DE_PASSE),
            role=role,
            **attributs,
        )
        session.add(utilisateur)
        session.commit()
        session.refresh(utilisateur)
        utilisateur_id = utilisateur.id

    client = TestClient(app)
    page = client.get("/connexion")
    jeton = re.search(r'name="_csrf" value="([^"]+)"', page.text).group(1)
    connexion = client.post(
        "/connexion",
        data={
            "telephone": telephone,
            "mot_de_passe": MOT_DE_PASSE,
            "_csrf": jeton,
        },
        follow_redirects=False,
    )
    assert connexion.status_code in (302, 303), (
        f"Connexion échouée pour {role.value}: "
        f"{connexion.status_code} {connexion.text[:250]}"
    )

    if role == RoleUtilisateur.ADMIN:
        page_2fa = client.get("/connexion/2fa")
        jeton_2fa = re.search(
            r'name="_csrf" value="([^"]+)"', page_2fa.text
        ).group(1)
        verification = client.post(
            "/connexion/2fa",
            data={
                "code": pyotp.TOTP(secret_totp).now(),
                "methode": "totp",
                "_csrf": jeton_2fa,
            },
            follow_redirects=False,
        )
        assert verification.status_code in (302, 303), (
            "La vérification TOTP du compte administrateur a échoué."
        )

    client.utilisateur_id = utilisateur_id
    return client


def _date_locale_future(heures: int = 3) -> str:
    return (
        datetime.now(ZONE_MADAGASCAR) + timedelta(hours=heures)
    ).strftime("%Y-%m-%dT%H:%M")


def _declarer_majorite(client: TestClient) -> None:
    reponse = _poster(
        client,
        "/formation/protection/age",
        {"statut_age": "majeur"},
    )
    assert reponse.status_code == 303
    assert "declaration_enregistree" in reponse.headers.get("location", "")


def _verifier_majorite(admin: TestClient, utilisateur_id: int) -> None:
    reponse = _poster(
        admin,
        f"/formation/admin/profils/{utilisateur_id}/verifier-majorite",
        {},
    )
    assert reponse.status_code == 303, (
        f"Validation de majorité refusée: {reponse.status_code} "
        f"{reponse.headers.get('location', '')}"
    )
    with Session(engine) as session:
        profil = session.get(FormationProfilSecurite, utilisateur_id)
        assert profil is not None
        assert profil.statut_age == "majeur_verifie"
        assert profil.verifie_par_id == admin.utilisateur_id


def _creer_seance_groupe(tuteur: TestClient, titre: str) -> int:
    reponse = _poster(
        tuteur,
        "/formation/sessions/creer",
        {
            "titre": titre,
            "description": "Séance de révision encadrée pour les tests.",
            "cours_id": "",
            "type_seance": "groupe",
            "debut_local": _date_locale_future(),
            "duree_minutes": "50",
            "capacite": "3",
        },
    )
    assert reponse.status_code == 303, (
        f"Création de séance refusée: {reponse.headers.get('location', '')}"
    )
    assert "seance_creee" in reponse.headers.get("location", "")
    with Session(engine) as session:
        seance = session.exec(
            select(FormationSeance).where(FormationSeance.titre == titre)
        ).one()
        return seance.id


def _ajouter_lien_familial(
    admin: TestClient,
    responsable: TestClient,
    eleve: TestClient,
) -> int:
    """Prépare le lien famille déjà contrôlé par l'administration."""
    with Session(engine) as session:
        lien = LienResponsableEleve(
            responsable_id=responsable.utilisateur_id,
            eleve_id=eleve.utilisateur_id,
            type_lien="parent",
            statut="actif",
            verifie_par_id=admin.utilisateur_id,
            date_verification=datetime.utcnow(),
        )
        session.add(lien)
        session.commit()
        session.refresh(lien)
        return lien.id


class TestFormationParcoursHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Déclenche une fois le vrai démarrage applicatif et la création des
        # tables sur la base SQLite temporaire de ce processus de test.
        with TestClient(app):
            pass

    def test_parcours_complet_mineur_responsable_tuteur_et_salle_livekit(self):
        admin = _creer_client_connecte(
            "Administrateur formation",
            RoleUtilisateur.ADMIN,
        )
        tuteur = _creer_client_connecte(
            "Tuteur formation",
            RoleUtilisateur.PROFESSEUR,
            demande_enseignant_le=datetime.utcnow(),
            verification_enseignant_le=datetime.utcnow(),
            verification_enseignant_par_id=admin.utilisateur_id,
        )
        responsable = _creer_client_connecte(
            "Responsable légal",
            RoleUtilisateur.RESPONSABLE,
            demande_responsable_le=datetime.utcnow(),
            verification_responsable_le=datetime.utcnow(),
            verification_responsable_par_id=admin.utilisateur_id,
        )
        mineur = _creer_client_connecte("Élève mineur")
        adulte = _creer_client_connecte("Élève majeur")

        # Le formateur doit faire une déclaration, puis attendre le contrôle
        # humain. Avant ce contrôle, la route réelle refuse la création vidéo.
        _declarer_majorite(tuteur)
        refus_creation = _poster(
            tuteur,
            "/formation/sessions/creer",
            {
                "titre": "Séance bloquée avant vérification",
                "description": "",
                "cours_id": "",
                "type_seance": "groupe",
                "debut_local": _date_locale_future(4),
                "duree_minutes": "50",
                "capacite": "3",
            },
        )
        self.assertEqual(refus_creation.status_code, 303)
        self.assertIn(
            "majorite_hote_requise",
            refus_creation.headers.get("location", ""),
        )
        _verifier_majorite(admin, tuteur.utilisateur_id)

        seance_id = _creer_seance_groupe(
            tuteur,
            "Séance de sécurité en groupe",
        )

        # Une réservation sans déclaration d'âge est refusée.
        sans_age = _poster(
            mineur,
            f"/formation/seances/{seance_id}/reserver",
            {},
        )
        self.assertEqual(sans_age.status_code, 303)
        self.assertIn("age_requis", sans_age.headers.get("location", ""))

        # La déclaration de minorité ne collecte ni date de naissance ni pièce.
        mineur_declare = _poster(
            mineur,
            "/formation/protection/age",
            {"statut_age": "mineur"},
        )
        self.assertEqual(mineur_declare.status_code, 303)
        with Session(engine) as session:
            profil_mineur = session.get(
                FormationProfilSecurite, mineur.utilisateur_id
            )
            self.assertEqual(profil_mineur.statut_age, "mineur")

        # Sans relation famille validée, une réservation de groupe est bloquée.
        sans_responsable = _poster(
            mineur,
            f"/formation/seances/{seance_id}/reserver",
            {},
        )
        self.assertEqual(sans_responsable.status_code, 303)
        self.assertIn(
            "responsable_requis",
            sans_responsable.headers.get("location", ""),
        )

        lien_id = _ajouter_lien_familial(admin, responsable, mineur)

        # La demande existe, mais elle ne réserve pas encore la place et
        # ne permet pas au formateur de confirmer sans accord parental.
        demande = _poster(
            mineur,
            f"/formation/seances/{seance_id}/reserver",
            {},
        )
        self.assertEqual(demande.status_code, 303)
        self.assertIn(
            "consentement_en_attente",
            demande.headers.get("location", ""),
        )
        with Session(engine) as session:
            consentement = session.exec(
                select(FormationConsentementResponsable).where(
                    FormationConsentementResponsable.seance_id == seance_id,
                    FormationConsentementResponsable.eleve_id == mineur.utilisateur_id,
                    FormationConsentementResponsable.responsable_id == responsable.utilisateur_id,
                )
            ).one()
            participant_mineur = session.exec(
                select(FormationParticipant).where(
                    FormationParticipant.seance_id == seance_id,
                    FormationParticipant.utilisateur_id == mineur.utilisateur_id,
                )
            ).one()
            self.assertEqual(consentement.lien_id, lien_id)
            self.assertEqual(consentement.statut, "en_attente")
            self.assertEqual(participant_mineur.statut, "en_attente")

        avant_accord = _poster(
            tuteur,
            f"/formation/seances/{seance_id}/participants/{participant_mineur.id}/traiter",
            {"action": "confirme"},
        )
        self.assertEqual(avant_accord.status_code, 303)
        self.assertIn(
            "consentement_responsable_requis",
            avant_accord.headers.get("location", ""),
        )
        with Session(engine) as session:
            participant_verifie = session.get(FormationParticipant, participant_mineur.id)
            self.assertEqual(participant_verifie.statut, "en_attente")

        # Le compte responsable doit correspondre au rôle effectif et au statut
        # d'approbation avant d'accéder à la file des consentements Formation.
        with Session(engine) as session:
            responsable_db = session.get(Utilisateur, responsable.utilisateur_id)
            self.assertEqual(responsable_db.role, RoleUtilisateur.RESPONSABLE)
            self.assertEqual(responsable_db.profil_souhaite, "responsable")
            self.assertEqual(responsable_db.statut_verification_responsable, "approuve")
            self.assertTrue(responsable_approuve(responsable_db))

        # Le responsable ne voit et ne traite que la demande de l'enfant lié.
        page_responsable = responsable.get(
            "/formation/consentements",
            follow_redirects=False,
        )
        self.assertEqual(
            page_responsable.status_code,
            200,
            f"Accès responsable redirigé vers {page_responsable.headers.get('location')}",
        )
        self.assertIn("Séance de sécurité en groupe", page_responsable.text)

        accord = _poster(
            responsable,
            f"/formation/consentements/{consentement.id}/traiter",
            {"action": "accorde"},
        )
        self.assertEqual(accord.status_code, 303)
        self.assertIn(
            "consentement_enregistre",
            accord.headers.get("location", ""),
        )

        # Un second apprenant majeur vérifié permet de satisfaire la règle
        # des deux apprenants confirmés lorsqu'un mineur entre dans la salle.
        _declarer_majorite(adulte)
        _verifier_majorite(admin, adulte.utilisateur_id)
        demande_adulte = _poster(
            adulte,
            f"/formation/seances/{seance_id}/reserver",
            {},
        )
        self.assertEqual(demande_adulte.status_code, 303)
        with Session(engine) as session:
            participant_adulte = session.exec(
                select(FormationParticipant).where(
                    FormationParticipant.seance_id == seance_id,
                    FormationParticipant.utilisateur_id == adulte.utilisateur_id,
                )
            ).one()
            participant_mineur = session.exec(
                select(FormationParticipant).where(
                    FormationParticipant.seance_id == seance_id,
                    FormationParticipant.utilisateur_id == mineur.utilisateur_id,
                )
            ).one()

        for participant in (participant_mineur, participant_adulte):
            confirmation = _poster(
                tuteur,
                f"/formation/seances/{seance_id}/participants/{participant.id}/traiter",
                {"action": "confirme"},
            )
            self.assertEqual(confirmation.status_code, 303)
            self.assertIn(
                "reservation_traitee",
                confirmation.headers.get("location", ""),
            )

        # On place la séance dans sa fenêtre autorisée pour tester la vraie
        # route de salle sans attendre l'heure réelle d'une réservation.
        with Session(engine) as session:
            seance = session.get(FormationSeance, seance_id)
            seance.debut_le = datetime.utcnow() - timedelta(minutes=5)
            session.add(seance)
            session.commit()

        # Le fournisseur vidéo est simulé : authentification, consentement,
        # approbation et contrôle du nombre d'apprenants restent exécutés.
        with (
            patch("app.routers.formation_router.livekit_configure", return_value=True),
            patch(
                "app.routers.formation_router.generer_jeton_salle",
                return_value="jeton-livekit-test",
            ),
        ):
            salle_mineur = mineur.get(
                f"/formation/seances/{seance_id}/salle"
            )
            self.assertEqual(salle_mineur.status_code, 200)
            self.assertIn('data-token="jeton-livekit-test"', salle_mineur.text)
            self.assertIn('data-host="false"', salle_mineur.text)

            salle_tuteur = tuteur.get(
                f"/formation/seances/{seance_id}/salle"
            )
            self.assertEqual(salle_tuteur.status_code, 200)
            self.assertIn('data-host="true"', salle_tuteur.text)

        # Une fois la séance commencée, le retrait de consentement est refusé :
        # il ne peut pas donner l'impression d'interrompre une salle en direct.
        retrait_tardif = _poster(
            responsable,
            f"/formation/consentements/{consentement.id}/traiter",
            {"action": "retire"},
        )
        self.assertEqual(retrait_tardif.status_code, 303)
        self.assertIn(
            "lien_invalide",
            retrait_tardif.headers.get("location", ""),
        )
        with Session(engine) as session:
            consentement_final = session.get(
                FormationConsentementResponsable, consentement.id
            )
            participant_final = session.get(
                FormationParticipant, participant_mineur.id
            )
            self.assertEqual(consentement_final.statut, "accorde")
            self.assertEqual(participant_final.statut, "confirme")
            evenements = session.exec(
                select(FormationEvenementSecurite).where(
                    FormationEvenementSecurite.seance_id == seance_id
                )
            ).all()
            self.assertTrue(
                any(e.action == "consentement_accorde" for e in evenements)
            )

    def test_refus_du_responsable_annule_la_demande_et_cree_un_audit(self):
        admin = _creer_client_connecte(
            "Administrateur refus",
            RoleUtilisateur.ADMIN,
        )
        tuteur = _creer_client_connecte(
            "Tuteur refus",
            RoleUtilisateur.PROFESSEUR,
            demande_enseignant_le=datetime.utcnow(),
            verification_enseignant_le=datetime.utcnow(),
            verification_enseignant_par_id=admin.utilisateur_id,
        )
        responsable = _creer_client_connecte(
            "Responsable refus",
            RoleUtilisateur.RESPONSABLE,
            demande_responsable_le=datetime.utcnow(),
            verification_responsable_le=datetime.utcnow(),
            verification_responsable_par_id=admin.utilisateur_id,
        )
        eleve = _creer_client_connecte("Élève refus")

        _declarer_majorite(tuteur)
        _verifier_majorite(admin, tuteur.utilisateur_id)
        seance_id = _creer_seance_groupe(tuteur, "Séance refus parental")
        _poster(eleve, "/formation/protection/age", {"statut_age": "mineur"})
        _ajouter_lien_familial(admin, responsable, eleve)

        reservation = _poster(
            eleve,
            f"/formation/seances/{seance_id}/reserver",
            {},
        )
        self.assertEqual(reservation.status_code, 303)
        with Session(engine) as session:
            consentement = session.exec(
                select(FormationConsentementResponsable).where(
                    FormationConsentementResponsable.seance_id == seance_id,
                    FormationConsentementResponsable.eleve_id == eleve.utilisateur_id,
                )
            ).one()
            participant = session.exec(
                select(FormationParticipant).where(
                    FormationParticipant.seance_id == seance_id,
                    FormationParticipant.utilisateur_id == eleve.utilisateur_id,
                )
            ).one()

        refus = _poster(
            responsable,
            f"/formation/consentements/{consentement.id}/traiter",
            {"action": "refuse"},
        )
        self.assertEqual(refus.status_code, 303)
        self.assertIn(
            "consentement_enregistre",
            refus.headers.get("location", ""),
        )
        with Session(engine) as session:
            consentement_final = session.get(
                FormationConsentementResponsable, consentement.id
            )
            participant_final = session.get(
                FormationParticipant, participant.id
            )
            evenement = session.exec(
                select(FormationEvenementSecurite).where(
                    FormationEvenementSecurite.seance_id == seance_id,
                    FormationEvenementSecurite.action == "consentement_refuse",
                )
            ).first()
            self.assertEqual(consentement_final.statut, "refuse")
            self.assertEqual(participant_final.statut, "refuse")
            self.assertIsNotNone(evenement)
            self.assertEqual(evenement.acteur_id, responsable.utilisateur_id)

    def test_ecriture_declaration_age_sans_csrf_est_rejetee(self):
        eleve = _creer_client_connecte("Élève sans CSRF")
        reponse = eleve.post(
            "/formation/protection/age",
            data={"statut_age": "mineur"},
            follow_redirects=False,
        )
        self.assertEqual(reponse.status_code, 403)
        with Session(engine) as session:
            self.assertIsNone(
                session.get(FormationProfilSecurite, eleve.utilisateur_id)
            )


    def test_repetiteur_sponsor_visibilite_et_publication_du_catalogue(self):
        admin = _creer_client_connecte(
            "Administrateur catalogue",
            RoleUtilisateur.ADMIN,
        )
        repetiteur = _creer_client_connecte(
            "Répétiteur catalogue",
            RoleUtilisateur.REPETITEUR,
            demande_repetiteur_le=datetime.utcnow(),
            verification_repetiteur_le=datetime.utcnow(),
            verification_repetiteur_par_id=admin.utilisateur_id,
        )
        sponsor = _creer_client_connecte(
            "Sponsor catalogue",
            RoleUtilisateur.SPONSOR,
        )
        eleve = _creer_client_connecte("Élève catalogue")

        # Le répétiteur vérifié peut gérer ses propres propositions.
        gestion_repetiteur = repetiteur.get(
            "/formation/gestion",
            follow_redirects=False,
        )
        self.assertEqual(gestion_repetiteur.status_code, 200)

        # Un sponsor et un apprenant ne disposent pas des fonctions de formateur.
        for client in (sponsor, eleve):
            gestion_refusee = client.get(
                "/formation/gestion",
                follow_redirects=False,
            )
            self.assertEqual(gestion_refusee.status_code, 303)
            self.assertEqual(gestion_refusee.headers.get("location"), "/formation")

        titre = "Cours temporaire de contrôle des accès"
        proposition = _poster(
            repetiteur,
            "/formation/cours/creer",
            {
                "categorie": "matiere",
                "titre": titre,
                "matiere": "Mathématiques",
                "langue": "",
                "niveau": "Collège",
                "description": (
                    "Contenu fictif utilisé uniquement pour vérifier le circuit "
                    "de publication et les permissions."
                ),
                "objectifs": "Contrôler les droits de proposition et de publication.",
                "mode_accompagnement": "mixte",
            },
        )
        self.assertEqual(proposition.status_code, 303)
        self.assertIn("/formation/cours/", proposition.headers.get("location", ""))
        self.assertIn("proposition_envoyee", proposition.headers.get("location", ""))

        with Session(engine) as session:
            cours = session.exec(
                select(FormationCours).where(FormationCours.titre == titre)
            ).one()
            cours_id = cours.id
            self.assertEqual(cours.statut, "en_attente")
            self.assertEqual(cours.createur_id, repetiteur.utilisateur_id)
            self.assertIsNone(cours.verifie_par_id)

        # Un cours en attente n'apparaît pas au catalogue public et reste
        # inaccessible à un autre rôle que son créateur ou l'administrateur.
        catalogue_eleve = eleve.get("/formation")
        self.assertEqual(catalogue_eleve.status_code, 200)
        self.assertNotIn(titre, catalogue_eleve.text)
        for client in (sponsor, eleve):
            detail_refuse = client.get(
                f"/formation/cours/{cours_id}",
                follow_redirects=False,
            )
            self.assertEqual(detail_refuse.status_code, 303)
            self.assertEqual(detail_refuse.headers.get("location"), "/formation")

        detail_createur = repetiteur.get(
            f"/formation/cours/{cours_id}",
            follow_redirects=False,
        )
        self.assertEqual(detail_createur.status_code, 200)

        # Même le créateur ne peut pas publier sa propre proposition.
        publication_refusee = _poster(
            repetiteur,
            f"/formation/admin/cours/{cours_id}/publier",
            {},
        )
        self.assertEqual(publication_refusee.status_code, 303)
        self.assertEqual(publication_refusee.headers.get("location"), "/formation")
        with Session(engine) as session:
            cours = session.get(FormationCours, cours_id)
            self.assertEqual(cours.statut, "en_attente")
            self.assertIsNone(cours.verifie_par_id)

        # La publication exige un compte administrateur authentifié et son CSRF.
        publication = _poster(
            admin,
            f"/formation/admin/cours/{cours_id}/publier",
            {},
        )
        self.assertEqual(publication.status_code, 303)
        self.assertIn("cours_publie", publication.headers.get("location", ""))
        with Session(engine) as session:
            cours = session.get(FormationCours, cours_id)
            self.assertEqual(cours.statut, "publie")
            self.assertEqual(cours.verifie_par_id, admin.utilisateur_id)
            self.assertIsNotNone(cours.date_publication)

        # Une fois publié, le cours devient consultable et réservable par l'élève.
        detail_public = eleve.get(
            f"/formation/cours/{cours_id}",
            follow_redirects=False,
        )
        self.assertEqual(detail_public.status_code, 200)
        inscription = _poster(
            eleve,
            f"/formation/cours/{cours_id}/inscription",
            {},
        )
        self.assertEqual(inscription.status_code, 303)
        self.assertIn(
            "inscription_confirmee",
            inscription.headers.get("location", ""),
        )
        with Session(engine) as session:
            ligne = session.exec(
                select(FormationInscription).where(
                    FormationInscription.cours_id == cours_id,
                    FormationInscription.utilisateur_id == eleve.utilisateur_id,
                )
            ).one()
            self.assertEqual(ligne.statut, "active")


    def test_catalogue_seed_actualise_le_pending_sans_ecraser_le_valide(self):
        from app.formation_seed import semer_catalogue_initial
        from app.formation_catalogue import CATALOGUE_INITIAL

        admin = _creer_client_connecte(
            "Administrateur synchronisation catalogue",
            RoleUtilisateur.ADMIN,
        )
        par_code = {item["code"]: item for item in CATALOGUE_INITIAL}
        code_pending = "demarrage-mathematiques-fondamentaux-v1"
        code_protege = "demarrage-francais-expression-v1"

        # Prépare les lignes initiales dans la base SQLite jetable des tests.
        with Session(engine) as session:
            semer_catalogue_initial(session)
            cours_pending = session.exec(
                select(FormationCours).where(
                    FormationCours.code_catalogue == code_pending
                )
            ).one()
            cours_protege = session.exec(
                select(FormationCours).where(
                    FormationCours.code_catalogue == code_protege
                )
            ).one()

            cours_pending.statut = "en_attente"
            cours_pending.verifie_par_id = None
            cours_pending.description = "Ancienne version de test à remplacer"

            cours_protege.statut = "publie"
            cours_protege.verifie_par_id = admin.utilisateur_id
            cours_protege.description = "Version éditoriale validée à préserver"
            session.add(cours_pending)
            session.add(cours_protege)
            session.commit()
            id_pending = cours_pending.id
            id_protege = cours_protege.id

        with Session(engine) as session:
            nb_actualises = semer_catalogue_initial(session)
            self.assertGreaterEqual(nb_actualises, 1)

        with Session(engine) as session:
            pending = session.get(FormationCours, id_pending)
            protege = session.get(FormationCours, id_protege)
            self.assertEqual(
                pending.description,
                par_code[code_pending]["description"],
            )
            self.assertEqual(pending.statut, "en_attente")
            self.assertIsNone(pending.verifie_par_id)

            self.assertEqual(
                protege.description,
                "Version éditoriale validée à préserver",
            )
            self.assertEqual(protege.statut, "publie")
            self.assertEqual(protege.verifie_par_id, admin.utilisateur_id)

            modules = session.exec(
                select(FormationModule)
                .where(FormationModule.cours_id == id_pending)
                .order_by(FormationModule.ordre)
            ).all()
            self.assertEqual(len(modules), 4)
            for module in modules:
                lecons = session.exec(
                    select(FormationLecon)
                    .where(FormationLecon.module_id == module.id)
                    .order_by(FormationLecon.ordre)
                ).all()
                self.assertEqual(len(lecons), 3)

        # Un second passage identique ne doit plus écrire de changement.
        with Session(engine) as session:
            self.assertEqual(semer_catalogue_initial(session), 0)


if __name__ == "__main__":
    unittest.main()
