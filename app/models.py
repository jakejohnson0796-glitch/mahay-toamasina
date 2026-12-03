"""
Modeles de donnees de MITARIDALA.

SQLModel = SQLAlchemy + Pydantic en un seul objet : chaque classe ci-dessous
est a la fois une table SQLite ET un schema de validation. C'est ce qui
permet de rester 100% Python sans dupliquer les definitions.
"""
from datetime import date, datetime
from enum import Enum
from typing import Optional

from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import CheckConstraint, Index, text, UniqueConstraint, Column, ForeignKey, Integer


class RoleUtilisateur(str, Enum):
    ETUDIANT = "etudiant"
    SPONSOR = "sponsor"      # petit commerce, service et partenaire étudiant
    REPETITEUR = "repetiteur"  # professionnel du soutien scolaire, distinct du sponsor
    PROFESSEUR = "professeur"  # anime des cours dans le module Classe virtuelle
    RESPONSABLE = "responsable"  # consulte uniquement le portail famille vérifié
    ADMIN = "admin"


class TypeDocument(str, Enum):
    ANNALE = "annale"        # sujet d'examen/partiel des annees precedentes
    CORRIGE = "corrige"      # corrige d'une annale
    FICHE = "fiche"          # fiche de revision
    COURS = "cours"          # support de cours complet


class StatutDocument(str, Enum):
    EN_ATTENTE = "en_attente"   # vient d'etre depose, pas encore visible publiquement
    APPROUVE = "approuve"       # valide par un moderateur, visible dans le manifeste
    REJETE = "rejete"


class ReferentielScolaire(SQLModel, table=True):
    """Version sourcée et validable du catalogue scolaire national.

    Les versions anciennes restent en base afin que les profils, documents
    et résultats puissent conserver le référentiel utilisé au moment de
    leur création. Un statut partiel signale explicitement qu'un inventaire
    n'est pas encore exhaustif (notamment pour le technique/professionnel).
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(unique=True, max_length=40)
    libelle: str
    annee_scolaire: Optional[str] = Field(default=None, max_length=20)
    source_officielle: str
    statut: str = Field(default="partiel", index=True, max_length=20)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_validation: Optional[datetime] = None
    valide_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")


class NiveauScolaire(SQLModel, table=True):
    """Classe normalisée, indépendante des niveaux universitaires L1-D3."""
    id: Optional[int] = Field(default=None, primary_key=True)
    referentiel_id: int = Field(foreign_key="referentielscolaire.id", index=True)
    code: str = Field(index=True, max_length=20)
    libelle: str
    cycle: str = Field(index=True, max_length=20)  # college / lycee
    ordre: int
    est_actif: bool = Field(default=True, index=True)
    source_officielle: Optional[str] = None
    statut_validation: str = Field(default="verifie", index=True, max_length=20)

    __table_args__ = (
        UniqueConstraint("referentiel_id", "code", name="uq_niveauscolaire_referentiel_code"),
    )


class OptionScolaire(SQLModel, table=True):
    """Série, option ou filière scolaire attachée à un niveau précis."""
    id: Optional[int] = Field(default=None, primary_key=True)
    referentiel_id: int = Field(foreign_key="referentielscolaire.id", index=True)
    niveau_id: int = Field(foreign_key="niveauscolaire.id", index=True)
    # Les options transitoires du baccalauréat peuvent dépendre d'une série :
    # ex. Série L → Option A1/A2/L ; Série S → Option C/D/S.
    parent_option_id: Optional[int] = Field(
        default=None, foreign_key="optionscolaire.id", index=True
    )
    code: str = Field(max_length=30)
    libelle: str
    type_option: str = Field(default="serie", index=True, max_length=30)
    est_active: bool = Field(default=True, index=True)
    source_officielle: Optional[str] = None
    statut_validation: str = Field(default="a_verifier", index=True, max_length=20)

    __table_args__ = (
        UniqueConstraint("niveau_id", "code", name="uq_optionscolaire_niveau_code"),
    )


class MatiereScolaire(SQLModel, table=True):
    """Catalogue normalisé des matières ; les associations par niveau/série
    sont portées par ProgrammeMatiereScolaire et non encodées en dur."""
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(unique=True, max_length=40)
    libelle: str
    libelle_malagasy: Optional[str] = None
    source_officielle: Optional[str] = None
    statut_validation: str = Field(default="a_verifier", index=True, max_length=20)
    est_active: bool = Field(default=True, index=True)


class ProgrammeMatiereScolaire(SQLModel, table=True):
    """Association versionnée niveau / série-option / matière."""
    id: Optional[int] = Field(default=None, primary_key=True)
    referentiel_id: int = Field(foreign_key="referentielscolaire.id", index=True)
    niveau_id: int = Field(foreign_key="niveauscolaire.id", index=True)
    option_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    matiere_id: int = Field(foreign_key="matierescolaire.id", index=True)
    obligatoire: bool = Field(default=True)
    source_officielle: Optional[str] = None
    statut_validation: str = Field(default="a_verifier", index=True, max_length=20)

    __table_args__ = (
        UniqueConstraint(
            "referentiel_id", "niveau_id", "option_id", "matiere_id",
            name="uq_programmematiere_referentiel_niveau_option_matiere",
        ),
    )


class EtablissementScolaire(SQLModel, table=True):
    """Établissement du secondaire. Le catalogue peut être progressivement
    enrichi ; une entrée non vérifiée ne doit pas être présentée comme officielle."""
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str = Field(index=True)
    code: Optional[str] = Field(default=None, unique=True)
    type_etablissement: str = Field(default="college_lycee", index=True, max_length=30)
    secteur: str = Field(default="inconnu", index=True, max_length=20)  # public / prive / inconnu
    region: Optional[str] = Field(default=None, index=True)
    district: Optional[str] = Field(default=None, index=True)
    commune: Optional[str] = Field(default=None, index=True)
    source_officielle: Optional[str] = None
    est_verifie: bool = Field(default=False, index=True)
    est_actif: bool = Field(default=True, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_maj: datetime = Field(default_factory=datetime.utcnow)


class ParametresAcademiquesEtablissement(SQLModel, table=True):
    """Paramètres pédagogiques configurables par établissement et année.

    Ils ne remplacent pas le catalogue national : ils fixent le calendrier,
    le barème et les règles locales appliquées aux prochains bulletins.
    Les snapshots publiés restent immuables.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    etablissement_id: int = Field(foreign_key="etablissementscolaire.id", index=True)
    annee_scolaire: str = Field(max_length=9, index=True)
    calendrier: str = Field(default="trimestre", max_length=20)
    periodes_json: str = Field(
        default='[{"code":"T1","libelle":"Trimestre 1"},{"code":"T2","libelle":"Trimestre 2"},{"code":"T3","libelle":"Trimestre 3"}]'
    )
    note_maximale: float = Field(default=20.0, ge=1.0, le=1000.0)
    seuil_reussite: float = Field(default=10.0, ge=0.0, le=1000.0)
    est_actif: bool = Field(default=True, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "etablissement_id", "annee_scolaire",
            name="uq_parametresacademiques_etablissement_annee",
        ),
        CheckConstraint(
            "calendrier IN ('trimestre', 'semestre', 'personnalise')",
            name="ck_parametresacademiques_calendrier",
        ),
        CheckConstraint(
            "note_maximale >= 1 AND note_maximale <= 1000",
            name="ck_parametresacademiques_note_maximale",
        ),
        CheckConstraint(
            "seuil_reussite >= 0 AND seuil_reussite <= note_maximale",
            name="ck_parametresacademiques_seuil_reussite",
        ),
        Index(
            "ix_parametresacademiques_etablissement_actif",
            "etablissement_id", "est_actif",
        ),
    )


class CoefficientMatiereEtablissement(SQLModel, table=True):
    """Coefficient d'une matière pour un établissement, une année et une classe."""
    id: Optional[int] = Field(default=None, primary_key=True)
    parametres_id: int = Field(foreign_key="parametresacademiquesetablissement.id", index=True)
    niveau_id: int = Field(foreign_key="niveauscolaire.id", index=True)
    option_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    matiere_id: int = Field(foreign_key="matierescolaire.id", index=True)
    coefficient: float = Field(default=1.0, ge=0.01, le=100.0)
    obligatoire: bool = Field(default=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        CheckConstraint(
            "coefficient > 0 AND coefficient <= 100",
            name="ck_coefficientmatiere_valeur",
        ),
        Index(
            "uq_coefficientmatiere_avec_option",
            "parametres_id", "niveau_id", "option_id", "matiere_id",
            unique=True,
            sqlite_where=text("option_id IS NOT NULL"),
            postgresql_where=text("option_id IS NOT NULL"),
        ),
        Index(
            "uq_coefficientmatiere_sans_option",
            "parametres_id", "niveau_id", "matiere_id",
            unique=True,
            sqlite_where=text("option_id IS NULL"),
            postgresql_where=text("option_id IS NULL"),
        ),
    )


class ParametresAcademiquesEvenement(SQLModel, table=True):
    """Journal append-only des changements de paramètres pédagogiques."""

    id: Optional[int] = Field(default=None, primary_key=True)
    etablissement_id: int = Field(foreign_key="etablissementscolaire.id", index=True)
    annee_scolaire: str = Field(max_length=9, index=True)
    acteur_id: Optional[int] = Field(
        default=None,
        sa_column=Column(
            Integer,
            ForeignKey("utilisateur.id", ondelete="SET NULL"),
            nullable=True,
            index=True,
        ),
    )
    acteur_nom: str = Field(max_length=200)
    action: str = Field(max_length=24, index=True)
    entite_type: str = Field(max_length=32)
    entite_id: Optional[int] = Field(default=None)
    details_json: str = Field(default="{}")
    date_evenement: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        CheckConstraint(
            "action IN ('creation', 'modification', 'activation', 'desactivation', 'suppression')",
            name="ck_parametresacademiquesevenement_action",
        ),
        Index(
            "ix_parametresacademiquesevenement_etab_annee_date",
            "etablissement_id", "annee_scolaire", "date_evenement",
        ),
    )


