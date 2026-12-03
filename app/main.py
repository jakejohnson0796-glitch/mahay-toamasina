"""
Point d'entree de MITARIDALA.

Lancer avec :  uvicorn app.main:app --reload
(depuis la racine du projet, apres avoir installe requirements.txt)
"""
import asyncio
import os
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from fastapi import FastAPI, Request, Depends
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from .templating import templates
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from sqlmodel import Session, select, func

from .config import parametres
from .database import executer_migrations, engine, get_session
from .models import Faculte, Universite, Mention, Filiere, CercleEtude, StatutCercle, Document, StatutDocument, TentativeQuiz
from .routers import auth_router, documents_router, sponsoring_router, cercles_router, abonnement_router, dashboard_router, repetiteur_router, quiz_router, jeu_cerebral_router, admin_router, admin_referentiel_router, admin_scolaire_router, tuteur_router, classe_router, classe_interactions_router, faq_router, feedback_router, academique_router, mode_emploi_router, notifications_router, revisions_router, gamification_router, onboarding_router, legal_router, scolaire_router, catalogue_scolaire_router, institution_router, suivi_academique_router, famille_router, bulletin_router, opportunites_router, harmonisation_router, programmes_officiels_router, formation_router
from .security_headers import EnTetesSecuriteMiddleware
from .static_cache import VersionedStaticAssetCacheMiddleware
from .request_limits import RequestSizeLimitMiddleware
from .admin_security import AdminActionConfirmationMiddleware
from .force_password_change import ForcePasswordChangeMiddleware
from .production_guard import valider_configuration_production
from .seed_faq import peupler_faq_initiale
from .admin_init import assurer_compte_admin
from .formation_seed import semer_catalogue_initial
from .cercles_referentiel import assurer_cercles_referentiel
from .cercles_scolaires import assurer_cercles_scolaires
from .referentiel_reconciliation import reconcilier
from scripts.dedupliquer_cercles_nationaux import deduplicquer as deduplicquer_cercles_nationaux
from scripts.import_academic_data import importer as importer_referentiel_academique
from .auth import utilisateur_courant
from . import ai_worker, jeux_classiques_router

BASE_DIR = Path(__file__).resolve().parent

def _configuration_documentation(environnement: str) -> dict[str, str | None]:
    """Expose OpenAPI/Swagger uniquement hors production."""
    if (environnement or "").strip().lower() == "production":
        return {"docs_url": None, "redoc_url": None, "openapi_url": None}
    return {"docs_url": "/docs", "redoc_url": "/redoc", "openapi_url": "/openapi.json"}


app = FastAPI(
    title="MITARIDALA — Madagascar",
    **_configuration_documentation(parametres.environnement),
)

# --- Garde-fou : refuse de demarrer en production avec la cle de demo ---
# Un secret par defaut connu de tous (present dans .env.example, donc
# visible sur GitHub) permettrait a n'importe qui de forger un cookie de
# session valide pour n'importe quel compte, y compris admin, s'il etait
# oublie tel quel sur un vrai deploiement. On echoue bruyamment plutot
# que de demarrer silencieusement dans un etat dangereux.
# Render est toujours un déploiement exposé : refuser explicitement un mode
# de développement, même si une variable mal configurée tente de le forcer.
if os.getenv("RENDER", "").strip().lower() == "true" and parametres.environnement.strip().lower() != "production":
    raise RuntimeError("ENVIRONNEMENT doit être 'production' sur Render. Démarrage refusé pour éviter des cookies non sécurisés.")

if parametres.environnement == "production" and parametres.session_secret_key == "a-changer-en-production":
    raise RuntimeError(
        "SESSION_SECRET_KEY est encore la valeur de demo alors que "
        "ENVIRONNEMENT=production. Genere une vraie valeur (python -c "
        "\"import secrets; print(secrets.token_hex(32))\") et definis-la "
        "dans les variables d'environnement de l'hebergeur avant de redeployer."
    )

# La protection des actions admin doit s'executer APRES SessionMiddleware
# afin de pouvoir lire request.session. Comme Starlette execute les middlewares
# ajoutes en dernier en premier, on enregistre donc AdminActionConfirmation
# avant SessionMiddleware.
app.add_middleware(AdminActionConfirmationMiddleware)
# Le garde-fou est placé sous SessionMiddleware pour pouvoir lire la session.
app.add_middleware(ForcePasswordChangeMiddleware)

