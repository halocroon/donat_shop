const SECTIONS = ["games", "accounts", "subs"];
const GAMES = [
    { slug: "pubg", name: "PUBG" },
    { slug: "mlbb", name: "Mobile Legends" },
    { slug: "brawl", name: "Brawl Stars" },
    { slug: "apex", name: "Apex Legends" },
    { slug: "genshin", name: "Genshin Impact" },
];

let token = localStorage.getItem("token");
let items = [];
let query = "";
let authMode = "login";

const $ = (id) => document.getElementById(id);
const rub = (n) => n.toLocaleString("ru-RU") + " ₽";
const esc = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const hue = (s) => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 360, 7);

function card(p) {
    const refund = p.is_refundable ? "Возврат возможен" : "Без возврата";
    return `<article class="card">
    <div class="card-art" style="--h:${hue(p.game)}"><span>${esc(p.game)}</span></div>
    <div class="card-body">
      <h3>${esc(p.title)}</h3>
      <p>${esc(p.description)}</p>
      <div class="card-foot">
        <span class="price">${rub(p.price)}</span>
        <span class="badge ${p.is_refundable ? "ok" : "no"}">${refund}</span>
      </div>
      <button class="btn wide buy" type="button" data-id="${p.id}">Купить</button>
    </div>
  </article>`;
}

function logoHtml(game, cls) {
    return `<img class="${cls}" src="/static/img/games/${game.slug}.png" alt="" data-ph="${esc(game.name[0])}">`;
}

function fixLogos(root) {
    root.querySelectorAll("img[data-ph]").forEach((img) => {
        const swap = () => {
            const d = document.createElement("div");
            d.className = "ph " + img.className;
            d.textContent = img.dataset.ph;
            img.replaceWith(d);
        };
        if (img.complete && img.naturalWidth === 0) swap();
        else img.addEventListener("error", swap, { once: true });
    });
}

const matches = (p) => (p.game + " " + p.title).toLowerCase().includes(query);

function renderResults() {
    $("results").hidden = !query;
    if (!query) return;
    const list = items.filter(matches);
    $("resultsTitle").textContent = `Результаты по запросу «${query}»`;
    $("grid-results").innerHTML = list.length ? list.map(card).join("") : `<p class="empty">Ничего не найдено</p>`;
}

function renderCatalog() {
    for (const s of SECTIONS) {
        $("grid-" + s).innerHTML = items.filter((p) => p.section === s).map(card).join("");
    }
    renderResults();
}

function renderTiles() {
    $("tiles").innerHTML = GAMES.map(
        (g) => `<a class="tile" href="#game/${g.slug}">${logoHtml(g, "tile-logo")}<span>${esc(g.name)}</span></a>`
    ).join("");
    fixLogos($("tiles"));
}

function renderGame(game) {
    $("gameTitle").textContent = game.name;
    $("gameLogo").innerHTML = logoHtml(game, "game-logo");
    fixLogos($("gameLogo"));
    const list = items.filter((p) => p.game === game.name);
    const donate = list.filter((p) => p.section === "donate");
    const accounts = list.filter((p) => p.section === "accounts");
    $("grid-game-donate").innerHTML = donate.length ? donate.map(card).join("") : `<p class="empty">Пока нет товаров</p>`;
    $("gameAccountsBlock").hidden = !accounts.length;
    $("grid-game-accounts").innerHTML = accounts.map(card).join("");
}

function route() {
    const m = location.hash.match(/^#game\/([a-z0-9-]+)$/);
    const game = m && GAMES.find((g) => g.slug === m[1]);
    $("home").hidden = !!game;
    $("gameView").hidden = !game;
    if (game) {
        renderGame(game);
        window.scrollTo(0, 0);
        return;
    }
    const target = location.hash.length > 1 && document.getElementById(location.hash.slice(1));
    if (target) target.scrollIntoView();
    else window.scrollTo(0, 0);
}

window.addEventListener("hashchange", route);

$("search").addEventListener("input", (e) => {
    query = e.target.value.trim().toLowerCase();
    if (location.hash.startsWith("#game/")) location.hash = "#home";
    renderResults();
});

async function loadCatalog() {
    items = await (await fetch("/products")).json();
    renderTiles();
    renderCatalog();
    route();
}

function checkout() {
    if (!token) return openAuth("login");
    alert("Создание заказа и фейковая оплата будут на следующем этапе");
}

document.querySelectorAll(".topup-card").forEach((row) => {
    const input = row.querySelector("input");
    const total = row.querySelector(".total");
    const err = row.querySelector(".err");
    let timer;
    let seq = 0;

    async function update() {
        const my = ++seq;
        const r = await fetch(`/topup/quote?platform=${row.dataset.platform}&amount=${encodeURIComponent(input.value)}`);
        if (my !== seq) return;
        if (!r.ok) {
            total.textContent = "—";
            err.textContent = "Сумма от 100 до 15 000 ₽";
            return;
        }
        const q = await r.json();
        total.textContent = rub(q.total);
        err.textContent = "";
    }

    input.addEventListener("input", () => {
        clearTimeout(timer);
        timer = setTimeout(update, 250);
    });
    row.querySelector(".topup-btn").addEventListener("click", checkout);
    update();
});

document.addEventListener("click", (e) => {
    if (e.target.closest(".buy")) checkout();
    const menu = $("accountMenu");
    if (menu && !e.target.closest(".account")) menu.hidden = true;
});

async function errorText(res) {
    const d = (await res.json()).detail;
    const text = Array.isArray(d) ? d.map((x) => x.msg).join(", ") : d;
    return text.replace(/^Value error, /, "");
}

function setMode(mode) {
    authMode = mode;
    $("tabLogin").classList.toggle("active", mode === "login");
    $("tabRegister").classList.toggle("active", mode === "register");
    $("fPass2Label").hidden = mode !== "register";
    $("authSubmit").textContent = mode === "login" ? "Войти" : "Создать аккаунт";
    $("fPass").autocomplete = mode === "login" ? "current-password" : "new-password";
    $("authError").textContent = "";
}

function openAuth(mode) {
    setMode(mode);
    $("authDialog").showModal();
}

async function submitAuth() {
    const username = $("fUser").value.trim();
    const password = $("fPass").value;
    $("authError").textContent = "";
    if (authMode === "register") {
        if (password !== $("fPass2").value) return ($("authError").textContent = "Пароли не совпадают");
        const r = await fetch("/auth/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, password }),
        });
        if (!r.ok) return ($("authError").textContent = await errorText(r));
    }
    const r = await fetch("/auth/login", { method: "POST", body: new URLSearchParams({ username, password }) });
    if (!r.ok) return ($("authError").textContent = await errorText(r));
    token = (await r.json()).access_token;
    localStorage.setItem("token", token);
    $("authDialog").close();
    renderAuth();
}

