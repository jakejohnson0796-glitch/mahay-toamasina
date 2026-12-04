/* MITARIDALA — assistant d'inscription en quatre étapes.
   Les règles métier et les validations serveur restent dans auth_router.py. */
(function (document) {
  "use strict";

  function initialiserAssistantInscription() {
    const form = document.getElementById("formulaire-inscription");
    if (!form) return;

    const panels = Array.from(form.querySelectorAll("[data-wizard-panel]"));
    const progressItems = Array.from(document.querySelectorAll("[data-auth-progress] [data-step]"));
    const roleSelect = document.getElementById("role");
    const roleOptions = Array.from(form.querySelectorAll('input[name="role"]'));
    const modeResponsable = document.getElementById("mode_responsable");
    const parcoursOptions = Array.from(form.querySelectorAll('input[name="parcours_initial"]'));
    const formationGuide = document.getElementById("auth-formation-guide");
    const validationGuide = document.getElementById("auth-validation-guide");
    const terms = document.getElementById("accepter_conditions");
    const summaryProfile = document.getElementById("auth-recap-profile");
    const summarySpace = document.getElementById("auth-recap-space");
    const accountFields = [
      document.getElementById("nom"),
      document.getElementById("telephone_local"),
      document.getElementById("mot_de_passe")
    ].filter(Boolean);

    if (panels.length !== 4 || !roleSelect || !progressItems.length) return;

    let currentStep = 1;

    function profilChoisi() {
      return Boolean(
        (modeResponsable && modeResponsable.checked) ||
        roleOptions.some(function (option) { return option.checked; })
      );
    }

    function parcoursFormationChoisi() {
      return roleSelect.value === "etudiant" && parcoursOptions.some(function (option) {
        return option.checked && option.value === "formation";
      });
    }

    function parcoursAcademiqueRequis() {
      return roleSelect.value === "professeur" ||
        (roleSelect.value === "etudiant" && !parcoursFormationChoisi());
    }

    function compteValide() {
      return accountFields.every(function (field) {
        return field.value.trim().length > 0 && field.checkValidity();
      });
    }

    function parcoursValide() {
      if (!parcoursAcademiqueRequis()) return true;
      const requiredFields = Array.from(form.querySelectorAll("#bloc-academique [required]"))
        .filter(function (field) { return !field.disabled; });
      return requiredFields.every(function (field) { return field.checkValidity(); });
    }

    function etapeValide(step) {
      if (step === 1) return profilChoisi();
      if (step === 2) return compteValide();
      if (step === 3) return parcoursValide();
      if (step === 4) return Boolean(terms && terms.checked);
      return false;
    }

    function premierChampInvalide(step) {
      if (step === 1) {
        const firstRole = roleOptions.find(function (option) { return !option.disabled; });
        if (firstRole) return firstRole;
      }
      if (step === 2) {
        return accountFields.find(function (field) {
          return !field.value.trim() || !field.checkValidity();
        });
      }
      if (step === 3 && parcoursAcademiqueRequis()) {
        return Array.from(form.querySelectorAll("#bloc-academique [required]")).find(function (field) {
          return !field.disabled && !field.checkValidity();
        });
      }
      if (step === 4 && terms && !terms.checked) return terms;
      return null;
    }

    function actualiserGuidesParcours() {
      const role = roleSelect.value;
      const responsable = Boolean(modeResponsable && modeResponsable.checked);
      if (formationGuide) formationGuide.hidden = !parcoursFormationChoisi();
      if (validationGuide) {
        validationGuide.hidden = !(responsable || role === "repetiteur" || role === "sponsor");
      }
    }

    function actualiserRecapitulatif() {
      if (summaryProfile) {
        if (modeResponsable && modeResponsable.checked) {
          summaryProfile.textContent = "Parent / responsable légal";
        } else {
          const selected = roleOptions.find(function (option) { return option.checked; });
          const label = selected ? selected.closest("label") : null;
          const strong = label ? label.querySelector("strong") : null;
          summaryProfile.textContent = strong ? strong.textContent.trim() : "—";
        }
      }
      if (summarySpace) {
        let value = "Accès après validation";
        if (modeResponsable && modeResponsable.checked) {
          value = "Espace famille · vérification";
        } else if (parcoursFormationChoisi()) {
          value = "Centre de formation";
        } else if (roleSelect.value === "etudiant" || roleSelect.value === "professeur") {
          value = "Parcours scolaire et universitaire";
        }
        summarySpace.textContent = value;
      }
    }

    function rendreEtape() {
      panels.forEach(function (panel) {
        const active = Number(panel.dataset.wizardPanel) === currentStep;
        panel.hidden = !active;
        panel.setAttribute("aria-hidden", active ? "false" : "true");
      });

      progressItems.forEach(function (item) {
        const number = Number(item.dataset.step);
        const active = number === currentStep;
        item.classList.toggle("is-active", active);
        item.classList.toggle("is-complete", number < currentStep && etapeValide(number));
        if (active) item.setAttribute("aria-current", "step");
        else item.removeAttribute("aria-current");
      });

      panels.forEach(function (panel) {
        const number = Number(panel.dataset.wizardPanel);
        const prev = panel.querySelector("[data-wizard-prev]");
        const next = panel.querySelector("[data-wizard-next]");
        if (prev) prev.hidden = number === 1;
        if (next) {
          next.hidden = number === 4;
          next.disabled = !etapeValide(number);
        }
      });

      const submit = form.querySelector('button[type="submit"]');
      if (submit) submit.disabled = !(currentStep === 4 && etapeValide(4));

      actualiserGuidesParcours();
      actualiserRecapitulatif();
      form.dataset.wizardStep = String(currentStep);
    }

    function allerAEtape(step, focus) {
      if (step > currentStep && !etapeValide(currentStep)) {
        const invalid = premierChampInvalide(currentStep);
        if (invalid) {
          if (typeof invalid.reportValidity === "function") invalid.reportValidity();
          invalid.focus();
        }
        rendreEtape();
        return false;
      }
      currentStep = Math.max(1, Math.min(4, step));
      rendreEtape();
      if (focus) {
        const panel = panels.find(function (item) {
          return Number(item.dataset.wizardPanel) === currentStep;
        });
        const heading = panel && panel.querySelector(".auth-wizard-panel-heading h3");
        if (heading) {
          heading.setAttribute("tabindex", "-1");
          heading.focus({preventScroll:true});
        }
        const pane = document.querySelector(".auth-form-pane");
        if (pane) pane.scrollIntoView({behavior:"smooth", block:"start"});
      }
      return true;
    }

    form.querySelectorAll("[data-wizard-next]").forEach(function (button) {
      button.addEventListener("click", function () {
        const panel = button.closest("[data-wizard-panel]");
        const number = Number(panel && panel.dataset.wizardPanel);
        allerAEtape(number + 1, true);
      });
    });

    form.querySelectorAll("[data-wizard-prev]").forEach(function (button) {
      button.addEventListener("click", function () {
        const panel = button.closest("[data-wizard-panel]");
        const number = Number(panel && panel.dataset.wizardPanel);
        allerAEtape(number - 1, true);
      });
    });

    form.addEventListener("input", rendreEtape);
    form.addEventListener("change", rendreEtape);

    form.addEventListener("submit", function (event) {
      if (currentStep !== 4) {
        event.preventDefault();
        if (etapeValide(currentStep)) allerAEtape(currentStep + 1, true);
        else {
          const invalid = premierChampInvalide(currentStep);
          if (invalid && typeof invalid.reportValidity === "function") invalid.reportValidity();
        }
        return;
      }
      if (!etapeValide(4)) {
        event.preventDefault();
        const invalid = premierChampInvalide(4);
        if (invalid) invalid.focus();
      }
    });

    form.addEventListener("invalid", function (event) {
      const panel = event.target && event.target.closest("[data-wizard-panel]");
      if (!panel) return;
      const step = Number(panel.dataset.wizardPanel);
      if (step && step !== currentStep) {
        currentStep = step;
        rendreEtape();
      }
    }, true);

    allerAEtape(1, false);
  }

  if (document.readyState === "complete") {
    initialiserAssistantInscription();
  } else {
    document.addEventListener("DOMContentLoaded", initialiserAssistantInscription, {once:true});
  }
})(document);