class ParcoursTechniqueProfessionnel(SQLModel, table=True):
    """Intitulé national normalisé d'une filière ou d'un métier ETFP.

    Le triplet secteur/filière/métier conserve la terminologie du catalogue
    officiel METFP. La disponibilité dans un établissement est portée
    séparément par OffreEtablissementScolaire et doit être vérifiée pour
    l'année scolaire concernée.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(unique=True, max_length=120)
    secteur: Optional[str] = Field(default=None, index=True, max_length=120)
    filiere: Optional[str] = Field(default=None, index=True, max_length=180)
    metier: Optional[str] = Field(default=None, index=True, max_length=180)
    source_officielle: str = Field(max_length=500)
    statut_validation: str = Field(default="a_verifier", index=True, max_length=20)
    est_actif: bool = Field(default=True, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_maj: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        CheckConstraint(
            "length(trim(coalesce(filiere, ''))) > 0 OR "
            "length(trim(coalesce(metier, ''))) > 0",
            name="ck_parcours_etfp_filiere_ou_metier",
        ),
    )


class OffreEtablissementScolaire(SQLModel, table=True):
    """Offre réellement proposée par un établissement pour un parcours donné.

    Les noms de classes/séries/matières et les filières ETFP ne suffisent pas
    à prouver leur disponibilité locale. Chaque offre possède sa propre
    source, son statut de vérification et peut être archivée sans supprimer
    l'historique.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    etablissement_id: int = Field(foreign_key="etablissementscolaire.id", index=True)
    code_offre: str = Field(max_length=160)
    type_offre: str = Field(index=True, max_length=20)  # classe / serie / matiere / formation
    niveau_scolaire_id: Optional[int] = Field(default=None, foreign_key="niveauscolaire.id", index=True)
    option_scolaire_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    matiere_scolaire_id: Optional[int] = Field(default=None, foreign_key="matierescolaire.id", index=True)
    parcours_etfp_id: Optional[int] = Field(default=None, foreign_key="parcourstechniqueprofessionnel.id", index=True)
    annee_scolaire: Optional[str] = Field(default=None, max_length=20, index=True)
    source_officielle: str = Field(max_length=500)
    statut_validation: str = Field(default="a_verifier", index=True, max_length=20)
    est_active: bool = Field(default=True, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_maj: datetime = Field(default_factory=datetime.utcnow)
    valide_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    date_validation: Optional[datetime] = None

    __table_args__ = (
        CheckConstraint(
            "(type_offre = 'classe' AND niveau_scolaire_id IS NOT NULL "
            "AND option_scolaire_id IS NULL AND matiere_scolaire_id IS NULL "
            "AND parcours_etfp_id IS NULL) OR "
            "(type_offre = 'serie' AND niveau_scolaire_id IS NOT NULL "
            "AND option_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL "
            "AND parcours_etfp_id IS NULL) OR "
            "(type_offre = 'matiere' AND niveau_scolaire_id IS NOT NULL "
            "AND matiere_scolaire_id IS NOT NULL AND parcours_etfp_id IS NULL) OR "
            "(type_offre = 'formation' AND niveau_scolaire_id IS NULL "
            "AND option_scolaire_id IS NULL AND matiere_scolaire_id IS NULL "
            "AND parcours_etfp_id IS NOT NULL)",
            name="ck_offre_etablissement_cible_type",
        ),
        Index(
            "uq_offre_etablissement_code_active",
            "etablissement_id",
            "code_offre",
            "annee_scolaire",
            unique=True,
            postgresql_where=text("est_active = TRUE"),
            sqlite_where=text("est_active = 1"),
        ),
        Index(
            "ix_offre_etablissement_statut_type",
            "etablissement_id",
            "statut_validation",
            "type_offre",
            "est_active",
        ),
    )


class StatutAbonnement(str, Enum):
    EN_ATTENTE_PAIEMENT = "en_attente_paiement"
    ACTIF = "actif"
    EXPIRE = "expire"


class StatutAbonnementEtudiant(str, Enum):
    """Cycle de vie de l'abonnement Premium d'un etudiant. Distinct de
    StatutAbonnement (qui concerne le sponsoring des repetiteurs/commerces,
    un autre cote du marche avec une autre logique d'activation) : ici
    l'activation passe TOUJOURS par une validation manuelle d'un admin sur
    preuve de paiement, jamais automatique."""
    ESSAI = "essai"                 # essai gratuit de 60 jours, actif automatiquement a l'inscription
    EN_ATTENTE = "en_attente"       # demande soumise (avec ou sans preuve), en attente de validation admin
    ACTIF = "actif"                 # valide par un admin, Premium accessible
    EXPIRE = "expire"               # essai ou abonnement paye arrive a echeance sans renouvellement
    REFUSE = "refuse"               # demande rejetee par un admin (ex: preuve de paiement invalide)


class Universite(SQLModel, table=True):
    """Niveau le plus haut du referentiel academique national (§2-3 du
    brief refonte academique). Le référentiel peut contenir plusieurs universités publiques de Madagascar.
    Les migrations historiques conservent leurs données d'origine sans
    renumérotation ni perte."""
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str = Field(index=True, unique=True)
    ville: Optional[str] = None
    code: Optional[str] = Field(default=None, unique=True)
    est_active: bool = Field(default=True)

    facultes: list["Faculte"] = Relationship(back_populates="universite")


class Domaine(SQLModel, table=True):
    """Regroupement NATIONAL de Mention (ex: 'Economie / Gestion'
    regroupe les mentions Gestion, Economie, Sociologie...).

    Deliberement une entite nationale independante, PAS un enfant
    strict de Faculte/Composante — decision prise lors de l'analyse du
    referentiel MESUPRES (mahay_universites_mentions_filieres_recensement.xlsx) :
    le meme domaine academique porte un intitule different selon
    l'universite (ex: la mention nationale 'Gestion' releve du domaine
    texte 'Economie / Gestion / Sociologie' a Antananarivo, 'Gestion'
    tout court a Mahajanga/Toliara, 'Economie / Gestion' a
    Fianarantsoa). Un Domaine enfant strict de Composante aurait
    fragmente ces mentions en plusieurs domaines differents, contraire
    au principe des cercles nationaux (§2-3 et §33 du brief : Domaine
    fait partie de l'"identite academique" nationale, separee de
    l'"origine universitaire" Universite/Ville/Composante).

    Optionnel sur Mention (nullable) pour la meme raison que
    Mention.l'est deja sur Filiere : ne jamais deviner une
    classification ambigue (§44), laisser vide plutot qu'incertain."""
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str = Field(index=True, unique=True)
    est_active: bool = Field(default=True)

    mentions: list["Mention"] = Relationship(back_populates="domaine")


class Mention(SQLModel, table=True):
    """Regroupement de filieres (ex: 'Sciences de Gestion' regroupe
    Finance et Comptabilite, GRH...). Optionnel sur Filiere (nullable) :
    les filieres existantes ne sont PAS auto-affectees a une mention
    par la migration (cela demanderait de deviner un classement —
    laisse a une revision manuelle via l'admin, voir §44 du brief :
    'la normalisation doit etre faite avec prudence')."""
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str = Field(index=True, unique=True)
    # Nullable : voir la docstring de Domaine ci-dessus (rattachement
    # national optionnel, jamais devine si ambigu — l'import depuis le
    # fichier Excel le laisse vide des qu'une meme mention apparait
    # sous plusieurs libelles de domaine differents selon l'universite).
    domaine_id: Optional[int] = Field(default=None, foreign_key="domaine.id")
    est_active: bool = Field(default=True)

    domaine: Optional[Domaine] = Relationship(back_populates="mentions")
    filieres: list["Filiere"] = Relationship(back_populates="mention")


class Faculte(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    # "unique=True" retire ici (deplace vers une contrainte composite
    # (universite_id, nom) — voir __table_args__ ci-dessous et la
    # migration f2b8e6a1c9d3) : un meme intitule de faculte ("Faculte
    # des Sciences") existe legitimement dans plusieurs universites.
    nom: str = Field(index=True)
    # Nullable au niveau du modele Python pour ne jamais bloquer un code
    # qui construirait un Faculte sans le renseigner explicitement, mais
    # la migration la remplit pour toutes les lignes existantes puis
    # pose une contrainte NOT NULL en base (voir la migration :
    # aucune Faculte ne doit rester sans universite).
    universite_id: Optional[int] = Field(default=None, foreign_key="universite.id")

    universite: Optional[Universite] = Relationship(back_populates="facultes")
    filieres: list["Filiere"] = Relationship(back_populates="faculte")

    __table_args__ = (
        UniqueConstraint("universite_id", "nom", name="uq_faculte_universite_nom"),
    )


class Filiere(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str
    faculte_id: int = Field(foreign_key="faculte.id")
    # Nullable expres : voir la docstring de Mention ci-dessus.
    mention_id: Optional[int] = Field(default=None, foreign_key="mention.id")
    # Ajoute suite a l'analyse du referentiel Toamasina niveau-par-niveau
    # (rapport du 10/09/2026, cf. la note laissee dans a3c7f1e9b2d4 sur
    # ce point precis) : une ligne Filiere represente maintenant un
    # triplet (mention, niveau, nom de parcours), pas juste un nom sur
    # toute la scolarite. "Entreprises agro-industrielles et Commerce
    # International" (L3) et "Commerce International" (M1) sous la
    # mention Gestion sont donc deux lignes distinctes.
    #
    # NULL = ligne heritee non-datee (toutes les Filiere creees avant
    # ce champ) : reste valide, juste moins precise qu'une nouvelle
    # ligne -- jamais invalidee ni migree de force (voir la migration
    # qui a introduit ce champ). Pas de colonne Debut/Fin specialisation
    # separee : l'etendue d'un parcours (ex: "Droit prive" existe de L3
    # a M2") se lit directement dans l'ensemble des lignes qui partagent
    # le meme (mention_id, nom normalise), jamais stockee en double.
    niveau: Optional[str] = None

    faculte: Optional[Faculte] = Relationship(back_populates="filieres")
    mention: Optional[Mention] = Relationship(back_populates="filieres")


class ProgrammeUniversitaire(SQLModel, table=True):
    """Source de verite de l'offre d'une filiere dans une universite.

    Filiere decrit le parcours national ; ProgrammeUniversitaire dit ou
    ce parcours est reellement propose. Une offre active est unique pour
    le couple universite/filiere ; les anciennes offres peuvent rester
    en base avec est_active=False pour conserver l'historique.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    universite_id: int = Field(foreign_key="universite.id")
    filiere_id: int = Field(foreign_key="filiere.id")
    annee_academique: Optional[str] = None
    est_active: bool = Field(default=True)

    __table_args__ = (
        Index(
            "ix_programme_universite_filiere_actif",
            "universite_id",
            "filiere_id",
            "est_active",
        ),
        Index(
            "uq_programme_actif_universite_filiere",
            "universite_id",
            "filiere_id",
            unique=True,
            postgresql_where=text("est_active = TRUE"),
            sqlite_where=text("est_active = 1"),
        ),
    )



class EtablissementPartenaire(SQLModel, table=True):
    """Organisation partenaire autorisée à préinscrire ses étudiants en masse."""

    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str = Field(index=True, max_length=200)
    code: str = Field(unique=True, max_length=32)
    type_etablissement: str = Field(default="universite", index=True, max_length=30)
    region: Optional[str] = Field(default=None, max_length=100)
    commune: Optional[str] = Field(default=None, max_length=120)
    est_actif: bool = Field(default=True, index=True)
    cree_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class Utilisateur(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str
    # Le telephone sert d'identifiant de connexion : c'est ce que tout le
    # monde utilise deja pour mobile money, plus fiable qu'un email ici.
    telephone: Optional[str] = Field(default=None, index=True, unique=True)
    # Un étudiant préinscrit par son établissement peut se connecter avec
    # un identifiant institutionnel unique, sans disposer d'un téléphone.
    # Les comptes classiques continuent d'utiliser le téléphone comme avant.
    identifiant_connexion: Optional[str] = Field(default=None, index=True, unique=True, max_length=160)
    institution_id: Optional[int] = Field(default=None, foreign_key="etablissementpartenaire.id", index=True)
    matricule_institutionnel: Optional[str] = Field(default=None, index=True, max_length=80)
    # Facultatif -- l'identifiant de connexion reste le telephone, cet
    # email ne sert QUE de canal de secours pour "mot de passe oublie"
    # (voir /mot-de-passe-oublie dans auth_router.py, /securite pour le
    # renseigner). Sans email sur le compte, seule la reinitialisation
    # par un admin (/admin/utilisateurs) reste possible. Pas de contrainte
    # unique : deux comptes ne devraient normalement pas partager un
    # email, mais ce n'est pas ce champ qui identifie un compte (c'est
    # telephone), donc pas besoin d'en faire une regle stricte au niveau
    # base de donnees.
    email: Optional[str] = None
    mot_de_passe_hash: str

    # Secret distinct du mot de passe de connexion, demande avant chaque
    # action d'administration sensible. Il est toujours stocke uniquement
    # sous forme de hash bcrypt.
    mot_de_passe_confirmation_admin_hash: Optional[str] = None
    confirmation_admin_configuree_le: Optional[datetime] = None

    # True juste apres une reinitialisation par un admin (voir
    # /admin/utilisateurs/{id}/reinitialiser-mot-de-passe) ou par SMS
    # (voir /mot-de-passe-oublie) : affiche un rappel sur /securite tant
    # que l'utilisateur n'a pas defini lui-meme un nouveau mot de passe
    # (voir POST /securite/mot-de-passe dans auth_router.py, qui remet
    # ce champ a False). Jamais True par defaut a l'inscription.
    doit_changer_mot_de_passe: bool = Field(default=False)
    role: RoleUtilisateur = Field(default=RoleUtilisateur.ETUDIANT)
    # Profil pédagogique choisi à l'inscription : distinct des permissions
    # effectives (role). Une demande professeur ne confère aucun privilège.
    profil_souhaite: str = Field(default="eleve", index=True, max_length=20)
    cycle_education: Optional[str] = Field(default=None, index=True, max_length=20)
    niveau_scolaire_id: Optional[int] = Field(default=None, foreign_key="niveauscolaire.id", index=True)
    option_scolaire_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    etablissement_scolaire_id: Optional[int] = Field(default=None, foreign_key="etablissementscolaire.id", index=True)
    # Choix déclaré du programme BEPC 2027 pour les élèves de 3e : pe / ps_a / ps_b.
    # Null pour les anciens profils et les comptes qui n’ont pas encore choisi.
    bepc_2027_parcours: Optional[str] = Field(default=None, max_length=8, index=True)
    statut_verification_enseignant: str = Field(default="non_concerne", index=True, max_length=20)
    demande_enseignant_le: Optional[datetime] = None
    verification_enseignant_le: Optional[datetime] = None
    verification_enseignant_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    motif_refus_enseignant: Optional[str] = None
    # Vérification indépendante des répétiteurs : une demande n'accorde jamais
    # le rôle professionnel tant qu'un administrateur ne l'a pas approuvée.
    statut_verification_repetiteur: str = Field(default="non_concerne", index=True, max_length=20)
    demande_repetiteur_le: Optional[datetime] = None
    verification_repetiteur_le: Optional[datetime] = None
    verification_repetiteur_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    motif_refus_repetiteur: Optional[str] = None
    # Les comptes sponsor et responsable suivent le même contrôle préalable :
    # leur inscription ne leur accorde jamais ces rôles avant approbation admin.
    statut_verification_sponsor: str = Field(default="non_concerne", index=True, max_length=20)
    demande_sponsor_le: Optional[datetime] = None
    verification_sponsor_le: Optional[datetime] = None
    verification_sponsor_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    motif_refus_sponsor: Optional[str] = None
    statut_verification_responsable: str = Field(default="non_concerne", index=True, max_length=20)
    demande_responsable_le: Optional[datetime] = None
    verification_responsable_le: Optional[datetime] = None
    verification_responsable_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    motif_refus_responsable: Optional[str] = None
    matieres_repetiteur: Optional[str] = Field(default=None, max_length=500)
    niveaux_repetiteur: Optional[str] = Field(default=None, max_length=500)
    tarif_horaire_repetiteur_ariary: Optional[int] = None
    filiere_id: Optional[int] = Field(default=None, foreign_key="filiere.id")
    # Composante choisie explicitement dans le profil. Indispensable pour
    # les etudiants en tronc commun, car aucune Filiere ne permet sinon de
    # retrouver une composante unique. Pour les anciens comptes specialises,
    # le backend peut encore la deduire de filiere_id jusqu'a actualisation.
    faculte_id: Optional[int] = Field(default=None, foreign_key="faculte.id", index=True)
    # Ajoute avec Filiere.niveau (voir sa docstring) : jusqu'ici "la
    # filiere EST la mention" (§6 du brief) -- mais un etudiant en
    # tronc commun (avant specialisation, ex: tout L1) n'a justement
    # AUCUNE filiere, et se retrouvait donc sans mention du tout. Ce
    # champ se renseigne des le tronc commun, independamment de
    # filiere_id (qui, lui, reste NULL tant qu'aucun parcours nomme
    # n'est choisi -- voir profil_academique_incomplet() dans
    # referentiel_academique.py). Si filiere_id est renseigne, il doit
    # pointer vers une Filiere de CE mention_id (verifie a l'ecriture,
    # pas de contrainte SQL -- meme logique que le reste du profil
    # academique dans ce fichier).
    mention_id: Optional[int] = Field(default=None, foreign_key="mention.id")
    # Ajoutes pour le referentiel academique national (§15 du brief) :
    # nullable, les comptes existants n'en ont pas et continuent de
    # fonctionner normalement (aucune fonctionnalite actuelle n'exige
    # ces deux champs). universite_id derive normalement de filiere_id
    # via ProgrammeUniversitaire, mais on le stocke explicitement : un
    # etudiant choisit d'abord SON universite, ce qui restreint ensuite
    # la liste de filieres proposees a l'inscription.
    universite_id: Optional[int] = Field(default=None, foreign_key="universite.id")
    niveau: Optional[str] = None  # voir app/referentiel.py (NIVEAUX)
    # Horodatage de la derniere modification du niveau (§14 de la mise
    # a jour) : permet au backend de faire respecter le delai minimum
    # de 14 jours entre deux changements. None = jamais modifie (donc
    # aucune restriction au premier changement).
    niveau_modifie_le: Optional[datetime] = None
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    # Preuve explicite de l'acceptation de la version des conditions affichée
    # lors de l'inscription. Null pour les comptes créés avant cette exigence.
    conditions_acceptees_le: Optional[datetime] = None
    version_conditions_acceptees: Optional[str] = Field(default=None, max_length=32)
    banni: bool = Field(default=False)

    # --- Double authentification (TOTP, gratuite — aucun SMS/service
    # tiers, calculee localement par une app comme Google Authenticator).
    # Voir app/routers/auth_router.py. totp_secret reste vide tant que la
    # 2FA n'est pas activee ; totp_active=True seulement apres que
    # l'utilisateur a confirme un code valide (evite un verrouillage si
    # le QR code a ete mal scanne)."""
    totp_secret: Optional[str] = None
    totp_active: bool = Field(default=False)
    # Méthode MFA optionnelle : code à usage unique envoyé par email.
    # Elle n'est active qu'après confirmation de possession de l'adresse email.
    email_otp_active: bool = Field(default=False)
    # Jeton de génération changé à chaque changement de facteur MFA.
    # None préserve l'empreinte des sessions historiques avant cette migration.
    mfa_session_generation: Optional[str] = None

    # --- Photo de profil (upload reel OU repli sur l'avatar genere
    # automatiquement -- voir app/storage.py, sauvegarder_avatar(), et
    # couleur_avatar() dans app/templating.py pour le calcul de la
    # couleur/initiale quand ce champ est vide). None => aucune photo
    # uploadee (le cas de tous les comptes existants juste apres cette
    # migration) : l'avatar initiale+couleur est utilise a la place
    # PARTOUT ou un utilisateur est affiche (voir
    # components/avatar.html), jamais de valeur par defaut factice ici.
    #
    # Meme convention que Document.chemin_fichier ci-dessus : reference
    # OPAQUE (chemin local relatif, OU cle d'objet dans le bucket
    # Supabase), jamais interpretee en dehors de app/storage.py --
    # l'affichage passe toujours par la route
    # /profil/photo/{utilisateur_id} (voir auth_router.py), jamais par
    # ce champ directement dans un template.
    photo_chemin: Optional[str] = None

    # --- "A propos" (bio courte affichee dans le panneau "Profil de
    # l'utilisateur" du chat de cercle, voir /cercles/{id}/membres/{id}/profil
    # dans cercles_router.py). Facultatif, texte libre court (limite
    # appliquee cote formulaire ET serveur, voir POST /profil/bio dans
    # auth_router.py) -- None => aucune section "A propos" affichee,
    # jamais de texte par defaut invente ici.
    bio: Optional[str] = None

    # Activite du compte : sert a afficher le nombre de jours ecoules depuis
    # la derniere utilisation et a declencher un rappel apres au moins
    # 3 jours sans utilisation lors de la prochaine authentification.
    derniere_activite_le: Optional[datetime] = Field(default=None, index=True)
    onboarding_commence_le: Optional[datetime] = Field(default=None, index=True)
    onboarding_termine_le: Optional[datetime] = Field(default=None, index=True)

    __table_args__ = (
        UniqueConstraint("institution_id", "matricule_institutionnel", name="uq_utilisateur_institution_matricule"),
    )


class LienResponsableEleve(SQLModel, table=True):
    """Rattachement familial vérifié manuellement avant tout accès aux données.

    Le responsable doit être un compte déclaré comme tel. Le lien n'est
    jamais créé par simple connaissance du numéro de téléphone de l'élève :
    un administrateur valide l'autorité légale hors plateforme puis audite
    l'activation. Une révocation coupe immédiatement l'accès au portail.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    responsable_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    eleve_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    type_lien: str = Field(default="parent", max_length=24)
    statut: str = Field(default="actif", index=True, max_length=16)
    verifie_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_verification: datetime = Field(default_factory=datetime.utcnow)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    revoque_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_revocation: Optional[datetime] = None

    __table_args__ = (
        UniqueConstraint("responsable_id", "eleve_id", name="uq_lienresponsableeleve_pair"),
        CheckConstraint("responsable_id <> eleve_id", name="ck_lienresponsableeleve_distinct"),
        CheckConstraint(
            "type_lien IN ('parent', 'tuteur_legal', 'responsable_autorise')",
            name="ck_lienresponsableeleve_type",
        ),
        CheckConstraint("statut IN ('actif', 'revoque')", name="ck_lienresponsableeleve_statut"),
        Index("ix_lienresponsableeleve_responsable_statut", "responsable_id", "statut"),
        Index("ix_lienresponsableeleve_eleve_statut", "eleve_id", "statut"),
    )


class EvenementLienResponsableEleve(SQLModel, table=True):
    """Journal append-only des validations et révocations du lien famille."""
    id: Optional[int] = Field(default=None, primary_key=True)
    lien_id: int = Field(foreign_key="lienresponsableeleve.id", index=True)
    acteur_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    action: str = Field(max_length=16, index=True)
    type_lien: str = Field(max_length=24)
    date_evenement: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        CheckConstraint(
            "action IN ('validation', 'reactivation', 'revocation')",
            name="ck_evenementlienresponsable_action",
        ),
    )


class CodeSecours2FA(SQLModel, table=True):
    """Codes de secours a usage unique, generes a l'activation de la 2FA,
    pour se reconnecter si l'utilisateur perd l'acces a son application
    d'authentification (telephone perdu/casse/reinstalle). Chaque code
    est hache (jamais stocke en clair, meme si techniquement a usage
    unique) et marque utilise des qu'il sert, plutot que supprime — garde
    une trace de quand chaque code a ete consomme."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    code_hash: str
    utilise: bool = Field(default=False)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_utilisation: Optional[datetime] = None


class CodeEmail2FA(SQLModel, table=True):
    """Codes email MFA à usage unique, stockés hachés et à expiration courte.

    purpose vaut "activation" pendant la vérification de l'adresse ou
    "connexion" pendant le défi MFA. Le code en clair n'est jamais placé
    dans la session signée du navigateur ni enregistré en base.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    purpose: str = Field(max_length=20, index=True)
    code_hash: str
    expire_le: datetime
    utilise: bool = Field(default=False)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_utilisation: Optional[datetime] = None


class CodeReinitialisationMotDePasse(SQLModel, table=True):
    """Code a 6 chiffres envoye par SMS pour la fonctionnalite "mot de
    passe oublie" (voir /mot-de-passe-oublie dans auth_router.py et
    app/sms.py). Meme principe que CodeSecours2FA ci-dessus (hache,
    jamais stocke en clair, marque utilise plutot que supprime) avec une
    difference : une expiration courte (expire_le, 15 minutes -- un code
    de reinitialisation n'a pas vocation a rester valable des jours,
    contrairement a un code de secours 2FA)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    code_hash: str
    expire_le: datetime
    utilise: bool = Field(default=False)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    # Référence nationale, par exemple : MG-DEG-2024-0147
    reference: str = Field(index=True, unique=True)
    titre: str
    matiere: str
    type_document: TypeDocument
    annee: int
    # Sous-parcours explicitement choisi pour les annales BEPC de la session 2027.
    # None pour les autres documents/années ou les anciennes lignes sans classement.
    bepc_session_2027_parcours: Optional[str] = Field(default=None, max_length=8, index=True)
    # Nullable pour autoriser les ressources scolaires : une ressource doit
    # désormais être classée par le référentiel universitaire OU scolaire.
    filiere_id: Optional[int] = Field(default=None, foreign_key="filiere.id", index=True)
    portee_academique: str = Field(default="universitaire", index=True, max_length=20)
    niveau_scolaire_id: Optional[int] = Field(default=None, foreign_key="niveauscolaire.id", index=True)
    option_scolaire_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    etablissement_scolaire_id: Optional[int] = Field(default=None, foreign_key="etablissementscolaire.id", index=True)
    matiere_scolaire_id: Optional[int] = Field(default=None, foreign_key="matierescolaire.id", index=True)
    uploader_id: int = Field(foreign_key="utilisateur.id")
    chemin_fichier: str
    statut: StatutDocument = Field(default=StatutDocument.EN_ATTENTE, index=True)
    nb_telechargements: int = Field(default=0)
    date_upload: datetime = Field(default_factory=datetime.utcnow)
    # Portee cercle, optionnelle : un document reste toujours visible dans
    # la bibliotheque generale (/documents, filtree par filiere/matiere/
    # type), et apparait EN PLUS dans l'onglet Documents du cercle si
    # uploade depuis un cercle precis. None = uploade directement depuis
    # la bibliotheque, sans passer par un cercle (comportement d'origine,
    # inchange pour toutes les lignes existantes).
    cercle_id: Optional[int] = Field(default=None, foreign_key="cercleetude.id", index=True)
    # Fiche de compréhension pédagogique générée après le dépôt.
    resume_ia: str = Field(default="")
    fiche_pedagogique_json: str = Field(default="{}")
    resume_statut_ia: str = Field(default="a_generer", index=True)
    resume_genere_le: Optional[datetime] = None
    # Version malagasy distincte pour suivre la langue choisie dans l’interface.
    resume_ia_mg: str = Field(default="")
    fiche_pedagogique_mg_json: str = Field(default="{}")
    resume_statut_ia_mg: str = Field(default="a_generer", index=True)
    # Version anglaise distincte, jamais remplacée par la version française.
    resume_ia_en: str = Field(default="")
    fiche_pedagogique_en_json: str = Field(default="{}")
    resume_statut_ia_en: str = Field(default="a_generer", index=True)
    # Validation explicite de l’extraction pédagogique avant usage par le Quiz/Tuteur.
    fiche_validation_statut: str = Field(default="a_verifier", index=True)
    fiche_validee_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    fiche_validee_le: Optional[datetime] = None
    # Version publique du cours harmonisé, publiée uniquement après validation admin.
    contenu_harmonise: str = Field(default="", max_length=100000)
    version_harmonisee: int = Field(default=0)
    date_mise_a_jour_harmonisee: Optional[datetime] = None

    __table_args__ = (
        CheckConstraint(
            "(portee_academique = 'universitaire' AND filiere_id IS NOT NULL "
            "AND niveau_scolaire_id IS NULL) OR "
            "(portee_academique = 'scolaire' AND filiere_id IS NULL "
            "AND niveau_scolaire_id IS NOT NULL)",
            name="ck_document_portee_academique_cible",
        ),
    )


class ProgressionNotion(SQLModel, table=True):
    """Etat d'apprentissage d'une notion pour un etudiant.

    Les compteurs sont mis a jour a chaque question d'un quiz termine.
    Ils permettent de distinguer une faiblesse persistante d'une notion
    deja consolidee, sans recalculer tout l'historique a chaque affichage.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    matiere: str = Field(index=True)
    notion: str = Field(index=True)
    niveau: Optional[str] = None
    nb_questions: int = Field(default=0)
    nb_reussites: int = Field(default=0)
    nb_erreurs: int = Field(default=0)
    # Score dynamique de maîtrise (0-100), mis à jour après chaque question.
    score_maitrise: int = Field(default=0)
    # Nombre de bonnes réponses consécutives sur cette notion.
    serie_reussites: int = Field(default=0)
    # Nombre de séances de révision ayant touché cette notion.
    nb_revisions: int = Field(default=0)
    derniere_erreur_le: Optional[datetime] = None
    derniere_reussite_le: Optional[datetime] = None
    # Prochaine date prévue par la révision espacée.
    prochaine_revision_le: Optional[datetime] = None
    # Niveau de difficulté le plus élevé réellement réussi sur cette notion.
    niveau_max_reussi: Optional[str] = None
    # Confiance persistante du moteur dans l'estimation de maîtrise (0-100).
    confiance_maitrise: int = Field(default=0)
    # True uniquement lorsqu'une notion a rempli les critères de preuve.
    maitrise_confirmee: bool = Field(default=False, index=True)
    # Dernier instant où les critères de maîtrise ont été effectivement réunis.
    derniere_preuve_le: Optional[datetime] = None
    # Date à laquelle une nouvelle preuve devrait être recherchée.
    prochaine_preuve_le: Optional[datetime] = None
    # Preuves objectives de diversité : empreintes des questions distinctes et identifiants des séances.
    # JSON compact pour rester compatible SQLite/PostgreSQL et préserver l'historique existant.
    preuves_apprentissage_json: str = Field(default="{}")
    date_maj: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "utilisateur_id",
            "matiere",
            "notion",
            name="uq_progression_notion_utilisateur_matiere_notion",
        ),
        Index(
            "ix_progression_notion_utilisateur_score",
            "utilisateur_id",
            "nb_erreurs",
            "nb_reussites",
        ),
    )



class ErreurIAEnsemble(SQLModel, table=True):
    """Memoire persistante des signaux d'erreur detectes par l'ensemble IA.

    On ne conserve pas le texte brut des critiques : seule une empreinte,
    une categorie et des compteurs sont stockes. Cette memoire sert a
    renforcer les prochaines generations sans journaliser le contenu
    potentiellement sensible d'un etudiant ou d'un cours.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    type_interaction: str = Field(index=True)  # "quiz" ou "tuteur"
    matiere: str = Field(default="", index=True)
    niveau: str = Field(default="", index=True)
    modele: str = Field(index=True)
    categorie: str = Field(index=True)
    signature: str = Field(index=True)
    occurrences: int = Field(default=1)
    premiere_detection_le: datetime = Field(default_factory=datetime.utcnow)
    derniere_detection_le: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "type_interaction",
            "matiere",
            "niveau",
            "modele",
            "categorie",
            "signature",
            name="uq_erreur_ia_ensemble_signature",
        ),
        Index(
            "ix_erreur_ia_ensemble_recurrence",
            "type_interaction",
            "matiere",
            "niveau",
            "occurrences",
        ),
    )


