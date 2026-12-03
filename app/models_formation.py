"""Modèles isolés du centre de formation MITARIDALA.

Ces tables préfixées formation_ ne réutilisent pas les objets « cours » et
« seance » du module Classe virtuelle. Les comptes restent ceux de Mitaridala.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import CheckConstraint, Index, UniqueConstraint
from sqlmodel import Field, SQLModel


class FormationCours(SQLModel, table=True):
    __tablename__ = "formation_cours"
    __table_args__ = (
        CheckConstraint("categorie IN ('matiere', 'langue')", name="ck_formation_cours_categorie"),
        CheckConstraint("mode_accompagnement IN ('humain', 'ia', 'mixte')", name="ck_formation_cours_mode"),
        CheckConstraint("statut IN ('brouillon', 'en_attente', 'publie', 'archive')", name="ck_formation_cours_statut"),
        Index("ix_formation_cours_publication", "statut", "date_publication"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    categorie: str = Field(max_length=16, index=True)
    titre: str = Field(max_length=160)
    matiere: Optional[str] = Field(default=None, max_length=120, index=True)
    langue: Optional[str] = Field(default=None, max_length=80, index=True)
    niveau: str = Field(max_length=80, default="Tous niveaux")
    description: str = Field(max_length=3000)
    objectifs: str = Field(default="", max_length=2000)
    mode_accompagnement: str = Field(default="humain", max_length=12)
    statut: str = Field(default="en_attente", max_length=16, index=True)
    createur_id: int = Field(foreign_key="utilisateur.id", index=True)
    verifie_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_publication: Optional[datetime] = None
    # Identifiant stable des parcours d’amorçage éditoriaux, nullable pour les contenus créés par les formateurs.
    code_catalogue: Optional[str] = Field(default=None, max_length=80, unique=True, index=True)


class FormationModule(SQLModel, table=True):
    __tablename__ = "formation_module"
    __table_args__ = (
        UniqueConstraint("cours_id", "ordre", name="uq_formation_module_cours_ordre"),
        Index("ix_formation_module_cours_ordre", "cours_id", "ordre"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: int = Field(foreign_key="formation_cours.id", index=True)
    titre: str = Field(max_length=160)
    description: str = Field(default="", max_length=1200)
    ordre: int = Field(default=1)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class FormationLecon(SQLModel, table=True):
    __tablename__ = "formation_lecon"
    __table_args__ = (
        CheckConstraint("type_activite IN ('cours', 'exercice', 'conversation')", name="ck_formation_lecon_type"),
        UniqueConstraint("module_id", "ordre", name="uq_formation_lecon_module_ordre"),
        Index("ix_formation_lecon_module_ordre", "module_id", "ordre"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    module_id: int = Field(foreign_key="formation_module.id", index=True)
    titre: str = Field(max_length=160)
    contenu: str = Field(max_length=12000)
    type_activite: str = Field(default="cours", max_length=16)
    duree_minutes: int = Field(default=20)
    ordre: int = Field(default=1)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class FormationInscription(SQLModel, table=True):
    __tablename__ = "formation_inscription"
    __table_args__ = (
        UniqueConstraint("cours_id", "utilisateur_id", name="uq_formation_inscription_cours_user"),
        CheckConstraint("statut IN ('active', 'terminee', 'annulee')", name="ck_formation_inscription_statut"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: int = Field(foreign_key="formation_cours.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    statut: str = Field(default="active", max_length=12, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class FormationSeance(SQLModel, table=True):
    __tablename__ = "formation_seance"
    __table_args__ = (
        CheckConstraint("type_seance IN ('individuel', 'conversation', 'groupe')", name="ck_formation_seance_type"),
        CheckConstraint("statut IN ('ouverte', 'annulee', 'terminee')", name="ck_formation_seance_statut"),
        CheckConstraint("duree_minutes BETWEEN 15 AND 180", name="ck_formation_seance_duree"),
        CheckConstraint("capacite BETWEEN 1 AND 12", name="ck_formation_seance_capacite"),
        Index("ix_formation_seance_debut_statut", "debut_le", "statut"),
        Index("ix_formation_seance_tuteur_debut", "tuteur_id", "debut_le"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: Optional[int] = Field(default=None, foreign_key="formation_cours.id", index=True)
    tuteur_id: int = Field(foreign_key="utilisateur.id", index=True)
    titre: str = Field(max_length=160)
    description: str = Field(default="", max_length=1600)
    type_seance: str = Field(default="individuel", max_length=16)
    debut_le: datetime = Field(index=True)
    duree_minutes: int = Field(default=50)
    capacite: int = Field(default=1)
    nom_salle_livekit: str = Field(max_length=100, unique=True)
    statut: str = Field(default="ouverte", max_length=12, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class FormationParticipant(SQLModel, table=True):
    __tablename__ = "formation_participant"
    __table_args__ = (
        UniqueConstraint("seance_id", "utilisateur_id", name="uq_formation_participant_seance_user"),
        CheckConstraint("statut IN ('en_attente', 'confirme', 'refuse', 'annule')", name="ck_formation_participant_statut"),
        Index("ix_formation_participant_seance_statut", "seance_id", "statut"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="formation_seance.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    statut: str = Field(default="en_attente", max_length=12, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_traitement: Optional[datetime] = None


class FormationProgressionLecon(SQLModel, table=True):
    __tablename__ = "formation_progression_lecon"
    __table_args__ = (
        UniqueConstraint("lecon_id", "utilisateur_id", name="uq_formation_progression_lecon_user"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    lecon_id: int = Field(foreign_key="formation_lecon.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    terminee_le: datetime = Field(default_factory=datetime.utcnow)


class FormationSignalement(SQLModel, table=True):
    __tablename__ = "formation_signalement"
    __table_args__ = (
        CheckConstraint("cible_type IN ('cours', 'seance', 'utilisateur')", name="ck_formation_signalement_cible"),
        CheckConstraint("statut IN ('ouvert', 'examine', 'clos')", name="ck_formation_signalement_statut"),
        Index("ix_formation_signalement_statut_date", "statut", "date_creation"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    auteur_id: int = Field(foreign_key="utilisateur.id", index=True)
    cible_type: str = Field(max_length=16)
    cible_id: int
    motif: str = Field(max_length=120)
    details: str = Field(default="", max_length=1200)
    statut: str = Field(default="ouvert", max_length=12, index=True)
    traite_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_traitement: Optional[datetime] = None


class FormationProfilSecurite(SQLModel, table=True):
    """Déclaration minimale d'âge et vérification de majorité, sans date de naissance."""
    __tablename__ = "formation_profil_securite"
    __table_args__ = (
        CheckConstraint(
            "statut_age IN ('a_declarer', 'mineur', 'majorite_en_attente', 'majeur_verifie')",
            name="ck_formation_profil_securite_statut_age",
        ),
    )

    utilisateur_id: int = Field(foreign_key="utilisateur.id", primary_key=True)
    statut_age: str = Field(default="a_declarer", max_length=24, index=True)
    date_declaration: Optional[datetime] = None
    verifie_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_verification: Optional[datetime] = None
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)