# Cle de session : lue depuis SESSION_SECRET_KEY (.env) si presente, sinon
# retombe sur la valeur de demo. A REMPLACER avant toute mise en ligne
# reelle (voir .env.example).
app.add_middleware(
    SessionMiddleware,
    secret_key=parametres.session_secret_key,
    # https_only : le navigateur refuse d'envoyer le cookie en clair (HTTP).
    # Desactive seulement en developpement local (ou HTTPS n'est pas
    # configure) ; errone en production sinon toute la protection tombe.
    https_only=parametres.environnement == "production",
    same_site="lax",
    # Session expiree apres 14 jours d'inactivite : limite la fenetre de
    # danger si un cookie est vole (poste partage, appareil perdu...).
    max_age=14 * 24 * 60 * 60,
    session_cookie="__Host-session" if parametres.environnement == "production" else "session",
)
# La limite doit se situer avant le parsing multipart et avant le middleware
# de confirmation admin, tout en conservant les en-têtes de sécurité externes.
app.add_middleware(RequestSizeLimitMiddleware)
app.add_middleware(EnTetesSecuriteMiddleware, https_actif=parametres.environnement == "production")
app.add_middleware(VersionedStaticAssetCacheMiddleware)

# Rejeter les en-têtes Host arbitraires avant qu'ils puissent influencer
# les URLs, cookies, redirections ou contrôles d'origine.
_HOTES_RENDU = {"mitaridala.onrender.com", "mahay-toamasina.onrender.com"}
_HOTES_LOCAUX = {"localhost", "127.0.0.1", "testserver"}


def _construire_hotes_autorises(
    environnement: str,
    url_canonique: str,
    hotes_personnalises: str = "",
) -> list[str]:
    """Construit une liste d'hôtes exacts ; aucun loopback ni joker en production."""
    production = (environnement or "").strip().casefold() == "production"
    autorises = set(_HOTES_RENDU)
    if not production:
        autorises.update(_HOTES_LOCAUX)

    try:
        hote_canonique = urlsplit(url_canonique).hostname
    except ValueError as erreur:
        raise RuntimeError("SEO_CANONICAL_BASE_URL contient un hôte invalide.") from erreur
    if hote_canonique:
        hote_canonique = hote_canonique.casefold()
        if (
            "*" in hote_canonique
            or any(caractere in hote_canonique for caractere in "/\\:@?#")
            or any(caractere.isspace() for caractere in hote_canonique)
        ):
            raise RuntimeError("SEO_CANONICAL_BASE_URL doit désigner un nom d'hôte exact.")
        if production and (
            hote_canonique in _HOTES_LOCAUX
            or hote_canonique.endswith(".localhost")
            or hote_canonique == "::1"
        ):
            raise RuntimeError("SEO_CANONICAL_BASE_URL ne peut pas désigner une adresse locale en production.")
        autorises.add(hote_canonique)

    for valeur in (hotes_personnalises or "").split(","):
        hote = valeur.strip().casefold()
        if not hote:
            continue
        # TRUSTED_HOSTS accepte des noms exacts, pas des URL, ports ou jokers.
        if (
            "*" in hote
            or any(caractere in hote for caractere in "/\\:@?#")
            or any(caractere.isspace() for caractere in hote)
        ):
            raise RuntimeError(
                "TRUSTED_HOSTS doit contenir uniquement des noms d'hôte exacts séparés par des virgules."
            )
        if production and hote in _HOTES_LOCAUX:
            raise RuntimeError("TRUSTED_HOSTS ne peut pas autoriser localhost en production.")
        autorises.add(hote)

    return sorted(autorises)


app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=_construire_hotes_autorises(
        parametres.environnement,
        parametres.seo_canonical_base_url,
        os.getenv("TRUSTED_HOSTS", ""),
    ),
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

