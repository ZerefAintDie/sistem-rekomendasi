// Replikasi REACTA UI: one step at a time with a player bar, tabs, filters, picker helpers, loading poll.
// Every number on the page is rendered by the server from a Trace; this file only shows and hides.
(function () {
  "use strict";
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  // ------------------------------------------------------------ fingerprints: 16 cells from data-c
  // Without JS a fingerprint still shows its hue as one flat square.
  $$(".fp[data-c]").forEach(function (fp) {
    var code = fp.dataset.c, html = "";
    for (var i = 0; i < code.length; i++) html += '<i class="c' + code.charAt(i) + '"></i>';
    fp.innerHTML = html;
  });

  // ------------------------------------------------------------ steps + player (trace page)
  var steps = document.getElementById("steps");
  if (steps) {
    var panels = $$(".step-panel", steps);
    var stepLinks = $$(".stepper a[data-step]");
    var player = document.getElementById("player");
    var prev = document.getElementById("player-prev");
    var next = document.getElementById("player-next");
    var pickHref = prev ? prev.getAttribute("href") : "/";
    var segs = $$(".player-seg");
    document.body.classList.add("js-steps");
    if (player) player.hidden = false;

    var show = function (id, moveFocus) {
      var target = document.getElementById(id);
      if (!target || panels.indexOf(target) < 0) target = panels[0];
      var i = panels.indexOf(target);
      panels.forEach(function (p) { p.classList.toggle("is-active", p === target); });
      var key = target.id.replace("langkah-", "");
      stepLinks.forEach(function (a) {
        var on = a.dataset.step === key;
        a.classList.toggle("is-current", on);
        if (on) { a.setAttribute("aria-current", "step"); a.scrollIntoView({ block: "nearest", inline: "nearest" }); }
        else a.removeAttribute("aria-current");
      });
      if (player) {
        $("#player-n").textContent = target.dataset.n;
        $("#player-name").textContent = target.dataset.label;
        // step 1 (pick user) is a page of its own, so "previous" from step 2 leaves the trace
        prev.setAttribute("href", i === 0 ? pickHref : "#" + panels[i - 1].id);
        prev.querySelector(".player-btn-text").textContent = i === 0 ? "Pilih user" : "Sebelumnya";
        // after the last step the player offers to start over with another user
        var last = i === panels.length - 1;
        next.setAttribute("href", last ? pickHref : "#" + panels[i + 1].id);
        next.querySelector(".player-btn-text").textContent = last ? "Pilih user lain" : "Berikutnya";
        segs.forEach(function (s, j) {            // seg 0 = pick user, always done here
          s.classList.toggle("is-done", j <= i);
          s.classList.toggle("is-now", j === i + 1);
        });
      }
      if (moveFocus) {
        var h = target.querySelector("h2");
        if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
        window.scrollTo(0, 0);
      }
    };
    var fromHash = function (moveFocus) { show((location.hash || "#langkah-riwayat").slice(1), moveFocus); };
    window.addEventListener("hashchange", function () { fromHash(true); });
    fromHash(false);

    // Left / right arrow keys move between steps, unless the user is typing or inside a tab list.
    document.addEventListener("keydown", function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      var el = document.activeElement;
      if (el && (el.closest("input, select, textarea, [role=tablist], .segmented"))) return;
      var link = e.key === "ArrowRight" ? next : prev;
      if (link && (link.getAttribute("href") || "").charAt(0) === "#") {     // arrows stay inside the trace
        e.preventDefault();
        location.href = link.getAttribute("href");
      }
    });
  }

  // ------------------------------------------------------------ tabs (sessions in PISA, new tracks)
  $$("[data-tabs]").forEach(function (list) {
    var tabs = $$("[role=tab]", list);
    var select = function (tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.setAttribute("tabindex", on ? "0" : "-1");
        var panel = document.getElementById(t.getAttribute("aria-controls"));
        if (panel) { if (on) panel.removeAttribute("data-hidden"); else panel.setAttribute("data-hidden", ""); }
      });
      if (focus) tab.focus();
    };
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { select(tab, false); });
      tab.addEventListener("keydown", function (e) {
        var j = null;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") j = (i + 1) % tabs.length;
        else if (e.key === "ArrowLeft" || e.key === "ArrowUp") j = (i - 1 + tabs.length) % tabs.length;
        else if (e.key === "Home") j = 0;
        else if (e.key === "End") j = tabs.length - 1;
        if (j !== null) { e.preventDefault(); select(tabs[j], true); }
      });
    });
  });

  // ------------------------------------------------------------ switch that toggles a class (mark target tracks)
  $$("input[data-toggle-class]").forEach(function (box) {
    var target = $(box.dataset.target);
    if (!target) return;
    var msg = document.getElementById("mosaic-msg");
    var apply = function () {
      target.classList.toggle(box.dataset.toggleClass, box.checked);
      if (msg) {
        var n = $$(".tile.in-gt", target).length;
        msg.textContent = !box.checked ? "" : n === 0
          ? "Tidak ada lagu dari sesi target yang muncul di 30 sesi ini."
          : n + " kotak berisi lagu yang muncul lagi di sesi target.";
      }
    };
    box.addEventListener("change", apply);
    apply();
  });

  // ------------------------------------------------------------ fictional names on/off (kept across pages)
  var aliasBox = document.getElementById("alias-toggle");
  if (aliasBox) {
    var root = document.documentElement;
    aliasBox.checked = !root.classList.contains("ids-only");
    aliasBox.addEventListener("change", function () {
      root.classList.toggle("ids-only", !aliasBox.checked);
      try { localStorage.setItem("reacta-ids-only", aliasBox.checked ? "0" : "1"); } catch (e) {}
    });
  }

  // ------------------------------------------------------------ score filter
  var filter = document.getElementById("score-filter");
  var list = document.getElementById("score-table");
  if (filter && list) {
    filter.hidden = false;
    var fmsg = document.getElementById("score-filter-msg");
    var rows = $$("li[data-source]", list);
    filter.addEventListener("change", function (e) {
      var v = e.target.value, n = 0;
      rows.forEach(function (r) {
        var on = v === "all" || r.dataset.source === v;
        r.hidden = !on;
        if (on) n++;
      });
      list.classList.toggle("is-filtered", v !== "all");
      fmsg.textContent = v === "all" ? "" : n === 0
        ? "Tidak ada lagu jenis ini di " + rows.length + " skor tertinggi."
        : n + " dari " + rows.length + " lagu ditampilkan.";
    });
  }

  // ------------------------------------------------------------ loading poll
  var poll = $("[data-poll]");
  if (poll) {
    var tick = function () {
      fetch(poll.dataset.poll, { cache: "no-store" })
        .then(function (r) { return r.json(); })
        .then(function (s) { if (s.state !== "loading") location.reload(); else setTimeout(tick, 2000); })
        .catch(function () { setTimeout(tick, 4000); });
    };
    setTimeout(tick, 1500);
  }

  // ------------------------------------------------------------ user grid: show in batches
  var grid = document.getElementById("user-grid");
  var more = document.getElementById("more-users");
  if (grid && more) {
    var items = $$("li", grid);
    var batch = parseInt(grid.dataset.batch, 10) || 24;
    var shown = Math.min(batch, items.length);
    var moreMsg = document.getElementById("more-users-msg");
    var render = function () {
      items.forEach(function (li, i) { if (i < shown) li.removeAttribute("data-hidden"); else li.setAttribute("data-hidden", ""); });
      more.hidden = shown >= items.length;
      moreMsg.textContent = shown + " dari " + items.length + " user ditampilkan." +
        (shown >= items.length ? " Cari ID lain lewat kolom di atas." : "");
    };
    more.addEventListener("click", function () {
      var first = items[shown];
      shown = Math.min(shown + batch, items.length);
      render();
      if (first) first.querySelector("a").focus();
    });
    render();
  }

  // ------------------------------------------------------------ picker (home)
  var form = document.getElementById("pick-form");
  if (form) {
    var input = document.getElementById("user");
    var dl = document.getElementById("user-list");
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
            dl.innerHTML = "";
            j.users.forEach(function (u) {
              var o = document.createElement("option");
              o.value = u.user_id; o.textContent = (u.name ? u.name + ", " : "") + u.n_sessions + " sesi";
              dl.appendChild(o);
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
        setMsg(userMsg, "Isi ID user dengan angka, atau pilih dari daftar di bawah.", true);
        input.focus();
        return;
      }
      btn.setAttribute("aria-disabled", "true");
      setMsg(submitMsg, "Menghitung trace untuk user " + id + ". Ini bisa butuh beberapa detik.");
    });
  }
})();
