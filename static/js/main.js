// Small, dependency-free JS modules — no framework needed for this site.
(function () {
  const btn = document.getElementById("mobile-menu-btn");
  const menu = document.getElementById("mobile-menu");
  if (btn && menu) {
    btn.addEventListener("click", function () {
      const isOpen = !menu.classList.contains("hidden");
      menu.classList.toggle("hidden");
      btn.setAttribute("aria-expanded", String(!isOpen));
    });
  }

  // Lazy-load gallery/project videos only when the user opens them,
  // rather than loading every <video>/<iframe> on page load (spec §10).
  document.querySelectorAll("[data-lazy-video]").forEach(function (trigger) {
    trigger.addEventListener("click", function () {
      const container = trigger.closest("[data-video-container]");
      if (!container) return;
      const src = container.getAttribute("data-src");
      const isYoutube = container.getAttribute("data-embed") === "true";
      const el = document.createElement(isYoutube ? "iframe" : "video");
      if (isYoutube) {
        el.src = src;
        el.setAttribute("allow", "autoplay; encrypted-media; picture-in-picture");
        el.setAttribute("allowfullscreen", "");
        el.className = "w-full h-full";
      } else {
        el.src = src;
        el.controls = true;
        el.autoplay = true;
        el.className = "w-full h-full";
      }
      container.innerHTML = "";
      container.appendChild(el);
    });
  });
})();