app.include_router(auth_router.router)
app.include_router(documents_router.router)
app.include_router(harmonisation_router.router)
app.include_router(sponsoring_router.router)
app.include_router(cercles_router.router)
app.include_router(abonnement_router.router)
app.include_router(dashboard_router.router)
app.include_router(repetiteur_router.router)
app.include_router(formation_router.router)
app.include_router(quiz_router.router)
app.include_router(jeu_cerebral_router.router)
app.include_router(jeux_classiques_router.router)
app.include_router(admin_router.router)
app.include_router(admin_referentiel_router.router)
app.include_router(admin_scolaire_router.router)
app.include_router(programmes_officiels_router.router)
app.include_router(institution_router.router)
app.include_router(tuteur_router.router)
app.include_router(classe_router.router)
app.include_router(classe_interactions_router.router)
app.include_router(suivi_academique_router.router)
app.include_router(famille_router.router)
app.include_router(bulletin_router.router)
app.include_router(faq_router.router)
app.include_router(feedback_router.router)
app.include_router(academique_router.router)
app.include_router(scolaire_router.router)
app.include_router(catalogue_scolaire_router.router)
app.include_router(mode_emploi_router.router)
app.include_router(notifications_router.router)
app.include_router(revisions_router.router)
app.include_router(gamification_router.router)
app.include_router(onboarding_router.router)
app.include_router(legal_router.router)
app.include_router(opportunites_router.router)

# FastAPI copie les routes d'un APIRouter au moment de include_router().
# Certains imports croisés enregistrent tardivement des routes après cette copie.
# On synchronise les routeurs concernés en réutilisant les APIRoute déjà construites :
# leurs dépendances (dont verifier_csrf), validations et paramètres restent intacts.
def _synchroniser_routes_tardives(*routeurs) -> None:
    routes_montees = {
        (
            getattr(_route, "path", None),
            frozenset(getattr(_route, "methods", None) or ()),
        )
        for _route in app.router.routes
        if getattr(_route, "methods", None)
    }
    for _routeur in routeurs:
        for _route in _routeur.routes:
            _methodes = frozenset(getattr(_route, "methods", None) or ())
            _chemin = getattr(_route, "path", None)
            if not _chemin or not _methodes:
                continue
            _cle = (_chemin, _methodes)
            if _cle not in routes_montees:
                app.router.routes.append(_route)
                routes_montees.add(_cle)


# Les routeurs d'authentification, de documents et de notifications peuvent
# recevoir des routes après include_router() via des imports croisés. La CI
# vérifie que les mutations sensibles sont réellement exposées avec CSRF.
_synchroniser_routes_tardives(
    auth_router.router,
    documents_router.router,
    notifications_router.router,
)


def _masquer_mot_de_passe(url: str) -> str:
    """Renvoie l'URL de connexion avec le mot de passe remplace par ****,
    pour affichage dans les logs. Utilise urllib.parse (plutot qu'un
    decoupage manuel sur '@'/':') car un mot de passe peut lui-meme
    contenir '@', ':' ou d'autres caracteres speciaux — un decoupage
    naif peut alors soit laisser une partie du mot de passe en clair,
    soit tronquer le nom d'utilisateur/le schema par erreur."""
    morceaux = urlsplit(url)
    if not morceaux.password:
        return url

    identifiants = f"{morceaux.username}:****" if morceaux.username else "****"
    hote = f"{morceaux.hostname}:{morceaux.port}" if morceaux.port else (morceaux.hostname or "")
    netloc_masque = f"{identifiants}@{hote}" if hote else identifiants

    return urlunsplit((morceaux.scheme, netloc_masque, morceaux.path, morceaux.query, morceaux.fragment))