class PerformanceModeleIA(SQLModel, table=True):
    """Metriques agregees des critiques IA pour piloter le routage adaptatif.

    Les compteurs servent a mesurer le comportement reel de chaque modele ;
    ils ne remplacent jamais une validation humaine pour les signalements.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    type_interaction: str = Field(index=True)
    matiere: str = Field(default="", index=True)
    niveau: str = Field(default="", index=True)
    modele: str = Field(index=True)
    strategie: str = Field(default="standard", index=True)
    appels: int = Field(default=0)
    confiants: int = Field(default=0)
    problemes: int = Field(default=0)
    arbitrages: int = Field(default=0)
    derniere_duree_secondes: Optional[float] = None
    duree_moyenne_secondes: float = Field(default=0.0)
    premiere_utilisation_le: datetime = Field(default_factory=datetime.utcnow)
    derniere_utilisation_le: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "type_interaction",
            "matiere",
            "niveau",
            "modele",
            "strategie",
            name="uq_performance_modele_ia",
        ),
        Index(
            "ix_performance_modele_ia_lookup",
            "type_interaction",
            "matiere",
            "niveau",
        ),
    )


class TentativeQuiz(SQLModel, table=True):
    """Un quiz genere pour un etudiant : le meme enregistrement sert
    d'abord de 'quiz en cours' (questions generees, pas encore repondu),
    puis devient un resultat d'historique une fois soumis. Les questions
    et les reponses sont stockees en JSON (texte) plutot qu'en tables
    normalisees : structure qui ne varie jamais independamment de la
    tentative, pas besoin de la requeter en dehors de cette tentative."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    langue: str = Field(default="fr", max_length=5, index=True)
    # Source documentaire facultative : conserve le lien quiz → cours → Tuteur IA.
    document_id: Optional[int] = Field(default=None, foreign_key="document.id", index=True)
    matiere: str
    niveau: str
    cycle_education: Optional[str] = Field(default=None, max_length=20)
    niveau_scolaire_id: Optional[int] = Field(default=None, foreign_key="niveauscolaire.id", index=True)
    option_scolaire_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    difficulte: str
    nb_questions: int
    questions_json: str  # [{question, choix[], index_bonne_reponse, explication}, ...]
    reponses_json: Optional[str] = None  # [index_choisi_ou_null, ...], rempli a la soumission
    score: Optional[int] = None  # nombre de bonnes reponses, rempli a la soumission
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_soumission: Optional[datetime] = None
    # --- Mode examen : matiere/niveau/difficulte tires au sort par le
    # serveur (pas choisis par l'etudiant) et chronometre affiche cote
    # client, qui soumet automatiquement le quiz a l'expiration. ---
    mode_examen: bool = Field(default=False)
    duree_secondes: Optional[int] = None


