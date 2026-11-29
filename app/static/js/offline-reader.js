(function () {
  "use strict";

  var DB_NAME = "mitaridala-offline", DB_VERSION = 1, STORE = "cours";
  var title = document.getElementById("offline-title");
  var meta = document.getElementById("offline-meta");
  var status = document.getElementById("offline-status");
  var content = document.getElementById("offline-content");
  var langueCourante = "fr";

  var TEXTES = {
    fr: {
      library: "Mes cours hors connexion", libraryReadOnly: "Bibliothèque locale · lecture seule",
      openCourse: "Ouvrir le cours", backLibrary: "← Mes cours hors connexion",
      unavailableStorage: "Stockage hors connexion indisponible.",
      courseMissing: "Cours non disponible",
      courseMissingText: "Ce cours n'a pas été téléchargé sur cet appareil ou son pack a été supprimé.",
      expired: "Pack expiré", expiredText: "Ce téléchargement a expiré après quatorze jours. Reconnecte-toi pour le renouveler.",
      saved: "Pack enregistré le", expires: "expiration le", intro: "Présentation du cours",
      objectives: "Objectifs pédagogiques", sessions: "Séances", assignments: "Devoirs et consignes",
      noItems: "Aucun élément enregistré.", state: "État", created: "Créée le",
      due: "À rendre avant le", scale: "Barème", coefficient: "Coefficient",
      closed: "Devoir clôturé", revisionSheets: "Tes fiches de révision personnelles",
      summary: "Résumé", goals: "Objectifs", concepts: "Notions à connaître",
      examples: "Exemple", commonErrors: "Erreurs fréquentes", why: "Pourquoi",
      avoid: "Comment les éviter", tools: "Outils à retenir", exercises: "Exercices",
      difficulty: "Difficulté", hint: "Indice", correction: "Correction",
      pointsToReview: "Points à retravailler", revisionPlan: "Plan de révision",
      selfCheck: "Vérifie ta compréhension", answer: "Réponse", sourceLimits: "Limites des sources",
      savedAt: "Enregistré le", available: "cours disponible(s) hors connexion.",
      expiryNote: "Les packs expirent après quatorze jours.", expiredPlural: "Tes téléchargements ont expiré. Reconnecte-toi pour les renouveler.",
      none: "Aucun cours enregistré. Connecte-toi, ouvre un cours et choisis « Enregistrer pour le hors connexion ».",
      noAccount: "Aucun compte récent n'est disponible sur cet appareil. Reconnecte-toi, puis enregistre tes cours.",
      someMissing: " Certains éléments anciens ne sont pas inclus.", revisionCount: " fiche(s) de révision personnelle incluse(s).",
      appName: "Cours hors connexion — MITARIDALA", offlineLabel: "Lecture hors connexion",
       kicker: "Mon espace d'apprentissage",
       footerNote: "Ce contenu est une copie locale en lecture seule. Les séances en direct, notes, présences, quiz notés et dépôts de devoirs nécessitent une connexion.",
       footerLibrary: "Bibliothèque de cours hors connexion"
    },
    mg: {
      library: "Ny lesoko tsy mila Internet", libraryReadOnly: "Tahiry eto amin'ity fitaovana ity · vakiana ihany",
      openCourse: "Sokafy ny lesona", backLibrary: "← Ny lesoko tsy mila Internet",
      unavailableStorage: "Tsy misy ny fitahirizana tsy mila Internet.",
      courseMissing: "Tsy hita ny lesona",
      courseMissingText: "Tsy nalaina teto amin'ity fitaovana ity ity lesona ity na efa nesorina ny rakitra.",
      expired: "Tapitra ny fe-potoana", expiredText: "Tapitra taorian'ny efatra ambin'ny folo andro ity rakitra ity. Mifandraisa amin'ny Internet mba hanavao azy.",
      saved: "Voatahiry tamin'ny", expires: "tapitra amin'ny", intro: "Fampahafantarana ny lesona",
      objectives: "Tanjona amin'ny fianarana", sessions: "Fivoriana", assignments: "Asa sy toromarika",
      noItems: "Tsy misy zavatra voatahiry.", state: "Toe-javatra", created: "Noforonina tamin'ny",
      due: "Alefa alohan'ny", scale: "Isa ambony indrindra", coefficient: "Lanjany",
      closed: "Nakatona ny asa", revisionSheets: "Taratasy famerenanao manokana",
      summary: "Famintinana", goals: "Tanjona", concepts: "Hevitra tokony ho fantatra",
      examples: "Ohatra", commonErrors: "Fahadisoana fahita", why: "Antony",
      avoid: "Fomba hisorohana", tools: "Fitaovana hotadidina", exercises: "Fanazaran-tena",
      difficulty: "Haavon'ny fahasarotana", hint: "Torohevitra", correction: "Fanitsiana",
      pointsToReview: "Hevitra mbola mila averina", revisionPlan: "Drafitra famerenana",
      selfCheck: "Hamarino ny fahazoanao", answer: "Valiny", sourceLimits: "Fetra amin'ny loharano",
      savedAt: "Voatahiry tamin'ny", available: "lesona azo vakiana tsy mila Internet.",
      expiryNote: "Tapitra ny rakitra rehefa afaka efatra ambin'ny folo andro.", expiredPlural: "Tapitra ny fe-potoan'ny rakitrao. Mifandraisa amin'ny Internet mba hanavao azy.",
      none: "Tsy misy lesona voatahiry. Midira, sokafy ny lesona iray ary safidio ny hoe « Tehirizo tsy mila Internet ».",
      noAccount: "Tsy misy kaonty nampiasaina farany amin'ity fitaovana ity. Midira ary tehirizo ny lesonao.",
      someMissing: " Misy zavatra taloha tsy tafiditra.", revisionCount: " taratasy famerenana manokana tafiditra.",
      appName: "Lesona tsy mila Internet — MITARIDALA", offlineLabel: "Famakiana tsy mila Internet",
       kicker: "Toerana fianarako",
       footerNote: "Dika voatahiry eto amin'ny fitaovana ity ary vakiana ihany. Mila Internet ny fampianarana mivantana, naoty, fanatrehana, fanadinana misy naoty ary fandefasana asa.",
       footerLibrary: "Tahiry lesona tsy mila Internet"
    },
    en: {
      library: "My offline courses", libraryReadOnly: "Local library · read only",
      openCourse: "Open course", backLibrary: "← My offline courses",
      unavailableStorage: "Offline storage is unavailable.",
      courseMissing: "Course unavailable",
      courseMissingText: "This course was not downloaded on this device or its pack has been deleted.",
      expired: "Pack expired", expiredText: "This download expired after fourteen days. Reconnect to renew it.",
      saved: "Pack saved on", expires: "expires on", intro: "Course overview",
      objectives: "Learning objectives", sessions: "Sessions", assignments: "Assignments and instructions",
      noItems: "No items saved.", state: "Status", created: "Created on",
      due: "Due before", scale: "Maximum score", coefficient: "Coefficient",
      closed: "Assignment closed", revisionSheets: "Your personal revision sheets",
      summary: "Summary", goals: "Objectives", concepts: "Key concepts",
      examples: "Example", commonErrors: "Common mistakes", why: "Why",
      avoid: "How to avoid them", tools: "Key tools", exercises: "Exercises",
      difficulty: "Difficulty", hint: "Hint", correction: "Solution",
      pointsToReview: "Topics to review", revisionPlan: "Revision plan",
      selfCheck: "Check your understanding", answer: "Answer", sourceLimits: "Source limitations",
      savedAt: "Saved on", available: "course(s) available offline.",
      expiryNote: "Packs expire after fourteen days.", expiredPlural: "Your downloads have expired. Reconnect to renew them.",
      none: "No course saved. Sign in, open a course, then choose “Save for offline use”.",
      noAccount: "No recent account is available on this device. Sign in and save your courses again.",
      someMissing: " Some older items are not included.", revisionCount: " personal revision sheet(s) included.",
      appName: "Offline courses — MITARIDALA", offlineLabel: "Offline reading",
       kicker: "My learning space",
       footerNote: "This is a read-only local copy. Live sessions, grades, attendance, graded quizzes and assignment submissions require a connection.",
       footerLibrary: "Offline course library"
    }
  };

  function normaliserLangue(valeur) {
    var langue = String(valeur || "fr").toLowerCase().split("-")[0];
    return Object.prototype.hasOwnProperty.call(TEXTES, langue) ? langue : "fr";
  }
  function t(cle) {
    return TEXTES[langueCourante][cle] || TEXTES.fr[cle] || cle;
  }
  function appliquerLanguePage(langue) {
    langueCourante = normaliserLangue(langue);
    document.documentElement.lang = langueCourante;
    document.title = t("appName");
    var etiquette = document.querySelector(".offline-status");
    var kicker = document.querySelector(".offline-kicker");
    var piedTexte = document.querySelector(".offline-footer p");
    var piedLien = document.querySelector(".offline-footer a");
    if (etiquette) {
      var point = etiquette.querySelector("[aria-hidden='true']");
      etiquette.textContent = "";
      if (point) etiquette.appendChild(point);
      etiquette.appendChild(document.createTextNode(" " + t("offlineLabel")));
    }
    if (kicker) kicker.textContent = t("kicker");
    if (piedTexte) piedTexte.textContent = t("footerNote");
    if (piedLien) piedLien.textContent = t("footerLibrary");
  }
  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }
  function dateText(value) {
    if (!value) return "";
    var date = new Date(value);
    if (Number.isNaN(date.getTime())) return "";
    var locale = langueCourante === "mg" ? "mg-MG" : (langueCourante === "en" ? "en-GB" : "fr-FR");
    try {
      return new Intl.DateTimeFormat(locale, {dateStyle: "medium", timeStyle: "short"}).format(date);
    } catch (_) {
      // Certains WebView mobiles n'embarquent pas encore les données ICU malagasy.
      return new Intl.DateTimeFormat("fr-FR", {dateStyle: "medium", timeStyle: "short"}).format(date);
    }
  }
  function libraryLink() {
    var link = el("a", "offline-library-link", t("backLibrary"));
    link.href = "/static/offline.html";
    return link;
  }
  function openDb() {
    return new Promise(function (resolve, reject) {
      if (!("indexedDB" in window)) {
        reject(new Error(t("unavailableStorage")));
        return;
      }
      var request = indexedDB.open(DB_NAME, DB_VERSION);
      request.onupgradeneeded = function () {
        if (!request.result.objectStoreNames.contains(STORE)) request.result.createObjectStore(STORE, {keyPath: "cle"});
      };
      request.onsuccess = function () { resolve(request.result); };
      request.onerror = function () { reject(request.error || new Error(t("unavailableStorage"))); };
    });
  }
  function readPack(key) {
    return openDb().then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx = db.transaction(STORE, "readonly"), request = tx.objectStore(STORE).get(key);
        request.onsuccess = function () { resolve(request.result || null); };
        request.onerror = function () { reject(request.error || new Error("Lecture impossible.")); };
        tx.oncomplete = function () { db.close(); };
        tx.onerror = function () { db.close(); };
      });
    });
  }
  function readAllPacks() {
    return openDb().then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx = db.transaction(STORE, "readonly"), request = tx.objectStore(STORE).getAll();
        request.onsuccess = function () { resolve(request.result || []); };
        request.onerror = function () { reject(request.error || new Error("Lecture des cours impossible.")); };
        tx.oncomplete = function () { db.close(); };
        tx.onerror = function () { db.close(); };
      });
    });
  }
  function deletePack(key) {
    return openDb().then(function (db) {
      return new Promise(function (resolve, reject) {
        var tx = db.transaction(STORE, "readwrite");
        tx.objectStore(STORE).delete(key);
        tx.oncomplete = function () { db.close(); resolve(); };
        tx.onerror = function () { db.close(); reject(tx.error || new Error("Suppression impossible.")); };
      });
    });
  }
  function ajouterTexteAvecMath(node, valeur) {
    var texte = String(valeur || "");
    var expression = /\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$\$([\s\S]+?)\$\$|\$([^$\n]+)\$/g;
    var dernier = 0, correspondance;
    if (!window.katex || typeof window.katex.render !== "function") {
      node.appendChild(document.createTextNode(texte));
      return;
    }
    while ((correspondance = expression.exec(texte)) !== null) {
      if (correspondance.index > dernier) {
        node.appendChild(document.createTextNode(texte.slice(dernier, correspondance.index)));
      }
      var formule = correspondance[1] || correspondance[2] || correspondance[3] || correspondance[4] || "";
      var affichage = Boolean(correspondance[1] || correspondance[3]);
      var rendu = el(affichage ? "div" : "span", affichage ? "offline-math-display" : "offline-math-inline");
      try {
        window.katex.render(formule, rendu, {
          displayMode: affichage,
          throwOnError: false,
          strict: "ignore",
          trust: false
        });
      } catch (_) {
        rendu.textContent = correspondance[0];
      }
      node.appendChild(rendu);
      dernier = expression.lastIndex;
    }
    if (dernier < texte.length) node.appendChild(document.createTextNode(texte.slice(dernier)));
  }
  function addText(container, label, value) {
    if (!value) return;
    var block = el("div", "offline-item");
    if (label) block.appendChild(el("h3", "", label));
    var paragraph = el("p", "");
    ajouterTexteAvecMath(paragraph, value);
    block.appendChild(paragraph);
    container.appendChild(block);
  }
  function addList(container, label, items, formatter) {
    if (!Array.isArray(items) || !items.length) return;
    var section = el("div", "offline-item");
    if (label) section.appendChild(el("h3", "", label));
    var list = el("ul", "offline-list");
    items.forEach(function (item) {
      var text = formatter ? formatter(item) : String(item || "");
      if (text) list.appendChild(el("li", "", text));
    });
    if (list.children.length) {
      section.appendChild(list);
      container.appendChild(section);
    }
  }
  function renderRevisionSheets(fiches) {
    if (!Array.isArray(fiches) || !fiches.length) return;
    var section = el("section", "offline-section");
    section.appendChild(el("h2", "", t("revisionSheets")));
    var languePack = langueCourante;
    fiches.forEach(function (fiche) {
      if (!fiche || typeof fiche !== "object") return;
      appliquerLanguePage(fiche.langue || languePack);
      var card = el("article", "offline-revision-card");
      card.appendChild(el("h3", "", fiche.titre_seance || t("sessions")));
      addText(card, t("summary"), fiche.resume);
      addList(card, t("goals"), fiche.objectifs);
      if (Array.isArray(fiche.notions)) {
        var notions = el("div", "offline-revision-group");
        notions.appendChild(el("h4", "", t("concepts")));
        fiche.notions.forEach(function (notion) {
          var item = el("article", "offline-item");
          if (notion.titre) item.appendChild(el("h4", "", notion.titre));
          addText(item, "", notion.explication);
          addText(item, t("examples"), notion.exemple);
          notions.appendChild(item);
        });
        card.appendChild(notions);
      }
      if (Array.isArray(fiche.erreurs_frequentes)) {
        var erreurs = el("div", "offline-revision-group");
        erreurs.appendChild(el("h4", "", t("commonErrors")));
        fiche.erreurs_frequentes.forEach(function (erreur) {
          var item = el("article", "offline-item");
          if (erreur.erreur) item.appendChild(el("h4", "", erreur.erreur));
          addText(item, t("why"), erreur.pourquoi);
          addText(item, t("avoid"), erreur.comment_eviter);
          erreurs.appendChild(item);
        });
        card.appendChild(erreurs);
      }
      if (Array.isArray(fiche.outils_a_retenir)) {
        var outils = el("div", "offline-revision-group");
        outils.appendChild(el("h4", "", t("tools")));
        fiche.outils_a_retenir.forEach(function (outil) {
          var item = el("article", "offline-item");
          if (outil.titre) item.appendChild(el("h4", "", outil.titre));
          addText(item, "", outil.contenu);
          addText(item, "", outil.explication);
          outils.appendChild(item);
        });
        card.appendChild(outils);
      }
      if (Array.isArray(fiche.exercices)) {
        var exercices = el("div", "offline-revision-group");
        exercices.appendChild(el("h4", "", t("exercises")));
        fiche.exercices.forEach(function (exercice) {
          var item = el("article", "offline-item");
          if (exercice.enonce) item.appendChild(el("h4", "", exercice.enonce));
          addText(item, t("difficulty"), exercice.difficulte);
          addText(item, t("hint"), exercice.indice);
          addText(item, t("correction"), exercice.correction);
          exercices.appendChild(item);
        });
        card.appendChild(exercices);
      }
      addList(card, t("pointsToReview"), fiche.points_a_retravailler);
      if (Array.isArray(fiche.plan_revision)) {
        addList(card, t("revisionPlan"), fiche.plan_revision, function (item) {
          return [item.moment, item.action].filter(Boolean).join(" — ");
        });
      }
      if (Array.isArray(fiche.auto_evaluation)) {
        addList(card, t("selfCheck"), fiche.auto_evaluation, function (item) {
          return [item.question, item.reponse ? t("answer") + ": " + item.reponse : ""].filter(Boolean).join(" — ");
        });
      }
      addText(card, t("sourceLimits"), fiche.limites_sources);
      section.appendChild(card);
    });
    appliquerLanguePage(languePack);
    content.appendChild(section);
  }
  function listBlock(label, items, type) {
    var section = el("section", "offline-section");
    section.appendChild(el("h2", "", label));
    if (!items.length) section.appendChild(el("p", "offline-empty", t("noItems")));
    items.forEach(function (item) {
      var card = el("article", "offline-item");
      card.appendChild(el("h3", "", item.titre || "—"));
      if (item.description) {
        var description = el("p", "");
        ajouterTexteAvecMath(description, item.description);
        card.appendChild(description);
      }
      var details = [];
      if (type === "seance") {
        if (item.statut) details.push(t("state") + " : " + item.statut.replace(/_/g, " "));
        if (item.cree_le) details.push(t("created") + " " + dateText(item.cree_le));
      } else {
        if (item.date_limite) details.push(t("due") + " " + dateText(item.date_limite));
        if (Number.isFinite(item.bareme)) details.push(t("scale") + " : " + item.bareme);
        if (Number.isFinite(item.coefficient)) details.push(t("coefficient") + " : " + item.coefficient);
        if (item.periode) details.push(item.periode);
        if (item.clos) details.push(t("closed"));
      }
      if (details.length) card.appendChild(el("p", "offline-detail", details.join(" · ")));
      section.appendChild(card);
    });
    content.appendChild(section);
  }
  function renderCourse(pack) {
    appliquerLanguePage(pack.langue);
    var course = pack.cours || {};
    title.textContent = course.nom || t("library");
    meta.textContent = [course.matiere, course.niveau].filter(Boolean).join(" · ");
    status.textContent = t("saved") + " " + dateText(pack.enregistre_le) + " · " + t("expires") + " " + dateText(pack.expires_le) + ".";
    content.replaceChildren();
    content.appendChild(libraryLink());
    var intro = el("section", "offline-section");
    intro.appendChild(el("h2", "", t("intro")));
    if (course.description) {
      var descriptionCours = el("p", "");
      ajouterTexteAvecMath(descriptionCours, course.description);
      intro.appendChild(descriptionCours);
    }
    if (course.objectifs) {
      intro.appendChild(el("h3", "", t("objectives")));
      var objectifsCours = el("p", "");
      ajouterTexteAvecMath(objectifsCours, course.objectifs);
      intro.appendChild(objectifsCours);
    }
    content.appendChild(intro);
    listBlock(t("sessions"), Array.isArray(pack.seances) ? pack.seances : [], "seance");
    listBlock(t("assignments"), Array.isArray(pack.devoirs) ? pack.devoirs : [], "devoir");
    renderRevisionSheets(pack.fiches_revision);
    var nbFiches = Array.isArray(pack.fiches_revision) ? pack.fiches_revision.length : 0;
    if (nbFiches) status.textContent += " " + nbFiches + t("revisionCount");
    if (pack.limites && (pack.limites.seances_tronquees || pack.limites.devoirs_tronques || pack.limites.fiches_tronquees)) {
      status.textContent += t("someMissing");
    }
  }
  function renderLibrary(userId, langue) {
    appliquerLanguePage(langue);
    title.textContent = t("library");
    meta.textContent = t("libraryReadOnly");
    content.replaceChildren();
    readAllPacks().then(function (packs) {
      var now = Date.now(), valid = [], expired = [];
      packs.forEach(function (pack) {
        if (!pack || pack.userId !== userId) return;
        var expiry = Date.parse(pack.expires_le || "");
        if (!Number.isFinite(expiry) || expiry <= now) expired.push(pack.cle);
        else valid.push(pack);
      });
      expired.forEach(function (key) { deletePack(key).catch(function () {}); });
      valid.sort(function (a, b) { return Date.parse(b.enregistre_le || 0) - Date.parse(a.enregistre_le || 0); });
      if (!valid.length) {
        status.textContent = expired.length ? t("expiredPlural") : t("none");
        return;
      }
      status.textContent = valid.length + " " + t("available") + " " + t("expiryNote");
      valid.forEach(function (pack) {
        var card = el("article", "offline-section offline-course-card"), course = pack.cours || {};
        card.appendChild(el("h2", "", course.nom || "—"));
        card.appendChild(el("p", "offline-detail", [course.matiere, course.niveau].filter(Boolean).join(" · ")));
        card.appendChild(el("p", "offline-detail", t("savedAt") + " " + dateText(pack.enregistre_le) + " · " + t("expires") + " " + dateText(pack.expires_le)));
        var link = el("a", "offline-open-link", t("openCourse"));
        link.href = "/static/offline.html#u=" + encodeURIComponent(userId) + "&c=" + encodeURIComponent(pack.courseId);
        card.appendChild(link);
        content.appendChild(card);
      });
    }).catch(function () {
      status.textContent = t("unavailableStorage");
    });
  }

  var params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
  var userId = params.get("u") || "", courseId = params.get("c") || "";
  if (userId && courseId && /^\d+$/.test(userId) && /^\d+$/.test(courseId)) {
    readPack(userId + ":" + courseId).then(function (pack) {
      if (!pack || pack.userId !== userId || String(pack.courseId) !== courseId || !pack.cours) {
        appliquerLanguePage(pack && pack.langue);
        title.textContent = t("courseMissing");
        status.textContent = t("courseMissingText");
        content.appendChild(libraryLink());
        return;
      }
      var expiry = Date.parse(pack.expires_le || "");
      if (!Number.isFinite(expiry) || expiry <= Date.now()) {
        deletePack(userId + ":" + courseId).catch(function () {});
        appliquerLanguePage(pack.langue);
        title.textContent = t("expired");
        status.textContent = t("expiredText");
        content.appendChild(libraryLink());
        return;
      }
      renderCourse(pack);
    }).catch(function () {
      title.textContent = "MITARIDALA";
      status.textContent = "Impossible de lire le pack enregistré sur cet appareil.";
    });
  } else {
    var lastUser = "", lastLanguage = "fr";
    try {
      lastUser = localStorage.getItem("mitaridala:offline:last-user") || "";
      lastLanguage = localStorage.getItem("mitaridala:offline:last-language") || "fr";
    } catch (_) {}
    appliquerLanguePage(lastLanguage);
    if (!/^\d+$/.test(lastUser)) {
      title.textContent = t("library");
      meta.textContent = t("libraryReadOnly");
      status.textContent = t("noAccount");
    } else {
      renderLibrary(lastUser, lastLanguage);
    }
  }
})();