@app.on_event("startup")
async def au_demarrage() -> None:
    # En production, bloque explicitement les configurations qui perdraient
    # les donnees ou qui permettraient de forger les sessions.
    valider_configuration_production(parametres)

    # --- DEBUG : affiche clairement quelle base de donnees est utilisee ---
    url_affichee = _masquer_mot_de_passe(parametres.database_url)

    if url_affichee.startswith("sqlite"):
        print(f"[DEBUG DATABASE] SQLite local utilise : {url_affichee}")
        print("[DEBUG DATABASE] Si tu attendais Supabase, verifie que DATABASE_URL")
        print("[DEBUG DATABASE] est bien rempli dans .env ET que le serveur a ete")
        print("[DEBUG DATABASE] completement redemarre (Ctrl+C puis relance, pas juste --reload).")
    else:
        print(f"[DEBUG DATABASE] Connexion Postgres/Supabase visee : {url_affichee}")

    # --- Connexion + migrations Alembic, avec erreur explicite si echec ---
    try:
        executer_migrations()
        print("[DEBUG DATABASE] Migrations Alembic appliquees — connexion OK.")
    except Exception as erreur:
        print("=" * 70)
        print("[ERREUR DATABASE] Impossible de se connecter / creer les tables.")
        print(f"[ERREUR DATABASE] Type : {type(erreur).__name__}")
        print(f"[ERREUR DATABASE] Detail : {erreur}")
        print("=" * 70)
        raise  # on relance l'erreur pour que uvicorn plante au lieu de demarrer silencieusement en mode degrade

    # Les migrations restent synchrones : le schema doit etre pret avant que
    # l'application serve des donnees. Le remplissage/maintenance peut en
    # revanche etre effectue apres le boot, dans un thread, afin que Render
    # puisse atteindre le serveur et valider son health check sans attendre
    # l'import du referentiel, le seed et la maintenance des cercles.
    print("[DEBUG DATABASE] Migrations OK — lancement de l'initialisation des donnees en arriere-plan.")
    app.state.initialisation_etat = "en_cours"
    app.state.initialisation_etape = "en_attente"
    initialisation = asyncio.create_task(asyncio.to_thread(_initialiser_donnees_apres_demarrage))
    app.state.initialisation_donnees = initialisation

    def _notifier_fin_initialisation(tache: asyncio.Task) -> None:
        try:
            tache.result()
        except asyncio.CancelledError:
            app.state.initialisation_etat = "annulee"
        except Exception as erreur_initialisation:
            app.state.initialisation_etat = "erreur"
            if not str(getattr(app.state, "initialisation_etape", "")).startswith("erreur:"):
                app.state.initialisation_etape = "erreur:initialisation"
            print(
                "[ERREUR DATABASE] Initialisation des donnees en arriere-plan "
                f"echouee : {type(erreur_initialisation).__name__}: {erreur_initialisation}",
                flush=True,
            )
        else:
            app.state.initialisation_etat = "ok"
            app.state.initialisation_etape = "terminee"
            print("[DEBUG DATABASE] Initialisation des donnees terminee.", flush=True)

    initialisation.add_done_callback(_notifier_fin_initialisation)

    # Render Free ne fournit pas de Background Worker gratuit. Lorsque Redis
    # est configure, la boucle IA tourne donc dans un thread interne au Web
    # service. Les appels IA restent hors de la boucle asyncio HTTP, tandis
    # que Redis absorbe les rafales et PostgreSQL reste le filet de securite.
    if parametres.redis_url:
        arret_worker = threading.Event()
        worker_ia = threading.Thread(
            target=ai_worker.boucle_worker,
            args=(arret_worker,),
            name="ai-worker-inline",
            daemon=True,
        )
        worker_ia.start()
        app.state.ai_worker_stop = arret_worker
        app.state.ai_worker_thread = worker_ia
        print(
            "[DEBUG AI QUEUE] Worker IA integre au Web demarre — "
            f"redis=True cle={ai_worker.ai_queue.CLE_FILE_REDIS}."
        )
    else:
        app.state.ai_worker_stop = None
        app.state.ai_worker_thread = None
        print(
            "[DEBUG AI QUEUE] Redis absent — worker IA integre desactive "
            "(fallback SQL disponible uniquement si lance manuellement)."
        )

    (BASE_DIR.parent / "uploads").mkdir(exist_ok=True)
    print("[DEBUG DATABASE] Demarrage HTTP pret.")

@app.on_event("shutdown")
async def arreter_worker_ia() -> None:
    """Arrete proprement le worker IA embarque avant l'extinction du Web."""
    arret_worker = getattr(app.state, "ai_worker_stop", None)
    if arret_worker is not None:
        arret_worker.set()

    thread = getattr(app.state, "ai_worker_thread", None)
    if thread is not None and thread.is_alive():
        await asyncio.to_thread(thread.join, 20)
        if thread.is_alive():
            print("[DEBUG AI QUEUE] Worker IA encore actif apres 20s; arret du Web.")
        else:
            print("[DEBUG AI QUEUE] Worker IA arrete proprement.")


