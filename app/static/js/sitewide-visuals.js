/* MITARIDALA — repli fiable des photos de présentation si Wikimedia est inaccessible. */
(function () {
  "use strict";

  function initialiserImagesEditoriales() {
    document.querySelectorAll(".visuel-page-global img[data-fallback-src], .hero-photo-malagasy img[data-fallback-src]").forEach(function (image) {
      image.addEventListener("error", function () {
        const fallback = image.dataset.fallbackSrc;
        if (!fallback || image.dataset.fallbackUsed === "true") return;
        image.dataset.fallbackUsed = "true";
        image.src = fallback;
      }, { once: true });
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initialiserImagesEditoriales, { once: true });
  } else {
    initialiserImagesEditoriales();
  }
})();
