/* MITARIDALA — repli fiable des photos de présentation si Wikimedia est inaccessible. */
(function () {
  "use strict";

  function initialiserImagesEditoriales() {
    document.querySelectorAll(".visuel-page-global img[data-fallback-src], .hero-photo-malagasy img[data-fallback-src]").forEach(function (image) {
      function utiliserRepli() {
        const fallback = image.dataset.fallbackSrc;
        if (!fallback || image.dataset.fallbackUsed === "true") return;
        image.dataset.fallbackUsed = "true";
        image.src = fallback;
      }

      // Le navigateur peut signaler une image cassée avant DOMContentLoaded.
      if (image.complete && image.naturalWidth === 0) {
        utiliserRepli();
        return;
      }
      image.addEventListener("error", utiliserRepli, { once: true });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiserImagesEditoriales, { once: true });
  } else {
    initialiserImagesEditoriales();
  }
})();
