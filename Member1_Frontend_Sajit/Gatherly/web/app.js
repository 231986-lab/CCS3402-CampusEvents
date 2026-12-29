import { api } from "./campus-api.js";
const colors = ["tech", "creative", "business", "community", "career"];
const pathsSvg = {
  home: '<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"/>',
  calendar:
    '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18"/>',
  ticket:
    '<path d="M2 9a3 3 0 0 0 0 6v3a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-3a3 3 0 0 1 0-6V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2z"/><path d="M13 4v2m0 4v2m0 4v4"/>',
  users:
    '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
  pin: '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
  chart: '<path d="M3 3v18h18"/><path d="m7 15 4-5 3 3 6-7"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  arrow: '<path d="M5 12h14m-6-6 6 6-6 6"/>',
  chevron: '<path d="m9 18 6-6-6-6"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
  edit: '<path d="M12 20h9M16.5 3.5a2.12 2.12 0 0 1 3 3L9 17l-4 1 1-4L16.5 3.5z"/>',
  trash: '<path d="M3 6h18M8 6V4h8v2m3 0-1 15H6L5 6m5 4v7m4-7v7"/>',
  exit: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4M16 17l5-5-5-5m5 5H9"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  close: '<path d="M18 6 6 18M6 6l12 12"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  alert:
    '<path d="M12 9v4m0 4h.01M10.2 3.8 1.9 18a2 2 0 0 0 1.7 3h16.8a2 2 0 0 0 1.7-3L13.8 3.8a2 2 0 0 0-3.6 0Z"/>',
  download: '<path d="M12 3v12m-5-5 5 5 5-5M4 17v3h16v-3"/>',
  sparkle:
    '<path d="m12 2 1.8 6.2L20 10l-6.2 1.8L12 18l-1.8-6.2L4 10l6.2-1.8zM19 17l.7 2.3L22 20l-2.3.7L19 23l-.7-2.3L16 20l2.3-.7z"/>',
  more: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
  filter: '<path d="M4 7h16M7 12h10m-7 5h4"/>',
  userplus:
    '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM19 8v8m-4-4h8"/>',
  copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
  dots: '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
  shield: '<path d="m12 22 8-4V6l-8-4-8 4v12z"/><path d="m9 12 2 2 4-4"/>',
  tag: '<path d="M20 12 12 20a2 2 0 0 1-3 0l-6-6a2 2 0 0 1 0-3l8-8h7a2 2 0 0 1 2 2z"/><circle cx="16" cy="8" r="1"/>',
  reset: '<path d="M3 12a9 9 0 1 0 3-6.7M3 3v6h6"/>',
  settings: '<path d="M4 7h16m-8-4v8M4 17h16m-8-4v8"/>',
};
const icon = (name, size = 18) =>
  `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${pathsSvg[name] || pathsSvg.home}</svg>`;
const esc = (s) =>
  String(s ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const initials = (name) =>
  String(name)
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((x) => x[0] || "")
    .join("")
    .toUpperCase();
function toast(msg, error = false) {
  const root = document.querySelector("#toast-root");
  root.innerHTML = `<div class="toast ${error ? "error" : ""}">${icon(error ? "alert" : "check", 17)} ${esc(msg)}</div>`;
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => (root.innerHTML = ""), 3500);
}
function render() {
  document.title = `${session ? paths[route] : "Sign in"} · Gatherly`;
  if (!session) {
    document.querySelector("#app").innerHTML = renderLogin();
    return;
  }
  document.querySelector("#app").innerHTML =
    `<div class="app-shell"><div class="mobile-shade ${mobileOpen ? "show" : ""}" data-action="close-mobile"></div>${renderSidebar()}<div class="main-wrap">${renderTopbar()}<main id="main-content" class="page">${renderPage()}</main></div></div>`;
}
function renderLogin() {
  return `<main id="main-content" class="login-page"><section class="login-left" aria-label="Event management platform"><div class="login-brand"><span class="brand-logo">${icon("ticket", 23)}</span>gatherly<span style="font-size:19px;color:#bcafff">.</span></div><div class="login-copy"><div class="hero-kicker">${icon("sparkle", 15)} EXPERIENCE MORE</div><h1>Better events.<br><em>Brighter moments.</em></h1><p>One beautiful space to manage events, registrations and people — all together.</p><div class="login-visual"><div><small>Event access pass</small><b style="display:block;margin-top:8px">Your next big<br>moment starts here.</b></div><div class="ticket-stripe"><small>UPM CAMPUS</small>${icon("ticket", 23)}</div></div></div><div class="login-footer">© 2026 Gatherly · CCS3402 Campus events</div></section><section class="login-right"><div class="login-card"><div class="login-topline">Campus events</div><h2>${signup ? "Create student account" : "Sign in to your space"}</h2><p>${signup ? "Use a unique username and email." : "Use your campus event username."}</p><form id="login">${field("username", "Username")}${signup ? field("email", "Email", "email") : ""}${field("password", "Password", "password")}${signup ? field("password2", "Confirm password", "password") : ""}<button class="btn btn-primary login-submit">${signup ? "Create account" : "Sign in"}</button></form><button class="btn btn-ghost" data-action="switch">${signup ? "Back to sign in" : "Create student account"}</button></div></section></main>`;
}
const navLink = (key, ic) =>
  `<button class="nav-item ${route === key ? "active" : ""}" data-action="nav" data-page="${key}" ${route === key ? 'aria-current="page"' : ""}><span class="nav-icon">${icon(ic, 18)}</span><span>${paths[key]}</span>${key === "registrations" ? `<span class="nav-count">${nonCancelled().length}</span>` : ""}</button>`;