class JeuCerebralSession(SQLModel, table=True):
    """Une session de défis cognitifs, séparée des résultats scolaires des quiz.

    La banque de questions et les réponses restent JSON pour pouvoir conserver
    les questions exactes, leur difficulté IA et le chemin adaptatif réellement suivi.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    theme_id: str = Field(max_length=40)
    langue: str = Field(default="fr", max_length=5)
    source_generation: str = Field(default="ia", max_length=16)
    difficulte_initiale: str = Field(default="Moyen", max_length=16)
    nb_questions: int = Field(default=5)
    questions_json: str
    reponses_json: str = Field(default="{}")
    score: Optional[int] = None  # pourcentage, uniquement pour une session terminée
    bonnes_reponses: Optional[int] = None
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)
    date_fin: Optional[datetime] = None
    recommandation_json: str = Field(default="{}")

    __table_args__ = (
        Index("ix_jeu_cerebral_user_date", "utilisateur_id", "date_creation"),
    )



class TournoiChampion(SQLModel, table=True):
    """Salon persistant d'un tournoi Questions pour un champion."""
    __tablename__ = "tournoichampion"

    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(max_length=8, index=True, unique=True)
    createur_id: int = Field(foreign_key="utilisateur.id", index=True)
    difficulte: str = Field(default="moyen", max_length=12)
    statut: str = Field(default="attente", index=True, max_length=16)
    questions_json: str
    index_question: int = Field(default=0)
    nb_questions: int = Field(default=10)
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)
    date_demarrage: Optional[datetime] = None
    date_fin: Optional[datetime] = None

    __table_args__ = (
        Index("ix_tournoichampion_statut_date", "statut", "date_creation"),
    )


class ParticipantTournoiChampion(SQLModel, table=True):
    """Un joueur humain inscrit à un tournoi."""
    __tablename__ = "participanttournoichampion"

    id: Optional[int] = Field(default=None, primary_key=True)
    tournoi_id: int = Field(foreign_key="tournoichampion.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    score: int = Field(default=0)
    bonnes_reponses: int = Field(default=0)
    serie: int = Field(default=0)
    date_adhesion: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "tournoi_id",
            "utilisateur_id",
            name="uq_participant_tournoi_utilisateur",
        ),
        Index("ix_participant_tournoi_adhesion", "tournoi_id", "date_adhesion"),
    )


class ReponseTournoiChampion(SQLModel, table=True):
    """Réponse immuable d'un joueur à une manche, unique même sur double clic."""
    __tablename__ = "reponsetournoichampion"

    id: Optional[int] = Field(default=None, primary_key=True)
    tournoi_id: int = Field(foreign_key="tournoichampion.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    question_index: int = Field(index=True)
    choix: int
    correcte: bool = Field(default=False)
    points: int = Field(default=0)
    date_reponse: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "tournoi_id",
            "utilisateur_id",
            "question_index",
            name="uq_reponse_tournoi_joueur_manche",
        ),
        Index("ix_reponse_tournoi_manche", "tournoi_id", "question_index"),
    )


class MissionApprentissage(SQLModel, table=True):
    """État persistant de la mission adaptative courante d'un étudiant."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    progression_id: int = Field(foreign_key="progressionnotion.id", index=True)
    etape: str = Field(default="comprendre", index=True)
    statut: str = Field(default="active", index=True)
    nb_tentatives: int = Field(default=0)
    dernier_score: Optional[int] = None
    derniere_tentative_id: Optional[int] = Field(default=None, foreign_key="tentativequiz.id", index=True)
    derniere_session_tuteur_id: Optional[int] = Field(default=None, foreign_key="sessiontuteur.id", index=True)
    dernier_feedback: Optional[str] = None
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_maj: datetime = Field(default_factory=datetime.utcnow)
    date_fin: Optional[datetime] = None

    __table_args__ = (
        UniqueConstraint("utilisateur_id", name="uq_missionapprentissage_utilisateur"),
    )


class SignalementQuestionQuiz(SQLModel, table=True):
    """Signalement par un etudiant d'une question/reponse generee par
    l'IA qui lui semble fausse ou incoherente. Traite manuellement par
    un admin (pas de correction automatique — l'IA peut se tromper a
    nouveau en 'corrigeant', mieux vaut un humain qui tranche)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    tentative_id: int = Field(foreign_key="tentativequiz.id")
    index_question: int  # position (0-based) dans questions_json de la tentative
    signale_par_id: int = Field(foreign_key="utilisateur.id")
    motif: Optional[str] = None
    date_signalement: datetime = Field(default_factory=datetime.utcnow)
    traite: bool = Field(default=False)


class ConsultationDocument(SQLModel, table=True):
    """Trace qu'un etudiant a consulte/telecharge un document, pour
    alimenter le 'derniers documents consultes' du tableau de bord.
    Un enregistrement par consultation (pas de deduplication en base) :
    c'est au moment de la lecture qu'on ne garde que la plus recente par
    document. Uniquement enregistre pour les telechargements connectes
    (le telechargement reste possible sans compte, comme avant)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    document_id: int = Field(foreign_key="document.id")
    date_consultation: datetime = Field(default_factory=datetime.utcnow)


class Abonnement(SQLModel, table=True):
    """Demande de partenariat sponsor/repetiteur — c'est ce cote du marche
    qui paie, pas l'etudiant (voir la note sur le modele economique dans
    le README).

    Pas de prix fixe affiche publiquement : chaque sponsor est different
    (repetiteur individuel, petit commerce, service...), donc le prix est
    negocie directement avec lui APRES ce premier contact, pas impose a
    l'avance sur le site. prix_ariary reste donc vide tant que ce prix
    n'a pas ete convenu ; c'est un admin qui le renseigne manuellement
    (avec le moyen de paiement retenu) au moment de faire passer la
    demande en ACTIF, une fois l'accord trouve hors-ligne."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    message: Optional[str] = None  # contexte donne par le sponsor a l'envoi de sa demande (activite, besoin...)
    prix_ariary: Optional[int] = None  # rempli par l'admin une fois le prix negocie hors-ligne
    fournisseur_paiement: Optional[str] = None  # "mvola" / "orange_money" / "airtel_money" — decide avec le prix
    reference_paiement: Optional[str] = None
    statut: StatutAbonnement = Field(default=StatutAbonnement.EN_ATTENTE_PAIEMENT)
    date_debut: Optional[datetime] = None
    date_fin: Optional[datetime] = None


class StatutCercle(str, Enum):
    ACTIF = "actif"
    ARCHIVE = "archive"


class RoleMembreCercle(str, Enum):
    CREATEUR = "createur"
    MEMBRE = "membre"


