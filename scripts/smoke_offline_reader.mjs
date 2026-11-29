import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { JSDOM } from "jsdom";

const code = await readFile(new URL("../app/static/js/offline-reader.js", import.meta.url), "utf8");

function html() {
  return `<!doctype html><html lang="fr"><head><title>Offline</title></head><body>
    <header><span class="offline-status"><span aria-hidden="true">●</span> Lecture hors connexion</span></header>
    <p class="offline-kicker">Mon espace</p>
    <h1 id="offline-title"></h1><p id="offline-meta"></p>
    <p id="offline-status" role="status"></p><div id="offline-content"></div>
    <footer class="offline-footer"><p>Footer FR</p><a href="/static/offline.html">Bibliothèque</a></footer>
  </body></html>`;
}

function ouvrir(pack) {
  const dom = new JSDOM(html(), {
    url: "https://mitaridala.test/static/offline.html#u=42&c=12",
    runScripts: "outside-only",
    pretendToBeVisual: true
  });

  // Faux IndexedDB asynchrone : le test vérifie le rendu sans serveur ni stockage réel.
  dom.window.indexedDB = {
    open() {
      const request = {};
      dom.window.setTimeout(() => {
        request.result = {
          transaction() {
            const tx = {
              objectStore() {
                return {
                  get(key) {
                    const resultat = {};
                    dom.window.setTimeout(() => {
                      resultat.result = key === pack.cle ? pack : null;
                      if (resultat.onsuccess) resultat.onsuccess();
                      if (tx.oncomplete) tx.oncomplete();
                    }, 0);
                    return resultat;
                  }
                };
              },
              oncomplete: null,
              onerror: null
            };
            return tx;
          },
          close() {}
        };
        if (request.onsuccess) request.onsuccess();
      }, 0);
      return request;
    }
  };

  const formules = [];
  const localesDate = [];
  const IntlDateTimeFormat = dom.window.Intl.DateTimeFormat;
  dom.window.Intl.DateTimeFormat = function (locale, options) {
    localesDate.push(locale);
    if (locale === "mg-MG") throw new RangeError("ICU malagasy non disponible dans ce WebView");
    return new IntlDateTimeFormat(locale, options);
  };
  dom.window.katex = {
    render(formula, element, options) {
      formules.push({ formula, displayMode: options.displayMode, trust: options.trust });
      element.textContent = "MATH(" + formula + ")";
    }
  };
  dom.window.eval(code);
  return { dom, formules, localesDate };
}

const pack = {
  cle: "42:12",
  userId: "42",
  courseId: "12",
  langue: "mg",
  enregistre_le: new Date().toISOString(),
  expires_le: new Date(Date.now() + 86400000).toISOString(),
  cours: { id: 12, nom: "Matematika", matiere: "Matematika", niveau: "L1", description: "Famaritana \\(A^2\\)", objectifs: "Mahafantatra ny matrice." },
  seances: [{ id: 7, titre: "Matrice", description: "Fampidirana", statut: "terminee" }],
  devoirs: [],
  fiches_revision: [{
    seance_id: 7,
    titre_seance: "Matrice",
    langue: "mg",
    resume: "Fintina: \\(A^2 = A \\times A\\). <img src=x onerror=alert(1)>",
    objectifs: ["Mahafantatra ny matrice"],
    notions: [{ titre: "Matrice", explication: "Tabilao misy isa.", exemple: "\\(2 \\times 2\\)" }],
    erreurs_frequentes: [{ erreur: "Fahadisoana", pourquoi: "Antony", comment_eviter: "Fisorohana" }],
    outils_a_retenir: [{ titre: "Determinant", contenu: "\\(ad-bc\\)", explication: "Ho an'ny 2 × 2." }],
    exercices: [{ enonce: "Kajio ny determinant.", difficulte: "Mora", indice: "ad-bc", correction: "Valiny 5" }],
    points_a_retravailler: ["Avereno ny formule."],
    plan_revision: [{ moment: "Rahampitso", action: "Manaova fanazaran-tena." }],
    auto_evaluation: [{ question: "Inona no atao hoe matrice?", reponse: "Tabilao." }],
    limites_sources: "Loharano voamarina."
  }],
  limites: {}
};

const { dom, formules, localesDate } = ouvrir(pack);
await new Promise(resolve => dom.window.setTimeout(resolve, 40));

assert.equal(dom.window.document.documentElement.lang, "mg");
assert.match(dom.window.document.title, /MITARIDALA/);
assert.match(dom.window.document.querySelector(".offline-footer p").textContent, /Mila Internet/);
assert.match(dom.window.document.getElementById("offline-title").textContent, /Matematika/);
assert.match(dom.window.document.getElementById("offline-content").textContent, /Taratasy famerenanao manokana/);
assert.match(dom.window.document.getElementById("offline-content").textContent, /Kajio ny determinant/);
assert.match(dom.window.document.getElementById("offline-content").textContent, /Fisorohana/);
assert.equal(dom.window.document.querySelectorAll("#offline-content img").length, 0, "le contenu fourni ne doit pas être injecté en HTML");
assert.match(dom.window.document.getElementById("offline-content").textContent, /<img src=x onerror=alert\(1\)>/);
assert.ok(formules.some(x => x.formula === "A^2 = A \\times A"));
assert.ok(formules.some(x => x.formula === "2 \\times 2"));
assert.ok(formules.every(x => x.trust === false));
assert.ok(localesDate.includes("mg-MG"), "le lecteur doit d'abord essayer la locale malagasy");
assert.ok(localesDate.includes("fr-FR"), "le WebView doit disposer d'un formatage de secours");

console.log("Offline revision reader smoke passed.");