class FormationConsentementResponsable(SQLModel, table=True):
    """Accord séparé d'un responsable lié et validé pour une séance donnée."""
    __tablename__ = "formation_consentement_responsable"
    __table_args__ = (
        UniqueConstraint(
            "seance_id", "eleve_id", "responsable_id",
            name="uq_formation_consentement_seance_eleve_responsable",
        ),
        CheckConstraint(
            "statut IN ('en_attente', 'accorde', 'refuse', 'retire')",
            name="ck_formation_consentement_responsable_statut",
        ),
        Index("ix_formation_consentement_seance_statut", "seance_id", "statut"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="formation_seance.id", index=True)
    eleve_id: int = Field(foreign_key="utilisateur.id", index=True)
    responsable_id: int = Field(foreign_key="utilisateur.id", index=True)
    lien_id: int = Field(foreign_key="lienresponsableeleve.id", index=True)
    statut: str = Field(default="en_attente", max_length=12, index=True)
    version_consentement: str = Field(max_length=40)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)


class FormationEvenementSecurite(SQLModel, table=True):
    """Journal d'audit des déclarations d'âge et décisions de consentement."""
    __tablename__ = "formation_evenement_securite"
    __table_args__ = (
        CheckConstraint(
            "action IN ('declaration_mineur', 'demande_majorite', 'validation_majorite', "
            "'consentement_accorde', 'consentement_refuse', 'consentement_retire')",
            name="ck_formation_evenement_securite_action",
        ),
        Index("ix_formation_evenement_securite_utilisateur_date", "utilisateur_id", "date_evenement"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    acteur_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    seance_id: Optional[int] = Field(default=None, foreign_key="formation_seance.id", index=True)
    action: str = Field(max_length=32)
    statut_age: Optional[str] = Field(default=None, max_length=24)
    date_evenement: datetime = Field(default_factory=datetime.utcnow)

