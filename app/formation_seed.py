"""Initialisation idempotente du catalogue du Centre de formation."""

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from .models import RoleUtilisateur, Utilisateur
from .models_formation import FormationCours, FormationLecon, FormationModule
from .formation_catalogue import CATALOGUE_INITIAL


_CHAMPS_COURS = (
    "categorie",
    "titre",
    "matiere",
    "langue",
    "niveau",
    "description",
    "objectifs",
    "mode_accompagnement",
)


def _appliquer_definition(session: Session, cours: FormationCours, definition: dict) -> bool:
    """Synchronise seulement le contenu éditorial, sans modifier statut ni propriétaire.

    La synchronisation est additive : elle crée les nouveaux modules/leçons,
    met à jour ceux qui portent le même ordre, et ne supprime jamais une leçon
    existante susceptible d'avoir une progression associée.
    """
    modifie = False
    for champ in _CHAMPS_COURS:
        valeur = definition.get(champ)
        if valeur is None and champ in {"matiere", "langue"}:
            valeur = None
        elif champ == "mode_accompagnement" and valeur is None:
            valeur = "mixte"
        if getattr(cours, champ) != valeur:
            setattr(cours, champ, valeur)
            modifie = True

    modules_existants = session.exec(
        select(FormationModule)
        .where(FormationModule.cours_id == cours.id)
        .order_by(FormationModule.ordre, FormationModule.id)
    ).all()
    modules_par_ordre = {module.ordre: module for module in modules_existants}

    for ordre_module, definition_module in enumerate(definition["modules"], start=1):
        module = modules_par_ordre.get(ordre_module)
        if module is None:
            module = FormationModule(
                cours_id=cours.id,
                titre=definition_module["titre"],
                description=definition_module["description"],
                ordre=ordre_module,
            )
            session.add(module)
            session.flush()
            modules_par_ordre[ordre_module] = module
            modifie = True

        for champ in ("titre", "description"):
            valeur = definition_module[champ]
            if getattr(module, champ) != valeur:
                setattr(module, champ, valeur)
                modifie = True

        lecons_existantes = session.exec(
            select(FormationLecon)
            .where(FormationLecon.module_id == module.id)
            .order_by(FormationLecon.ordre, FormationLecon.id)
        ).all()
        lecons_par_ordre = {lecon.ordre: lecon for lecon in lecons_existantes}

        for ordre_lecon, (titre, contenu, type_activite, duree) in enumerate(
            definition_module["lecons"], start=1
        ):
            lecon = lecons_par_ordre.get(ordre_lecon)
            if lecon is None:
                lecon = FormationLecon(
                    module_id=module.id,
                    titre=titre,
                    contenu=contenu,
                    type_activite=type_activite,
                    duree_minutes=duree,
                    ordre=ordre_lecon,
                )
                session.add(lecon)
                lecons_par_ordre[ordre_lecon] = lecon
                modifie = True
                continue

            valeurs = {
                "titre": titre,
                "contenu": contenu,
                "type_activite": type_activite,
                "duree_minutes": duree,
            }
            for champ, valeur in valeurs.items():
                if getattr(lecon, champ) != valeur:
                    setattr(lecon, champ, valeur)
                    modifie = True

    return modifie


def semer_catalogue_initial(session: Session) -> int:
    """Ajoute ou enrichit les cinq parcours initiaux, sans publier de cours.

    Un parcours existant n'est actualisé que s'il est encore en attente et
    n'a jamais été validé par un administrateur. Les contenus publiés,
    archivés ou déjà traités restent intacts.
    """
    administrateur = session.exec(
        select(Utilisateur)
        .where(
            Utilisateur.role == RoleUtilisateur.ADMIN,
            Utilisateur.banni.is_(False),
        )
        .order_by(Utilisateur.id)
    ).first()
    if not administrateur:
        return 0

    # Sérialise le seed entre les deux services Render qui partagent la base.
    session.exec(
        select(Utilisateur)
        .where(Utilisateur.id == administrateur.id)
        .with_for_update()
    ).one()

    ajoutes = 0
    actualises = 0

    for definition in CATALOGUE_INITIAL:
        cours = session.exec(
            select(FormationCours).where(
                FormationCours.code_catalogue == definition["code"]
            )
        ).first()

        if cours is None:
            cours = FormationCours(
                code_catalogue=definition["code"],
                categorie=definition["categorie"],
                titre=definition["titre"],
                matiere=definition.get("matiere"),
                langue=definition.get("langue"),
                niveau=definition["niveau"],
                description=definition["description"],
                objectifs=definition["objectifs"],
                mode_accompagnement=definition.get("mode_accompagnement", "mixte"),
                statut="en_attente",
                createur_id=administrateur.id,
            )
            session.add(cours)
            session.flush()
            _appliquer_definition(session, cours, definition)
            ajoutes += 1
            continue

        # Ne jamais remplacer le travail d'un validateur ou le contenu publié.
        if cours.statut != "en_attente" or cours.verifie_par_id is not None:
            continue

        if _appliquer_definition(session, cours, definition):
            actualises += 1

    if ajoutes or actualises:
        try:
            session.commit()
        except IntegrityError:
            # La ligne administrateur sérialise les deux démarrages Render.
            # L'index unique code_catalogue reste le dernier garde-fou.
            session.rollback()
            return 0

    return ajoutes + actualises