function renderSidebar() {
  return `<aside class="sidebar ${mobileOpen ? "mobile-open" : ""}" aria-label="Sidebar navigation"><a class="brand" href="#/dashboard" data-action="nav" data-page="dashboard"><span class="brand-logo">${icon("ticket", 21)}</span><div><div class="brand-name">gatherly<span style="color:#a798ff">.</span></div><div class="brand-suffix">EVENT MANAGER</div></div></a><nav aria-label="Main menu"><div class="nav-label">Workspace</div>${navLink("dashboard", "home")}${navLink("events", "calendar")}${navLink("registrations", "ticket")}${admin() ? `<div class="nav-label">Management</div>${navLink("venues", "pin")}${navLink("categories", "tag")}${navLink("tags", "dots")}` : ""}${navLink("reports", "chart")}</nav><div class="sidebar-spacer"></div><div class="help-panel">${icon("sparkle", 19)}<strong>Make it memorable.</strong><p>Create meaningful experiences with simple event tools.</p><button data-action="nav" data-page="events">Explore events</button></div><div class="side-user"><span class="avatar">${session.role === "admin" ? "AD" : "ST"}</span><span class="side-user-text"><strong>${esc(session.username)}</strong><span>${esc(ROLES[session.role])}</span></span><button class="icon-button side-exit" data-action="logout" title="Sign out" aria-label="Sign out">${icon("exit", 16)}</button></div></aside>`;
}
function stat(label, value, ic, color, foot) {
  return `<div class="stat-card"><div class="stat-top">${esc(label)}<span class="stat-ico ${color}">${icon(ic, 18)}</span></div><strong>${Number(value).toLocaleString("en-GB")}</strong><div class="stat-foot">${esc(foot)}</div></div>`;
}
function openModal(title, subtitle, content, buttons = "") {
  document.querySelector("#modal-root").innerHTML =
    `<div class="modal-backdrop" data-action="modal-backdrop"><section class="modal" role="dialog" aria-modal="true" aria-label="${esc(title)}"><header class="modal-header"><div><h2 class="modal-title">${esc(title)}</h2><p class="modal-subtitle">${esc(subtitle)}</p></div><button class="btn-icon" data-action="close-modal" aria-label="Close modal">${icon("close", 20)}</button></header><div class="modal-body">${content}</div><footer class="modal-footer"><button class="btn btn-outline" data-action="close-modal">Cancel</button>${buttons || `<button class="btn btn-primary" type="button" data-action="submit-modal">${icon("check", 15)} Save changes</button>`}</footer></section></div>`;
  document.body.style.overflow = "hidden";
  setTimeout(
    () =>
      document
        .querySelector(".modal input:not([type=hidden]),.modal select")
        ?.focus(),
    10,
  );
}
function closeModal() {
  document.querySelector("#modal-root").innerHTML = "";
  document.body.style.overflow = "";
}
const paths = {
    dashboard: "Overview",
    events: "Events",
    registrations: "Registrations",
    venues: "Venues",
    categories: "Categories",
    tags: "Tags",
    reports: "Reports",
  },
  ROLES = { admin: "Administrator", student: "Student" };
let signup = false,
  toastTimeout,
  mobileOpen = false,
  session,
  route = "dashboard",
  db = {},
  query = "",
  filter = "",
  busy = false;
