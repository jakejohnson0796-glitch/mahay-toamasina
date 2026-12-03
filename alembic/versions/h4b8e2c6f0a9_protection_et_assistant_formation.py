"""Protection du centre de formation, contexte IA et identifiants de catalogue."""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "h4b8e2c6f0a9"
down_revision: Union[str, Sequence[str], None] = "g9d4b1e7c2a5"
branch_labels = None
depends_on = None


def _activer_rls(tables: tuple[str, ...]) -> None:
    bind = op.get_bind()
    if bind.dialect.name != "postgresql":
        return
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


def upgrade() -> None:
    op.add_column(
        "formation_cours",
        sa.Column("code_catalogue", sa.String(length=80), nullable=True),
    )
    op.create_index(
        "ix_formation_cours_code_catalogue",
        "formation_cours",
        ["code_catalogue"],
        unique=True,
    )

    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        op.add_column(
            "sessiontuteur",
            sa.Column("formation_cours_id", sa.Integer(), nullable=True),
        )
        op.add_column(
            "sessiontuteur",
            sa.Column("formation_lecon_id", sa.Integer(), nullable=True),
        )
        op.create_foreign_key(
            "fk_sessiontuteur_formation_cours_id_formation_cours",
            "sessiontuteur",
            "formation_cours",
            ["formation_cours_id"],
            ["id"],
        )
        op.create_foreign_key(
            "fk_sessiontuteur_formation_lecon_id_formation_lecon",
            "sessiontuteur",
            "formation_lecon",
            ["formation_lecon_id"],
            ["id"],
        )
    else:
        with op.batch_alter_table("sessiontuteur") as batch:
            batch.add_column(sa.Column(
                "formation_cours_id", sa.Integer(),
                sa.ForeignKey("formation_cours.id"), nullable=True,
            ))
            batch.add_column(sa.Column(
                "formation_lecon_id", sa.Integer(),
                sa.ForeignKey("formation_lecon.id"), nullable=True,
            ))
    op.create_index(
        "ix_sessiontuteur_formation_cours_id",
        "sessiontuteur",
        ["formation_cours_id"],
    )
    op.create_index(
        "ix_sessiontuteur_formation_lecon_id",
        "sessiontuteur",
        ["formation_lecon_id"],
    )

    op.create_table(
        "formation_profil_securite",
        sa.Column("utilisateur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), primary_key=True),
        sa.Column("statut_age", sa.String(24), nullable=False, server_default="a_declarer"),
        sa.Column("date_declaration", sa.DateTime(), nullable=True),
        sa.Column("verifie_par_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=True),
        sa.Column("date_verification", sa.DateTime(), nullable=True),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.Column("date_modification", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.CheckConstraint(
            "statut_age IN ('a_declarer', 'mineur', 'majorite_en_attente', 'majeur_verifie')",
            name="ck_formation_profil_securite_statut_age",
        ),
    )
    op.create_index(
        "ix_formation_profil_securite_statut_age",
        "formation_profil_securite",
        ["statut_age"],
    )

    op.create_table(
        "formation_consentement_responsable",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("seance_id", sa.Integer(), sa.ForeignKey("formation_seance.id"), nullable=False),
        sa.Column("eleve_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("responsable_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("lien_id", sa.Integer(), sa.ForeignKey("lienresponsableeleve.id"), nullable=False),
        sa.Column("statut", sa.String(12), nullable=False, server_default="en_attente"),
        sa.Column("version_consentement", sa.String(40), nullable=False),
        sa.Column("date_creation", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.Column("date_modification", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.UniqueConstraint(
            "seance_id", "eleve_id", "responsable_id",
            name="uq_formation_consentement_seance_eleve_responsable",
        ),
        sa.CheckConstraint(
            "statut IN ('en_attente', 'accorde', 'refuse', 'retire')",
            name="ck_formation_consentement_responsable_statut",
        ),
    )
    op.create_index("ix_formation_consentement_responsable_seance_id", "formation_consentement_responsable", ["seance_id"])
    op.create_index("ix_formation_consentement_responsable_eleve_id", "formation_consentement_responsable", ["eleve_id"])
    op.create_index("ix_formation_consentement_responsable_responsable_id", "formation_consentement_responsable", ["responsable_id"])
    op.create_index("ix_formation_consentement_responsable_lien_id", "formation_consentement_responsable", ["lien_id"])
    op.create_index("ix_formation_consentement_responsable_statut", "formation_consentement_responsable", ["statut"])
    op.create_index("ix_formation_consentement_seance_statut", "formation_consentement_responsable", ["seance_id", "statut"])

    op.create_table(
        "formation_evenement_securite",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("utilisateur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=False),
        sa.Column("acteur_id", sa.Integer(), sa.ForeignKey("utilisateur.id"), nullable=True),
        sa.Column("seance_id", sa.Integer(), sa.ForeignKey("formation_seance.id"), nullable=True),
        sa.Column("action", sa.String(32), nullable=False),
        sa.Column("statut_age", sa.String(24), nullable=True),
        sa.Column("date_evenement", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.CheckConstraint(
            "action IN ('declaration_mineur', 'demande_majorite', 'validation_majorite', "
            "'consentement_accorde', 'consentement_refuse', 'consentement_retire')",
            name="ck_formation_evenement_securite_action",
        ),
    )
    op.create_index("ix_formation_evenement_securite_utilisateur_id", "formation_evenement_securite", ["utilisateur_id"])
    op.create_index("ix_formation_evenement_securite_acteur_id", "formation_evenement_securite", ["acteur_id"])
    op.create_index("ix_formation_evenement_securite_seance_id", "formation_evenement_securite", ["seance_id"])
    op.create_index("ix_formation_evenement_securite_utilisateur_date", "formation_evenement_securite", ["utilisateur_id", "date_evenement"])

    _activer_rls((
        "formation_profil_securite",
        "formation_consentement_responsable",
        "formation_evenement_securite",
    ))


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for table in (
            "formation_evenement_securite",
            "formation_consentement_responsable",
            "formation_profil_securite",
        ):
            bind.exec_driver_sql(f"ALTER TABLE public.{table} DISABLE ROW LEVEL SECURITY")

    for index, table in (
        ("ix_formation_evenement_securite_utilisateur_date", "formation_evenement_securite"),
        ("ix_formation_evenement_securite_seance_id", "formation_evenement_securite"),
        ("ix_formation_evenement_securite_acteur_id", "formation_evenement_securite"),
        ("ix_formation_evenement_securite_utilisateur_id", "formation_evenement_securite"),
        ("ix_formation_consentement_seance_statut", "formation_consentement_responsable"),
        ("ix_formation_consentement_responsable_statut", "formation_consentement_responsable"),
        ("ix_formation_consentement_responsable_lien_id", "formation_consentement_responsable"),
        ("ix_formation_consentement_responsable_responsable_id", "formation_consentement_responsable"),
        ("ix_formation_consentement_responsable_eleve_id", "formation_consentement_responsable"),
        ("ix_formation_consentement_responsable_seance_id", "formation_consentement_responsable"),
        ("ix_formation_profil_securite_statut_age", "formation_profil_securite"),
        ("ix_sessiontuteur_formation_lecon_id", "sessiontuteur"),
        ("ix_sessiontuteur_formation_cours_id", "sessiontuteur"),
        ("ix_formation_cours_code_catalogue", "formation_cours"),
    ):
        op.drop_index(index, table_name=table)

    op.drop_table("formation_evenement_securite")
    op.drop_table("formation_consentement_responsable")
    op.drop_table("formation_profil_securite")

    if bind.dialect.name == "postgresql":
        op.drop_constraint(
            "fk_sessiontuteur_formation_lecon_id_formation_lecon",
            "sessiontuteur", type_="foreignkey",
        )
        op.drop_constraint(
            "fk_sessiontuteur_formation_cours_id_formation_cours",
            "sessiontuteur", type_="foreignkey",
        )
        op.drop_column("sessiontuteur", "formation_lecon_id")
        op.drop_column("sessiontuteur", "formation_cours_id")
    else:
        with op.batch_alter_table("sessiontuteur") as batch:
            batch.drop_column("formation_lecon_id")
            batch.drop_column("formation_cours_id")
    op.drop_column("formation_cours", "code_catalogue")
