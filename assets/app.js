// Libros Pálidos · menú móvil y eventos de medición.
// Los eventos van a dataLayer (GTM). Si no hay GTM o la persona no acepta cookies, GTM no envía nada a GA4.
(function () {
  var btn = document.querySelector(".menu-btn"), menu = document.getElementById("menu");
  if (btn && menu) btn.addEventListener("click", function () {
    var abierto = menu.classList.toggle("abierto");
    btn.setAttribute("aria-expanded", abierto ? "true" : "false");
  });
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest ? ev.target.closest("[data-evento]") : null;
    if (!a) return;
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({
      event: a.getAttribute("data-evento"),
      libro: a.getAttribute("data-libro") || undefined,
      idioma: a.getAttribute("data-idioma") || document.documentElement.lang,
      lamina: a.getAttribute("data-lamina") || undefined,
      red: a.getAttribute("data-red") || undefined,
      enlace: a.href || undefined
    });
  });
})();
