from datetime import datetime

from types import SimpleNamespace

from app.models import RoleUtilisateur
from app.models_formation import (
    FormationConsentementResponsable,
    FormationCours,
    FormationEvenementSecurite,
    FormationLecon,
    FormationModule,
    FormationParticipant,
    FormationProfilSecurite,
    FormationSeance,
)
from app.routers import formation_router


def test_centre_formation_uses_separate_tables_from_virtual_classrooms():
    assert FormationCours.__tablename__ == "formation_cours"
    assert FormationModule.__tablename__ == "formation_module"
    assert FormationLecon.__tablename__ == "formation_lecon"
    assert FormationSeance.__tablename__ == "formation_seance"
    assert FormationParticipant.__tablename__ == "formation_participant"
    assert FormationCours.__tablename__ != "cours"
    assert FormationSeance.__tablename__ != "seance"


def test_only_an_active_student_can_be_a_learner():
    eleve = SimpleNamespace(role=RoleUtilisateur.ETUDIANT, banni=False)
    professeur = SimpleNamespace(role=RoleUtilisateur.PROFESSEUR, banni=False)
    banni = SimpleNamespace(role=RoleUtilisateur.ETUDIANT, banni=True)

    assert formation_router._est_apprenant(eleve)
    assert not formation_router._est_apprenant(professeur)
    assert not formation_router._est_apprenant(banni)
    assert not formation_router._est_apprenant(None)


def test_course_management_is_limited_to_its_verified_owner_or_global_admin(monkeypatch):
    monkeypatch.setattr(formation_router, "_est_admin", lambda _user: False)
    monkeypatch.setattr(formation_router, "_est_formateur", lambda _user: True)
    cours = SimpleNamespace(createur_id=21)
    proprietaire = SimpleNamespace(id=21)
    autre_formateur = SimpleNamespace(id=22)

    assert formation_router._peut_gerer_cours(cours, proprietaire)
    assert not formation_router._peut_gerer_cours(cours, autre_formateur)
    assert not formation_router._peut_gerer_cours(cours, None)


def test_session_management_is_limited_to_its_verified_host_or_global_admin(monkeypatch):
    monkeypatch.setattr(formation_router, "_est_admin", lambda _user: False)
    monkeypatch.setattr(formation_router, "_est_formateur", lambda _user: True)
    seance = SimpleNamespace(tuteur_id=31)

    assert formation_router._peut_gerer_seance(seance, SimpleNamespace(id=31))
    assert not formation_router._peut_gerer_seance(seance, SimpleNamespace(id=32))


def test_local_madagascar_datetime_is_stored_as_utc_naive():
    utc = formation_router._date_locale_vers_utc("2026-12-03T10:30")

    assert utc == datetime(2026, 12, 3, 7, 30)
    assert utc.tzinfo is None


def test_public_tutor_name_hides_full_family_name():
    assert formation_router._nom_public("Rado Randriam") == "Rado R."
    assert formation_router._nom_public("Rado") == "Rado"


def test_contact_filter_blocks_external_contact_details():
    assert formation_router._CONTACT_INTERDIT.search("Écris-moi sur exemple@mail.com")
    assert formation_router._CONTACT_INTERDIT.search("Contact au 034 12 345 67")
    assert not formation_router._CONTACT_INTERDIT.search("Révision des fonctions et des dérivées")


def test_session_overlap_prevents_same_tutor_double_booking():
    existante = SimpleNamespace(
        debut_le=datetime(2026, 12, 3, 7, 0),
        duree_minutes=50,
    )

    assert formation_router._a_chevauchement(
        datetime(2026, 12, 3, 7, 30), 25, [existante]
    )
    assert not formation_router._a_chevauchement(
        datetime(2026, 12, 3, 7, 50), 25, [existante]
    )

def test_all_live_practice_reservations_require_host_approval():
    assert formation_router._statut_reservation_initial() == "en_attente"


def test_booking_and_approval_load_the_session_with_a_database_lock():
    class QueryProbe:
        statement = None

        def exec(self, statement):
            self.statement = statement
            return self

        def first(self):
            return SimpleNamespace(id=9)

    probe = QueryProbe()
    assert formation_router._charger_seance_verrouillee(probe, 9).id == 9
    assert probe.statement._for_update_arg is not None