def _executer_etape_initialisation(nom: str, action):
    """Journalise une étape de maintenance avec durée, sans exposer de données."""
    debut = time.monotonic()
    app.state.initialisation_etape = nom
    print(f"[INIT DATA] Debut etape: {nom}", flush=True)
    try:
        resultat = action()
    except Exception as erreur:
        duree = time.monotonic() - debut
        app.state.initialisation_etape = f"erreur:{nom}"
        print(
            f"[INIT DATA] Echec etape: {nom} apres {duree:.1f}s "
            f"({type(erreur).__name__})",
            flush=True,
        )
        raise
    duree = time.monotonic() - debut
    app.state.initialisation_etape = f"terminee:{nom}"
    print(f"[INIT DATA] Fin etape: {nom} duree={duree:.1f}s", flush=True)
    return resultat


def _initialiser_donnees_apres_demarrage() -> None:
    debut_total = time.monotonic()
    app.state.initialisation_etape = "demarrage"
    print("[INIT DATA] Initialisation des donnees demarree.", flush=True)
    print("[DEBUG DATABASE] Verification des donnees initiales...", flush=True)
    with Session(engine) as session:
        # Le referentiel academique national est synchronise a chaque premier
        # lancement et a chaque redemarrage si la source versionnee est presente.
        # Cela vaut aussi pour SQLite local : un nouveau lancement doit partir
        # directement sur la couverture nationale.
        # Le JSON versionne est la source exacte et reproductible du
        # referentiel Toamasina (utilisee aussi par le smoke test PostgreSQL).
        # Le classeur XLSX reste un fallback pour les environnements qui
        # n'ont pas encore le fichier JSON.
        candidats_referentiel = [
            BASE_DIR.parent / "mahay_toamasina_referentiel_source.json",
            BASE_DIR.parent / "mahay_universites_mentions_filieres_recensement.xlsx",
        ]
        chemin_referentiel = next(
            (chemin for chemin in candidats_referentiel if chemin.exists()),
            None,
        )
        if chemin_referentiel is not None:
            try:
                rapport_referentiel = _executer_etape_initialisation(
                    "import_referentiel",
                    lambda: importer_referentiel_academique(str(chemin_referentiel)),
                )
                print(
                    "[DEBUG ACADEMIQUE] Referentiel national synchronise — "
                    f"source={chemin_referentiel.name}, "
                    f"{len(rapport_referentiel.domaines_crees)} nouveau(x) domaine(s), "
                    f"{len(rapport_referentiel.domaines_canonicalises)} variante(s) de domaine fusionnée(s), "
                    f"{len(rapport_referentiel.mentions_domaine_rattache)} rattachement(s) nouveau(x) et "
                    f"{len(rapport_referentiel.mentions_domaine_reaffectees)} corrigé(s) Mention→Domaine, "
                    f"{len(rapport_referentiel.mentions_domaine_ambigu)} mention(s) encore ambigüe(s), "
                    f"{len(rapport_referentiel.filieres_creees)} filiere(s) creee(s), "
                    f"{rapport_referentiel.programmes_crees} offre(s) creee(s)."
                )
            except Exception as erreur_referentiel:
                print(
                    "[ERREUR ACADEMIQUE] Synchronisation du referentiel national "
                    f"impossible : {type(erreur_referentiel).__name__}: {erreur_referentiel}"
                )
        else:
            print(
                "[DEBUG ACADEMIQUE] Source du referentiel national absente — "
                "synchronisation ignoree."
            )
        _executer_etape_initialisation(
            "faq_initiale", lambda: peupler_faq_initiale(session)
        )
        _executer_etape_initialisation(
            "compte_admin", lambda: assurer_compte_admin(session)
        )
        _executer_etape_initialisation(
            "catalogue_formation",
            lambda: semer_catalogue_initial(session),
        )
        # Apres assurer_compte_admin : un cercle genere automatiquement a
        # besoin d'un createur_id valide (voir cercles_referentiel.py).
        # 1) Répare d'abord les doublons de cercles historiques afin que
        # la fusion des Filiere ci-dessous ne puisse pas heurter l'index
        # national unique.
        # A ce stade, les offres de la source peuvent etre temporairement
        # marquees inactives avant que reconcilier() les reactive. Le pre-
        # nettoyage fusionne les doublons mais ne doit pas archiver les seuls
        # cercles d'un parcours pour cette raison transitoire ; la verification
        # stricte et l'archivage des vraies offres retirees ont lieu apres.
        rapport_dedup_avant = _executer_etape_initialisation(
            "dedoublonnage_cercles_pre",
            lambda: deduplicquer_cercles_nationaux(
                session, verifier_offres_actives=False
            ),
        )
        if rapport_dedup_avant.groupes_fusionnes or rapport_dedup_avant.cercles_archives:
            print(
                "[DEBUG DATABASE] Pré-nettoyage cercles — "
                f"{len(rapport_dedup_avant.groupes_fusionnes)} groupe(s) fusionne(s), "
                f"{len(rapport_dedup_avant.cercles_archives)} cercle(s) archive(s)."
            )

        # 2) Réconciliation stricte de l'offre Toamasina avec la source
        # canonique : fusion des Filiere équivalentes, désactivation des
        # anciennes offres absentes et activation des seules lignes publiables.
        rapport_reconciliation = _executer_etape_initialisation(
            "reconciliation_referentiel",
            lambda: reconcilier(session, str(chemin_referentiel)),
        )
        print(
            "[DEBUG ACADEMIQUE] Réconciliation Toamasina — "
            f"{rapport_reconciliation.offres_activees} offre(s) activée(s), "
            f"{rapport_reconciliation.offres_desactivees} désactivée(s), "
            f"{rapport_reconciliation.filieres_supprimees} doublon(s) supprimé(s), "
            f"{rapport_reconciliation.filieres_fusionnees} fusion(s) de filières."
        )

        # 3) Les identités de tronc commun viennent du référentiel
        # canonique, pas d'une déduction heuristique.
        identites_tronc = rapport_reconciliation.tronc_commun
        nb_cercles_crees = _executer_etape_initialisation(
            "cercles_universitaires",
            lambda: assurer_cercles_referentiel(
                session,
                identites_tronc=identites_tronc,
            ),
        )
        if nb_cercles_crees:
            print(f"[DEBUG DATABASE] {nb_cercles_crees} cercle(s) national/nationaux provisionne(s) automatiquement.")

        # La synchronisation scolaire est distincte de la synchronisation
        # universitaire : elle utilise uniquement les classes/options/matières
        # vérifiées et conserve les cercles manuels avec du contenu ou des membres.
        rapport_cercles_scolaires = _executer_etape_initialisation(
            "cercles_scolaires",
            lambda: assurer_cercles_scolaires(session),
        )
        print(
            "[DEBUG DATABASE] Synchronisation cercles scolaires — "
            f"{rapport_cercles_scolaires['cibles']} cible(s), "
            f"{rapport_cercles_scolaires['crees']} créé(s), "
            f"{rapport_cercles_scolaires['reactives']} réactivé(s), "
            f"{rapport_cercles_scolaires['actualises']} mis à jour, "
            f"{rapport_cercles_scolaires['archives']} archivé(s), "
            f"{rapport_cercles_scolaires['preserves']} préservé(s), "
            f"{rapport_cercles_scolaires['existants']} déjà présent(s)."
        )

        # Fusionne les cercles nationaux "doublons" restants (un par
        # universite au lieu d'un seul, bug historique corrige dans
        # cercles_referentiel.py mais dont les doublons d'AVANT la
        # correction ne se nettoient pas tout seuls — voir
        # scripts/dedupliquer_cercles_nationaux.py). Execute ici, a
        # chaque demarrage plutot qu'a la main via `python -m
        # scripts...`, parce que le plan gratuit de Render ne donne pas
        # d'acces shell pour lancer un script a la demande. Idempotent
        # (un groupe deja fusionne n'est plus retouche), donc sans
        # risque de le rejouer a chaque redemarrage.
        rapport_dedup = _executer_etape_initialisation(
            "dedoublonnage_cercles_final",
            lambda: deduplicquer_cercles_nationaux(session),
        )
        if rapport_dedup.cercles_archives:
            print(
                f"[DEBUG DATABASE] {len(rapport_dedup.cercles_archives)} cercle(s) national/nationaux "
                f"doublon(s) fusionne(s) et archive(s) ({rapport_dedup.membres_reassignes} membre(s) reassigne(s))."
            )
    (BASE_DIR.parent / "uploads").mkdir(exist_ok=True)
    duree_totale = time.monotonic() - debut_total
    app.state.initialisation_etape = "terminee"
    print(
        f"[INIT DATA] Initialisation terminee en {duree_totale:.1f}s.",
        flush=True,
    )
    print("[DEBUG DATABASE] Donnees initiales OK.", flush=True)
    print("[DEBUG DATABASE] Demarrage termine.", flush=True)