const $ = (s) => document.querySelector(s),
  admin = () => session?.role === "admin",
  nonCancelled = () => db.registrations.filter((r) => r.status !== "CANCELLED"),
  find = (k, id) => db[k].find((x) => x.id === id) || {},
  label = (k, id) => esc(find(k, id).name || "—");
const when = (t) =>
  new Date(t).toLocaleString("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Kuala_Lumpur",
  });
function renderTopbar() {
  return `<header class="topbar"><button class="mobile-menu" data-action="toggle-mobile" aria-label="Menu">${icon("menu")}</button><strong>${paths[route]}</strong><div class="topbar-actions"><span>MYT · ${esc(session.username)}</span><button class="btn btn-outline btn-small" data-action="logout">Sign out</button></div></header>`;
}
const button = (a, t, id = "", style = "outline") =>
  `<button type="button" class="btn btn-${style} btn-small" data-action="${a}" data-id="${id}">${t}</button>`;
function table(headers, rows) {
  return `<div class="panel table-scroll"><table><thead><tr>${headers.map((h) => "<th>" + h + "</th>").join("")}</tr></thead><tbody>${rows.join("")}</tbody></table>${rows.length ? "" : '<p class="blank">No matching records.</p>'}</div>`;
}
const row = (...cols) =>
  "<tr>" + cols.map((c) => "<td>" + c + "</td>").join("") + "</tr>";
function metrics() {
  let s = db.summary;
  return (
    '<div class="stats">' +
    stat("Events", s.events, "calendar", "purple", "Campus calendar") +
    stat(
      "Confirmed",
      s.CONFIRMED,
      "ticket",
      "green",
      admin() ? "All students" : "My places",
    ) +
    stat("Attended", s.ATTENDED, "users", "orange", "Checked in") +
    stat("Cancelled", s.CANCELLED, "chart", "pink", "Retained records") +
    "</div>"
  );
}
function cards(items) {
  return (
    '<div class="events-grid">' +
    items
      .map((e) => {
        let r = db.registrations.find((x) => x.event === e.id),
          full = e.booked >= e.capacity,
          closed = Date.parse(e.start_time) <= Date.now();
        return `<article class="event-card"><div class="event-cover cover-${colors[(e.id - 1) % 5]}"><div class="cover-shapes"></div><span class="cover-tag">${label("categories", e.category)}</span><div class="cover-text">${esc(e.title)}</div></div><div class="event-body"><div class="event-meta">${icon("calendar", 15)} ${when(e.start_time)} – ${when(e.end_time).slice(-5)}</div><div class="event-meta">${icon("pin", 15)} ${label("venues", e.venue)}</div><p class="blurb">${esc(e.description)}</p><small>${e.tags.map((id) => "#" + label("tags", id)).join(" ")}</small><progress max="${e.capacity}" value="${e.booked}"></progress><strong>${e.capacity - e.booked} of ${e.capacity} seats left</strong><div class="event-actions">${admin() ? button("edit", "Edit", e.id) + button("delete", "Delete", e.id) : closed ? "Closed" : r && r.status !== "CANCELLED" ? "Registered" : full ? "Full" : r ? button("restore", "Rejoin", r.id, "primary") : button("book", "Register", e.id, "primary")}</div></div></article>`;
      })
      .join("") +
    "</div>"
  );
}
const edits = (id) =>
  button("edit", "Edit", id) + " " + button("delete", "Delete", id);
