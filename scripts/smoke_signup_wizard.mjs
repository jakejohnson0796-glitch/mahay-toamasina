import assert from "node:assert/strict";
import fs from "node:fs";
import { chromium } from "playwright";

const authUi = fs.readFileSync("app/static/js/auth-ui.js", "utf8");

function fixture() {
  return `<!doctype html>
  <html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <style>
    [hidden]{display:none!important}
    body{font:16px system-ui;padding:24px;max-width:720px;margin:auto}
    label{display:inline-flex;gap:8px;padding:8px;margin:6px;border:1px solid #aaa;border-radius:8px}
    input,select,button{font:inherit;padding:8px}
    .is-active{font-weight:800}
  </style></head><body>
  <h1 id="titre-inscription" tabindex="-1">Quel profil veux-tu créer ?</h1>
  <p id="auth-step-intro">Bienvenue</p>
  <div data-auth-progress><span data-step="1">1</span><span data-step="2">2</span><span data-step="3">3</span><span data-step="4">4</span></div>
  <p data-auth-step-status aria-live="polite"></p>
  <figure class="auth-school-scene"><img id="signup-photo-smoke" src="about:blank" data-fallback-src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt=""></figure>
  <form id="formulaire-inscription" action="/inscription" method="post">
    <select id="role" class="auth-profile-sync">
      <option value="">Choisir</option><option value="etudiant">Élève</option><option value="professeur">Enseignant</option><option value="repetiteur">Répétiteur</option><option value="sponsor">Sponsor</option>
    </select>
    <section data-auth-panel="1" class="is-current">
      <fieldset id="bloc-choix-profil">
        <legend>Profil</legend>
        <label class="auth-profile-card"><input type="radio" name="role" value="etudiant" required>Élève</label>
        <label class="auth-profile-card"><input type="radio" name="role" value="professeur" required>Enseignant</label>
        <label class="auth-profile-card"><input type="radio" name="role" value="repetiteur" required>Répétiteur</label>
        <label class="auth-profile-card"><input type="radio" name="role" value="sponsor" required>Sponsor</label>
      </fieldset>
      <fieldset id="bloc-choix-parcours">
        <label><input type="radio" name="parcours_initial" value="academique" checked>Académique</label>
        <label><input type="radio" name="parcours_initial" value="formation">Formation</label>
      </fieldset>
      <label for="mode_responsable"><input type="checkbox" id="mode_responsable" name="mode_responsable" value="oui">Responsable légal</label>
      <button type="button" data-auth-next>Continuer</button>
    </section>
    <section data-auth-panel="2" hidden>
      <label>Nom<input id="nom" name="nom" required></label>
      <label>Téléphone<input id="telephone_local" data-telephone-local="telephone" required></label>
      <input type="hidden" id="telephone" name="telephone">
      <label>Mot de passe<input id="mot_de_passe" name="mot_de_passe" type="password" minlength="8" required data-password-strength></label>
      <div data-password-meter data-score="0"><span></span><span></span><span></span><span></span></div>
      <p id="mot-de-passe-force" data-password-label></p>
      <button type="button" data-auth-back>Retour</button><button type="button" data-auth-next>Continuer</button>
    </section>
    <section data-auth-panel="3" hidden>
      <div id="bloc-academique">
        <select id="cycle_education" name="cycle_education" disabled required>
          <option value="">Choisir</option><option value="primaire">Primaire</option><option value="college">Collège</option><option value="lycee">Lycée</option><option value="universite">Université</option>
        </select>
        <div id="bloc-cycles-enseignes" hidden>
          <input type="checkbox" name="cycles_enseignes" value="primaire">
          <input type="checkbox" name="cycles_enseignes" value="college">
          <input type="checkbox" name="cycles_enseignes" value="lycee">
          <input type="checkbox" name="cycles_enseignes" value="universite">
        </div>
        <div id="bloc-scolaire" hidden>
          <select id="niveau_scolaire_id" name="niveau_scolaire_id"><option value="">Choisir</option><option value="6e">6e</option></select>
          <select id="option_scolaire_id" name="option_scolaire_id" disabled><option value="">Aucun</option></select>
          <select id="etablissement_scolaire_id" name="etablissement_scolaire_id" disabled><option value="">Aucun</option></select>
        </div>
        <div id="bloc-universite" hidden>
          <select id="universite_id" name="universite_id" required><option value="">Choisir</option><option value="1">Université</option></select>
          <select id="composante_id" name="composante_id" required disabled><option value="">Choisir</option><option value="1">Composante</option></select>
          <select id="mention_id" name="mention_id" required disabled><option value="">Choisir</option><option value="1">Mention</option></select>
          <select id="niveau" name="niveau" required disabled><option value="">Choisir</option><option value="L1">L1</option></select>
        </div>
        <p id="cycle-principal-hint"></p>
        <p id="info-tronc-commun" hidden></p>
      </div>
      <button type="button" data-auth-back>Retour</button><button type="button" data-auth-next>Continuer</button>
    </section>
    <section data-auth-panel="4" hidden>
      <label><input type="checkbox" id="accepter_conditions" name="accepter_conditions" required>Conditions</label>
      <button type="button" data-auth-back>Retour</button><button type="submit">Créer mon compte</button>
    </section>
  </form>
  <script>${authUi}</script>
  </body></html>`;
}

