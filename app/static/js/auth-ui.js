/* MITARIDALA — interactions connexion / inscription. */
(function () {
  "use strict";

  function formaterTelephoneLocal(chiffres) {
    // Affiche le format local a 10 chiffres (034 12 345 67) lorsqu'un 0
    // est saisi, tout en conservant le format international historique
    // a 9 chiffres (34 12 345 67) pour les comptes existants.
    if (chiffres.startsWith("0")) {
      return [chiffres.slice(0, 3), chiffres.slice(3, 5), chiffres.slice(5, 8), chiffres.slice(8, 10)]
        .filter(Boolean)
        .join(" ");
    }
    return [chiffres.slice(0, 2), chiffres.slice(2, 4), chiffres.slice(4, 7), chiffres.slice(7, 9)]
      .filter(Boolean)
      .join(" ");
  }

  function initialiserTelephone() {
    document.querySelectorAll("[data-telephone-local]").forEach(function (champLocal) {
      const champCache = document.getElementById(champLocal.dataset.telephoneLocal);
      const formulaire = champLocal.form;
      if (!champCache || !formulaire) return;

      champLocal.addEventListener("input", function () {
        const chiffres = champLocal.value.replace(/\D/g, "").slice(0, 10);
        champLocal.value = formaterTelephoneLocal(chiffres);
      });

      formulaire.addEventListener("submit", function (evenement) {
        const chiffres = champLocal.value.replace(/\D/g, "");
        // Compatibilite : un utilisateur peut saisir son ancien format
        // international de 9 chiffres (34xxxxxxxx) ou le nouveau format
        // local de 10 chiffres incluant le 0 (034xxxxxxxx). Dans les deux
        // cas, on envoie toujours au backend la forme canonique locale.
        if (chiffres.length === 9) {
          champLocal.setCustomValidity("");
          champCache.value = "0" + chiffres;
          return;
        }
        if (chiffres.length === 10 && chiffres.startsWith("0")) {
          champLocal.setCustomValidity("");
          champCache.value = chiffres;
          return;
        }
        evenement.preventDefault();
        champLocal.setCustomValidity("Entrez le numéro complet : 034 12 345 67 ou 34 12 345 67.");
        champLocal.reportValidity();
      });
    });
  }

  function initialiserMotDePasse() {
    document.querySelectorAll("[data-password-target]").forEach(function (bouton) {
      const champ = document.getElementById(bouton.dataset.passwordTarget);
      if (!champ) return;

      bouton.addEventListener("click", function () {
        const visible = champ.type === "text";
        champ.type = visible ? "password" : "text";
        bouton.textContent = visible ? "Voir" : "Masquer";
        bouton.setAttribute("aria-pressed", String(!visible));
        bouton.setAttribute(
          "aria-label",
          visible ? "Afficher le mot de passe" : "Masquer le mot de passe"
        );
      });
    });
  }

  function scoreMotDePasse(valeur) {
    let score = 0;
    if (valeur.length >= 8) score += 1;
    if (valeur.length >= 12) score += 1;
    if (/[A-Z]/.test(valeur) && /[a-z]/.test(valeur)) score += 1;
    if (/\d/.test(valeur) && /[^A-Za-z0-9]/.test(valeur)) score += 1;
    return Math.min(score, 4);
  }

  function initialiserForceMotDePasse() {
    const champ = document.querySelector("[data-password-strength]");
    const meter = document.querySelector("[data-password-meter]");
    const label = document.querySelector("[data-password-label]");
    if (!champ || !meter || !label) return;

    const libelles = {
      0: "Commencez à saisir votre mot de passe.",
      1: "Faible — ajoutez au moins 8 caractères.",
      2: "Correct — ajoutez encore un peu de variété.",
      3: "Solide — votre mot de passe est plus robuste.",
      4: "Très solide."
    };

    function actualiser() {
      const score = scoreMotDePasse(champ.value);
      meter.dataset.score = String(score);
      label.textContent = libelles[score];
    }

    champ.addEventListener("input", actualiser);
    actualiser();
  }

  function initialiserRoleEtProgression() {
    const roleSelect = document.getElementById("role");
    const modeResponsable = document.getElementById("mode_responsable");
    const roleField = document.getElementById("bloc-choix-profil");
    const roleOptions = Array.from(document.querySelectorAll('input[name="role"]'));
    const roleCards = Array.from(document.querySelectorAll(".auth-profile-card"));
    const blocChoixParcours = document.getElementById("bloc-choix-parcours");
    const parcoursOptions = Array.from(document.querySelectorAll('input[name="parcours_initial"]'));
    const blocAcademique = document.getElementById("bloc-academique");
    const cycleSelect = document.getElementById("cycle_education");
    const blocUniversite = document.getElementById("bloc-universite");
    const blocScolaire = document.getElementById("bloc-scolaire");
    const blocCyclesEnseignes = document.getElementById("bloc-cycles-enseignes");
    const champsCyclesEnseignes = Array.from(document.querySelectorAll('input[name="cycles_enseignes"]'));
    const cyclePrincipalHint = document.getElementById("cycle-principal-hint");
    let dernierCyclePrincipal = cycleSelect ? cycleSelect.value : "";
    const nomsCycles = {
      primaire: "Primaire",
      college: "Collège",
      lycee: "Lycée",
      universite: "Université / enseignement supérieur"
    };
    const progress = document.querySelector("[data-auth-progress]");
    if (!roleSelect || !roleOptions.length || !blocAcademique || !progress) return;

    const champsUniversitaires = [
      document.getElementById("universite_id"),
      document.getElementById("composante_id"),
      document.getElementById("mention_id"),
      document.getElementById("niveau")
    ].filter(Boolean);

    const champsScolaires = [
      document.getElementById("niveau_scolaire_id"),
      document.getElementById("option_scolaire_id"),
      document.getElementById("etablissement_scolaire_id")
    ].filter(Boolean);

    const niveauScolaire = document.getElementById("niveau_scolaire_id");
    const optionScolaire = document.getElementById("option_scolaire_id");
    const etablissementScolaire = document.getElementById("etablissement_scolaire_id");
    const champsCompte = [
      document.getElementById("nom"),
      document.getElementById("telephone_local"),
      document.getElementById("mot_de_passe")
    ].filter(Boolean);
    const etapes = Array.from(progress.querySelectorAll("[data-step]"));

    function setEtapeActive(numero) {
      etapes.forEach(function (etape) {
        const valeur = Number(etape.dataset.step);
        etape.classList.toggle("is-active", valeur === numero);
        etape.classList.toggle("is-complete", valeur < numero);
      });
    }

    function compteComplet() {
      return champsCompte.every(function (champ) {
        return champ.value.trim().length > 0;
      });
    }

    function estProfilAvecParcours() {
      const parcoursFormation = roleSelect.value === "etudiant" &&
        parcoursOptions.some(function (option) {
          return option.checked && option.value === "formation";
        });
      return !(modeResponsable && modeResponsable.checked) &&
        (roleSelect.value === "etudiant" || roleSelect.value === "professeur") &&
        !parcoursFormation;
    }

    function profilChoisi() {
      return Boolean(
        (modeResponsable && modeResponsable.checked) ||
        roleOptions.some(function (option) { return option.checked; })
      );
    }

    function actualiserCartesProfil() {
      roleCards.forEach(function (carte) {
        const option = carte.querySelector('input[name="role"]');
        carte.classList.toggle("is-selected", Boolean(option && option.checked));
      });
    }

    function cycleValide() {
      return Boolean(cycleSelect && ["primaire", "college", "lycee", "universite"].includes(cycleSelect.value));
    }

    function academiqueComplete() {
      if (!estProfilAvecParcours()) return true;
      if (!cycleValide()) return false;

      if (cycleSelect.value === "universite") {
        // Un candidat professeur peut déclarer un cycle universitaire sans
        // prétendre être étudiant dans une filière donnée. Si un parcours
        // est commencé, le backend exige toujours qu'il soit cohérent.
        if (
          roleSelect.value === "professeur" &&
          champsUniversitaires.every(function (champ) { return !champ.value.trim(); })
        ) return true;
        return champsUniversitaires.every(function (champ) {
          return champ.value.trim().length > 0 && !champ.disabled;
        });
      }

      // Un élève doit préciser sa classe. Un professeur peut déclarer
      // enseigner au collège/lycée sans devoir choisir une seule classe ;
      // le niveau reste facultatif et sert alors de spécialité indicative.
      if (roleSelect.value === "professeur" && (!niveauScolaire || !niveauScolaire.value)) {
        return !optionScolaire || !optionScolaire.value;
      }
      return Boolean(niveauScolaire && niveauScolaire.value && !niveauScolaire.disabled);
    }

    function actualiser() {
      const estResponsable = Boolean(modeResponsable && modeResponsable.checked);
      const peutChoisirParcours = !estResponsable && roleSelect.value === "etudiant";
      if (!peutChoisirParcours) {
        const parcoursAcademique = parcoursOptions.find(function (option) {
          return option.value === "academique";
        });
        if (parcoursAcademique) parcoursAcademique.checked = true;
      }
      if (blocChoixParcours) blocChoixParcours.hidden = !peutChoisirParcours;
      const profilActif = estProfilAvecParcours();
      if (roleField) roleField.hidden = estResponsable;
      if (roleSelect) roleSelect.disabled = estResponsable;
      roleOptions.forEach(function (option) {
        option.disabled = estResponsable;
        option.required = !estResponsable;
      });
      actualiserCartesProfil();
      const estUniversitaire = profilActif && cycleSelect && cycleSelect.value === "universite";
      const estScolaire = profilActif && cycleSelect && ["primaire", "college", "lycee"].includes(cycleSelect.value);
      const estProfesseur = roleSelect.value === "professeur";
      const cyclePrincipalActuel = cycleSelect ? cycleSelect.value : "";

      // Quand le cycle principal change, l'ancienne sélection n'est pas
      // transférée silencieusement vers la liste des cycles supplémentaires.
      if (dernierCyclePrincipal && dernierCyclePrincipal !== cyclePrincipalActuel) {
        const ancienCycle = champsCyclesEnseignes.find(function (champ) {
          return champ.value === dernierCyclePrincipal;
        });
        if (ancienCycle) ancienCycle.checked = false;
      }
      dernierCyclePrincipal = cyclePrincipalActuel;

      blocAcademique.hidden = !profilActif;
      if (blocCyclesEnseignes) blocCyclesEnseignes.hidden = !estProfesseur;
      champsCyclesEnseignes.forEach(function (champ) {
        const estCyclePrincipal = Boolean(
          estProfesseur && cyclePrincipalActuel && champ.value === cyclePrincipalActuel
        );
        if (estCyclePrincipal) champ.checked = true;
        champ.disabled = !estProfesseur || estCyclePrincipal;
        const libelle = champ.closest("label");
        if (libelle) {
          libelle.classList.toggle("is-cycle-principal", estCyclePrincipal);
        }
      });
      if (cyclePrincipalHint) {
        cyclePrincipalHint.textContent = nomsCycles[cyclePrincipalActuel]
          ? "Cycle principal inclus automatiquement : " + nomsCycles[cyclePrincipalActuel] + "."
          : "Le cycle principal sera inclus automatiquement.";
      }
      if (cycleSelect) {
        cycleSelect.disabled = !profilActif;
        cycleSelect.required = profilActif;
      }
      if (blocUniversite) blocUniversite.hidden = !estUniversitaire;
      if (blocScolaire) blocScolaire.hidden = !estScolaire;

      champsUniversitaires.forEach(function (champ) {
        champ.required = Boolean(estUniversitaire && !estProfesseur);
      });
      if (niveauScolaire) {
        niveauScolaire.required = Boolean(estScolaire && roleSelect.value !== "professeur");
      }
      const labelNiveau = document.querySelector('label[for="niveau_scolaire_id"]');
      if (labelNiveau) {
        labelNiveau.textContent = roleSelect.value === "professeur"
          ? "Niveau enseigné (facultatif)"
          : "Classe (obligatoire)";
      }
      if (optionScolaire) optionScolaire.required = false;
      if (etablissementScolaire) etablissementScolaire.required = false;

      const panneauActuel = document.querySelector("[data-auth-panel].is-current");
      const numeroEtape = Number(panneauActuel && panneauActuel.dataset.authPanel) || 1;
      setEtapeActive(numeroEtape);
    }

    roleSelect.addEventListener("change", actualiser);
    roleOptions.forEach(function (option) {
      option.addEventListener("change", function () {
        if (!option.checked) return;
        roleSelect.value = option.value;
        roleSelect.dispatchEvent(new Event("change", { bubbles: true }));
      });
    });
    if (modeResponsable) modeResponsable.addEventListener("change", actualiser);
    parcoursOptions.forEach(function (option) {
      option.addEventListener("change", actualiser);
    });
    if (cycleSelect) cycleSelect.addEventListener("change", actualiser);
    champsCompte.forEach(function (champ) {
      champ.addEventListener("input", actualiser);
      champ.addEventListener("change", actualiser);
    });
    champsUniversitaires.concat(champsScolaires).forEach(function (champ) {
      champ.addEventListener("change", actualiser);
    });

    const roleSelectionnee = roleOptions.find(function (option) { return option.checked; });
    roleSelect.value = roleSelectionnee ? roleSelectionnee.value : "";
    actualiser();
  }
  function initialiserAssistantEtapes() {
    const formulaire = document.getElementById("formulaire-inscription");
    if (!formulaire) return;

    const panneaux = Array.from(formulaire.querySelectorAll("[data-auth-panel]"));
    const progression = document.querySelector("[data-auth-progress]");
    const statut = document.querySelector("[data-auth-step-status]");
    const titre = document.getElementById("titre-inscription");
    const intro = document.getElementById("auth-step-intro");
    const roleSelect = document.getElementById("role");
    const modeResponsable = document.getElementById("mode_responsable");

    if (panneaux.length !== 4 || !progression || !roleSelect || !titre) return;

    const textes = {
      1: {
        titre: "Quel profil veux-tu créer ?",
        intro: "Choisis ton profil et l’espace que tu souhaites découvrir en premier.",
        statut: "Profil"
      },
      2: {
        titre: "Créons ton compte.",
        intro: "Quelques informations pour sécuriser ton accès à MITARIDALA.",
        statut: "Compte"
      },
      3: {
        titre: "Précisons ton parcours.",
        intro: "Ces informations permettent d’adapter les cours, documents et espaces proposés à ton niveau.",
        statut: "Études"
      },
      4: {
        titre: "Ton espace est presque prêt.",
        intro: "Relis les conditions et confirme la création de ton compte.",
        statut: "Validation"
      }
    };

    let etapeActuelle = 1;
    let etapePrecedenteFinale = 3;

    function parcoursDemande() {
      const option = formulaire.querySelector('input[name="parcours_initial"]:checked');
      return option ? option.value : "academique";
    }

    function profilSelectionne() {
      const option = formulaire.querySelector('input[name="role"]:checked');
      return option ? option.value : roleSelect.value;
    }

    function doitAfficherParcoursAcademique() {
      const estResponsable = Boolean(modeResponsable && modeResponsable.checked);
      const role = profilSelectionne();
      const formation = role === "etudiant" && parcoursDemande() === "formation";
      return !estResponsable && !formation && (role === "etudiant" || role === "professeur");
    }

    function champDansSousSectionMasquee(champ, panneau) {
      let parent = champ.parentElement;
      while (parent && parent !== panneau) {
        if (parent.hidden) return true;
        parent = parent.parentElement;
      }
      return false;
    }

    function validerPanneau(panneau) {
      const champs = Array.from(panneau.querySelectorAll("input, select, textarea"));
      for (const champ of champs) {
        if (!champ.willValidate || champ.disabled || champDansSousSectionMasquee(champ, panneau)) continue;
        if (!champ.checkValidity()) {
          champ.reportValidity();
          champ.focus();
          return false;
        }
      }
      return true;
    }

    function actualiserProgression() {
      const etapes = Array.from(progression.querySelectorAll("[data-step]"));
      etapes.forEach(function (element) {
        const numero = Number(element.dataset.step);
        element.classList.toggle("is-active", numero === etapeActuelle);
        element.classList.toggle("is-complete", numero < etapeActuelle);
        if (numero === etapeActuelle) {
          element.setAttribute("aria-current", "step");
        } else {
          element.removeAttribute("aria-current");
        }
      });
      progression.setAttribute("aria-label", "Étape " + etapeActuelle + " sur 4");
      if (statut) {
        statut.textContent = "Étape " + etapeActuelle + " sur 4 · " + textes[etapeActuelle].statut;
      }
    }

    function afficherEtape(numero, deplacement) {
      if (numero === 3 && !doitAfficherParcoursAcademique()) numero = 4;
      etapeActuelle = Math.min(4, Math.max(1, numero));

      panneaux.forEach(function (panneau) {
        const actif = Number(panneau.dataset.authPanel) === etapeActuelle;
        panneau.hidden = !actif;
        panneau.classList.toggle("is-current", actif);
      });

      titre.textContent = textes[etapeActuelle].titre;
      if (intro) intro.textContent = textes[etapeActuelle].intro;
      actualiserProgression();

      if (deplacement) {
        titre.focus({ preventScroll: true });
        titre.scrollIntoView({
          behavior: window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
          block: "start"
        });
      }
    }

    function avancer() {
      const panneau = panneaux.find(function (element) {
        return Number(element.dataset.authPanel) === etapeActuelle;
      });
      if (!panneau || !validerPanneau(panneau)) return;

      if (etapeActuelle === 1) {
        afficherEtape(2, true);
      } else if (etapeActuelle === 2) {
        etapePrecedenteFinale = doitAfficherParcoursAcademique() ? 3 : 2;
        afficherEtape(doitAfficherParcoursAcademique() ? 3 : 4, true);
      } else if (etapeActuelle === 3) {
        etapePrecedenteFinale = 3;
        afficherEtape(4, true);
      }
    }

    formulaire.querySelectorAll("[data-auth-next]").forEach(function (bouton) {
      bouton.addEventListener("click", avancer);
    });
    formulaire.querySelectorAll("[data-auth-back]").forEach(function (bouton) {
      bouton.addEventListener("click", function () {
        if (etapeActuelle === 4) {
          afficherEtape(etapePrecedenteFinale, true);
        } else {
          afficherEtape(etapeActuelle - 1, true);
        }
      });
    });

    // Entrée passe à l'étape suivante au lieu de soumettre prématurément tout le formulaire.
    formulaire.addEventListener("keydown", function (evenement) {
      if (
        evenement.key === "Enter" &&
        etapeActuelle !== 4 &&
        evenement.target.tagName !== "TEXTAREA" &&
        evenement.target.tagName !== "BUTTON"
      ) {
        evenement.preventDefault();
        avancer();
      }
    });

    // Filet de sécurité : aucune soumission ne peut contourner les étapes côté interface.
    formulaire.addEventListener("submit", function (evenement) {
      if (etapeActuelle !== 4) {
        evenement.preventDefault();
        avancer();
        return;
      }
      const panneauFinal = panneaux.find(function (element) {
        return Number(element.dataset.authPanel) === 4;
      });
      if (!panneauFinal || !validerPanneau(panneauFinal)) {
        evenement.preventDefault();
      }
    });

    formulaire.dataset.wizardEnhanced = "true";
    afficherEtape(1, false);
  }

  function initialiserGaleriePhotos() {
    document.querySelectorAll(".auth-school-scene img[data-fallback-src]").forEach(function (image) {
      image.addEventListener("error", function () {
        const fallback = image.dataset.fallbackSrc;
        if (!fallback || image.dataset.fallbackUsed === "true") return;
        image.dataset.fallbackUsed = "true";
        image.src = fallback;
      }, { once: true });
    });
  }

  function initialiser() {
    initialiserTelephone();
    initialiserMotDePasse();
    initialiserForceMotDePasse();
    initialiserRoleEtProgression();
    initialiserAssistantEtapes();
    initialiserGaleriePhotos();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiser);
  } else {
    initialiser();
  }
})();
