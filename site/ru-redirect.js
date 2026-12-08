(function () {
  "use strict";
  try {
    localStorage.setItem("muos-neoretro-lang", "ru");
  } catch (e) {}
  var hash = window.location.hash || "";
  window.location.replace("../?lang=ru" + hash);
})();