class CercleEtude(SQLModel, table=True):
    """Un salon de discussion national : les etudiants de TOUTES les
    universites partageant la meme (mention, filiere, niveau) se
    retrouvent dans le meme cercle (mise a jour du brief : "L'universite
    n'est pas une frontiere", §2 et §17). Un cercle peut aussi rester un
    simple groupe libre transversal (mention_id/filiere_id/niveau tous
    None), comme avant cette evolution."""
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str
    description: Optional[str] = None
    filiere_id: Optional[int] = Field(default=None, foreign_key="filiere.id", index=True)
    # Denormalise a dessein (deductible via filiere.mention_id) : le
    # brief definit explicitement l'identite d'un cercle comme le
    # triplet (mention_id, filiere_id, niveau) — §27 : "Ne pas utiliser
    # university_id pour determiner l'identite du cercle", la mention
    # fait partie de cette identite au meme titre que la filiere.
    # Nullable : les cercles groupe-libre ou dont la filiere n'a pas
    # encore de mention assignee (voir Filiere.mention_id, laisse NULL
    # tant que non verifie manuellement) restent valides sans mention.
    mention_id: Optional[int] = Field(default=None, foreign_key="mention.id")
    niveau: Optional[str] = None
    # Un cercle peut relever du référentiel universitaire, scolaire ou être
    # explicitement transversal ; les colonnes historiques restent intactes.
    portee_academique: str = Field(default="universitaire", index=True, max_length=20)
    niveau_scolaire_id: Optional[int] = Field(default=None, foreign_key="niveauscolaire.id", index=True)
    option_scolaire_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    etablissement_scolaire_id: Optional[int] = Field(default=None, foreign_key="etablissementscolaire.id", index=True)
    matiere_scolaire_id: Optional[int] = Field(default=None, foreign_key="matierescolaire.id", index=True)
    # True uniquement pour les cercles scolaires provisionnés par le
    # synchroniseur du référentiel. Permet de réconcilier les cibles
    # automatiquement sans archiver un cercle créé et géré par les usagers.
    synchronise_referentiel: bool = Field(default=False, index=True)
    statut: StatutCercle = Field(default=StatutCercle.ACTIF)
    createur_id: int = Field(foreign_key="utilisateur.id", index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)

    # Reflete exactement l'index cree par la migration e1a4c9d2b7f5
    # (ix_cercle_national_unique_actif) : declare ici aussi pour que
    # SQLModel.metadata.create_all() (utilise par les tests et par tout
    # outil d'introspection future) reste coherent avec le vrai schema
    # de production, plutot que de ne connaitre l'index que via la
    # migration.
    __table_args__ = (
        CheckConstraint(
            "(portee_academique = 'scolaire' AND mention_id IS NULL AND filiere_id IS NULL "
            "AND niveau IS NULL AND niveau_scolaire_id IS NOT NULL) OR "
            "(portee_academique = 'universitaire' AND niveau_scolaire_id IS NULL "
            "AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL "
            "AND matiere_scolaire_id IS NULL) OR "
            "(portee_academique = 'transversal' AND mention_id IS NULL AND filiere_id IS NULL "
            "AND niveau IS NULL AND niveau_scolaire_id IS NULL AND option_scolaire_id IS NULL "
            "AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL)",
            name="ck_cercle_portee_cible_separee",
        ),
        Index(
            "ix_cercle_national_unique_actif",
            "mention_id", "filiere_id", "niveau",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND mention_id IS NOT NULL AND filiere_id IS NOT NULL AND niveau IS NOT NULL"),
            postgresql_where=text("statut = 'ACTIF' AND mention_id IS NOT NULL AND filiere_id IS NOT NULL AND niveau IS NOT NULL"),
        ),
        Index(
            "ix_cercle_tronc_unique_actif",
            "mention_id", "niveau",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND mention_id IS NOT NULL AND filiere_id IS NULL AND niveau IS NOT NULL"),
            postgresql_where=text("statut = 'ACTIF' AND mention_id IS NOT NULL AND filiere_id IS NULL AND niveau IS NOT NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_000",
            "niveau_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_001",
            "niveau_scolaire_id",
            "option_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_010",
            "niveau_scolaire_id",
            "etablissement_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_011",
            "niveau_scolaire_id",
            "option_scolaire_id",
            "etablissement_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_100",
            "niveau_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_101",
            "niveau_scolaire_id",
            "option_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_110",
            "niveau_scolaire_id",
            "etablissement_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
        Index(
            "ix_cercle_scolaire_unique_111",
            "niveau_scolaire_id",
            "option_scolaire_id",
            "etablissement_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'ACTIF' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
    )


class MembreCercle(SQLModel, table=True):
    """Appartenance d'un utilisateur a un cercle d'etude — seuls les
    membres voient et envoient des messages dans le salon."""
    id: Optional[int] = Field(default=None, primary_key=True)
    cercle_id: int = Field(foreign_key="cercleetude.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    # Le createur du cercle a toujours role=CREATEUR (voir §23 du brief) ;
    # backfille par la migration a partir de CercleEtude.createur_id
    # pour toutes les lignes existantes, donc jamais NULL en pratique
    # malgre le defaut MEMBRE ici (defaut de securite si jamais une
    # ligne etait creee sans passer par le flux normal).
    role: RoleMembreCercle = Field(default=RoleMembreCercle.MEMBRE)
    date_adhesion: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "cercle_id", "utilisateur_id",
            name="uq_membrecercle_cercle_utilisateur",
        ),
    )


class ThemeDuJour(SQLModel, table=True):
    """Correspond exactement au schema cree par la migration
    6ce046f6408e ('theme du jour unique avec cercle dedie') : cette
    table existait deja en base sans modele ORM associe dans le code
    (le reste de la fonctionnalite n'avait jamais ete commite). Un
    theme par date_jour (unique), avec un lien optionnel vers un cercle
    dedie a la discussion de ce theme ce jour-la."""
    id: Optional[int] = Field(default=None, primary_key=True)
    date_jour: date = Field(index=True, unique=True)
    theme: str
    amorce: str
    cercle_id: Optional[int] = Field(default=None, foreign_key="cercleetude.id", index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class DemandeAccompagnement(SQLModel, table=True):
    """Demande privée de soutien scolaire entre un élève et un répétiteur vérifié.

    Aucun téléphone, email, adresse ou lien de contact n'est stocké ici.
    Les coordonnées des deux comptes restent invisibles dans les vues.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    etudiant_id: int = Field(foreign_key="utilisateur.id", index=True)
    repetiteur_id: int = Field(foreign_key="utilisateur.id", index=True)
    matiere: str = Field(max_length=120)
    niveau: str = Field(max_length=120)
    message: str = Field(max_length=800)
    statut: str = Field(default="en_attente", index=True, max_length=20)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_traitement: Optional[datetime] = None

    __table_args__ = (
        CheckConstraint("etudiant_id <> repetiteur_id", name="ck_demandeaccompagnement_distinct"),
        CheckConstraint(
            "statut IN ('en_attente', 'acceptee', 'refusee')",
            name="ck_demandeaccompagnement_statut",
        ),
        Index("ix_demandeaccompagnement_repetiteur_statut", "repetiteur_id", "statut"),
        Index("ix_demandeaccompagnement_etudiant_statut", "etudiant_id", "statut"),
    )


class StatutDemandeAdhesion(str, Enum):
    EN_ATTENTE = "en_attente"
    ACCEPTEE = "acceptee"
    REJETEE = "rejetee"


class DemandeAdhesionCercle(SQLModel, table=True):
    """Demande d'un utilisateur pour rejoindre un cercle. Doit etre
    examinee (accepter/refuser) par le createur du cercle ou un admin
    avant que l'utilisateur devienne reellement membre (voir
    app/routers/cercles_router.py). Une seule demande EN_ATTENTE par
    (cercle_id, utilisateur_id) — voir la migration pour la contrainte
    d'unicite partielle cote base, doublee d'une verification
    applicative pour rester compatible SQLite."""
    id: Optional[int] = Field(default=None, primary_key=True)
    cercle_id: int = Field(foreign_key="cercleetude.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    # Nullable en base (les demandes existantes n'en ont pas), mais le
    # prochain formulaire de demande d'adhesion devra l'exiger cote
    # route pour les nouvelles demandes (§21 du brief : "Pourquoi
    # souhaitez-vous rejoindre ce cercle ?" obligatoire) — pas encore
    # branche a ce stade (modeles/migration seulement).
    raison: Optional[str] = None
    statut: StatutDemandeAdhesion = Field(default=StatutDemandeAdhesion.EN_ATTENTE)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_traitement: Optional[datetime] = None
    traite_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)


class StatutDemandeCreationCercle(str, Enum):
    EN_ATTENTE = "en_attente"
    APPROUVEE = "approuvee"
    REJETEE = "rejetee"


class DemandeCreationCercle(SQLModel, table=True):
    """Demande de creation d'un cercle NATIONAL (§20-24 de la mise a
    jour) : la creation n'est plus directe, elle passe par une
    validation admin. Non encore branchee a ce stade (schema seulement)
    — la creation directe actuelle (cercles_router.creer_cercle)
    continue de fonctionner sans changement tant que ce nouveau flux
    n'est pas active."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    mention_id: Optional[int] = Field(default=None, foreign_key="mention.id")
    filiere_id: Optional[int] = Field(default=None, foreign_key="filiere.id", index=True)
    niveau: Optional[str] = None
    # Portée scolaire séparée du workflow universitaire existant.
    portee_academique: str = Field(default="universitaire", index=True, max_length=20)
    niveau_scolaire_id: Optional[int] = Field(default=None, foreign_key="niveauscolaire.id", index=True)
    option_scolaire_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    etablissement_scolaire_id: Optional[int] = Field(default=None, foreign_key="etablissementscolaire.id", index=True)
    matiere_scolaire_id: Optional[int] = Field(default=None, foreign_key="matierescolaire.id", index=True)
    nom: str
    description: Optional[str] = None
    raison: str
    statut: StatutDemandeCreationCercle = Field(default=StatutDemandeCreationCercle.EN_ATTENTE, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_traitement: Optional[datetime] = None
    traite_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    # Rempli seulement quand la demande est approuvee (le cercle est
    # alors reellement cree) — permet de retrouver le cercle issu de
    # cette demande depuis l'historique admin.
    cercle_cree_id: Optional[int] = Field(default=None, foreign_key="cercleetude.id", index=True)

    __table_args__ = (
        CheckConstraint(
            "(portee_academique = 'scolaire' AND mention_id IS NULL AND filiere_id IS NULL "
            "AND niveau IS NULL AND niveau_scolaire_id IS NOT NULL) OR "
            "(portee_academique = 'universitaire' AND niveau_scolaire_id IS NULL "
            "AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL "
            "AND matiere_scolaire_id IS NULL) OR "
            "(portee_academique = 'transversal' AND mention_id IS NULL AND filiere_id IS NULL "
            "AND niveau IS NULL AND niveau_scolaire_id IS NULL AND option_scolaire_id IS NULL "
            "AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL)",
            name="ck_demandecreationcercle_portee_cible_separee",
        ),
        Index(
            "ix_demande_creation_unique_nationale_attente",
            "mention_id", "filiere_id", "niveau",
            unique=True,
            sqlite_where=text(
                "statut = 'EN_ATTENTE' AND mention_id IS NOT NULL "
                "AND filiere_id IS NOT NULL AND niveau IS NOT NULL"
            ),
            postgresql_where=text(
                "statut = 'EN_ATTENTE' AND mention_id IS NOT NULL "
                "AND filiere_id IS NOT NULL AND niveau IS NOT NULL"
            ),
        ),
        Index(
            "ix_demande_creation_unique_tronc_attente",
            "mention_id", "niveau",
            unique=True,
            sqlite_where=text(
                "statut = 'EN_ATTENTE' AND mention_id IS NOT NULL "
                "AND filiere_id IS NULL AND niveau IS NOT NULL"
            ),
            postgresql_where=text(
                "statut = 'EN_ATTENTE' AND mention_id IS NOT NULL "
                "AND filiere_id IS NULL AND niveau IS NOT NULL"
            ),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_000",
            "niveau_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_001",
            "niveau_scolaire_id",
            "option_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_010",
            "niveau_scolaire_id",
            "etablissement_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_011",
            "niveau_scolaire_id",
            "option_scolaire_id",
            "etablissement_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NULL"),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_100",
            "niveau_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_101",
            "niveau_scolaire_id",
            "option_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_110",
            "niveau_scolaire_id",
            "etablissement_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
        Index(
            "ix_demande_creation_scolaire_unique_111",
            "niveau_scolaire_id",
            "option_scolaire_id",
            "etablissement_scolaire_id",
            "matiere_scolaire_id",
            unique=True,
            sqlite_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
            postgresql_where=text("statut = 'EN_ATTENTE' AND portee_academique = 'scolaire' AND niveau_scolaire_id IS NOT NULL AND option_scolaire_id IS NOT NULL AND etablissement_scolaire_id IS NOT NULL AND matiere_scolaire_id IS NOT NULL"),
        ),
    )


class StatutDemandeChangementFiliere(str, Enum):
    EN_ATTENTE = "en_attente"
    APPROUVEE = "approuvee"
    REJETEE = "rejetee"


class DemandeChangementFiliere(SQLModel, table=True):
    """Change de mention et/ou de parcours (§17 du brief) : un etudiant
    ne peut pas modifier mention_id/filiere_id directement depuis son
    profil (§16) — passe par une demande soumise a validation admin.
    nouvelle_filiere_id est nullable depuis l'ajout de Filiere.niveau
    et Utilisateur.mention_id (rapport du 10/09/2026) : une demande peut
    ne concerner que la mention (retour/passage au tronc commun, ou
    changement de mention avant d'avoir choisi un parcours precis),
    sans parcours cible."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    ancienne_filiere_id: Optional[int] = Field(default=None, foreign_key="filiere.id")
    nouvelle_filiere_id: Optional[int] = Field(default=None, foreign_key="filiere.id")
    # Ajoute avec Utilisateur.mention_id : la mention cible de la
    # demande. Nullable pour les demandes anciennes (approuvees avant
    # ce champ) -- jamais retro-remplie, juste absente pour elles.
    nouvelle_mention_id: Optional[int] = Field(default=None, foreign_key="mention.id")
    # Composante cible du changement academique. Obligatoire pour une
    # demande vers le tronc commun ; pour les anciennes demandes, None
    # reste compatible et le backend derive la composante d'un parcours
    # cible quand c'est possible.
    nouvelle_faculte_id: Optional[int] = Field(default=None, foreign_key="faculte.id")
    motif: str
    statut: StatutDemandeChangementFiliere = Field(default=StatutDemandeChangementFiliere.EN_ATTENTE)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_traitement: Optional[datetime] = None
    traite_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")


class MessageCercle(SQLModel, table=True):
    """Un message envoye dans un cercle d'etude (historique persistant,
    relu a chaque ouverture du salon en plus du flux temps reel)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    cercle_id: int = Field(foreign_key="cercleetude.id")
    auteur_id: int = Field(foreign_key="utilisateur.id", index=True)
    contenu: str
    date_envoi: datetime = Field(default_factory=datetime.utcnow)
    # Partage de fichier (PDF) : optionnel, un message peut etre texte
    # seul, fichier seul, ou les deux.
    piece_jointe_chemin: Optional[str] = None
    piece_jointe_nom: Optional[str] = None
    # Suppression douce (moderation) : le message reste en base pour
    # l'historique/audit, mais n'est plus affiche ni diffuse en clair.
    supprime: bool = Field(default=False)

    # --- Messagerie enrichie (reponses/thread, edition, epinglage) ---
    # NULL = message normal poste dans le fil principal. Renseigne = ce
    # message est une reponse au message parent (§5 du brief messagerie),
    # ce qui permet de regrouper toutes les reponses d'un meme parent en
    # thread (§6) sans table de jonction separee.
    parent_message_id: Optional[int] = Field(default=None, foreign_key="messagecercle.id")
    # None = jamais modifie (n'affiche pas "modifie" cote UI). Rempli a
    # chaque edition par l'auteur (§9 du brief).
    date_modification: Optional[datetime] = None
    # Un seul message epingle par cercle a la fois en pratique (impose
    # cote service, pas en base, pour rester tolerant si jamais deux
    # moderateurs epinglent au meme moment) — voir §10 du brief.
    epingle: bool = Field(default=False)
    epingle_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    date_epinglage: Optional[datetime] = None


class SignalementMessage(SQLModel, table=True):
    """Signalement d'un message par un membre du cercle, a traiter par un
    admin (voir/supprimer le message, ou rejeter le signalement)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    message_id: int = Field(foreign_key="messagecercle.id")
    signale_par_id: int = Field(foreign_key="utilisateur.id", index=True)
    motif: Optional[str] = None
    date_signalement: datetime = Field(default_factory=datetime.utcnow)
    traite: bool = Field(default=False)

    # Un meme membre ne doit pas pouvoir empiler plusieurs signalements
    # encore ouverts sur le meme message. La contrainte est partielle :
    # apres traitement, un nouveau signalement reste possible si
    # necessaire.
    __table_args__ = (
        Index(
            "ix_signalement_message_unique_nontraite",
            "message_id", "signale_par_id",
            unique=True,
            sqlite_where=text("traite = 0"),
            postgresql_where=text("traite = false"),
        ),
    )


class TypeReaction(str, Enum):
    """Les 7 reactions initiales du brief (§4). La valeur stockee est le
    nom du sentiment plutot que l'emoji lui-meme, pour rester lisible en
    base et laisser le rendu de l'emoji au frontend (evite aussi tout
    souci d'encodage Unicode, deja identifie comme fragile sur certains
    Android courants a Madagascar — cf. audit "Le Phare")."""
    POUCE = "pouce"          # 👍
    COEUR = "coeur"          # ❤️
    RIRE = "rire"            # 😂
    ETONNE = "etonne"        # 😮
    TRISTE = "triste"        # 😢
    COLERE = "colere"        # 😡
    FETE = "fete"            # 🎉


class MessageReaction(SQLModel, table=True):
    """Reaction emoji d'un utilisateur sur un message. Table relationnelle
    dediee (pas un JSON sur MessageCercle, cf. §4 du brief) : necessaire
    pour compter par type, savoir qui a reagi, et empecher le doublon
    exact via une contrainte d'unicite au niveau base plutot qu'une
    simple verification applicative (plus sur en cas d'appels
    concurrents)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    message_id: int = Field(foreign_key="messagecercle.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    type_reaction: TypeReaction
    date_creation: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        # Le contrat metier est "une reaction active max par utilisateur
        # et par message", meme si l'ancien schema autorisait encore
        # plusieurs types simultanes. L'unicite est maintenant imposee
        # sur la paire elle-meme.
        UniqueConstraint("message_id", "utilisateur_id", name="uq_reaction_message_utilisateur"),
    )


