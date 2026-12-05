import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";

const root = process.cwd();
const read = (file) => fs.readFileSync(path.join(root, file), "utf8");
const base = read("app/templates/base.html");
const cssPaths = [...base.matchAll(/href="\/static\/([^"?]+\.css)(?:\?[^"]*)?"/g)]
  .map((m) => "app/static/" + m[1])
  .filter((file, index, all) => all.indexOf(file) === index);
if (!cssPaths.includes("app/static/sitewide-refresh.css")) {
  throw new Error("La refonte CSS globale doit être chargée par base.html.");
}
const styleTags = cssPaths.map((file) => {
  const css = read(file).replace(/<\/style/gi, "<\\/style");
  return "<style>" + css + "</style>";
}).join("\n");

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
const failures = [];
try {
  const html = `<!doctype html><html lang="fr" data-theme="clair"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">${styleTags}</head>
  <body><div class="app-mise-en-page"><div class="app-page">
    <main class="main-clair main-clair-pleine-largeur">
      <section class="visuel-page-global">
        <div class="visuel-page-global-texte"><span class="visuel-page-eyebrow">Communauté éducative</span><strong class="visuel-page-title">Apprendre ensemble à Madagascar</strong><small>Un espace commun pour apprendre, partager et progresser.</small></div>
        <figure class="visuel-page-global-illustration"><img id="banner-photo" data-fallback-src="/static/images/site/community.svg" src="about:blank" alt=""><figcaption class="visuel-page-credit">Photo · Licence CC · Source</figcaption></figure>
      </section>
      <div class="contenu-clair"><section class="hero-phare"><p class="eyebrow">MITARIDALA</p><h1>Apprendre et <em>progresser</em></h1><p class="sous-titre">Une plateforme éducative conçue à Madagascar.</p><figure class="hero-photo-malagasy"><img id="hero-photo" data-fallback-src="/static/images/site/universite.svg" src="about:blank" alt=""><figcaption>Photo universitaire · CC</figcaption></figure></section><section class="carte-claire"><h2>Ressources</h2><p>Un contenu de test.</p></section></div>
    </main>
  </div></div></body></html>`;
  await page.setContent(html, { waitUntil: "domcontentloaded" });
  await page.addScriptTag({ path: "app/static/js/sitewide-visuals.js" });
  for (const id of ["banner-photo", "hero-photo"]) {
    await page.locator("#" + id).evaluate((img) => img.dispatchEvent(new Event("error")));
    const fallback = await page.locator("#" + id).getAttribute("src");
    if (!fallback || !fallback.startsWith("/static/images/site/")) failures.push("Repli image absent pour " + id);
  }
  for (const theme of ["clair", "sombre"]) {
    await page.locator("html").evaluate((el, value) => el.setAttribute("data-theme", value), theme);
    for (const width of [320, 360, 390, 430, 640, 768, 900, 1024, 1280, 1440, 1920]) {
      await page.setViewportSize({ width, height: width < 600 ? 820 : 940 });
      const state = await page.evaluate(() => {
        const banner = document.querySelector(".visuel-page-global").getBoundingClientRect();
        const title = document.querySelector(".visuel-page-title").getBoundingClientRect();
        const figure = document.querySelector(".visuel-page-global-illustration").getBoundingClientRect();
        const photo = document.querySelector(".hero-photo-malagasy img").getBoundingClientRect();
        return {
          scrollWidth: document.documentElement.scrollWidth,
          banner: { left: banner.left, right: banner.right, width: banner.width, height: banner.height },
          title: { width: title.width, height: title.height },
          figure: { width: figure.width, height: figure.height },
          photo: { width: photo.width, height: photo.height }
        };
      });
      if (state.scrollWidth > width + 1) failures.push(theme + " " + width + "px : débordement horizontal");
      if (state.banner.width < 1 || state.banner.height < 180) failures.push(theme + " " + width + "px : bannière absente ou trop petite");
      if (state.title.width < 1 || state.title.height < 1) failures.push(theme + " " + width + "px : titre invisible");
      if (state.figure.width < 1 || state.figure.height < 1) failures.push(theme + " " + width + "px : photo bannière invisible");
      if (state.photo.width < 1 || state.photo.height < 1) failures.push(theme + " " + width + "px : photo hero invisible");
    }
  }
} finally {
  await browser.close();
}
if (failures.length) {
  console.error("Smoke refonte globale : " + failures.length + " anomalie(s).");
  failures.slice(0, 30).forEach((failure) => console.error(" - " + failure));
  process.exit(1);
}
console.log("Smoke refonte globale OK : 22 dimensions de vue, thèmes clair/sombre, bannières et repli des photos.");