@app.get("/sw.js", include_in_schema=False)
def service_worker() -> Response:
    """Sert le worker à la racine pour lui permettre de contrôler toute l'application."""
    contenu = (BASE_DIR / "static" / "sw.js").read_text(encoding="utf-8")
    return PlainTextResponse(
        contenu,
        media_type="application/javascript",
        headers={
            "Cache-Control": "no-cache",
            "Service-Worker-Allowed": "/",
        },
    )


@app.get("/health")
def health() -> dict:
    """Endpoint de liveness rapide : le processus HTTP est vivant."""
    thread = getattr(app.state, "ai_worker_thread", None)
    return {
        "status": "ok",
        "release": parametres.release_commit,
        "renderer": "direct-katex-v3",
        "ai_worker_configured": bool(parametres.redis_url),
        "ai_worker_alive": bool(thread and thread.is_alive()),
        "initialisation_etat": getattr(app.state, "initialisation_etat", "inconnu"),
        "initialisation_etape": getattr(app.state, "initialisation_etape", "inconnu"),
    }


@app.get("/ready")
def readiness() -> Response:
    """Readiness : schema DB migre et initialisation des donnees terminee."""
    etat_initialisation = getattr(app.state, "initialisation_etat", "inconnu")
    etape_initialisation = getattr(app.state, "initialisation_etape", "inconnu")

    try:
        with engine.connect() as connexion:
            connexion.exec_driver_sql("SELECT 1")
    except Exception as erreur:
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "reason": "database_unavailable",
                "initialisation_etat": etat_initialisation,
                "initialisation_etape": etape_initialisation,
                "detail": type(erreur).__name__,
            },
        )

    if etat_initialisation == "erreur":
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "reason": "initialisation_failed",
                "initialisation_etat": etat_initialisation,
                "initialisation_etape": etape_initialisation,
            },
        )

    if etat_initialisation != "ok":
        return JSONResponse(
            status_code=503,
            content={
                "status": "not_ready",
                "reason": "initialisation_in_progress",
                "initialisation_etat": etat_initialisation,
                "initialisation_etape": etape_initialisation,
            },
        )

    return JSONResponse(
        status_code=200,
        content={
            "status": "ready",
            "release": parametres.release_commit,
            "renderer": "direct-katex-v3",
            "initialisation_etat": etat_initialisation,
            "initialisation_etape": etape_initialisation,
        },
    )


