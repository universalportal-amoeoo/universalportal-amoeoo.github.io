/* Client-side page gate. This only hides pages in the browser; it is not real security.
   Compares SHA-256(username + ":" + password) to PORTAL_CONFIG.gate.hash (hex) via WebCrypto.
   Do not put a password in this file. */
(function () {
  "use strict";
  var KEY = "up-gate";
  var expected = String((window.PORTAL_CONFIG && window.PORTAL_CONFIG.gate && window.PORTAL_CONFIG.gate.hash) || "").toLowerCase();

  function hex(buf) {
    return Array.from(new Uint8Array(buf), function (b) { return b.toString(16).padStart(2, "0"); }).join("");
  }
  function digest(s) {
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)).then(hex);
  }
  function unlock() {
    document.documentElement.classList.add("unlocked");
    try { sessionStorage.setItem(KEY, "1"); } catch (e) {}
  }
  function lock() {
    try { sessionStorage.removeItem(KEY); } catch (e) {}
    document.documentElement.classList.remove("unlocked");
  }

  var form = document.getElementById("gate-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var u = (form.elements.user.value || "").trim();
      var p = form.elements.pass.value || "";
      var err = document.getElementById("gate-err");
      digest(u + ":" + p).then(function (h) {
        if (expected && h === expected) {
          if (err) err.hidden = true;
          form.reset();
          unlock();
        } else if (err) {
          err.hidden = false;
        }
      }).catch(function () { if (err) err.hidden = false; });
    });
  }

  var out = document.getElementById("gate-logout");
  if (out) {
    out.addEventListener("click", function (e) {
      e.preventDefault();
      lock();
      location.reload();
    });
  }
})();