async function createPage(browser) {
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await page.setContent(fixture(), { waitUntil: "domcontentloaded" });
  await page.locator("#signup-photo-smoke").evaluate((image) => image.dispatchEvent(new Event("error")));
  assert.equal(await page.locator("#signup-photo-smoke").getAttribute("src"), "data:image/gif;base64,R0lGODlhAQABAAAAACw=", "La photo doit retomber sur le visuel local si Wikimedia est indisponible.");
  return page;
}

async function fillAccount(page) {
  await page.locator("#nom").fill("Rakoto Jean");
  await page.locator("#telephone_local").fill("0341234567");
  await page.locator("#mot_de_passe").fill("Mitaridala2026!");
  await page.locator('[data-auth-panel="2"] [data-auth-next]').click();
}

const browser = await chromium.launch({ headless: true });
const page = await createPage(browser);
try {
  // Aucun profil : l'étape 1 ne doit pas être franchie.
  await page.locator('[data-auth-panel="1"] [data-auth-next]').click();
  assert.equal(await page.locator('[data-auth-panel="1"]').isVisible(), true, "Le profil doit être obligatoire.");

  // Élève -> Centre de formation : le formulaire passe de l'étape 2 à l'étape 4.
  await page.locator('input[name="role"][value="etudiant"]').check();
  await page.locator('input[name="parcours_initial"][value="formation"]').check();
  await page.locator('[data-auth-panel="1"] [data-auth-next]').click();
  assert.equal(await page.locator('[data-auth-panel="2"]').isVisible(), true);
  await fillAccount(page);
  assert.equal(await page.locator('[data-auth-panel="4"]').isVisible(), true, "Le parcours Formation doit ignorer l'étape scolaire.");
  await page.locator('[data-auth-panel="4"] [data-auth-back]').click();
  assert.equal(await page.locator('[data-auth-panel="2"]').isVisible(), true, "Retour depuis la finalisation Formation.");

  // Élève -> parcours académique : le cycle et la classe sont réellement demandés.
  await page.locator('[data-auth-panel="2"] [data-auth-back]').click();
  await page.locator('input[name="parcours_initial"][value="academique"]').check();
  await page.locator('[data-auth-panel="1"] [data-auth-next]').click();
  await fillAccount(page);
  assert.equal(await page.locator('[data-auth-panel="3"]').isVisible(), true, "Le parcours académique doit afficher l'étape Études.");
  await page.locator("#cycle_education").selectOption("college");
  await page.locator("#niveau_scolaire_id").selectOption("6e");
  await page.locator('[data-auth-panel="3"] [data-auth-next]').click();
  assert.equal(await page.locator('[data-auth-panel="4"]').isVisible(), true, "Un parcours académique complet doit atteindre la validation.");

  // Répétiteur : pas de cycle scolaire à fournir.
  const repeater = await createPage(browser);
  await repeater.locator('input[name="role"][value="repetiteur"]').check();
  await repeater.locator('[data-auth-panel="1"] [data-auth-next]').click();
  await repeater.locator("#nom").fill("Répétiteur Test");
  await repeater.locator("#telephone_local").fill("0341234567");
  await repeater.locator("#mot_de_passe").fill("Mitaridala2026!");
  await repeater.locator('[data-auth-panel="2"] [data-auth-next]').click();
  assert.equal(await repeater.locator('[data-auth-panel="4"]').isVisible(), true, "Le répétiteur ne doit pas être forcé à choisir un cycle scolaire.");
  await repeater.close();

  console.log("Smoke inscription OK : validation du profil, parcours Formation, parcours académique et profil répétiteur.");
} finally {
  await page.close();
  await browser.close();
}