@app.get("/google8d625d7edf0d28f9.html", include_in_schema=False)
def google_search_console_verification() -> FileResponse:
    """Sert le fichier exact demandé par Google Search Console à la racine du site."""
    fichier_verification = BASE_DIR.parent / "google8d625d7edf0d28f9.html"
    return FileResponse(fichier_verification, media_type="text/html")


@app.get("/robots.txt", include_in_schema=False)
def robots(request: Request) -> Response:
    """Autorise l'exploration publique et référence le sitemap canonique."""
    base_url = parametres.seo_canonical_base_url.rstrip("/")
    return PlainTextResponse(
        "\n".join([
            "User-agent: *",
            "Allow: /",
            "Disallow: /admin",
            "Disallow: /securite",
            "Disallow: /dashboard",
            "Disallow: /notifications",
            "Disallow: /mes-revisions",
            "Disallow: /abonnement",
            "Disallow: /cercles/*/membres",
            "Disallow: /cercles/*/demandes",
            f"Sitemap: {base_url}/sitemap.xml",
        ]) + "\n"
    )


@app.get("/sitemap.xml", include_in_schema=False)
def sitemap(request: Request) -> Response:
    """Sitemap des seules pages publiques stables de MITARIDALA."""
    base_url = parametres.seo_canonical_base_url.rstrip("/")
    chemins = [
        "/",
        "/a-propos",
        "/universites",
        "/documents",
        "/cercles",
        "/faq",
        "/mode-emploi",
        "/contact",
        "/cadre-legal",
        "/opportunites",
    ]
    lignes = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for chemin in chemins:
        lignes.append(f"  <url><loc>{base_url}{chemin}</loc></url>")
    lignes.append("</urlset>")
    return Response(
        content="\n".join(lignes),
        media_type="application/xml",
    )