function logout() {
    token = null;
    localStorage.removeItem("token");
    renderAuth();
}

async function renderAuth() {
    if (!$("chat").hidden) openChat();
    const box = $("auth");
    if (token) {
        const r = await fetch("/auth/me", { headers: { Authorization: "Bearer " + token } });
        if (r.ok) {
            const u = await r.json();
            const role = u.role === "admin" ? " (админ)" : "";
            box.innerHTML = `<div class="account">
        <button class="account-btn" id="accountBtn" type="button">
          <span class="avatar">${esc(u.username[0].toUpperCase())}</span>
          <span>${esc(u.username)}</span>
        </button>
        <div class="menu" id="accountMenu" hidden>
          <div class="menu-name">${esc(u.username)}${role}</div>
          <button class="menu-item" type="button" disabled>Аватар и профиль, скоро</button>
          <button class="menu-item" id="logout" type="button">Выйти</button>
        </div>
      </div>`;
            $("accountBtn").onclick = (e) => {
                e.stopPropagation();
                $("accountMenu").hidden = !$("accountMenu").hidden;
            };
            $("logout").onclick = logout;
            return;
        }
        token = null;
        localStorage.removeItem("token");
    }
    box.innerHTML = `<button class="btn" id="loginBtn" type="button">Войти</button>`;
    $("loginBtn").onclick = () => openAuth("login");
}

function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("theme", theme);
    document.querySelectorAll(".seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.theme === theme));
}

document.querySelectorAll(".seg-btn").forEach((b) => b.addEventListener("click", () => applyTheme(b.dataset.theme)));
$("settingsBtn").onclick = () => $("settingsDialog").showModal();
$("settingsClose").onclick = () => $("settingsDialog").close();

$("tabLogin").onclick = () => setMode("login");
$("tabRegister").onclick = () => setMode("register");
$("authSubmit").onclick = submitAuth;
$("doClose").onclick = () => $("authDialog").close();
$("authDialog").addEventListener("keydown", (e) => {
    if (e.key === "Enter") submitAuth();
});

let chatSessionId = null;

const authHeaders = () => ({ Authorization: "Bearer " + token });

function addMessage(sender, text) {
    const div = document.createElement("div");
    div.className = "msg " + sender;
    div.textContent = text;
    $("chatLog").appendChild(div);
    $("chatLog").scrollTop = $("chatLog").scrollHeight;
}

async function openChat() {
    $("chat").hidden = false;
    $("chatFab").hidden = true;
    $("chatError").textContent = "";
    const log = $("chatLog");
    if (!token) {
        chatSessionId = null;
        log.innerHTML = "";
        addMessage("bot", "Войди в аккаунт, чтобы написать в поддержку.");
        return;
    }
    const r = await fetch("/chat/sessions", { headers: authHeaders() });
    if (r.status === 401) return logout();
    if (!r.ok) return ($("chatError").textContent = await errorText(r));
    const sessions = await r.json();
    let id = sessions.length ? sessions[0].id : null;
    if (id === null) {
        const c = await fetch("/chat/session", { method: "POST", headers: authHeaders() });
        if (!c.ok) return ($("chatError").textContent = await errorText(c));
        id = (await c.json()).id;
    }
    chatSessionId = id;
    const h = await fetch(`/chat/history/${id}`, { headers: authHeaders() });
    if (!h.ok) return ($("chatError").textContent = await errorText(h));
    const history = await h.json();
    log.innerHTML = "";
    if (!history.messages.length) {
        addMessage("bot", "Привет! Я помогу с пополнением, донатом, оплатой и возвратом. Что тебя интересует?");
    }
    history.messages.forEach((m) => addMessage(m.sender, m.text));
}

async function sendMessage() {
    if (!token) return openAuth("login");
    if (!chatSessionId) return openChat();
    const text = $("chatInput").value.trim();
    if (!text) return ($("chatError").textContent = "Сообщение не может быть пустым");
    $("chatError").textContent = "";
    const r = await fetch("/chat/message", {
        method: "POST",
        headers: {...authHeaders(), "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: chatSessionId, text }),
    });
    if (!r.ok) return ($("chatError").textContent = await errorText(r));
    $("chatInput").value = "";
    const data = await r.json();
    addMessage("user", data.user_message.text);
    addMessage("bot", data.bot_message.text);
}

$("chatFab").onclick = openChat;
$("chatClose").onclick = () => {
    $("chat").hidden = true;
    $("chatFab").hidden = false;
};
$("chatSend").onclick = sendMessage;
$("chatInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendMessage();
});

applyTheme(document.documentElement.dataset.theme);
loadCatalog();
renderAuth();