class MessageMention(SQLModel, table=True):
    """Une mention @Membre dans un message, extraite et stockee a l'envoi
    plutot que reparsee a chaque affichage : permet une notification
    fiable (§7 du brief) et une future page "mes mentions" sans dependre
    du rendu du texte."""
    id: Optional[int] = Field(default=None, primary_key=True)
    message_id: int = Field(foreign_key="messagecercle.id")
    utilisateur_mentionne_id: int = Field(foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("message_id", "utilisateur_mentionne_id", name="uq_mention_message_utilisateur"),
    )


class TypeNotification(str, Enum):
    """Types d'evenements du centre de notifications.
    
    La colonne SQL historique stocke ces valeurs comme texte : ajouter un
    nouveau type ne necessite donc pas de migration de donnees.
    """
    REPONSE_MESSAGE = "reponse_message"
    REPONSE_THREAD = "reponse_thread"
    REACTION = "reaction"
    MENTION = "mention"
    REPONSE_FEEDBACK = "reponse_feedback"
    INACTIVITE_3_JOURS = "inactivite_3_jours"
    NOUVELLE_INSCRIPTION = "nouvelle_inscription"
    NOUVEAU_DOCUMENT = "nouveau_document"
    DOCUMENT_APPROUVE = "document_approuve"
    DOCUMENT_REJETE = "document_rejete"
    DOCUMENT_SUPPRIME = "document_supprime"
    FICHE_REVISION_PRETE = "fiche_revision_prete"
    FICHE_REVISION_DOCUMENT_PRETE = "fiche_revision_document_prete"
    NOUVEAU_DEVOIR = "nouveau_devoir"
    NOTE_PUBLIEE = "note_publiee"
    STATUT_PRESENCE = "statut_presence"
    RAPPEL_ECHEANCE = "rappel_echeance"
    HARMONISATION_COURS = "harmonisation_cours"


class Notification(SQLModel, table=True):
    """Notification generique adressee a un utilisateur. Un seul modele
    pour tous les types (§25 : "reutiliser le systeme existant s'il
    existe" — comme aucun n'existait, celui-ci est concu des le depart
    pour etre reutilise par les futurs chantiers FAQ/Feedback plutot que
    duplique). cercle_id/message_id/acteur_id sont tous nullables car un
    type de notification futur (ex: reponse admin a un avis) n'aura pas
    de cercle/message associe."""
    id: Optional[int] = Field(default=None, primary_key=True)
    destinataire_id: int = Field(foreign_key="utilisateur.id", index=True)
    type_notification: TypeNotification
    # Genere au moment de la creation (pas recalcule a l'affichage) pour
    # rester correct meme si l'acteur ou le message change/est supprime
    # ensuite. Ex: "Thomas a repondu a votre message".
    contenu: str
    acteur_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    cercle_id: Optional[int] = Field(default=None, foreign_key="cercleetude.id")
    message_id: Optional[int] = Field(default=None, foreign_key="messagecercle.id")
    url_destination: Optional[str] = Field(default=None, max_length=300)
    lu: bool = Field(default=False)
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)


class AbonnementEtudiant(SQLModel, table=True):
    """Acces Premium d'un etudiant : demarre automatiquement en essai
    gratuit de 60 jours a l'inscription, puis (optionnellement) en
    abonnement paye de 5 000 Ar/mois valide manuellement par un admin sur
    preuve de paiement hors-ligne (Mobile Money / virement).

    Un seul enregistrement par etudiant : on ne cree pas une ligne par
    cycle de paiement, on prolonge celui-ci (date_fin += 30 jours a chaque
    validation admin) — plus simple a interroger pour "l'etudiant a-t-il
    acces au Premium en ce moment", et l'historique des demandes reste de
    toute facon dans le fichier de preuve + les dates deja enregistrees.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", unique=True)
    statut: StatutAbonnementEtudiant = Field(default=StatutAbonnementEtudiant.ESSAI)

    # --- Essai gratuit ---
    date_debut_essai: datetime = Field(default_factory=datetime.utcnow)
    date_fin_essai: datetime

    # --- Abonnement paye (rempli seulement une fois une demande soumise) ---
    date_fin_abonnement: Optional[datetime] = None
    preuve_paiement_chemin: Optional[str] = None
    fournisseur_paiement: Optional[str] = None  # "mvola" / "orange_money" / "airtel_money" / "virement"
    reference_paiement: Optional[str] = None

    # --- Tracabilite de la derniere action admin ---
    valide_par_admin_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_derniere_action_admin: Optional[datetime] = None
    motif_refus: Optional[str] = None

    date_maj: datetime = Field(default_factory=datetime.utcnow)


class SessionTuteur(SQLModel, table=True):
    """Un echange avec le tuteur IA : l'etudiant pose une question libre,
    l'IA repond en 4 parties structurees (explication, exemple, exercice,
    correction). Un enregistrement par question posee — sert aussi
    d'historique consultable plus tard."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    langue: str = Field(default="fr", max_length=5, index=True)
    # Source facultative conservée pour reprendre le même cours après la réponse.
    document_id: Optional[int] = Field(default=None, foreign_key="document.id", index=True)
    notion: Optional[str] = None
    progression_id: Optional[int] = Field(default=None, index=True)
    # Conserve le contexte d’une question démarrée depuis le centre de formation.
    formation_cours_id: Optional[int] = Field(default=None, foreign_key="formation_cours.id", index=True)
    formation_lecon_id: Optional[int] = Field(default=None, foreign_key="formation_lecon.id", index=True)
    question: str
    # Indice distinct de la correction, dévoilé uniquement à la demande de l’étudiant.
    indice: str = Field(default="")
    # Une réponse de compréhension est évaluée explicitement avant de débloquer l'exercice.
    comprehension_validee: bool = Field(default=False)
    comprehension_reponse: str = Field(default="")
    comprehension_feedback: str = Field(default="")
    comprehension_indice: str = Field(default="")
    explication: str
    exemple: str
    exercice: str
    correction: str
    statut_verification_ia: str = Field(default="en_attente", index=True)
    date_verification_ia: Optional[datetime] = None
    erreur_verification_ia: Optional[str] = None
    # Provenance des extraits documentaires présentés au Tuteur (JSON sans texte du document).
    sources_documentaires_json: str = Field(default="[]")
    date_creation: datetime = Field(default_factory=datetime.utcnow)


# ============================================================
# Classe virtuelle — voir app/routers/classe_router.py
# ============================================================
# Modelise volontairement sur le meme schema que les cercles d'etude
# (createur/proprietaire + inscription + messages) plutot que d'inventer
# un systeme parallele : Cours ~ CercleEtude, InscriptionCours ~
# MembreCercle, Seance ajoute juste la notion de creneau/salle vivante.

class StatutSeance(str, Enum):
    PLANIFIEE = "planifiee"
    EN_COURS = "en_cours"
    TERMINEE = "terminee"


class Cours(SQLModel, table=True):
    """Un cours anime par un professeur (role PROFESSEUR uniquement —
    voir _est_professeur_du_cours dans classe_router.py). Contient
    plusieurs Seance. Les etudiants y participent via InscriptionCours."""
    id: Optional[int] = Field(default=None, primary_key=True)
    nom: str
    matiere: str
    niveau: str
    # Champs scolaires distincts de la chaîne universitaire déjà utilisée.
    portee_academique: str = Field(default="universitaire", index=True, max_length=20)
    niveau_scolaire_id: Optional[int] = Field(default=None, foreign_key="niveauscolaire.id", index=True)
    option_scolaire_id: Optional[int] = Field(default=None, foreign_key="optionscolaire.id", index=True)
    etablissement_scolaire_id: Optional[int] = Field(default=None, foreign_key="etablissementscolaire.id", index=True)
    matiere_scolaire_id: Optional[int] = Field(default=None, foreign_key="matierescolaire.id", index=True)
    # Année pédagogique figée à la création pour éviter qu'un ancien cours
    # bascule sur les coefficients du nouvel exercice scolaire.
    annee_scolaire: Optional[str] = Field(default=None, max_length=9, index=True)
    description: Optional[str] = None
    objectifs: Optional[str] = None
    code_invitation: Optional[str] = Field(default=None, unique=True, index=True, max_length=12)
    professeur_id: int = Field(foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class InscriptionCours(SQLModel, table=True):
    """Un etudiant inscrit a un cours (ajoute directement par le
    professeur, meme logique que l'ajout de membre par telephone dans
    les cercles — pas de workflow de demande ici, cf. cahier des charges
    'inviter ou ajouter des etudiants')."""
    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: int = Field(foreign_key="cours.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    date_inscription: datetime = Field(default_factory=datetime.utcnow)


class Seance(SQLModel, table=True):
    """Une seance planifiee d'un cours. Le nom_salle_livekit est genere
    a la creation (unique, stable) — c'est lui qui identifie la salle
    LiveKit ; la salle elle-meme n'existe reellement cote LiveKit que le
    temps ou des participants y sont connectes (LiveKit gere ca tout
    seul, rien a provisionner a l'avance cote MITARIDALA)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: int = Field(foreign_key="cours.id")
    titre: str
    description: Optional[str] = None
    statut: StatutSeance = Field(default=StatutSeance.PLANIFIEE)
    nom_salle_livekit: str = Field(unique=True)
    date_debut_reelle: Optional[datetime] = None
    date_fin_reelle: Optional[datetime] = None
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class PresenceSeance(SQLModel, table=True):
    """Historique technique des connexions réelles à une salle."""
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    heure_entree: datetime = Field(default_factory=datetime.utcnow)
    heure_sortie: Optional[datetime] = None
    duree_estimee_secondes: int = Field(default=0)


class StatutPointage(str, Enum):
    A_RENSEIGNER = "a_renseigner"
    PRESENT = "present"
    ABSENT = "absent"
    RETARD = "retard"
    EXCUSE = "excuse"


class PointagePresence(SQLModel, table=True):
    """Statut pédagogique validé par le professeur, distinct des connexions LiveKit."""
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    statut: StatutPointage = Field(default=StatutPointage.A_RENSEIGNER)
    justificatif: Optional[str] = Field(default=None, max_length=1200)
    saisi_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_maj: datetime = Field(default_factory=datetime.utcnow)
    __table_args__ = (
        UniqueConstraint("seance_id", "utilisateur_id", name="uq_pointagepresence_seance_utilisateur"),
        Index("ix_pointagepresence_utilisateur_statut", "utilisateur_id", "statut"),
    )


# ============================================================
# Tableau blanc collaboratif — voir app/routers/classe_router.py
# ============================================================

class TypeEvenementTableau(str, Enum):
    TRAIT = "trait"              # dessin libre (liste de points)
    FORME = "forme"               # rectangle/cercle/ligne
    TEXTE = "texte"
    SUPPRESSION = "suppression"   # annule un element precis (undo/effacement cible)
    EFFACER_TOUT = "effacer_tout"


class EvenementTableauBlanc(SQLModel, table=True):
    """Journal append-only de tout ce qui se passe sur le tableau blanc
    d'une seance. Ne JAMAIS modifier/supprimer une ligne existante — un
    'undo' ajoute une nouvelle ligne de type SUPPRESSION qui reference
    l'element vise, un 'redo' ajoute une nouvelle ligne qui recree
    l'element original (meme element_id). Cette approche (plutot que
    modifier en place) permet de reconstituer l'etat exact du tableau a
    tout moment en rejouant le journal dans l'ordre — necessaire pour
    qu'un etudiant qui rejoint en retard voie le tableau tel qu'il est
    actuellement (voir _reconstituer_etat_tableau dans classe_router.py)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    type_evenement: TypeEvenementTableau
    element_id: str  # identifiant genere cote client (un dessin = un id stable)
    donnees: str = "{}"  # JSON serialise : points/couleur/epaisseur/texte/coords selon le type
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class AutorisationEcritureTableau(SQLModel, table=True):
    """Un etudiant explicitement autorise par le professeur (ou un admin)
    a dessiner sur le tableau de CETTE seance precise, en plus du
    prof/admin qui peuvent toujours ecrire. La ligne est supprimee quand
    l'autorisation est revoquee — sa seule presence fait foi, pas de
    champ 'actif' a verifier en plus."""
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)


# ============================================================
# Devoirs & rendus — voir app/routers/classe_router.py
# ============================================================

