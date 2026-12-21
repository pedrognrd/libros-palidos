// Libros Pálidos · aviso de cookies con Consent Mode v2 (adaptado del de El Director).
// build.py pone en <head> el consentimiento por defecto (todo denegado) y carga GTM.
// Aquí solo se muestra el aviso y se actualiza el consentimiento. GA4 vive dentro de GTM.
(function () {
  var CLAVE = "lp-cookies";
  var aviso = document.getElementById("aviso-cookies");
  if (!aviso) return;
  function leer() { try { return localStorage.getItem(CLAVE); } catch (e) { return null; } }
  function guardar(v) { try { localStorage.setItem(CLAVE, v); } catch (e) {} }
  function gtag() { window.dataLayer = window.dataLayer || []; window.dataLayer.push(arguments); }
  function borrarCookiesGA() {
    document.cookie.split(";").forEach(function (c) {
      var n = c.split("=")[0].trim();
      if (n.indexOf("_ga") === 0) {
        var dom = location.hostname.replace(/^www\./, "");
        document.cookie = n + "=; Max-Age=0; path=/";
        document.cookie = n + "=; Max-Age=0; path=/; domain=." + dom;
      }
    });
  }
  function mostrar() { aviso.hidden = false; }
  function ocultar() { aviso.hidden = true; }
  function aceptar() {
    guardar("si"); ocultar();
    gtag("consent", "update", { analytics_storage: "granted" });
    window.dataLayer.push({ event: "consentimiento_aceptado" });
  }
  function rechazar() {
    guardar("no"); ocultar();
    gtag("consent", "update", { analytics_storage: "denied" });
    borrarCookiesGA();
  }
  document.addEventListener("click", function (ev) {
    var b = ev.target.closest ? ev.target.closest("[data-cookies]") : null;
    if (!b) return;
    var accion = b.getAttribute("data-cookies");
    if (accion === "aceptar") aceptar();
    else if (accion === "rechazar") rechazar();
    else if (accion === "abrir") mostrar();
  });
  if (leer() === null) mostrar();
})();
