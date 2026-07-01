/* =====================================================================
   Golf Memorabilia Catalog — shared logic (landing + category pages)
   Data comes from assets/data.js (window.CATALOG_ITEMS / CATALOG_META).
   Logged-in edits are stored per-browser in localStorage and merged over
   the base data; use "Export items.json" to save them back to the source.
   ===================================================================== */
(function () {
"use strict";

const BASE = window.CATALOG_ITEMS || [];
const META = window.CATALOG_META || {};
const OVR_KEY = "gm_overrides", AUTH_KEY = "gm_auth";
const CREDS = { user: "kmorgan", pass: "tw97" };  // NOTE: client-side gate only, not real security.

const CATEGORY_ORDER = [
  "Masters Pin Flags", "Masters Scorecard : Signed", "Masters Scorecard : Multi-Signed",
  "Masters Scorecard : Unknown / Needs Review", "Score Cards", "Tournament Flag : Signed", "Tournament Flag : Multi-Signed",
  "Masters Badge : Admission", "Golf Ball : Signed", "Photograph : Signed", "Program / Ticket : Signed",
  "Pin Flag : Signed", "Miscellaneous Memorabilia", "Misc"
];
const SUBCATEGORY_ORDER = ["Champions", "Multi-Signed"];
const REVIEW_STATUSES = ["Unknown", "AI Suggested", "Needs Review", "Confirmed", "Rejected"];

/* ---------- helpers ---------- */
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
function catRank(c) { const i = CATEGORY_ORDER.indexOf(c); return i === -1 ? CATEGORY_ORDER.length : i; }
// Newest year first; items without an identified year sort to the end, then by title.
function byYearDesc(a, b) {
  const ya = a.year == null ? -Infinity : +a.year, yb = b.year == null ? -Infinity : +b.year;
  if (ya !== yb) return yb - ya;
  return String(a.title).localeCompare(String(b.title));
}
function slug(c) { return String(c).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }
function esc(s) { return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
function money(v) { return v == null || v === "" ? "—" : "$" + Number(v).toLocaleString(); }
function statusClass(status) {
  return ({ "Unknown": "st-unknown", "AI Suggested": "st-ai", "Needs Review": "st-needs",
    "Confirmed": "st-confirmed", "Rejected": "st-rejected", "Authenticated": "st-authentic",
    "Unauthenticated": "st-rejected", "Pending": "st-pending", "N/A": "st-unknown" }[status]) || "st-unknown";
}
function imgOrPlaceholder(src, cls, ph) {
  return `<img class="${cls}" src="${esc(src)}" alt="" loading="lazy"
    onerror="this.style.display='none';this.insertAdjacentHTML('afterend','<span class=&quot;ph&quot;>${ph}</span>')">`;
}

/* ---------- data + local edits ---------- */
function overrides() { try { return JSON.parse(localStorage.getItem(OVR_KEY)) || {}; } catch (e) { return {}; } }
function setOverrides(o) { localStorage.setItem(OVR_KEY, JSON.stringify(o)); }
function isEdited(id) { return !!overrides()[id]; }
function getItems() { const o = overrides(); return BASE.map(it => o[it.id] ? Object.assign({}, it, o[it.id]) : it); }
function getItem(id) { return getItems().find(x => x.id === id); }
function isAuthed() { return localStorage.getItem(AUTH_KEY) === "1"; }

/* ---------- auth UI (shared header button + login modal) ---------- */
function renderAuthbar() {
  const bar = $("#authbar"); if (!bar) return;
  if (isAuthed()) {
    bar.innerHTML =
      `<span class="who">Signed in as ${esc(CREDS.user)}</span>
       <button class="btn btn-gold" id="btn-export">Export items.json</button>
       <button class="btn btn-auth" id="btn-discard" title="Remove local edits from this browser">Discard edits</button>
       <button class="btn btn-auth" id="btn-logout">Log out</button>`;
    $("#btn-logout").onclick = () => { localStorage.removeItem(AUTH_KEY); location.reload(); };
    $("#btn-export").onclick = exportJson;
    $("#btn-discard").onclick = () => {
      if (confirm("Remove all local edits saved in this browser? The exported/source data is not affected.")) {
        localStorage.removeItem(OVR_KEY); location.reload();
      }
    };
  } else {
    bar.innerHTML = `<button class="btn btn-auth" id="btn-login">Owner login</button>`;
    $("#btn-login").onclick = openLogin;
  }
}
function openLogin() {
  let m = $("#login-modal");
  if (!m) {
    m = document.createElement("div");
    m.className = "modal-backdrop"; m.id = "login-modal";
    m.innerHTML =
      `<div class="modal narrow">
        <button class="modal-close" data-close aria-label="Close">&times;</button>
        <div class="login-body">
          <h2>Owner login</h2>
          <p>Sign in to edit captions, players, and categories. Editing tools stay hidden for visitors.</p>
          <label for="lg-user">Username</label>
          <input id="lg-user" autocomplete="username">
          <label for="lg-pass">Password</label>
          <input id="lg-pass" type="password" autocomplete="current-password">
          <div class="login-err" id="lg-err"></div>
          <div class="login-actions">
            <button class="btn btn-gold" id="lg-go">Sign in</button>
            <button class="btn btn-ghost" data-close>Cancel</button>
          </div>
        </div>
      </div>`;
    document.body.appendChild(m);
    $$("[data-close]", m).forEach(b => b.onclick = () => m.classList.remove("open"));
    m.addEventListener("click", e => { if (e.target === m) m.classList.remove("open"); });
    const attempt = () => {
      const u = $("#lg-user").value.trim(), p = $("#lg-pass").value;
      if (u === CREDS.user && p === CREDS.pass) { localStorage.setItem(AUTH_KEY, "1"); location.reload(); }
      else $("#lg-err").textContent = "Incorrect username or password.";
    };
    $("#lg-go").onclick = attempt;
    m.addEventListener("keydown", e => { if (e.key === "Enter") attempt(); });
  }
  m.classList.add("open");
  setTimeout(() => $("#lg-user").focus(), 30);
}
function exportJson() {
  const blob = new Blob([JSON.stringify(getItems(), null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = "items.json";
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

/* ---------- card + modal (shared) ---------- */
function cardHTML(it) {
  const playerBadges = (it.players || []).filter(p => p && p !== "Unknown").slice(0, 3)
    .map(p => `<span class="badge player">${esc(p)}</span>`).join("");
  const main = it.images && it.images[0] ? imgOrPlaceholder(it.images[0], "", "⛳") : `<span class="ph">⛳</span>`;
  const yearBadge = it.year ? `<span class="badge year">${esc(it.year)}</span>` : "";
  // Review status is an internal workflow tag — visitors don't see it, only the owner.
  const reviewBadge = isAuthed() ? `<span class="badge dot ${statusClass(it.reviewStatus)}">${esc(it.reviewStatus)}</span>` : "";
  const editedBadge = isAuthed() && isEdited(it.id) ? '<span class="edit-badge">EDITED</span>' : "";
  return `
    <article class="card" tabindex="0" role="button" data-id="${esc(it.id)}" aria-label="${esc(it.title)}">
      <div class="thumb">${main}<span class="type-tag">${esc(it.itemType)}</span></div>
      <div class="body">
        <h3>${esc(it.title)}${editedBadge}</h3>
        <div class="meta">${esc(it.tournament)}${it.course && it.course !== "N/A" && it.course !== "Various" ? " · " + esc(it.course) : ""}</div>
        <div class="players">${yearBadge}${playerBadges}</div>
        <div class="badges">
          ${reviewBadge}
        </div>
      </div>
    </article>`;
}

// Render a flat grid, or — when items carry a `subcategory` — grouped sections
// (e.g. Champions / Multi-Signed within "Masters Pin Flags"). Sorting within each
// group is preserved from the caller.
function resultsHTML(results) {
  const subs = [...new Set(results.map(r => r.subcategory).filter(Boolean))];
  if (!subs.length) return `<div class="grid">${results.map(cardHTML).join("")}</div>`;
  subs.sort((a, b) => {
    const ia = SUBCATEGORY_ORDER.indexOf(a), ib = SUBCATEGORY_ORDER.indexOf(b);
    return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
  });
  let html = "";
  subs.forEach(s => {
    const g = results.filter(r => r.subcategory === s);
    html += `<div class="subhead"><h3>${esc(s)}</h3><span>${g.length}</span></div>
      <div class="grid">${g.map(cardHTML).join("")}</div>`;
  });
  const none = results.filter(r => !r.subcategory);
  if (none.length) html += `<div class="grid">${none.map(cardHTML).join("")}</div>`;
  return html;
}

const modal = () => $("#modal");
let lastFocused = null;

/* ---------- image lightbox (click the detail image to enlarge) ---------- */
function lightbox() { return $("#lightbox"); }
function closeLightbox() { const lb = lightbox(); if (lb) lb.classList.remove("open"); }
function openLightbox(src) {
  let lb = lightbox();
  if (!lb) {
    lb = document.createElement("div");
    lb.id = "lightbox"; lb.className = "lightbox";
    lb.innerHTML = `<button class="lightbox-close" aria-label="Close">&times;</button><img alt="">`;
    document.body.appendChild(lb);
    lb.addEventListener("click", closeLightbox);   // click anywhere (backdrop or image) closes
  }
  lb.querySelector("img").src = src;
  lb.classList.add("open");
}

function autographHTML(a) {
  const isAI = a.status === "AI Suggested";
  const owner = isAuthed();
  const alts = (a.alternativeMatches && a.alternativeMatches.length)
    ? `<div class="auto-row"><b>Alternative matches:</b> ${esc(a.alternativeMatches.join("; "))}</div>` : "";
  // Owner-only: the workflow status badge and the internal review notes.
  const statusBadge = owner ? `<span class="badge dot ${statusClass(a.status)}">${esc(a.status)}</span>` : "";
  const reviewNotes = owner && a.notes ? `<div class="auto-row"><b>Review notes:</b> ${esc(a.notes)}</div>` : "";
  return `
    <div class="auto-card">
      <div class="auto-head">
        <span class="auto-name">${esc(a.suggestedPlayer || "Unknown")}${isAI ? '<span class="ai-flag">AI SUGGESTED</span>' : ""}</span>
        ${statusBadge}
      </div>
      ${a.confidence ? `<div class="auto-row"><b>Confidence:</b> ${esc(a.confidence)}</div>` : ""}
      ${a.visibleLetters ? `<div class="auto-row"><b>Visible letters:</b> ${esc(a.visibleLetters)}</div>` : ""}
      ${a.reasoning ? `<div class="auto-row"><b>Reasoning:</b> ${esc(a.reasoning)}</div>` : ""}
      ${a.supportingContext ? `<div class="auto-row"><b>Supporting context:</b> ${esc(a.supportingContext)}</div>` : ""}
      ${alts}
      ${reviewNotes}
    </div>`;
}

function openModal(id) {
  const it = getItem(id); if (!it) return;
  lastFocused = document.activeElement;
  const body = $("#modal-body");
  const imgs = it.images && it.images.length ? it.images : [];
  const mainImg = imgs.length ? imgOrPlaceholder(imgs[0], "", "⛳") : `<span class="ph">⛳</span>`;
  const thumbs = imgs.length > 1
    ? `<div class="thumbs">${imgs.map((src, i) => `<button class="${i === 0 ? "active" : ""}" data-idx="${i}" aria-label="Photo ${i + 1}">${imgOrPlaceholder(src, "", "⛳")}</button>`).join("")}</div>`
    : "";
  const players = (it.players || []).filter(p => p && p !== "Unknown");
  const hasAI = (it.autographs || []).some(a => a.status === "AI Suggested");
  const editBtn = isAuthed() ? `<button class="btn btn-ghost" id="btn-edit">Edit</button>` : "";

  body.innerHTML = `
    <div class="gallery">
      <div class="main-img" id="main-img">${mainImg}</div>
      ${thumbs}
    </div>
    <div class="detail">
      <div class="detail-head">
        <div>
          <h2 id="m-title">${esc(it.title)}</h2>
          <div class="sub">${esc(it.id)} · ${esc(it.itemType)}${it.year ? " · " + esc(it.year) : ""}</div>
        </div>
        ${editBtn}
      </div>
      <span class="cat-pill">${esc(it.category)}</span>
      ${isAuthed() ? `<div class="badges"><span class="badge dot ${statusClass(it.reviewStatus)}">Review: ${esc(it.reviewStatus)}</span></div>` : ""}
      <dl class="spec">
        <dt>Category</dt><dd>${esc(it.category)}</dd>
        <dt>Tournament</dt><dd>${esc(it.tournament)}</dd>
        <dt>Course</dt><dd>${esc(it.course)}</dd>
        <dt>Players</dt><dd>${players.length ? esc(players.join(", ")) : "—"}</dd>
        <dt>Estimated Value</dt><dd>${money(it.estimatedValue)}</dd>
        <dt>Condition</dt><dd>${esc(it.condition)}</dd>
      </dl>
      <div class="section-title">Notes</div>
      <div class="notes-box">${esc(it.notes) || "—"}</div>
      <div class="section-title">Autographs &amp; Suggestions</div>
      ${(it.autographs && it.autographs.length) ? it.autographs.map(autographHTML).join("") : `<div class="notes-box">No autographs recorded.</div>`}
      ${hasAI ? `<div class="disclaimer">⚠ AI-suggested identities are not confirmed. Verify against exemplars and a COA before relying on them.</div>` : ""}
    </div>`;

  const mainWrap = $("#main-img");
  let curSrc = imgs.length ? imgs[0] : null;
  if (curSrc) {
    mainWrap.classList.add("zoomable");
    mainWrap.onclick = () => openLightbox(curSrc);
  }
  $$(".thumbs button", body).forEach(btn => btn.onclick = () => {
    $$(".thumbs button", body).forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    curSrc = imgs[+btn.dataset.idx];
    mainWrap.innerHTML = imgOrPlaceholder(curSrc, "", "⛳");
  });
  if (isAuthed()) $("#btn-edit").onclick = () => openEditForm(it.id);

  modal().classList.add("open");
  document.body.style.overflow = "hidden";
  $("#modal-close").focus();
}

function closeModal() {
  modal().classList.remove("open");
  document.body.style.overflow = "";
  if (lastFocused) lastFocused.focus();
}

/* ---------- edit form (owner only) ---------- */
function openEditForm(id) {
  const it = getItem(id);
  const body = $("#modal-body");
  const sel = (id2, opts, val) => `<select id="${id2}">${opts.map(o => `<option ${o === val ? "selected" : ""}>${esc(o)}</option>`).join("")}</select>`;
  const catOpts = CATEGORY_ORDER.slice();
  if (!catOpts.includes(it.category)) catOpts.unshift(it.category);

  body.innerHTML = `
    <div class="detail" style="grid-column:1/-1">
      <h2>Edit — ${esc(it.title)}</h2>
      <div class="editing-note">Changes are saved in this browser only. Use <b>Export items.json</b> in the header, then drop the file into <code>output/data/items.json</code> (or update <code>build_catalog.py</code>) to make them permanent.</div>
      <form class="edit-form" id="edit-form">
        <div class="field"><label>Title</label><input id="e-title" value="${esc(it.title)}"></div>
        <div class="row2">
          <div class="field"><label>Category</label>${sel("e-category", catOpts, it.category)}</div>
          <div class="field"><label>Item type</label><input id="e-type" value="${esc(it.itemType)}"></div>
        </div>
        <div class="row2">
          <div class="field"><label>Year</label><input id="e-year" value="${it.year == null ? "" : esc(it.year)}" placeholder="e.g. 2004"></div>
          <div class="field"><label>Estimated value (USD)</label><input id="e-value" value="${it.estimatedValue == null ? "" : esc(it.estimatedValue)}" placeholder="e.g. 500"></div>
        </div>
        <div class="field"><label>Players (comma-separated)</label><input id="e-players" value="${esc((it.players || []).join(", "))}"></div>
        <div class="row2">
          <div class="field"><label>Review status</label>${sel("e-review", REVIEW_STATUSES, it.reviewStatus)}</div>
          <div class="field"><label>Condition</label><input id="e-condition" value="${esc(it.condition)}"></div>
        </div>
        <div class="field"><label>Notes / caption</label><textarea id="e-notes" rows="4">${esc(it.notes)}</textarea></div>
        <div class="edit-actions">
          <button type="button" class="btn btn-gold" id="e-save">Save changes</button>
          <button type="button" class="btn btn-ghost" id="e-cancel">Cancel</button>
          ${isEdited(it.id) ? `<button type="button" class="btn btn-auth" id="e-revert" style="color:#b02a2a">Revert to original</button>` : ""}
        </div>
      </form>
    </div>`;

  $("#e-cancel").onclick = () => openModal(id);
  $("#e-save").onclick = () => {
    const num = v => { v = v.trim(); return v === "" ? null : (isNaN(+v) ? v : +v); };
    const list = v => v.split(",").map(s => s.trim()).filter(Boolean);
    const patch = {
      title: $("#e-title").value.trim(),
      category: $("#e-category").value,
      itemType: $("#e-type").value.trim(),
      year: num($("#e-year").value),
      estimatedValue: num($("#e-value").value),
      players: list($("#e-players").value),
      reviewStatus: $("#e-review").value,
      condition: $("#e-condition").value.trim(),
      notes: $("#e-notes").value.trim(),
    };
    const o = overrides(); o[id] = Object.assign({}, o[id], patch); setOverrides(o);
    openModal(id);
    if (typeof window._gmRerender === "function") window._gmRerender();
    renderAuthbar();
  };
  const rev = $("#e-revert");
  if (rev) rev.onclick = () => {
    const o = overrides(); delete o[id]; setOverrides(o);
    openModal(id);
    if (typeof window._gmRerender === "function") window._gmRerender();
    renderAuthbar();
  };
}

/* ---------- wire the modal container once ---------- */
function wireModal(container) {
  container.addEventListener("click", e => {
    const card = e.target.closest(".card");
    if (card) openModal(card.dataset.id);
  });
  container.addEventListener("keydown", e => {
    if ((e.key === "Enter" || e.key === " ") && e.target.classList && e.target.classList.contains("card")) {
      e.preventDefault(); openModal(e.target.dataset.id);
    }
  });
  $("#modal-close").onclick = closeModal;
  modal().addEventListener("click", e => { if (e.target === modal()) closeModal(); });
  document.addEventListener("keydown", e => {
    if (e.key !== "Escape") return;
    if (lightbox() && lightbox().classList.contains("open")) { closeLightbox(); return; }
    if (modal().classList.contains("open")) closeModal();
  });
}

/* =====================================================================
   PAGE: landing (index.html)
   ===================================================================== */
function initLanding() {
  // welcome hero
  const hero = $("#hero");
  if (hero && META.welcome) {
    hero.innerHTML = `
      <div class="photo">${META.logo ? imgOrPlaceholder(META.logo, "", "⛳") : `<span class="ph">⛳</span>`}</div>
      <div class="intro">
        <h2>${esc(META.title || "Golf Memorabilia Collection")}</h2>
        <p>${esc(META.welcome)}</p>
        ${META.owner ? `<div class="sig">— ${esc(META.owner)}</div>` : ""}
      </div>`;
  }
  // category tiles
  const items = getItems();
  const groups = {};
  items.forEach(it => { (groups[it.category] = groups[it.category] || []).push(it); });
  const cats = Object.keys(groups).sort((a, b) => catRank(a) - catRank(b));
  $("#cat-tiles").innerHTML = cats.map(cat => {
    const g = groups[cat];
    const cover = g.find(x => x.images && x.images[0]);
    const img = cover ? imgOrPlaceholder(cover.images[0], "", "⛳") : `<span class="ph">⛳</span>`;
    return `
      <a class="cat-tile" href="category.html?cat=${encodeURIComponent(slug(cat))}">
        <div class="cover">${img}<span class="pill">${g.length}</span></div>
        <div class="label"><h4>${esc(cat)}</h4><div class="go">${g.length} item${g.length === 1 ? "" : "s"} →</div></div>
      </a>`;
  }).join("");

  // filters (player + type): when active, swap the category tiles for a filtered grid
  const fPlayer = $("#f-player"), fType = $("#f-type");
  if (fPlayer && fType) {
    const opts = (set) => [...set].sort((a, b) => String(a).localeCompare(String(b)))
      .map(v => `<option value="${String(v).replace(/"/g, "&quot;")}">${esc(v)}</option>`).join("");
    const players = new Set(), types = new Set();
    items.forEach(it => {
      (it.players || []).forEach(p => p && p !== "Unknown" && players.add(p));
      if (it.itemType) types.add(it.itemType);
    });
    fPlayer.innerHTML = `<option value="">All Players</option>` + opts(players);
    fType.innerHTML = `<option value="">All Types</option>` + opts(types);

    const apply = () => {
      const pv = fPlayer.value, tv = fType.value;
      const browse = $("#browse"), main = $("#results"), count = $("#count");
      if (!pv && !tv) { browse.hidden = false; main.hidden = true; count.textContent = ""; return; }
      const results = getItems().filter(it =>
        (!pv || (it.players || []).includes(pv)) && (!tv || it.itemType === tv)).sort(byYearDesc);
      browse.hidden = true; main.hidden = false;
      count.innerHTML = `Showing <b>${results.length}</b> matching item${results.length === 1 ? "" : "s"}`;
      main.innerHTML = results.length
        ? `<div class="grid">${results.map(cardHTML).join("")}</div>`
        : `<div class="empty"><div class="big">🔍</div>No items match your filters.</div>`;
    };
    fPlayer.onchange = apply; fType.onchange = apply;
    $("#clear").onclick = () => { fPlayer.value = ""; fType.value = ""; apply(); };
    window._gmRerender = apply;
    wireModal($("#results"));
    apply();
  }
}

/* =====================================================================
   PAGE: category (category.html?cat=slug)
   ===================================================================== */
const CAT_FILTERS = [
  { el: "#f-player", key: "players", label: "All Players", multi: true },
  { el: "#f-year", key: "year", label: "All Years", num: true },
  { el: "#f-type", key: "itemType", label: "All Types" },
];

function initCategory() {
  const params = new URLSearchParams(location.search);
  const wanted = params.get("cat");
  const items = getItems();
  const catName = [...new Set(items.map(i => i.category))].find(c => slug(c) === wanted);
  const titleEl = $("#cat-title h2");

  if (!catName) {
    titleEl.textContent = "Category not found";
    $("#main").innerHTML = `<div class="empty"><div class="big">🔍</div>That category doesn’t exist. <a href="index.html">Back to categories</a>.</div>`;
    return;
  }
  document.title = catName + " — Golf Memorabilia Catalog";
  titleEl.textContent = catName;
  const inCat = () => getItems().filter(i => i.category === catName);

  // populate filters from this category's items
  const src = inCat();
  CAT_FILTERS.forEach(f => {
    const sel = $(f.el);
    const set = new Set();
    src.forEach(it => {
      const v = it[f.key];
      if (f.multi && Array.isArray(v)) v.forEach(x => x && x !== "Unknown" && set.add(x));
      else if (v !== null && v !== undefined && v !== "" && v !== "N/A") set.add(v);
    });
    let vals = [...set].sort((a, b) => f.num ? b - a : String(a).localeCompare(String(b)));
    sel.innerHTML = `<option value="">${f.label}</option>` + vals.map(v => `<option value="${String(v).replace(/"/g, "&quot;")}">${v}</option>`).join("");
    sel.onchange = renderCat;
  });

  function matchesFilters(it) {
    for (const f of CAT_FILTERS) {
      const val = $(f.el).value; if (!val) continue;
      if (f.multi) { if (!(it[f.key] || []).includes(val)) return false; }
      else if (String(it[f.key]) !== val) return false;
    }
    return true;
  }
  function matchesSearch(it, q) {
    if (!q) return true;
    const hay = [it.title, it.itemType, it.year, it.tournament, it.course, it.condition,
      it.notes, it.id, (it.players || []).join(" "),
      (it.autographs || []).map(a => a.suggestedPlayer + " " + a.reasoning + " " + (a.alternativeMatches || []).join(" ")).join(" ")]
      .join(" ").toLowerCase();
    return q.toLowerCase().split(/\s+/).every(t => hay.includes(t));
  }
  function renderCat() {
    const q = $("#search").value.trim();
    const results = inCat().filter(it => matchesFilters(it) && matchesSearch(it, q)).sort(byYearDesc);
    $("#count").innerHTML = `Showing <b>${results.length}</b> of ${inCat().length} in this category`;
    $("#main").innerHTML = results.length
      ? resultsHTML(results)
      : `<div class="empty"><div class="big">🔍</div>No items match your filters.</div>`;
  }
  window._gmRerender = renderCat;
  $("#search").addEventListener("input", renderCat);
  $("#clear").onclick = () => { $("#search").value = ""; CAT_FILTERS.forEach(f => $(f.el).value = ""); renderCat(); };
  wireModal($("#main"));
  renderCat();
}

/* ---------- boot ---------- */
document.addEventListener("DOMContentLoaded", () => {
  renderAuthbar();
  if ($("#landing")) initLanding();
  if ($("#category-page")) initCategory();
});

})();