class Devoir(SQLModel, table=True):
    """Un devoir/exercice attache a un Cours (pas a une Seance precise :
    un devoir peut couvrir plusieurs seances). date_limite optionnelle —
    si absente, aucune deadline n'est appliquee."""
    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: int = Field(foreign_key="cours.id")
    titre: str
    description: Optional[str] = None
    date_limite: Optional[datetime] = None
    bareme: float = Field(default=20.0, ge=1.0, le=1000.0)
    coefficient: float = Field(default=1.0, ge=0.1, le=10.0)
    periode: Optional[str] = Field(default=None, max_length=40)
    criteres_json: Optional[str] = None
    est_clos: bool = Field(default=False, index=True)
    archive: bool = Field(default=False, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class RenduDevoir(SQLModel, table=True):
    """Le rendu d'un etudiant pour un devoir. Un etudiant peut re-rendre
    (ecrase le rendu precedent — voir rendre_devoir()) tant que la date
    limite n'est pas depassee. note/appreciation restent vides tant que
    le professeur n'a pas corrige."""
    id: Optional[int] = Field(default=None, primary_key=True)
    devoir_id: int = Field(foreign_key="devoir.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    chemin_fichier: str
    nom_fichier_original: str
    commentaire: Optional[str] = None
    date_rendu: datetime = Field(default_factory=datetime.utcnow)
    note: Optional[float] = None
    appreciation_prof: Optional[str] = None
    details_correction_json: Optional[str] = None
    correction_ia_json: Optional[str] = None
    date_correction: Optional[datetime] = None


# ============================================================
# FAQ & Feedback utilisateurs — voir app/routers/faq_router.py
# et app/routers/feedback_router.py
# ============================================================

class StatutFicheRevisionCours(str, Enum):
    """Cycle de vie d'une fiche de révision personnalisée, créée après une séance."""
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINEE = "terminee"
    ECHOUEE = "echouee"


class FicheRevisionCours(SQLModel, table=True):
    """Fiche privée générée par IA pour un étudiant et une séance précise.

    Le contenu est conservé en JSON pour permettre les téléchargements PDF
    et DOCX sans relancer l'IA à chaque demande. Une fiche ne devient jamais
    visible par un autre étudiant du même cours.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: int = Field(foreign_key="cours.id", index=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    langue: str = Field(default="fr", max_length=5, index=True)
    statut: StatutFicheRevisionCours = Field(
        default=StatutFicheRevisionCours.EN_ATTENTE,
        index=True,
    )
    contenu_json: str = Field(default="{}")
    sources_json: str = Field(default="{}")
    erreur_generation: Optional[str] = None
    version_generation: str = Field(default="v1", max_length=24)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)
    date_generation: Optional[datetime] = None

    __table_args__ = (
        UniqueConstraint(
            "seance_id",
            "utilisateur_id",
            name="uq_ficherevision_seance_utilisateur",
        ),
        Index(
            "ix_ficherevision_cours_utilisateur",
            "cours_id",
            "utilisateur_id",
        ),
    )



class StatutFicheRevisionDocument(str, Enum):
    """État du carnet de révision commun construit depuis un document de cours approuvé."""
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINEE = "terminee"
    ECHOUEE = "echouee"


class FicheRevisionDocument(SQLModel, table=True):
    """Cache source séparé par document et langue de sortie.

    Chaque version reste commune aux lecteurs autorisés qui ont choisi la même
    langue ; les versions française, malagasy et anglaise ne se remplacent pas.
    Le profil personnel reste séparé dans FicheRevisionCours.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: int = Field(foreign_key="document.id")
    langue: str = Field(default="fr", max_length=5)
    statut: StatutFicheRevisionDocument = Field(
        default=StatutFicheRevisionDocument.EN_ATTENTE,
        index=True,
    )
    contenu_json: str = Field(default="{}")
    sources_json: str = Field(default="{}")
    erreur_generation: Optional[str] = None
    version_generation: str = Field(default="v1", max_length=24)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)
    date_generation: Optional[datetime] = None

    __table_args__ = (
        Index(
            "uq_ficherevisiondocument_document_langue",
            "document_id",
            "langue",
            unique=True,
        ),
    )


class CategorieFAQ(str, Enum):
    """Categories fixes pour la V1 (pas de table dediee : le brief
    n'exige pas de gestion dynamique des categories, et une table
    supplementaire pour ~9 valeurs stables serait une complexite non
    justifiee). Facile a etendre en enum si un besoin de gestion
    dynamique apparait plus tard."""
    GENERAL = "general"
    COMPTE = "compte"
    COURS = "cours"
    QUIZ = "quiz"
    CERCLES = "cercles"
    IA = "ia"
    PROFIL = "profil"
    SECURITE = "securite"
    FEEDBACK = "feedback"


class FAQ(SQLModel, table=True):
    """Une question/reponse de la FAQ publique. Suppression logique via
    est_active (meme pattern que Universite.est_active/Mention.est_active) :
    une question retiree reste en base pour l'historique et peut etre
    reactivee, plutot qu'un DELETE physique qui perd l'information."""
    id: Optional[int] = Field(default=None, primary_key=True)
    question: str
    reponse: str
    categorie: CategorieFAQ = Field(default=CategorieFAQ.GENERAL, index=True)
    est_active: bool = Field(default=True, index=True)
    ordre_affichage: int = Field(default=0)
    cree_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)


class CategorieFeedback(str, Enum):
    GENERAL = "general"
    COURS = "cours"
    QUIZ = "quiz"
    CERCLES = "cercles"
    IA = "ia"
    INTERFACE = "interface"
    BUG = "bug"
    SUGGESTION = "suggestion"
    AUTRE = "autre"


class StatutFeedback(str, Enum):
    NOUVEAU = "nouveau"
    EN_COURS = "en_cours"
    REPONDU = "repondu"
    RESOLU = "resolu"
    MASQUE = "masque"


class Feedback(SQLModel, table=True):
    """Avis d'un utilisateur sur Mahay (note 1-5 + commentaire). est_public
    est un choix explicite de l'utilisateur a la soumission (Partie 14 du
    brief : valeur par defaut respectueuse de la confidentialite -> False),
    distinct de statut=MASQUE qui est une decision de moderation admin."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    note: int  # 1 a 5, valide en route (voir feedback_router.py)
    commentaire: str
    categorie: CategorieFeedback = Field(default=CategorieFeedback.GENERAL)
    statut: StatutFeedback = Field(default=StatutFeedback.NOUVEAU, index=True)
    est_public: bool = Field(default=False)
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)
    date_modification: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        Index("ix_feedback_note", "note"),
    )


class ReponseFeedback(SQLModel, table=True):
    """Reponse de l'equipe Mahay a un Feedback. Relation 1-1 (feedback_id
    unique) : un admin peut modifier sa reponse (Partie 6 du brief), pas en
    ajouter une deuxieme en parallele — plus simple a afficher et suffisant
    pour ce besoin."""
    id: Optional[int] = Field(default=None, primary_key=True)
    feedback_id: int = Field(foreign_key="feedback.id", unique=True, index=True)
    admin_id: int = Field(foreign_key="utilisateur.id")
    reponse: str
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)



class ActionGamification(SQLModel, table=True):
    """Evenement XP idempotent pour les actions d'apprentissage et de contribution."""
    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    action: str = Field(index=True)
    source_type: str = Field(default="", index=True)
    source_key: str = Field(default="")
    points: int
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        UniqueConstraint(
            "utilisateur_id",
            "action",
            "source_type",
            "source_key",
            name="uq_action_gamification_source",
        ),
    )


class StatutTacheIA(str, Enum):
    """Etat d'une tache IA durablee en base, traitee par le worker dedie."""
    EN_ATTENTE = "en_attente"
    EN_COURS = "en_cours"
    TERMINEE = "terminee"
    ECHOUEE = "echouee"