def test_tutor_schedule_creation_locks_the_owner_row():
    class QueryProbe:
        statement = None

        def exec(self, statement):
            self.statement = statement
            return self

        def one(self):
            return SimpleNamespace(id=31)

    probe = QueryProbe()
    formation_router._verrouiller_formateur(probe, 31)
    assert probe.statement._for_update_arg is not None

def test_minor_accounts_can_only_request_group_practice():
    assert not formation_router._age_autorise_reservation("mineur", "individuel")
    assert formation_router._age_autorise_reservation("mineur", "conversation")
    assert formation_router._age_autorise_reservation("mineur", "groupe")
    assert not formation_router._age_autorise_reservation("a_declarer", "groupe")
    assert not formation_router._age_autorise_reservation("majorite_en_attente", "individuel")


def test_only_manually_verified_adults_can_create_or_host_live_sessions():
    assert formation_router._age_autorise_animation("majeur_verifie")
    assert not formation_router._age_autorise_animation("majorite_en_attente")
    assert not formation_router._age_autorise_animation("mineur")
    assert not formation_router._age_autorise_animation("a_declarer")


def test_child_safety_and_guardian_consent_have_separate_auditable_tables():
    assert FormationProfilSecurite.__tablename__ == "formation_profil_securite"
    assert FormationConsentementResponsable.__tablename__ == "formation_consentement_responsable"
    assert FormationEvenementSecurite.__tablename__ == "formation_evenement_securite"


def test_contextual_ai_source_fields_are_available_on_tutor_sessions():
    from app.models import SessionTuteur

    assert "formation_cours_id" in SessionTuteur.__table__.columns
    assert "formation_lecon_id" in SessionTuteur.__table__.columns

def test_starter_catalogue_contains_five_reviewable_general_learning_paths():
    from app.formation_seed import CATALOGUE_INITIAL

    codes = [item["code"] for item in CATALOGUE_INITIAL]
    assert len(CATALOGUE_INITIAL) == 5
    assert len(set(codes)) == len(codes)
    assert any(item["matiere"] == "Mathématiques" for item in CATALOGUE_INITIAL if "matiere" in item)
    assert any(item["langue"] == "Anglais" for item in CATALOGUE_INITIAL if "langue" in item)
    for item in CATALOGUE_INITIAL:
        assert item["modules"]
        assert all(module["lecons"] for module in item["modules"])




def test_catalogue_initial_contains_complete_reviewable_learning_paths():
    from app.formation_seed import CATALOGUE_INITIAL

    assert len(CATALOGUE_INITIAL) == 5
    codes = [item["code"] for item in CATALOGUE_INITIAL]
    assert len(set(codes)) == len(codes)

    for item in CATALOGUE_INITIAL:
        assert item["description"]
        assert item["objectifs"]
        assert len(item["modules"]) == 4
        for module in item["modules"]:
            assert module["titre"]
            assert module["description"]
            assert len(module["lecons"]) == 3
            assert any(lecon[2] == "exercice" for lecon in module["lecons"])
            for titre, contenu, type_activite, duree in module["lecons"]:
                assert titre
                assert contenu
                assert type_activite in {"cours", "exercice", "conversation"}
                assert 5 <= duree <= 180
                assert len(contenu) <= 12000
                if type_activite == "exercice":
                    assert "Correction" in contenu or "correction" in contenu.lower()


def test_catalogue_indique_les_limites_des_references_officielles():
    from app.formation_seed import CATALOGUE_INITIAL

    par_code = {item["code"]: item for item in CATALOGUE_INITIAL}
    assert "2015-2016" in par_code["demarrage-mathematiques-fondamentaux-v1"]["description"]
    assert "2015-2016" in par_code["demarrage-francais-expression-v1"]["description"]
    assert "2015-2016" in par_code["demarrage-anglais-conversation-v1"]["description"]
    assert "2015-2016" in par_code["demarrage-physique-mesures-v1"]["description"]
    assert "ne pas le présenter comme une matière" in par_code[
        "demarrage-informatique-usages-numeriques-v1"
    ]["description"].lower()