function results() {
  let data = db[route].filter((o) => {
    let fields =
      route === "events"
        ? [
            o.title,
            o.description,
            find("venues", o.venue).name,
            find("categories", o.category).name,
            ...o.tags.map((id) => find("tags", id).name),
          ]
        : route === "registrations"
          ? [o.username, o.status, find("events", o.event).title]
          : [o.name, o.location, o.description];
    return (
      fields.join(" ").toLowerCase().includes(query.toLowerCase()) &&
      (!filter || String(o.category || o.status) === filter)
    );
  });
  if (route === "events")
    return data.length
      ? cards(data)
      : '<p class="blank">No matching events.</p>';
  if (route === "registrations")
    return table(
      ["Event", "Student", "Booked · MYT", "Status", "Actions"],
      data.map((r) =>
        row(
          esc(find("events", r.event).title),
          esc(r.username),
          when(r.registered_at),
          esc(r.status),
          admin()
            ? edits(r.id)
            : r.status === "ATTENDED"
              ? "Checked in"
              : (r.status === "CANCELLED"
                  ? button("restore", "Rejoin", r.id)
                  : button("cancel", "Cancel", r.id)) +
                " " +
                button("delete", "Delete", r.id),
        ),
      ),
    );
  if (route === "venues")
    return table(
      ["Venue", "Location", "Capacity", "Actions"],
      data.map((v) =>
        row(esc(v.name), esc(v.location), v.capacity, edits(v.id)),
      ),
    );
  return table(
    ["Name", "Linked events", "Actions"],
    data.map((x) =>
      row(
        esc(x.name),
        db.events.filter((e) =>
          route === "tags" ? e.tags.includes(x.id) : e.category === x.id,
        ).length,
        edits(x.id),
      ),
    ),
  );
}
function renderPage() {
  let title =
      route === "dashboard" ? "Hello, " + esc(session.username) : paths[route],
    canAdd =
      admin() && ["events", "categories", "tags", "venues"].includes(route);
  let head = `<div class="page-heading"><div><div class="eyebrow">UNIVERSITI PUTRA MALAYSIA</div><h1>${title}</h1></div>${canAdd ? button("new", "+ New " + singular[route], "", "primary") : route === "registrations" ? button("export", "Export CSV") : ""}</div>`;
  if (route === "dashboard")
    return (
      head +
      metrics() +
      '<div class="panel-head"><h2>Coming up</h2><button class="btn btn-primary" data-action="nav" data-page="events">Browse events →</button></div>' +
      cards(
        db.events
          .filter((e) => Date.parse(e.start_time) > Date.now())
          .slice(0, 3),
      )
    );
  if (route === "reports")
    return (
      head +
      metrics() +
      "<h2>Campus occupancy</h2>" +
      table(
        ["Event", "Venue", "Taken", "Remaining", "Occupancy"],
        db.events.map((e) =>
          row(
            esc(e.title),
            label("venues", e.venue),
            e.booked,
            e.capacity - e.booked,
            Math.round((e.booked / e.capacity) * 100) + "%",
          ),
        ),
      )
    );
  let opts =
    route === "events"
      ? db.categories
      : route === "registrations"
        ? ["CONFIRMED", "CANCELLED", "ATTENDED"].map((name) => ({
            name,
            id: name,
          }))
        : [];
  return (
    head +
    `<div class="toolbar"><input type="search" class="form-control" id="search" aria-label="Search" placeholder="Search ${route}" value="${esc(query)}">${opts.length ? `<select class="filter-select" id="filter" aria-label="Filter"><option value="">All ${route === "events" ? "categories" : "statuses"}</option>${opts.map((o) => `<option value="${o.id}" ${filter === String(o.id) ? "selected" : ""}>${esc(o.name)}</option>`).join("")}</select>` : ""}</div><section id="results">${results()}</section>`
  );
}
const singular = {
  events: "event",
  venues: "venue",
  tags: "tag",
  categories: "category",
  registrations: "registration",
};
function field(k, t, type = "text", v = "", optional = false) {
  return `<label class="form-group"><span class="form-label">${t}</span><input class="form-control" type="${type}" name="${k}" value="${esc(v)}" ${optional ? "" : "required"} ${type === "number" ? 'min="1"' : ""}></label>`;
}
function editor(id) {
  const x = find(route, id),
    f = (k, t, type = "text", opt = false) =>
      field(
        k,
        t,
        type,
        type === "datetime-local" ? x[k]?.slice(0, 16) : x[k],
        opt,
      );
  const select = (k, t, list) =>
    `<label class="form-group"><span class="form-label">${t}</span><select class="form-control" required name="${k}">${list.map((o) => `<option value="${o.id}" ${o.id === x[k] ? "selected" : ""}>${esc(o.name)}</option>`).join("")}</select></label>`;
  let html =
    route === "events"
      ? f("title", "Title") +
        f("description", "Description") +
        select("venue", "Venue", db.venues) +
        select("category", "Category", db.categories) +
        f("start_time", "Starts · MYT", "datetime-local") +
        f("end_time", "Ends · MYT", "datetime-local") +
        f("capacity", "Capacity", "number") +
        '<div class="full">Tags<br>' +
        db.tags
          .map(
            (t) =>
              `<label><input type="checkbox" name="tags" value="${t.id}" ${x.tags?.includes(t.id) ? "checked" : ""}> ${esc(t.name)} </label>`,
          )
          .join("") +
        "</div>"
      : route === "registrations"
        ? select(
            "status",
            "Status",
            ["CONFIRMED", "CANCELLED", "ATTENDED"].map((name) => ({
              id: name,
              name,
            })),
          )
        : f("name", "Name") +
          (route === "venues"
            ? f("location", "Location") + f("capacity", "Capacity", "number")
            : route === "categories"
              ? f("description", "Description", "text", true)
              : "");
  openModal(
    (id ? "Edit " : "New ") + singular[route],
    "Gatherly · Campus events",
    `<form id="editor" data-id="${id || ""}" class="form-grid">${html}<div id="problem" class="full" role="alert"></div></form>`,
  );
}
async function refresh() {
  session = await api("session/");
  if (!session.username) {
    session = null;
    db = {};
    render();
    return;
  }
  if (!admin() && ["venues", "categories", "tags"].includes(route))
    route = "dashboard";
  const keys = [
    "events",
    "venues",
    "categories",
    "registrations",
    "tags",
    "summary",
  ];
  const values = await Promise.all(keys.map((k) => api(k + "/")));
  db = Object.fromEntries(keys.map((k, i) => [k, values[i]]));
  render();
}
async function run(fn) {
  if (busy) return;
  busy = true;
  try {
    await fn();
  } catch (e) {
    if ($("#problem")) $("#problem").textContent = e.message;
    else toast(e.message, true);
  } finally {
    busy = false;
  }
}
function download() {
  const rows = [
    ["Event", "Username", "Status", "Registered"],
    ...db.registrations.map((r) => [
      find("events", r.event).title,
      r.username,
      r.status,
      r.registered_at,
    ]),
  ];
  const csv = rows
    .map((r) =>
      r
        .map(
          (v) =>
            '"' +
            String(v)
              .replace(/^([\s]*[=+@-])/, "'$1")
              .replaceAll('"', '""') +
            '"',
        )
        .join(","),
    )
    .join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  a.download = "registrations.csv";
  a.click();
  URL.revokeObjectURL(a.href);
}
document.addEventListener("input", (e) => {
  if (["search", "filter"].includes(e.target.id)) {
    query = $("#search").value;
    filter = $("#filter")?.value || "";
    $("#results").innerHTML = results();
  }
});
document.addEventListener("click", (e) => {
  let b = e.target.closest("[data-action]");
  if (!b) return;
  let { action: a, page, id } = b.dataset;
  if (a === "modal-backdrop") return;
  e.preventDefault();
  if (a === "submit-modal") return $("#editor").requestSubmit();
  if (a === "close-modal") return closeModal();
  if (a === "toggle-mobile" || a === "close-mobile") {
    mobileOpen = !mobileOpen;
    return render();
  }
  if (a === "switch") {
    signup = !signup;
    return render();
  }
  if (a === "export") return download();
  if (a === "new" || a === "edit") return editor(Number(id));
  run(async () => {
    let msg = "";
    if (a === "nav") {
      route = page;
      mobileOpen = false;
      query = filter = "";
      window.scrollTo(0, 0);
    }
    if (a === "logout") {
      await api("logout/", "POST", {});
      route = "dashboard";
      query = filter = "";
      mobileOpen = false;
    }
    if (a === "book") {
      await api("registrations/", "POST", { event: Number(id) });
      msg = "Registration confirmed.";
    }
    if (a === "restore" || a === "cancel") {
      await api("registrations/" + id + "/", "PATCH", {
        status: a === "restore" ? "CONFIRMED" : "CANCELLED",
      });
      msg = "Booking updated.";
    }
    if (a === "delete") {
      if (!confirm("Permanently delete this record?")) return;
      await api(route + "/" + id + "/", "DELETE");
      msg = "Record deleted.";
    }
    await refresh();
    if (msg) toast(msg);
  });
});
document.addEventListener("submit", (e) => {
  e.preventDefault();
  let form = e.target,
    data = new FormData(form),
    o = Object.fromEntries(data);
  run(async () => {
    if (form.id === "login") {
      if (signup)
        await api("signup/", "POST", {
          username: o.username,
          email: o.email,
          password1: o.password,
          password2: o.password2,
        });
      await api("login/", "POST", {
        username: o.username,
        password: o.password,
      });
      signup = false;
      route = "dashboard";
    } else {
      if (route === "events") {
        o.tags = data.getAll("tags").map(Number);
        for (let k of ["start_time", "end_time"]) o[k] += ":00+08:00";
      }
      const id = form.dataset.id;
      await api(route + "/" + (id ? id + "/" : ""), id ? "PATCH" : "POST", o);
      closeModal();
      toast("Saved successfully.");
    }
    await refresh();
  });
});
run(refresh);