class TacheIA(SQLModel, table=True):
    """File durable pour les traitements IA hors chemin HTTP.

    Le quiz est servi a l'etudiant avant cette tache. Le worker dedie prend
    ensuite la relecture multi-modeles et la memoire IA depuis cette file.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    type_tache: str = Field(index=True)
    # Une tache durable cible soit une verification de quiz, soit une
    # verification Tuteur. Les deux references sont nullable et le type_tache
    # determine la branche de traitement. La contrainte d'unicite propre au
    # Tuteur empeche les doublons sur une meme SessionTuteur.
    tentative_quiz_id: Optional[int] = Field(
        default=None,
        foreign_key="tentativequiz.id",
        index=True,
    )
    session_tuteur_id: Optional[int] = Field(
        default=None,
        foreign_key="sessiontuteur.id",
        index=True,
    )
    document_id: Optional[int] = Field(
        default=None,
        foreign_key="document.id",
        index=True,
    )
    fiche_revision_cours_id: Optional[int] = Field(
        default=None,
        foreign_key="ficherevisioncours.id",
        index=True,
    )
    fiche_revision_document_id: Optional[int] = Field(
        default=None,
        foreign_key="ficherevisiondocument.id",
        index=True,
    )
    analyse_comparative_lecon_id: Optional[int] = Field(
        default=None,
        foreign_key="analysecomparativelecon.id",
        index=True,
    )
    statut: StatutTacheIA = Field(default=StatutTacheIA.EN_ATTENTE, index=True)
    strategie_verification: str = Field(default="standard", index=True)
    score_risque: int = Field(default=0)
    nombre_essais: int = Field(default=0)
    disponible_le: datetime = Field(default_factory=datetime.utcnow, index=True)
    prise_en_charge_le: Optional[datetime] = None
    terminee_le: Optional[datetime] = None
    derniere_erreur: Optional[str] = None
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        UniqueConstraint(
            "type_tache",
            "tentative_quiz_id",
            name="uq_tache_ia_type_tentative",
        ),
        UniqueConstraint(
            "type_tache",
            "session_tuteur_id",
            name="uq_tache_ia_type_session_tuteur",
        ),
        Index(
            "uq_tache_ia_type_document",
            "type_tache",
            "document_id",
            unique=True,
        ),
        Index(
            "uq_tache_ia_type_fiche_revision_cours",
            "type_tache",
            "fiche_revision_cours_id",
            unique=True,
        ),
        Index(
            "uq_tache_ia_type_fiche_revision_document",
            "type_tache",
            "fiche_revision_document_id",
            unique=True,
        ),
        Index(
            "uq_tache_ia_type_analyse_comparative_lecon",
            "type_tache",
            "analyse_comparative_lecon_id",
            unique=True,
        ),
        Index(
            "ix_tache_ia_file",
            "statut",
            "disponible_le",
            "id",
        ),
    )

 
class CycleEnseigne(SQLModel, table=True):
    """Cycles dans lesquels un candidat enseignant déclare pouvoir enseigner.

    La portée est normalisée séparément du cycle principal du profil : un
    même professeur peut déclarer collège, lycée et université sans écraser
    son rattachement principal ni recevoir de droits avant validation admin.
    """
    __tablename__ = "cycleenseigne"

    id: Optional[int] = Field(default=None, primary_key=True)
    utilisateur_id: int = Field(
        sa_column=Column(
            Integer,
            ForeignKey("utilisateur.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        )
    )
    cycle_education: str = Field(index=True, max_length=20)
    date_declaration: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        CheckConstraint(
            "cycle_education IN ('primaire', 'college', 'lycee', 'universite')",
            name="ck_cycleenseigne_cycle",
        ),
        UniqueConstraint(
            "utilisateur_id",
            "cycle_education",
            name="uq_cycleenseigne_utilisateur_cycle",
        ),
    )


# Notes personnelles de séance : une note privée par étudiant et par cours en direct.
class NoteSeance(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    cours_id: int = Field(foreign_key="cours.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    contenu: str = Field(default="", max_length=30000)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("seance_id", "utilisateur_id", name="uq_noteseance_seance_utilisateur"),
        Index("ix_noteseance_cours_utilisateur", "cours_id", "utilisateur_id"),
    )


# Interactions pédagogiques en direct — quiz, groupes, documents et transcription.
class SondageSeance(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    cours_id: int = Field(foreign_key="cours.id", index=True)
    createur_id: int = Field(foreign_key="utilisateur.id")
    question: str = Field(max_length=300)
    options_json: str = Field(max_length=2000)
    type_sondage: str = Field(default="sondage", max_length=12)
    bonne_option: Optional[int] = None
    ouvert: bool = Field(default=True, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_cloture: Optional[datetime] = None


class ReponseSondageSeance(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sondage_id: int = Field(foreign_key="sondageseance.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    option_index: int
    date_creation: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("sondage_id", "utilisateur_id", name="uq_reponse_sondage_utilisateur"),
    )


class GroupeSousSalle(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    nom: str = Field(max_length=80)
    nom_salle_livekit: str = Field(unique=True, max_length=180)
    date_creation: datetime = Field(default_factory=datetime.utcnow)


class AffectationSousSalle(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    groupe_id: int = Field(foreign_key="groupesoussalle.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("seance_id", "utilisateur_id", name="uq_affectation_sous_salle_utilisateur"),
    )


class DocumentPartageSeance(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    cours_id: int = Field(foreign_key="cours.id", index=True)
    document_id: int = Field(foreign_key="document.id", index=True)
    partage_par_id: int = Field(foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("seance_id", "document_id", name="uq_document_partage_seance"),
    )


class ConsentementTranscription(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    consenti: bool = Field(default=False)
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("seance_id", "utilisateur_id", name="uq_consentement_transcription_utilisateur"),
    )


class TranscriptionSeance(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    seance_id: int = Field(foreign_key="seance.id", unique=True, index=True)
    demarree_par_id: int = Field(foreign_key="utilisateur.id")
    agent_dispatch_id: Optional[str] = Field(default=None, max_length=120)
    active: bool = Field(default=False, index=True)
    contenu: str = Field(default="", max_length=100000)
    resume_ia: str = Field(default="", max_length=30000)
    date_debut: Optional[datetime] = None
    date_fin: Optional[datetime] = None
    date_modification: datetime = Field(default_factory=datetime.utcnow)


class RoleMembreEtablissement(str, Enum):
    """Rôle organisationnel limité à un établissement partenaire."""

    RESPONSABLE = "responsable"
    GESTIONNAIRE = "gestionnaire"
    ENSEIGNANT = "enseignant"
    ETUDIANT = "etudiant"


class StatutMembreEtablissement(str, Enum):
    ACTIF = "actif"
    SUSPENDU = "suspendu"


class MembreEtablissement(SQLModel, table=True):
    """Appartenance d'un compte à un établissement, indépendante du rôle global.

    Un même compte peut appartenir à plusieurs établissements. Cette table est
    la source d'autorité pour les droits organisationnels locaux ; elle ne
    transforme jamais un compte en administrateur global.
    """

    id: Optional[int] = Field(default=None, primary_key=True)
    institution_id: int = Field(foreign_key="etablissementpartenaire.id")
    utilisateur_id: int = Field(foreign_key="utilisateur.id")
    role: str = Field(default=RoleMembreEtablissement.ETUDIANT.value, max_length=20)
    statut: str = Field(default=StatutMembreEtablissement.ACTIF.value, max_length=16)
    cree_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    modifie_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint(
            "institution_id",
            "utilisateur_id",
            name="uq_membre_etablissement_institution_utilisateur",
        ),
        CheckConstraint(
            "role IN ('responsable', 'gestionnaire', 'enseignant', 'etudiant')",
            name="ck_membre_etablissement_role",
        ),
        CheckConstraint(
            "statut IN ('actif', 'suspendu')",
            name="ck_membre_etablissement_statut",
        ),
        Index(
            "ix_membre_etablissement_institution_role_statut",
            "institution_id",
            "role",
            "statut",
        ),
        Index("ix_fk_membre_etablissement_institution_id", "institution_id"),
        Index("ix_fk_membre_etablissement_utilisateur_id", "utilisateur_id"),
        Index("ix_fk_membre_etablissement_cree_par_id", "cree_par_id"),
        Index("ix_fk_membre_etablissement_modifie_par_id", "modifie_par_id"),
    )

 
class OpportuniteAcademique(SQLModel, table=True):
    """Annonce académique publiée uniquement après vérification explicite de sa source."""
    id: Optional[int] = Field(default=None, primary_key=True)
    titre: str = Field(max_length=180, index=True)
    categorie: str = Field(max_length=30, index=True)
    description: str
    niveau_cible: Optional[str] = Field(default=None, max_length=80, index=True)
    region: Optional[str] = Field(default=None, max_length=100, index=True)
    date_limite: Optional[date] = Field(default=None, index=True)
    source_nom: str = Field(max_length=180)
    source_url: str = Field(max_length=1000)
    statut: str = Field(default="brouillon", max_length=16, index=True)
    cree_par_id: int = Field(foreign_key="utilisateur.id", index=True)
    verifie_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    verifiee_le: Optional[datetime] = None
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)
    __table_args__ = (
        CheckConstraint("categorie IN ('bourse', 'concours', 'admission', 'stage', 'formation', 'evenement')", name="ck_opportunite_academique_categorie"),
        CheckConstraint("statut IN ('brouillon', 'publiee', 'archivee')", name="ck_opportunite_academique_statut"),
        Index("ix_opportunite_statut_date_limite", "statut", "date_limite"),
    )


class StatutDemandeMiseAJourCours(str, Enum):
    EN_ATTENTE = "en_attente"
    EN_DISCUSSION = "en_discussion"
    PRECISIONS_DEMANDEES = "precisions_demandees"
    VALIDEE = "validee"
    REFUSEE = "refusee"


class DemandeMiseAJourCours(SQLModel, table=True):
    """Proposition motivée d'évolution d'un cours public."""

    id: Optional[int] = Field(default=None, primary_key=True)
    document_id: int = Field(foreign_key="document.id")
    auteur_id: int = Field(foreign_key="utilisateur.id")
    version_source: int = Field(default=0)
    passage_concerne: str = Field(max_length=2000)
    contenu_actuel: str = Field(default="", max_length=100000)
    contenu_propose: str = Field(max_length=100000)
    justification: str = Field(max_length=10000)
    source_justificative: str = Field(max_length=5000)
    impact_pedagogique: str = Field(max_length=5000)
    statut: str = Field(
        default=StatutDemandeMiseAJourCours.EN_ATTENTE.value,
        max_length=32,
    )
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)
    traite_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_traitement: Optional[datetime] = None
    motif_decision: str = Field(default="", max_length=5000)

    __table_args__ = (
        CheckConstraint(
            "statut IN ('en_attente', 'en_discussion', 'precisions_demandees', 'validee', 'refusee')",
            name="ck_demandemiseajourcours_statut",
        ),
        Index("ix_demande_mise_a_jour_document", "document_id"),
        Index("ix_demande_mise_a_jour_auteur", "auteur_id"),
        Index("ix_demande_mise_a_jour_statut_date", "statut", "date_creation"),
    )


class EchangeDemandeMiseAJourCours(SQLModel, table=True):
    """Commentaire de relecture conservé dans le fil de la demande."""

    id: Optional[int] = Field(default=None, primary_key=True)
    demande_id: int = Field(foreign_key="demandemiseajourcours.id", index=True)
    auteur_id: int = Field(foreign_key="utilisateur.id", index=True)
    message: str = Field(max_length=5000)
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)


class StatutLeconReferentielle(str, Enum):
    A_VERIFIER = "a_verifier"
    VERIFIEE = "verifiee"
    ARCHIVEE = "archivee"


class LeconReferentielle(SQLModel, table=True):
    """Leçon rattachée à une association officielle niveau / option / matière.

    Une leçon n'est accessible aux enseignants contributeurs qu'après
    vérification explicite de sa source par un administrateur.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    programme_matiere_id: int = Field(
        foreign_key="programmematierescolaire.id", index=True
    )
    code: str = Field(max_length=40)
    chapitre: str = Field(default="", max_length=200)
    titre: str = Field(max_length=240)
    objectifs_pedagogiques: str = Field(default="", max_length=5000)
    source_officielle: str = Field(max_length=1200)
    reference_source: str = Field(default="", max_length=1000)
    statut_validation: str = Field(
        default=StatutLeconReferentielle.A_VERIFIER.value,
        max_length=20,
        index=True,
    )
    cree_par_id: int = Field(foreign_key="utilisateur.id")
    valide_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)
    date_validation: Optional[datetime] = None
    motif_validation: str = Field(default="", max_length=2000)
    statut_publication: str = Field(default="non_publie", max_length=20, index=True)
    contenu_publie: str = Field(default="", max_length=100000)
    version_publiee: int = Field(default=0)
    date_publication: Optional[datetime] = None
    publie_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")

    __table_args__ = (
        UniqueConstraint(
            "programme_matiere_id",
            "code",
            name="uq_leconreferentielle_programme_code",
        ),
        CheckConstraint(
            "statut_validation IN ('a_verifier', 'verifiee', 'archivee')",
            name="ck_leconreferentielle_statut_validation",
        ),
        CheckConstraint(
            "statut_publication IN ('non_publie', 'publie')",
            name="ck_leconreferentielle_statut_publication",
        ),
        CheckConstraint(
            "version_publiee >= 0",
            name="ck_leconreferentielle_version_publiee",
        ),
        Index(
            "ix_leconreferentielle_programme_statut",
            "programme_matiere_id",
            "statut_validation",
        ),
    )


class ContributionLecon(SQLModel, table=True):
    """Contribution pédagogique immuable soumise par un enseignant vérifié."""
    id: Optional[int] = Field(default=None, primary_key=True)
    lecon_id: int = Field(foreign_key="leconreferentielle.id", index=True)
    auteur_id: int = Field(foreign_key="utilisateur.id", index=True)
    titre: str = Field(max_length=180)
    contenu: str = Field(max_length=12000)
    source_reference: str = Field(max_length=2000)
    justification: str = Field(max_length=5000)
    impact_pedagogique: str = Field(max_length=3000)
    statut: str = Field(default="soumise", max_length=20, index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)
    traite_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_traitement: Optional[datetime] = None
    motif_decision: str = Field(default="", max_length=3000)

    __table_args__ = (
        CheckConstraint(
            "statut IN ('soumise', 'retenue', 'refusee')",
            name="ck_contributionlecon_statut",
        ),
        Index(
            "ix_contributionlecon_lecon_statut_date",
            "lecon_id",
            "statut",
            "date_creation",
        ),
    )


class AnalyseComparativeLecon(SQLModel, table=True):
    """Instantané d'une comparaison IA de plusieurs contributions sourcées.

    L'analyse reste une aide à la relecture : elle n'autorise jamais à elle
    seule la publication d'un cours de référence.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    lecon_id: int = Field(foreign_key="leconreferentielle.id", index=True)
    langue: str = Field(default="fr", max_length=5, index=True)
    contributions_ids_json: str = Field(default="[]", max_length=2000)
    resultat_json: str = Field(max_length=60000)
    modele: str = Field(max_length=120)
    statut: str = Field(default="en_attente", max_length=20, index=True)
    cree_par_id: int = Field(foreign_key="utilisateur.id", index=True)
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        CheckConstraint(
            "statut IN ('en_attente', 'en_cours', 'terminee', 'a_revoir', 'echouee')",
            name="ck_analysecomparativelecon_statut",
        ),
        Index(
            "ix_analysecomparativelecon_lecon_date",
            "lecon_id",
            "date_creation",
        ),
    )


class VersionCoursHarmoniseLecon(SQLModel, table=True):
    """Snapshot public append-only d'une version validée d'une leçon."""
    id: Optional[int] = Field(default=None, primary_key=True)
    lecon_id: int = Field(foreign_key="leconreferentielle.id", index=True)
    numero_version: int
    contenu: str = Field(max_length=100000)
    analyse_id: Optional[int] = Field(
        default=None, foreign_key="analysecomparativelecon.id", index=True
    )
    contributions_ids_json: str = Field(default="[]", max_length=2000)
    publie_par_id: int = Field(foreign_key="utilisateur.id", index=True)
    motif_validation: str = Field(max_length=3000)
    date_publication: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        UniqueConstraint(
            "lecon_id",
            "numero_version",
            name="uq_versioncoursharmonise_lecon_numero",
        ),
        CheckConstraint(
            "numero_version >= 1",
            name="ck_versioncoursharmonise_numero",
        ),
        Index(
            "ix_versioncoursharmonise_lecon_publication",
            "lecon_id",
            "date_publication",
        ),
    )

class JournalActionAdmin(SQLModel, table=True):
    """Trace les actions exécutées par un admin dans l'espace réel d'un compte."""
    id: Optional[int] = Field(default=None, primary_key=True)
    # IDs historiques sans FK : un compte supprimé ne doit pas supprimer
    # ni empêcher la suppression de ses événements d'audit.
    admin_id: int = Field(index=True)
    utilisateur_cible_id: int = Field(index=True)
    utilisateur_cible_nom: str = Field(max_length=120)
    methode: str = Field(max_length=10)
    chemin: str = Field(max_length=240)
    statut_http: int
    date_creation: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        Index("ix_journalactionadmin_admin_date", "admin_id", "date_creation"),
        Index("ix_journalactionadmin_cible_date", "utilisateur_cible_id", "date_creation"),
    )


class BulletinScolaire(SQLModel, table=True):
    """Bulletin officiel d'un élève pour une période et un cours (matière).

    Les notes détaillées restent dans Devoir/RenduDevoir. Le snapshot JSON
    est figé à la publication afin qu'un changement ultérieur de note ne
    réécrive jamais silencieusement un bulletin déjà remis à la famille.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    cours_id: int = Field(foreign_key="cours.id", index=True)
    utilisateur_id: int = Field(foreign_key="utilisateur.id", index=True)
    periode: str = Field(max_length=40)
    appreciation: Optional[str] = Field(default=None, max_length=2000)
    statut: str = Field(default="brouillon", index=True, max_length=16)
    cree_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    publie_par_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id")
    date_creation: datetime = Field(default_factory=datetime.utcnow)
    date_modification: datetime = Field(default_factory=datetime.utcnow)
    date_publication: Optional[datetime] = None
    snapshot_json: str = "{}"

    __table_args__ = (
        UniqueConstraint(
            "cours_id", "utilisateur_id", "periode",
            name="uq_bulletinscolaire_cours_eleve_periode",
        ),
        CheckConstraint(
            "statut IN ('brouillon', 'publie')",
            name="ck_bulletinscolaire_statut",
        ),
        Index(
            "ix_bulletinscolaire_cours_periode_statut",
            "cours_id", "periode", "statut",
        ),
        Index(
            "ix_bulletinscolaire_eleve_statut_publication",
            "utilisateur_id", "statut", "date_publication",
        ),
    )


class BulletinScolaireEvenement(SQLModel, table=True):
    """Journal d'audit des créations, modifications et publications de bulletins.

    Les événements de réouverture conservent le snapshot qui était publié
    avant toute correction ; le document original reste donc retraçable.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    bulletin_id: int = Field(foreign_key="bulletinscolaire.id", index=True)
    acteur_id: Optional[int] = Field(default=None, foreign_key="utilisateur.id", index=True)
    action: str = Field(max_length=20, index=True)
    details_json: str = "{}"
    date_evenement: datetime = Field(default_factory=datetime.utcnow, index=True)

    __table_args__ = (
        CheckConstraint(
            "action IN ('creation', 'modification', 'publication', 'reouverture')",
            name="ck_bulletinscolaireevenement_action",
        ),
    )
