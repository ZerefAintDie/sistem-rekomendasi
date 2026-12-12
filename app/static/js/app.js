// Replikasi REACTA UI: theme toggle, one-step-at-a-time view, picker helpers, loading poll.
// Every number on the page is rendered by the server from a Trace; this file only shows and hides.
(function () {
  "use strict";
  var root = document.documentElement;

  // ------------------------------------------------------------ theme
  var toggle = document.getElementById("theme-toggle");
  function effectiveDark() {
    var t = root.dataset.theme;
    if (t === "dark") return true;
    if (t === "light") return false;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  }
  function syncToggle() {
    if (!toggle) return;
    var dark = effectiveDark();
    toggle.setAttribute("aria-pressed", dark ? "true" : "false");
    toggle.querySelector(".theme-toggle-text").textContent = dark ? "Tema terang" : "Tema gelap";
  }
  if (toggle) {
    toggle.addEventListener("click", function () {
      var next = effectiveDark() ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("reacta-theme", next); } catch (e) { /* storage blocked: theme lasts this page */ }
      syncToggle();
    });
    syncToggle();
  }

  // ------------------------------------------------------------ steps (trace page)
  var steps = document.getElementById("steps");
  if (steps) {
    var panels = Array.prototype.slice.call(steps.querySelectorAll(".step-panel"));
    var stepLinks = Array.prototype.slice.call(document.querySelectorAll(".stepper a[data-step]"));
    document.body.classList.add("js-steps");

    var show = function (id, moveFocus) {
      var target = document.getElementById(id);
      if (!target || panels.indexOf(target) < 0) target = panels[0];
      panels.forEach(function (p) { p.classList.toggle("is-active", p === target); });
      var key = target.id.replace("langkah-", "");
      stepLinks.forEach(function (a) {
        var on = a.dataset.step === key;
        a.classList.toggle("is-current", on);
        if (on) { a.setAttribute("aria-current", "step"); a.scrollIntoView({ block: "nearest", inline: "nearest" }); }
        else a.removeAttribute("aria-current");
      });
      if (moveFocus) {
        var h = target.querySelector("h2");
        if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
        window.scrollTo(0, 0);
      }
    };
    var fromHash = function (moveFocus) { show((location.hash || "#langkah-riwayat").slice(1), moveFocus); };
    window.addEventListener("hashchange", function () { fromHash(true); });
    fromHash(false);
  }

  // checkbox that toggles a class on a target (e.g. mark ground-truth tracks)
  document.querySelectorAll("input[data-toggle-class]").forEach(function (box) {
    var target = document.querySelector(box.dataset.target);
    if (!target) return;
    var apply = function () { target.classList.toggle(box.dataset.toggleClass, box.checked); };
    box.addEventListener("change", apply);
    apply();
  });

  // ------------------------------------------------------------ score filter
  var filter = document.getElementById("score-filter");
  var table = document.getElementById("score-table");
  if (filter && table) {
    filter.hidden = false;
    var msg = document.getElementById("score-filter-msg");
    var rows = Array.prototype.slice.call(table.tBodies[0].rows);
    filter.addEventListener("change", function (e) {
      var v = e.target.value, n = 0;
      rows.forEach(function (r) {
        var on = v === "all" || r.dataset.source === v;
        r.hidden = !on;
        if (on) n++;
      });
      msg.textContent = n === 0
        ? "Tidak ada lagu jenis ini di " + rows.length + " skor tertinggi."
        : n + " dari " + rows.length + " baris ditampilkan.";
    });
  }

  // ------------------------------------------------------------ loading poll
  var poll = document.querySelector("[data-poll]");
  if (poll) {
    var tick = function () {
      fetch(poll.dataset.poll, { cache: "no-store" })
        .then(function (r) { return r.json(); })
        .then(function (s) { if (s.state !== "loading") location.reload(); else setTimeout(tick, 2000); })
        .catch(function () { setTimeout(tick, 4000); });
    };
    setTimeout(tick, 1500);
  }

  // ------------------------------------------------------------ picker (home)
  var form = document.getElementById("pick-form");
  if (form) {
    var input = document.getElementById("user");
    var list = document.getElementById("user-list");
    var userMsg = document.getElementById("user-msg");
    var sel = document.getElementById("sesi");
    var sesiMsg = document.getElementById("sesi-msg");
    var submitMsg = document.getElementById("submit-msg");
    var btn = document.getElementById("pick-submit");
    var searchTimer = null, lastLoaded = null;

    var setMsg = function (el, text, isError) {
      el.textContent = text;
      el.classList.toggle("is-error", !!isError);
    };

    var loadTargets = function () {
      var id = input.value.trim();
      if (!/^\d+$/.test(id) || id === lastLoaded) return;
      lastLoaded = id;
      sel.disabled = true;
      setMsg(sesiMsg, "Memuat sesi target user " + id + "...");
      fetch(sel.dataset.targets.replace("{id}", id))
        .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
        .then(function (res) {
          sel.innerHTML = "";
          var first = document.createElement("option");
          first.value = ""; first.textContent = "Sesi test terakhir";
          sel.appendChild(first);
          if (!res.ok) { setMsg(sesiMsg, res.j.error || "User tidak ditemukan.", true); return; }
          res.j.targets.slice().reverse().forEach(function (t) {
            var o = document.createElement("option");
            o.value = t.session_id; o.textContent = t.session_id + " (" + t.time + ")";
            sel.appendChild(o);
          });
          setMsg(sesiMsg, res.j.targets.length + " sesi target tersedia.");
        })
        .catch(function () { lastLoaded = null; setMsg(sesiMsg, "Gagal memuat sesi. Cek koneksi ke server lalu coba lagi.", true); })
        .finally(function () { sel.disabled = false; });
    };

    input.addEventListener("input", function () {
      clearTimeout(searchTimer);
      var q = input.value.trim();
      if (q && !/^\d+$/.test(q)) { setMsg(userMsg, "ID user hanya berisi angka.", true); return; }
      setMsg(userMsg, "");
      searchTimer = setTimeout(function () {
        fetch(input.dataset.users + "?q=" + encodeURIComponent(q))
          .then(function (r) { return r.json(); })
          .then(function (j) {
            list.innerHTML = "";
            j.users.forEach(function (u) {
              var o = document.createElement("option");
              o.value = u.user_id; o.textContent = u.n_sessions + " sesi";
              list.appendChild(o);
            });
            if (q && j.total === 0) setMsg(userMsg, "Tidak ada user test dengan ID berawalan " + q + ".", true);
            else if (q) setMsg(userMsg, j.total + " user cocok.");
            if (j.total === 1 && String(j.users[0].user_id) === q) loadTargets();
          })
          .catch(function () { setMsg(userMsg, "Gagal mencari user. Cek koneksi ke server.", true); });
      }, 250);
    });
    input.addEventListener("change", loadTargets);
    if (input.value) loadTargets();

    form.addEventListener("submit", function (e) {
      var id = input.value.trim();
      if (!/^\d+$/.test(id)) {
        e.preventDefault();
        setMsg(userMsg, "Isi ID user dengan angka, atau pilih dari daftar.", true);
        input.focus();
        return;
      }
      btn.setAttribute("aria-disabled", "true");
      setMsg(submitMsg, "Menghitung trace untuk user " + id + ". Ini bisa butuh beberapa detik.");
    });
  }
})();
