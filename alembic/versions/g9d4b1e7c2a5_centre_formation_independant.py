"""Crée le domaine autonome du centre de formation.

Les salles LiveKit, cours, inscriptions et progressions de ce pôle ne touchent
pas aux tables historiques « cours » et « seance » de la classe virtuelle.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "g9d4b1e7c2a5"
down_revision: Union[str, Sequence[str], None] = "f3b8d2a6c941"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "formation_cours",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("categorie", sa.String(16), nullable=False),
        sa.Column("titre", sa.String(160), nullable=False),
        sa.Column("matiere", sa.String(120), nullable=True),
        sa.Column("langue", sa.String(80), nullable=True),
        sa.Column("niveau", sa.String(80), nullable=False, server_default="Tous niveaux"),
        sa.Column("description", sa.String(3000), nullable=False),
        sa.Column("objectifs", sa.String(2000), nullable=False, server_default=""),
        sa.Column("mode_accompagnement", sa.String(12), nullable=False, server_default="humain"),
        sa.Column("statut", sa.String(16), nullable=False, server_default="en_attente"),
        sa.Column("createur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("verifie_par_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=True),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.Column("date_publication", sa.DateTime(), nullable=True),
        sa.CheckConstraint("categorie IN ('matiere', 'langue')", name="ck_formation_cours_categorie"),
        sa.CheckConstraint("mode_accompagnement IN ('humain', 'ia', 'mixte')", name="ck_formation_cours_mode"),
        sa.CheckConstraint("statut IN ('brouillon', 'en_attente', 'publie', 'archive')", name="ck_formation_cours_statut"),
    )
    op.create_index("ix_formation_cours_categorie", "formation_cours", ["categorie"])
    op.create_index("ix_formation_cours_matiere", "formation_cours", ["matiere"])
    op.create_index("ix_formation_cours_langue", "formation_cours", ["langue"])
    op.create_index("ix_formation_cours_statut", "formation_cours", ["statut"])
    op.create_index("ix_formation_cours_createur_id", "formation_cours", ["createur_id"])
    op.create_index("ix_formation_cours_publication", "formation_cours", ["statut", "date_publication"])

    op.create_table(
        "formation_module",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("cours_id", sa.Integer(), sa.ForeignKey("formation_cours.id"), nullable=False),
        sa.Column("titre", sa.String(160), nullable=False),
        sa.Column("description", sa.String(1200), nullable=False, server_default=""),
        sa.Column("ordre", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.UniqueConstraint("cours_id", "ordre", name="uq_formation_module_cours_ordre"),
    )
    op.create_index("ix_formation_module_cours_id", "formation_module", ["cours_id"])
    op.create_index("ix_formation_module_cours_ordre", "formation_module", ["cours_id", "ordre"])

    op.create_table(
        "formation_lecon",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("module_id", sa.Integer(), sa.ForeignKey("formation_module.id"), nullable=False),
        sa.Column("titre", sa.String(160), nullable=False),
        sa.Column("contenu", sa.String(12000), nullable=False),
        sa.Column("type_activite", sa.String(16), nullable=False, server_default="cours"),
        sa.Column("duree_minutes", sa.Integer(), nullable=False, server_default="20"),
        sa.Column("ordre", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.CheckConstraint("type_activite IN ('cours', 'exercice', 'conversation')", name="ck_formation_lecon_type"),
        sa.UniqueConstraint("module_id", "ordre", name="uq_formation_lecon_module_ordre"),
    )
    op.create_index("ix_formation_lecon_module_id", "formation_lecon", ["module_id"])
    op.create_index("ix_formation_lecon_module_ordre", "formation_lecon", ["module_id", "ordre"])

    op.create_table(
        "formation_inscription",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("cours_id", sa.Integer(), sa.ForeignKey("formation_cours.id"), nullable=False),
        sa.Column("utilisateur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("statut", sa.String(12), nullable=False, server_default="active"),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.UniqueConstraint("cours_id", "utilisateur_id", name="uq_formation_inscription_cours_user"),
        sa.CheckConstraint("statut IN ('active', 'terminee', 'annulee')", name="ck_formation_inscription_statut"),
    )
    op.create_index("ix_formation_inscription_cours_id", "formation_inscription", ["cours_id"])
    op.create_index("ix_formation_inscription_utilisateur_id", "formation_inscription", ["utilisateur_id"])
    op.create_index("ix_formation_inscription_statut", "formation_inscription", ["statut"])

    op.create_table(
        "formation_seance",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("cours_id", sa.Integer(), sa.ForeignKey("formation_cours.id"), nullable=True),
        sa.Column("tuteur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("titre", sa.String(160), nullable=False),
        sa.Column("description", sa.String(1600), nullable=False, server_default=""),
        sa.Column("type_seance", sa.String(16), nullable=False, server_default="individuel"),
        sa.Column("debut_le", sa.DateTime(), nullable=False),
        sa.Column("duree_minutes", sa.Integer(), nullable=False, server_default="50"),
        sa.Column("capacite", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("nom_salle_livekit", sa.String(100), nullable=False, unique=True),
        sa.Column("statut", sa.String(12), nullable=False, server_default="ouverte"),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.CheckConstraint("type_seance IN ('individuel', 'conversation', 'groupe')", name="ck_formation_seance_type"),
        sa.CheckConstraint("statut IN ('ouverte', 'annulee', 'terminee')", name="ck_formation_seance_statut"),
        sa.CheckConstraint("duree_minutes BETWEEN 15 AND 180", name="ck_formation_seance_duree"),
        sa.CheckConstraint("capacite BETWEEN 1 AND 12", name="ck_formation_seance_capacite"),
    )
    op.create_index("ix_formation_seance_cours_id", "formation_seance", ["cours_id"])
    op.create_index("ix_formation_seance_tuteur_id", "formation_seance", ["tuteur_id"])
    op.create_index("ix_formation_seance_debut_le", "formation_seance", ["debut_le"])
    op.create_index("ix_formation_seance_statut", "formation_seance", ["statut"])
    op.create_index("ix_formation_seance_debut_statut", "formation_seance", ["debut_le", "statut"])
    op.create_index("ix_formation_seance_tuteur_debut", "formation_seance", ["tuteur_id", "debut_le"])

    op.create_table(
        "formation_participant",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("seance_id", sa.Integer(), sa.ForeignKey("formation_seance.id"), nullable=False),
        sa.Column("utilisateur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("statut", sa.String(12), nullable=False, server_default="en_attente"),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.Column("date_traitement", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("seance_id", "utilisateur_id", name="uq_formation_participant_seance_user"),
        sa.CheckConstraint("statut IN ('en_attente', 'confirme', 'refuse', 'annule')", name="ck_formation_participant_statut"),
    )
    op.create_index("ix_formation_participant_seance_id", "formation_participant", ["seance_id"])
    op.create_index("ix_formation_participant_utilisateur_id", "formation_participant", ["utilisateur_id"])
    op.create_index("ix_formation_participant_statut", "formation_participant", ["statut"])
    op.create_index("ix_formation_participant_seance_statut", "formation_participant", ["seance_id", "statut"])

    op.create_table(
        "formation_progression_lecon",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("lecon_id", sa.Integer(), sa.ForeignKey("formation_lecon.id"), nullable=False),
        sa.Column("utilisateur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("terminee_le", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.UniqueConstraint("lecon_id", "utilisateur_id", name="uq_formation_progression_lecon_user"),
    )
    op.create_index("ix_formation_progression_lecon_lecon_id", "formation_progression_lecon", ["lecon_id"])
    op.create_index("ix_formation_progression_lecon_utilisateur_id", "formation_progression_lecon", ["utilisateur_id"])

    op.create_table(
        "formation_signalement",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("auteur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("cible_type", sa.String(16), nullable=False),
        sa.Column("cible_id", sa.Integer(), nullable=False),
        sa.Column("motif", sa.String(120), nullable=False),
        sa.Column("details", sa.String(1200), nullable=False, server_default=""),
        sa.Column("statut", sa.String(12), nullable=False, server_default="ouvert"),
        sa.Column("traite_par_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=True),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.Column("date_traitement", sa.DateTime(), nullable=True),
        sa.CheckConstraint("cible_type IN ('cours', 'seance', 'utilisateur')", name="ck_formation_signalement_cible"),
        sa.CheckConstraint("statut IN ('ouvert', 'examine', 'clos')", name="ck_formation_signalement_statut"),
    )
    op.create_index("ix_formation_signalement_auteur_id", "formation_signalement", ["auteur_id"])
    op.create_index("ix_formation_signalement_statut", "formation_signalement", ["statut"])
    op.create_index("ix_formation_signalement_statut_date", "formation_signalement", ["statut", "date_creation"])

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        tables = (
            "formation_cours",
            "formation_module",
            "formation_lecon",
            "formation_inscription",
            "formation_seance",
            "formation_participant",
            "formation_progression_lecon",
            "formation_signalement",
        )
        roles = bind.execute(
            sa.text("SELECT rolname FROM pg_roles WHERE rolname IN ('anon', 'authenticated')")
        ).scalars().all()
        quote = bind.dialect.identifier_preparer.quote
        for table in tables:
            bind.exec_driver_sql(f"ALTER TABLE public.{table} ENABLE ROW LEVEL SECURITY")
            bind.exec_driver_sql(f"REVOKE ALL PRIVILEGES ON TABLE public.{table} FROM PUBLIC")
            for role in roles:
                if role in {"anon", "authenticated"}:
                    bind.exec_driver_sql(
                        f"REVOKE ALL PRIVILEGES ON TABLE public.{table} FROM " + quote(role)
                    )


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for table in (
            "formation_signalement",
            "formation_progression_lecon",
            "formation_participant",
            "formation_seance",
            "formation_inscription",
            "formation_lecon",
            "formation_module",
            "formation_cours",
        ):
            bind.exec_driver_sql(f"ALTER TABLE public.{table} DISABLE ROW LEVEL SECURITY")

    for index, table in (
        ("ix_formation_signalement_statut_date", "formation_signalement"),
        ("ix_formation_signalement_statut", "formation_signalement"),
        ("ix_formation_signalement_auteur_id", "formation_signalement"),
        ("ix_formation_progression_lecon_utilisateur_id", "formation_progression_lecon"),
        ("ix_formation_progression_lecon_lecon_id", "formation_progression_lecon"),
        ("ix_formation_participant_seance_statut", "formation_participant"),
        ("ix_formation_participant_statut", "formation_participant"),
        ("ix_formation_participant_utilisateur_id", "formation_participant"),
        ("ix_formation_participant_seance_id", "formation_participant"),
        ("ix_formation_seance_tuteur_debut", "formation_seance"),
        ("ix_formation_seance_debut_statut", "formation_seance"),
        ("ix_formation_seance_statut", "formation_seance"),
        ("ix_formation_seance_debut_le", "formation_seance"),
        ("ix_formation_seance_tuteur_id", "formation_seance"),
        ("ix_formation_seance_cours_id", "formation_seance"),
        ("ix_formation_inscription_statut", "formation_inscription"),
        ("ix_formation_inscription_utilisateur_id", "formation_inscription"),
        ("ix_formation_inscription_cours_id", "formation_inscription"),
        ("ix_formation_lecon_module_ordre", "formation_lecon"),
        ("ix_formation_lecon_module_id", "formation_lecon"),
        ("ix_formation_module_cours_ordre", "formation_module"),
        ("ix_formation_module_cours_id", "formation_module"),
        ("ix_formation_cours_publication", "formation_cours"),
        ("ix_formation_cours_createur_id", "formation_cours"),
        ("ix_formation_cours_statut", "formation_cours"),
        ("ix_formation_cours_langue", "formation_cours"),
        ("ix_formation_cours_matiere", "formation_cours"),
        ("ix_formation_cours_categorie", "formation_cours"),
    ):
        op.drop_index(index, table_name=table)
    for table in (
        "formation_signalement",
        "formation_progression_lecon",
        "formation_participant",
        "formation_seance",
        "formation_inscription",
        "formation_lecon",
        "formation_module",
        "formation_cours",
    ):
        op.drop_table(table)