@app.get("/")
def accueil(request: Request, session: Session = Depends(get_session)):
    facultes = session.exec(select(Faculte)).all()
    derniers_documents = session.exec(
        select(Document).where(Document.statut == StatutDocument.APPROUVE)
        .order_by(Document.date_upload.desc()).limit(5)
    ).all()

    # Section 9 du brief "Le Phare" : hero a 4 stats (documents,
    # universites, cercles actifs, quiz completes) au lieu de 2.
    nb_universites = session.exec(
        select(func.count()).select_from(Universite).where(Universite.est_active == True)  # noqa: E712
    ).one()
    nb_cercles_actifs = session.exec(
        select(func.count()).select_from(CercleEtude).where(CercleEtude.statut == StatutCercle.ACTIF)
    ).one()
    nb_quiz_completes = session.exec(
        select(func.count()).select_from(TentativeQuiz).where(TentativeQuiz.date_soumission.is_not(None))
    ).one()

    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "facultes": facultes,
            "nb_documents": session.exec(select(func.count()).select_from(Document).where(Document.statut == StatutDocument.APPROUVE)).one(),
            "derniers_documents": derniers_documents,
            "nb_universites": nb_universites,
            "nb_cercles_actifs": nb_cercles_actifs,
            "nb_quiz_completes": nb_quiz_completes,
            "utilisateur": utilisateur_courant(request, session),
        },
    )


@app.get("/a-propos")
def a_propos(request: Request, session: Session = Depends(get_session)):
    nb_universites = session.exec(select(func.count()).select_from(Universite).where(Universite.est_active == True)).one()
    return templates.TemplateResponse(
        request, "a_propos.html",
        {"nb_universites": nb_universites, "utilisateur": utilisateur_courant(request, session)},
    )


@app.get("/universites")
def universites(request: Request, session: Session = Depends(get_session)):
    # Donnees reelles deja en base — aucune universite, faculte ou
    # filiere n'est inventee pour cette page. Reflete le referentiel
    # academique national (Universite -> Faculte -> Filiere -> Mention),
    # a l'echelle de Madagascar.
    toutes_universites = session.exec(select(Universite).where(Universite.est_active == True)).all()  # noqa: E712
    toutes_facultes = session.exec(select(Faculte)).all()
    toutes_filieres = session.exec(select(Filiere)).all()
    mentions_par_id = {m.id: m for m in session.exec(select(Mention)).all()}

    facultes_par_universite: dict[int, list] = {}
    for faculte in toutes_facultes:
        facultes_par_universite.setdefault(faculte.universite_id, []).append(faculte)

    filieres_par_faculte: dict[int, list] = {}
    for filiere in toutes_filieres:
        filieres_par_faculte.setdefault(filiere.faculte_id, []).append(filiere)

    universites_info = []
    for u in toutes_universites:
        facultes = facultes_par_universite.get(u.id, [])
        nb_filieres = sum(len(filieres_par_faculte.get(f.id, [])) for f in facultes)
        universites_info.append({
            "universite": u,
            "facultes": [
                {"faculte": f, "filieres": filieres_par_faculte.get(f.id, [])}
                for f in facultes
            ],
            "nb_filieres": nb_filieres,
        })

    return templates.TemplateResponse(
        request,
        "universites.html",
        {
            "universites_info": universites_info,
            "mentions_par_id": mentions_par_id,
            "utilisateur": utilisateur_courant(request, session),
        },
    )


@app.get("/contact")
def contact(request: Request, session: Session = Depends(get_session)):
    return templates.TemplateResponse(request, "contact.html", {"utilisateur": utilisateur_courant(request, session)})