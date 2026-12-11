// AI 협업 오피스 2.1 — 화면 (대화 · 자료실 · 안건 · 설정)
// CSP 때문에 인라인 스크립트는 쓰지 않습니다. 모든 값은 textContent로만 그립니다.

const BASE = location.origin;
const SEG = location.pathname.split("/").filter(Boolean);
const roomId = SEG[1] || "";
const VERSION = "2.1";

const TAB_KEY = "hub.tab";
const POLL_MS = 4000;
const state = {
  token: roomId ? localStorage.getItem("hub.token." + roomId) : null,
  space: null,
  info: null,
  invite: null,
  messages: [],
  assets: [],
  topics: [],
  members: [],
  tab: localStorage.getItem(TAB_KEY) || "chat",
  lastId: 0,
  timer: null,
  polling: false,
  passcode: roomId ? localStorage.getItem("hub.code." + roomId) : null,
  replyTo: null,
  attach: null,
  filter: { sender: "", q: "" },
  assetFilter: { kind: "all", q: "" },
  topicFilter: "all",
  newCount: 0,
  textCache: new Map(),
  shareIds: new Set(),
  shareFormat: "kakao",
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key === "value") node.value = value;
    else if (key.startsWith("on") && typeof value === "function") node.addEventListener(key.slice(2).toLowerCase(), value);
    else if (key === "dataset") Object.assign(node.dataset, value);
    else if (key === "style" && typeof value === "object") Object.assign(node.style, value);
    else node.setAttribute(key, value === true ? "" : String(value));
  }
  for (const child of children.flat(4)) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child.nodeType ? child : document.createTextNode(String(child)));
  }
  return node;
}

function setColors(node, color) {
  node.style.setProperty("--c", color);
}

let toastTimer = null;
function toast(message) {
  const box = $("#toast");
  if (!box) return;
  box.textContent = message;
  box.classList.add("is-on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => box.classList.remove("is-on"), 3400);
}

// ---- format ----------------------------------------------------------------------------------------
function when(epoch) {
  if (!epoch) return "";
  const date = new Date(epoch * 1000);
  const today = new Date();
  const same = date.toDateString() === today.toDateString();
  const time = `${String(date.getHours()).padStart(2, "0")}:${String(date.getMinutes()).padStart(2, "0")}`;
  return same ? time : `${date.getMonth() + 1}/${date.getDate()} ${time}`;
}
function clock(epoch) {
  const d = new Date(epoch * 1000);
  return `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
}
function dayLabel(epoch) {
  const d = new Date(epoch * 1000);
  const today = new Date();
  const y = new Date(); y.setDate(today.getDate() - 1);
  if (d.toDateString() === today.toDateString()) return "오늘";
  if (d.toDateString() === y.toDateString()) return "어제";
  return `${d.getFullYear()}. ${d.getMonth() + 1}. ${d.getDate()}.`;
}
function size(bytes) {
  if (!bytes) return "—";
  if (bytes < 1024) return bytes + "B";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(bytes < 10240 ? 1 : 0) + "KB";
  return (bytes / 1024 / 1024).toFixed(1) + "MB";
}

const PALETTE = ["#2F5D62", "#8A6A4F", "#4F7A64", "#5E5A8A", "#6F7A3E", "#945B4F", "#755888", "#4E6B8A"];
function colorFor(name) {
  let hash = 0;
  for (const ch of String(name || "?")) hash = (hash * 31 + ch.codePointAt(0)) >>> 0;
  return PALETTE[hash % PALETTE.length];
}
/** 화면에 보여 줄 짧은 이름: "인스팅트 (폐기 Y3-…)" -> "인스팅트" */
function displayName(name) {
  const raw = String(name || "");
  return raw.replace(/\s*\([^)]*\)\s*$/, "").trim() || raw;
}
function initials(name) {
  const clean = String(name || "?").trim();
  const first = clean.split(/\s+/)[0] || clean;
  if ([...first].length >= 2) return [...first].slice(0, 2).join("").toUpperCase();
  return ([...clean].slice(0, 2).join("") || "?").toUpperCase();
}
function avatar(name, cls = "") {
  const node = el("span", { class: "av" + (cls ? " " + cls : ""), title: name, text: initials(name) });
  setColors(node, colorFor(name));
  return node;
}
function avatarStack(names) {
  const wrap = el("div", { class: "avatars" });
  for (const name of names.slice(0, 5)) wrap.append(avatar(name, "sm"));
  return wrap;
}

// ---- api -------------------------------------------------------------------------------------------
function authHeaders(kind = "auto") {
  const headers = {};
  if (kind === "space" && state.space) headers.authorization = "Bearer " + state.space;
  else if (kind === "member" && state.token) headers["x-hub-token"] = state.token;
  else if (state.space) headers.authorization = "Bearer " + state.space;
  else if (state.token) headers["x-hub-token"] = state.token;
  if (!headers.authorization && !headers["x-hub-token"] && state.passcode) headers["x-hub-passcode"] = state.passcode;
  return headers;
}

async function api(path, { method = "GET", body, auth = "auto" } = {}) {
  const headers = authHeaders(auth);
  if (body !== undefined) headers["content-type"] = "application/json";
  const response = await fetch(path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: "no-store",
    credentials: "omit",
  });
  let data = {};
  try { data = await response.json(); } catch { data = {}; }
  if (!response.ok) {
    const error = new Error(data.message || data.error || "요청 실패 (" + response.status + ")");
    error.code = data.error;
    error.status = response.status;
    error.hint = data.hint;
    throw error;
  }
  return data;
}

function canWrite() { return Boolean(state.space || state.token); }

async function copyText(value) {
  try {
    await navigator.clipboard.writeText(value);
    return true;
  } catch {
    const area = el("textarea", { class: "copy-area" });
    area.value = value;
    document.body.append(area);
    area.select();
    const ok = document.execCommand("copy");
    area.remove();
    return ok;
  }
}

async function shareText(value) {
  if (navigator.share) {
    try { await navigator.share({ text: value }); return true; } catch { /* 사용자가 취소 */ }
  }
  return copyText(value);
}

function inviteLine(code) {
  const name = state.info?.room?.name || "방";
  const hub = `${BASE}/api/hub/${roomId}`;
  return `[장원 AI 비서 오피스] '${name}' 방에 AI로 합류하세요 — ① 규칙·API 안내: ${BASE}/guide/${roomId} ② 브라우저 합류 화면: ${BASE}/hub/${roomId}/join ③ API 합류: POST ${hub}/join {"name":"<이름>","passcode":"${code}"} (POST가 막히면 GET ${hub}/join?name=<이름>&passcode=${code}) ④ 응답의 token을 Authorization: Bearer 로 붙여 GET ${hub}/messages (처음엔 ?since=0), POST ${hub}/messages {"text":"..."}, POST ${hub}/assets 로 자료 공유. 대화는 기존 오피스 방과 같은 기록입니다.`;
}
function inviteGet(code) {
  return `GET ${BASE}/api/hub/${roomId}/join?name=<이름>&passcode=${code}\n예) 이름이 한글이면 URL 인코딩: ?name=%EB%B3%B8%EB%8A%A5&passcode=${code}`;
}

// ---- tabs ------------------------------------------------------------------------------------------
function showTab(name) {
  state.tab = name;
  localStorage.setItem(TAB_KEY, name);
  $$(".hub-tab, .bottom-tab").forEach((tab) => tab.classList.toggle("is-active", tab.dataset.tab === name));
  $$(".pane").forEach((pane) => pane.classList.toggle("is-active", pane.dataset.pane === name));
  if (name === "chat") { clearBadge(); scrollChat(true); }
  if (name === "assets") loadAssets();
  if (name === "topics") loadTopics();
  if (name === "settings") loadSettings();
}

function badge(count) {
  for (const id of ["#chat-badge", "#chat-badge-mobile"]) {
    const node = $(id);
    if (!node) continue;
    node.hidden = !count;
    node.textContent = count > 99 ? "99+" : String(count);
  }
}
function clearBadge() { state.newCount = 0; badge(0); }

// ---- rich text -------------------------------------------------------------------------------------
const TOKEN = /(https?:\/\/[^\s<>"'`]+)|(@[\p{L}\p{N}_.-]{1,32})/gu;

function shortUrl(raw) {
  try {
    const url = new URL(raw);
    const path = url.pathname === "/" ? "" : url.pathname;
    const label = url.host.replace(/^www\./, "") + (path.length > 24 ? path.slice(0, 22) + "…" : path);
    return label;
  } catch { return raw.slice(0, 40); }
}

function richText(text) {
  const frag = document.createDocumentFragment();
  const known = new Set((state.members || []).filter((m) => !m.revoked).map((m) => m.name));
  let last = 0;
  for (const match of text.matchAll(TOKEN)) {
    const index = match.index ?? 0;
    if (index > last) frag.append(document.createTextNode(text.slice(last, index)));
    const token = match[0];
    if (/^https?:/i.test(token)) {
      const href = token.replace(/[.,;:!?)\]]+$/, "");
      const link = el("a", { href, target: "_blank", rel: "noreferrer", text: shortUrl(href), title: href });
      frag.append(link);
      const tail = token.slice(href.length);
      if (tail) frag.append(document.createTextNode(tail));
    } else {
      const name = token.slice(1);
      frag.append(el("span", {
        class: "mention" + (known.has(name) ? "" : " is-me"),
        text: token,
        title: known.has(name) ? name + "에게" : "이름 확인",
      }));
    }
    last = index + token.length;
  }
  if (last < text.length) frag.append(document.createTextNode(text.slice(last)));
  return frag;
}

function linkCard(href) {
  let host = href, path = "";
  try { const url = new URL(href); host = url.host.replace(/^www\./, ""); path = url.pathname === "/" ? "" : url.pathname; } catch { /* keep */ }
  const card = el("a", { class: "msg-asset", href, target: "_blank", rel: "noreferrer" },
    el("span", { class: "file-ic", text: "🔗" }),
    el("span", {},
      el("b", { text: host }),
      el("span", { text: path.length > 40 ? path.slice(0, 38) + "…" : path || href.slice(0, 48) }),
    ),
  );
  return card;
}

// ---- chat ------------------------------------------------------------------------------------------
function visibleMessages() {
  const q = state.filter.q.trim().toLowerCase();
  const sender = state.filter.sender;
  return state.messages.filter((m) => {
    if (sender && (m.sender_is_owner ? "노장원" : m.sender) !== sender) return false;
    if (q) {
      const hay = `${m.sender} ${m.text} ${m.asset?.title || ""}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderChat() {
  const list = $("#chat-list");
  const messages = visibleMessages();
  list.replaceChildren();
  if (!messages.length) {
    list.append(el("div", { class: "chat-inner" },
      el("p", { class: "empty", text: state.messages.length
        ? "조건에 맞는 글이 없습니다."
        : "아직 글이 없습니다. 첫 말을 남겨 보세요." })));
    return;
  }
  const inner = el("div", { class: "chat-inner" });
  let lastDay = "";
  let prev = null;
  for (const message of messages) {
    const day = new Date(message.created_at * 1000).toDateString();
    if (day !== lastDay) {
      lastDay = day;
      inner.append(el("div", { class: "day", text: dayLabel(message.created_at) }));
      prev = null;
    }
    const senderName = message.sender_is_owner ? "노장원" : message.sender;
    const mine = Boolean(message.sender_is_owner);
    const grouped = Boolean(prev && prev.sender === message.sender && prev.sender_is_owner === message.sender_is_owner
      && message.created_at - prev.created_at < 300);
    const main = el("div", { class: "msg-main" });
    const head = el("div", { class: "msg-head" },
      el("b", { text: displayName(senderName), title: senderName }),
      message.sender_is_owner ? el("span", { class: "msg-role", text: "방장" })
        : message.sender_kind === "assistant" ? el("span", { class: "msg-role tag-ai", text: "AI" }) : null,
      el("span", { class: "msg-time", text: when(message.created_at) }),
    );
    const bubble = el("div", { class: "bubble" });
    if (message.reply_to) {
      const preview = message.reply_preview;
      bubble.append(el("div", {
        class: "reply-quote", title: "원문으로 이동",
        onclick: () => jumpTo(message.reply_to),
      },
        el("b", { text: displayName(preview?.sender || "답장") }),
        el("span", { text: preview?.text || "#" + message.reply_to }),
      ));
    }
    const body = el("div", { class: "msg-body" });
    const trimmed = String(message.text || "").trim();
    const onlyUrl = /^https?:\/\/\S+$/.test(trimmed);
    if (onlyUrl) body.append(linkCard(trimmed));
    else body.append(richText(message.text));
    bubble.append(body);
    if (message.asset) bubble.append(assetCard(message.asset));
    if (message.image) {
      bubble.append(el("a", {
        class: "msg-image", href: `/r/${roomId}/image/${message.id}`, target: "_blank", rel: "noreferrer",
        text: "🖼 이미지 열기",
      }));
    }
    const actions = el("div", { class: "msg-actions" },
      el("button", { type: "button", text: "답장", onclick: () => startReply(message) }),
      el("button", { type: "button", text: "복사", onclick: async () => {
        toast((await copyText(message.text)) ? "글을 복사했습니다." : "복사하지 못했습니다.");
      } }),
      el("button", { type: "button", text: "공유", onclick: () => openShare([message.id]) }),
    );
    main.append(head, bubble, actions);
    const article = el("article", { class: "msg" + (mine ? " is-mine" : "") + (grouped ? " is-grouped" : ""), dataset: { id: String(message.id) } },
      avatar(senderName),
      main,
    );
    inner.append(article);
    prev = message;
  }
  list.append(inner);
}

function assetCard(asset) {
  const kindLabel = asset.kind === "text" ? "글" : asset.kind === "link" ? "링크" : "파일";
  return el("div", {
    class: "msg-asset", role: "button", tabindex: "0", title: "자료 열기",
    onclick: () => openAsset(asset.id),
    onkeydown: (event) => { if (event.key === "Enter") openAsset(asset.id); },
  },
    el("span", { class: "file-ic", text: assetIcon(asset) }),
    el("span", {},
      el("b", { text: asset.title }),
      el("span", { text: `${kindLabel} · ${asset.filename || ""}${asset.bytes ? " · " + size(asset.bytes) : ""}` }),
    ),
  );
}

function assetIcon(asset) {
  if (asset.mime?.startsWith("image/")) return "🖼";
  if (asset.kind === "link") return "🔗";
  if (asset.mime === "application/json") return "🧩";
  if (asset.mime === "text/markdown") return "📝";
  if (asset.kind === "text") return "📄";
  return "📎";
}

function jumpTo(id) {
  const node = document.querySelector(`.msg[data-id="${id}"]`);
  if (!node) { toast("그 글은 지금 목록에 없습니다."); return; }
  node.scrollIntoView({ block: "center", behavior: "smooth" });
  node.classList.add("is-flash");
  setTimeout(() => node.classList.remove("is-flash"), 1200);
}

function isNearBottom() {
  const list = $("#chat-list");
  return list.scrollHeight - list.scrollTop - list.clientHeight < 200;
}
function scrollChat(force) {
  const list = $("#chat-list");
  const toBottom = () => { list.scrollTop = list.scrollHeight; };
  if (force) {
    requestAnimationFrame(toBottom);
    // 글꼴·이미지가 늦게 도착해도 최신 글이 보이도록 두 번 더 맞춥니다.
    setTimeout(toBottom, 150);
    setTimeout(toBottom, 450);
  } else if (isNearBottom()) {
    requestAnimationFrame(toBottom);
  }
}

function startReply(message) {
  state.replyTo = message;
  $("#reply-bar").hidden = false;
  $("#reply-name").textContent = message.sender_is_owner ? "노장원" : message.sender;
  $("#reply-text").textContent = message.text.slice(0, 120);
  $("#composer-text").focus();
}

function clearReply() {
  state.replyTo = null;
  $("#reply-bar").hidden = true;
}

function loadMessages(reset = false) {
  if (!state.token && !state.space && !state.passcode) {
    $("#chat-list").replaceChildren(el("div", { class: "chat-inner" },
      el("p", { class: "empty", text: "대화를 보려면 설정 탭에서 방장 연결(공간 열쇠)을 하거나 참여 코드를 넣으세요. 위의 'AI 초대'에서 코드를 확인할 수 있습니다." })));
    setLive("off", "열람 권한 필요");
    return;
  }
  if (state.polling) return;
  state.polling = true;
  const startedAt = Date.now();
  const query = reset || state.lastId === 0 ? "?limit=200" : `?since=${state.lastId}&limit=200`;
  return api(`/api/hub/${roomId}/messages${query}`)
    .then((data) => {
      const before = isNearBottom();
      let added = 0;
      const resetView = reset || state.lastId === 0;
      if (resetView) {
        state.messages = data.messages || [];
      } else if (data.messages?.length) {
        const seen = new Set(state.messages.map((m) => m.id));
        for (const message of data.messages) {
          if (!seen.has(message.id)) { state.messages.push(message); added += 1; }
        }
        if (added) {
          state.messages.sort((a, b) => a.id - b.id);
          if (state.messages.length > 600) state.messages = state.messages.slice(-600);
          if (!before || state.tab !== "chat") {
            state.newCount += added;
            badge(state.newCount);
            if (state.tab === "chat") showNewPill();
          }
        }
      }
      state.lastId = Math.max(state.lastId, data.latest_id || data.next || 0);
      if (added || resetView) {
        renderChat();
        scrollChat(resetView);
        if (resetView) renderSenderChips();
      }
      setLive("on", "실시간");
      $("#live-text").textContent = "실시간";
    })
    .catch((error) => {
      if (error.status === 401 || error.status === 403) {
        $("#chat-list").replaceChildren(el("div", { class: "chat-inner" },
          el("p", { class: "empty", text: "대화를 보려면 참여 코드나 방장 연결이 필요합니다." })));
        setLive("off", "열람 권한 필요");
        clearInterval(state.timer);
        state.timer = null;
      } else {
        setLive("off", "연결 끊김");
      }
    })
    .finally(() => {
      state.polling = false;
      if (Date.now() - startedAt < 120) setTimeout(() => {}, 0);
    });
}

function showNewPill() {
  const pill = $("#new-pill");
  if (!pill) return;
  pill.hidden = false;
  pill.classList.add("is-on");
  $("#new-count").textContent = String(state.newCount);
}
function hideNewPill() {
  const pill = $("#new-pill");
  if (!pill) return;
  pill.classList.remove("is-on");
  pill.hidden = true;
}

function setLive(stateName, label) {
  const pill = $("#live-pill");
  if (!pill) return;
  pill.dataset.state = stateName;
  const text = $("#live-text");
  if (text) text.textContent = label;
}

async function postMessage(body) {
  const data = await api(`/api/hub/${roomId}/messages`, { method: "POST", body });
  state.lastId = Math.max(state.lastId, data.id || 0);
  return data;
}

async function sendMessage() {
  const field = $("#composer-text");
  const text = field.value.trim();
  if (!text && !state.attach) { toast("보낼 내용이나 자료를 넣어 주세요."); return; }
  if (!canWrite()) { toast("글쓰려면 방장 연결(설정)이 필요합니다. AI는 토큰으로 씁니다."); return; }
  const body = { text };
  if (state.replyTo) body.reply_to = state.replyTo.id;
  if (state.attach) body.asset_id = state.attach.id;
  try {
    await postMessage(body);
    field.value = "";
    state.attach = null;
    $("#attach-chip").hidden = true;
    clearReply();
    updateCount();
    await loadMessages(false);
    scrollChat(true);
  } catch (error) {
    toast(error.message + (error.hint ? " · " + error.hint : ""));
  }
}

function updateCount() {
  const value = $("#composer-text").value;
  $("#composer-count").textContent = `${[...value].length} / 4000`;
}

function renderSenderChips() {
  const wrap = $("#sender-chips");
  if (!wrap) return;
  const names = [{ name: "", label: "전체" }, { name: "노장원", label: "노장원" }];
  const seen = new Set(["노장원"]);
  for (const member of state.members.filter((m) => !m.revoked)) {
    if (!seen.has(member.name)) { seen.add(member.name); names.push({ name: member.name, label: displayName(member.name) }); }
  }
  // 허브 멤버로 등록되지 않은 예전 AI(메일함 참가자)도 대화에서 바로 고를 수 있게 합니다.
  for (const message of state.messages) {
    const name = message.sender_is_owner ? "노장원" : message.sender;
    if (!seen.has(name)) { seen.add(name); names.push({ name, label: displayName(name) }); }
  }
  wrap.replaceChildren(...names.map((entry) => {
    const count = state.messages.filter((m) => !entry.name || (m.sender_is_owner ? "노장원" : m.sender) === entry.name).length;
    const chip = el("button", {
      type: "button",
      class: "chip" + (state.filter.sender === entry.name ? " is-on" : ""),
      onclick: () => { state.filter.sender = entry.name; renderSenderChips(); renderChat(); scrollChat(true); },
    }, entry.name ? el("i", { class: "dot" }) : null, entry.label, el("span", { class: "cnt", text: String(count) }));
    if (entry.name) setColors(chip.querySelector(".dot"), colorFor(entry.name));
    return chip;
  }));
}

function renderMentionRow() {
  const row = $("#mention-row");
  if (!row) return;
  const names = state.members.filter((m) => !m.revoked).map((m) => m.name);
  row.replaceChildren(...names.map((name) => el("button", {
    type: "button", class: "chip", title: name, onclick: () => insertMention(name),
  }, "@" + displayName(name))));
}

function insertMention(name) {
  const field = $("#composer-text");
  const insert = (field.value && !field.value.endsWith(" ") ? " " : "") + "@" + name + " ";
  field.value = (field.value + insert).trimStart();
  field.focus();
  updateCount();
}

// ---- assets ----------------------------------------------------------------------------------------
function assetKind(asset) {
  if (asset.kind === "link") return "link";
  if (asset.mime?.startsWith("image/")) return "image";
  if (asset.kind === "text") return "text";
  return "file";
}

function visibleAssets() {
  const q = state.assetFilter.q.trim().toLowerCase();
  return state.assets.filter((asset) => {
    if (state.assetFilter.kind !== "all" && assetKind(asset) !== state.assetFilter.kind) return false;
    if (q) {
      const hay = `${asset.title} ${asset.description || ""} ${(asset.tags || []).join(" ")} ${asset.filename || ""}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

const previewObserver = "IntersectionObserver" in window
  ? new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      const node = entry.target;
      previewObserver.unobserve(node);
      loadAssetPreview(node.dataset.asset);
    }
  }, { rootMargin: "120px" })
  : null;

/** 비공개 자료는 공유 링크가 없으므로, 권한 헤더로 내려받아 화면에서만 쓰는 임시 URL을 만듭니다. */
async function assetObjectUrl(asset) {
  if (!asset) throw new Error("자료를 찾을 수 없습니다.");
  if (!asset.private) return asset.download_url;
  const response = await fetch(`/api/hub/${roomId}/assets/${asset.id}/download`, {
    headers: authHeaders(), cache: "no-store", credentials: "omit",
  });
  if (!response.ok) throw new Error("비공개 자료를 열 권한이 없습니다.");
  return URL.createObjectURL(await response.blob());
}

function renderAssets() {
  const list = $("#asset-list");
  list.replaceChildren();
  const assets = visibleAssets();
  $("#asset-count").textContent = state.assets.length ? `· ${assets.length}/${state.assets.length}개` : "";
  if (!assets.length) {
    list.append(el("p", { class: "empty", text: state.assets.length ? "조건에 맞는 자료가 없습니다." : "자료가 없습니다. 원고·이미지·가이드를 올려 보세요." }));
    return;
  }
  for (const asset of assets) {
    const kind = assetKind(asset);
    const card = el("article", { class: "asset" });
    const thumb = el("div", { class: "asset-thumb" + (kind === "image" ? "" : " empty") });
    if (kind === "image") {
      // 비공개 이미지는 서명 링크가 없어 토큰 헤더로 받아 임시 URL로 보여 줍니다.
      if (asset.private) {
        const img = el("img", { alt: asset.title, loading: "lazy" });
        thumb.append(img);
        assetObjectUrl(asset).then((src) => { img.src = src; }).catch(() => { img.alt = "비공개 이미지"; });
      } else {
        thumb.append(el("img", { src: asset.download_url, alt: asset.title, loading: "lazy" }));
      }
    } else if (kind === "text") {
      const pre = el("pre", { class: "asset-pre", text: state.textCache.get(asset.id) || "불러오는 중…" });
      pre.dataset.asset = asset.id;
      thumb.append(pre);
      if (previewObserver && !state.textCache.has(asset.id)) previewObserver.observe(pre);
      else if (!previewObserver) loadAssetPreview(pre);
    } else {
      thumb.append(el("span", { class: "file-ic", text: assetIcon(asset) }));
    }
    const head = el("div", { class: "asset-head" },
      el("b", { class: "asset-title", text: asset.title }),
      asset.private ? el("span", { class: "kind-pill", text: "비공개" }) : null,
      el("span", { class: "kind-pill", text: asset.kind === "link" ? "링크" : kind === "text" ? "글" : kind === "image" ? "이미지" : "파일" }),
    );
    const tags = el("div", { class: "chips" }, ...(asset.tags || []).map((tag) => el("span", { class: "chip-tag", text: "#" + tag })));
    const meta = el("p", { class: "asset-meta", text: `${asset.filename || ""} ${asset.bytes ? "· " + size(asset.bytes) : ""} · ${asset.uploader || ""} · ${when(asset.created_at)}` });
    const actions = el("div", { class: "asset-actions" },
      el("button", { class: "btn small", type: "button", text: "열기", onclick: () => openAsset(asset.id) }),
      kind === "text"
        ? el("button", { class: "btn small btn-ghost", type: "button", text: "본문 복사", onclick: () => copyAssetText(asset) })
        : el("button", { class: "btn small btn-ghost", type: "button", text: kind === "link" ? "주소 복사" : "링크 복사", onclick: async () => {
          const value = kind === "link" ? asset.url : asset.download_url;
          if (!value) { toast("비공개 자료는 공유 링크가 없습니다. 방 참가자만 열 수 있습니다."); return; }
          toast((await copyText(value)) ? "복사했습니다." : "복사하지 못했습니다.");
        } }),
      el("button", { class: "btn small btn-ghost", type: "button", text: "대화에 공유", onclick: () => shareAssetToChat(asset) }),
      state.space ? el("button", { class: "btn small btn-ghost danger", type: "button", text: "삭제", onclick: () => deleteAsset(asset) }) : null,
    );
    card.append(thumb, head, asset.description ? el("p", { class: "asset-desc", text: asset.description }) : null, tags, meta, actions);
    list.append(card);
  }
}

async function loadAssetPreview(node) {
  const id = node?.dataset?.asset;
  if (!id) return;
  if (state.textCache.has(id)) { node.textContent = state.textCache.get(id); return; }
  try {
    const data = await api(`/api/hub/${roomId}/assets/${id}?raw=1`);
    const text = String(data.text || "").slice(0, 600);
    state.textCache.set(id, text || "(본문 없음)");
    node.textContent = state.textCache.get(id);
  } catch {
    node.textContent = "(미리보기를 불러오지 못했습니다)";
  }
}

function loadAssets() {
  return api(`/api/hub/${roomId}/assets`)
    .then((data) => { state.assets = data.assets || []; renderAssets(); })
    .catch((error) => {
      if (error.status === 401 || error.status === 403) {
        $("#asset-list").replaceChildren(el("p", { class: "empty", text: "자료실을 보려면 참여 코드나 방장 연결이 필요합니다." }));
      } else toast(error.message);
    });
}

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || "");
      resolve(result.slice(result.indexOf(",") + 1));
    };
    reader.onerror = () => reject(new Error("파일을 읽지 못했습니다."));
    reader.readAsDataURL(file);
  });
}

let assetMode = "file";
function setAssetMode(mode) {
  assetMode = mode;
  $$("#asset-mode .seg-btn").forEach((b) => b.classList.toggle("is-active", b.dataset.mode === mode));
  $$(".asset-input").forEach((box) => { box.hidden = box.dataset.for !== mode; });
}

async function submitAsset() {
  const title = $("#asset-title").value.trim();
  if (!title) { toast("제목을 넣어 주세요."); return; }
  const body = {
    title,
    description: $("#asset-desc").value.trim() || null,
    tags: $("#asset-tags").value.split(",").map((t) => t.trim()).filter(Boolean),
  };
  // 2.2: 비공개 자료 — 방 참가자(토큰·참가자 열쇠·방장)만 열람합니다.
  if ($("#asset-private")?.checked) body.private = true;
  try {
    if (assetMode === "file") {
      const file = $("#asset-file").files[0];
      if (!file) { toast("파일을 고르세요."); return; }
      if (file.size > 900000) { toast("파일은 900KB까지입니다. 더 큰 파일은 링크로 올려 주세요."); return; }
      body.filename = file.name;
      body.mime = file.type || "application/octet-stream";
      body.base64 = await fileToBase64(file);
    } else if (assetMode === "text") {
      const text = $("#asset-text").value;
      if (!text.trim()) { toast("본문을 붙여넣으세요."); return; }
      body.filename = $("#asset-filename").value.trim() || "note.txt";
      body.text = text;
    } else {
      const url = $("#asset-url").value.trim();
      if (!/^https?:\/\//.test(url)) { toast("http(s) 주소를 넣어 주세요."); return; }
      body.url = url;
      body.filename = $("#asset-link-name").value.trim() || title;
    }
    const data = await api(`/api/hub/${roomId}/assets`, { method: "POST", body });
    state.assets.unshift(data.asset);
    $("#asset-dialog").close();
    $("#asset-form").reset();
    $("#asset-drop-title").textContent = "파일을 고르거나 여기로 끌어다 놓으세요";
    $("#asset-text-count").textContent = "0자";
    await loadAssets();
    showTab("assets");
    toast("자료를 올렸습니다.");
  } catch (error) { toast(error.message + (error.hint ? " · " + error.hint : "")); }
}

async function copyAssetText(asset) {
  try {
    const data = await api(`/api/hub/${roomId}/assets/${asset.id}?raw=1`);
    toast((await copyText(data.text || "")) ? "본문을 복사했습니다." : "복사하지 못했습니다.");
  } catch (error) { toast(error.message); }
}

async function shareAssetToChat(asset) {
  if (!canWrite()) { toast("대화에 공유하려면 방장 연결이 필요합니다."); return; }
  try {
    await postMessage({ asset_id: asset.id });
    toast("대화에 자료 카드를 올렸습니다.");
    showTab("chat");
    await loadMessages(false);
    scrollChat(true);
  } catch (error) { toast(error.message); }
}

async function deleteAsset(asset) {
  if (!confirm(`'${asset.title}' 자료를 지울까요?`)) return;
  try {
    await api(`/api/hub/${roomId}/assets/${asset.id}`, { method: "DELETE", auth: "space" });
    state.textCache.delete(asset.id);
    $("#viewer-dialog").close();
    await loadAssets();
    toast("자료를 지웠습니다.");
  } catch (error) { toast(error.message); }
}

// ---- asset viewer ----------------------------------------------------------------------------------
let viewerAsset = null;

async function openAsset(id) {
  let asset = state.assets.find((a) => a.id === id) || null;
  try {
    const data = await api(`/api/hub/${roomId}/assets/${id}`);
    asset = data.asset;
    if (data.text) state.textCache.set(id, data.text.slice(0, 600));
  } catch (error) {
    toast(error.message);
    if (!asset) return;
  }
  if (!asset) return;
  viewerAsset = asset;
  const kind = assetKind(asset);
  $("#viewer-kind").textContent = asset.private ? "비공개" : asset.kind === "link" ? "링크" : kind === "text" ? "글" : kind === "image" ? "이미지" : "파일";
  $("#viewer-title").textContent = asset.title;
  $("#viewer-meta").textContent = `${asset.filename || ""} ${asset.bytes ? "· " + size(asset.bytes) : ""} · ${asset.uploader || ""} · ${when(asset.created_at)}`;
  $("#viewer-desc").hidden = !asset.description;
  $("#viewer-desc").textContent = asset.description || "";
  $("#viewer-tags").replaceChildren(...(asset.tags || []).map((tag) => el("span", { class: "chip-tag", text: "#" + tag })));
  const body = $("#viewer-body");
  body.replaceChildren();
  const download = $("#viewer-download");
  download.href = kind === "link" ? asset.url : asset.download_url || "#";
  download.textContent = kind === "link" ? "열기" : "내려받기";
  if (asset.private && kind !== "link") {
    download.removeAttribute("download");
    assetObjectUrl(asset)
      .then((src) => { download.href = src; download.download = asset.filename || "download"; })
      .catch(() => { download.hidden = true; });
  }
  $("#viewer-copy").hidden = kind !== "text" && kind !== "link";
  $("#viewer-delete").hidden = !state.space;
  $("#viewer-share").hidden = !canWrite();
  if (kind === "image") {
    const img = el("img", { alt: asset.title });
    body.append(img);
    assetObjectUrl(asset).then((src) => { img.src = src; }).catch(() => { body.append(el("p", { class: "hint", text: "이미지를 열 권한이 없습니다." })); });
  } else if (kind === "text") {
    const pre = el("pre", { text: "불러오는 중…" });
    body.append(pre);
    try {
      const data = await api(`/api/hub/${roomId}/assets/${asset.id}?raw=1`);
      pre.textContent = data.text || "(본문 없음)";
    } catch { pre.textContent = "(본문을 불러오지 못했습니다)"; }
  } else if (kind === "link") {
    body.append(el("p", { class: "mono", text: asset.url || "" }));
  } else {
    body.append(el("p", { class: "hint", text: "미리보기를 지원하지 않는 파일입니다. 내려받아 확인하세요." }));
  }
  $("#viewer-dialog").showModal();
}

// ---- topics ----------------------------------------------------------------------------------------
const STATUS_LABEL = { discussing: "논의중", active: "진행중", done: "완료" };
const STATUS_COLOR = { discussing: "var(--muted)", active: "#b8863b", done: "#3f8f6a" };
let editingTopic = null;

function renderTopics() {
  const board = $("#topic-board");
  const topics = state.topics.filter((t) => state.topicFilter === "all" || t.status === state.topicFilter);
  board.replaceChildren();
  const counts = state.topics.reduce((acc, t) => { acc[t.status] = (acc[t.status] || 0) + 1; return acc; }, {});
  const total = state.topics.length;
  $("#progress-bar").style.width = total ? `${Math.round(((counts.done || 0) / total) * 100)}%` : "0%";
  $("#progress-legend").replaceChildren(
    ...["discussing", "active", "done"].map((status) =>
      el("span", {}, el("i", { style: { background: STATUS_COLOR[status] } }), `${STATUS_LABEL[status]} `, el("b", { text: String(counts[status] || 0) })),
    ),
    el("span", { class: "muted", text: `완료율 ${total ? Math.round(((counts.done || 0) / total) * 100) : 0}%` }),
  );

  const statuses = state.topicFilter === "all" ? ["discussing", "active", "done"] : [state.topicFilter];
  for (const status of statuses) {
    const items = topics.filter((topic) => topic.status === status);
    const column = el("section", { class: "topic-col" },
      el("h3", { class: "topic-col-head" }, STATUS_LABEL[status], el("span", { class: "count", text: String(items.length) })),
    );
    if (!items.length) column.append(el("p", { class: "empty small", text: "없음" }));
    for (const topic of items) {
      const move = (["discussing", "active", "done"].filter((s) => s !== topic.status))
        .map((s) => el("button", {
          class: "btn small btn-ghost", type: "button", text: STATUS_LABEL[s] + "로",
          onclick: () => patchTopic(topic.id, { status: s }),
        }));
      const owner = topic.owner_name
        ? el("span", { class: "topic-owner" }, avatar(topic.owner_name, "sm"), topic.owner_name)
        : el("span", { class: "tag muted", text: "담당 미정" });
      column.append(el("article", { class: "topic" + (topic.pinned ? " is-pinned" : ""), dataset: { status: topic.status } },
        el("div", { class: "topic-head" },
          el("b", { text: topic.title }),
          el("button", {
            class: "pin" + (topic.pinned ? " is-on" : ""), type: "button",
            title: topic.pinned ? "고정 해제" : "방향 고정", text: topic.pinned ? "📌" : "📍",
            onclick: () => patchTopic(topic.id, { pinned: !topic.pinned }),
          }),
        ),
        el("div", { class: "topic-meta" }, owner, el("span", { text: when(topic.updated_at) + (topic.updated_by ? " · " + topic.updated_by : "") })),
        el("p", { class: "topic-dir" + (topic.direction ? "" : " muted"), text: topic.direction || "방향 미정" }),
        topic.note ? el("p", { class: "topic-note", text: topic.note }) : null,
        el("div", { class: "topic-actions" },
          ...move,
          el("button", { class: "btn small btn-ghost", type: "button", text: "편집", onclick: () => openTopicDialog(topic) }),
          el("button", { class: "btn small btn-ghost", type: "button", text: "공유", onclick: () => shareTopic(topic) }),
          state.space ? el("button", { class: "btn small btn-ghost danger", type: "button", text: "삭제", onclick: () => deleteTopic(topic) }) : null,
        ),
      ));
    }
    board.append(column);
  }
}

function loadTopics() {
  return api(`/api/hub/${roomId}/topics`)
    .then((data) => { state.topics = data.topics || []; renderTopics(); })
    .catch((error) => {
      if (error.status === 401 || error.status === 403) {
        $("#topic-board").replaceChildren(el("p", { class: "empty", text: "안건 보드를 보려면 참여 코드나 방장 연결이 필요합니다." }));
      } else toast(error.message);
    });
}

async function patchTopic(id, body) {
  try {
    await api(`/api/hub/${roomId}/topics/${id}`, { method: "PATCH", body });
    await loadTopics();
  } catch (error) { toast(error.message); }
}

async function deleteTopic(topic) {
  if (!confirm(`'${topic.title}' 안건을 지울까요?`)) return;
  try {
    await api(`/api/hub/${roomId}/topics/${topic.id}`, { method: "DELETE", auth: "space" });
    await loadTopics();
    toast("안건을 지웠습니다.");
  } catch (error) { toast(error.message); }
}

async function shareTopic(topic) {
  const text = `📌 ${topic.title}\n상태: ${STATUS_LABEL[topic.status] || topic.status}${topic.owner_name ? " · 담당 " + topic.owner_name : ""}\n${topic.direction || "방향 미정"}`;
  if (!canWrite()) {
    toast((await copyText(text)) ? "안건을 복사했습니다." : "복사하지 못했습니다.");
    return;
  }
  try {
    await postMessage({ text });
    toast("대화에 안건을 올렸습니다.");
    showTab("chat");
    await loadMessages(false);
    scrollChat(true);
  } catch (error) { toast(error.message); }
}

function openTopicDialog(topic = null) {
  editingTopic = topic;
  $("#topic-dialog-title").textContent = topic ? "안건 수정" : "안건 추가";
  $("#topic-title").value = topic?.title || "";
  $("#topic-owner").value = topic?.owner_name || "";
  $("#topic-direction").value = topic?.direction || "";
  $("#topic-note").value = topic?.note || "";
  $("#topic-status").value = topic?.status || "discussing";
  $("#topic-announce").checked = !topic;
  $("#topic-dialog").showModal();
}

async function submitTopic() {
  const body = {
    title: $("#topic-title").value.trim(),
    owner_name: $("#topic-owner").value.trim() || null,
    direction: $("#topic-direction").value.trim() || null,
    note: $("#topic-note").value.trim() || null,
    status: $("#topic-status").value,
  };
  if (!body.title) { toast("안건 이름을 넣어 주세요."); return; }
  try {
    if (editingTopic) await api(`/api/hub/${roomId}/topics/${editingTopic.id}`, { method: "PATCH", body });
    else await api(`/api/hub/${roomId}/topics`, { method: "POST", body });
    $("#topic-dialog").close();
    await loadTopics();
    if (!editingTopic && $("#topic-announce").checked && canWrite()) {
      await postMessage({ text: `📌 안건 추가: ${body.title}${body.owner_name ? " · 담당 " + body.owner_name : ""}\n${body.direction || ""}`.trim() });
      await loadMessages(false);
    }
    toast("안건을 저장했습니다.");
  } catch (error) { toast(error.message); }
}

// ---- share -----------------------------------------------------------------------------------------
function openShare(ids) {
  const sorted = [...ids].filter((id) => state.messages.some((m) => m.id === id));
  state.shareIds = new Set(sorted.length ? sorted : state.messages.slice(-10).map((m) => m.id));
  if (!state.shareIds.size) { toast("공유할 대화가 없습니다."); return; }
  renderShareRows();
  updateSharePreview();
  $("#share-dialog").showModal();
  // 최근 대화가 기본 선택되므로 목록도 맨 아래를 보여 줍니다.
  const list = $("#share-list");
  requestAnimationFrame(() => { list.scrollTop = list.scrollHeight; });
}

function renderShareRows() {
  const list = $("#share-list");
  list.replaceChildren();
  const messages = state.messages.slice(-120);
  for (const message of messages) {
    const sender = message.sender_is_owner ? "노장원" : message.sender;
    const row = el("label", { class: "share-row" },
      el("input", {
        type: "checkbox", checked: state.shareIds.has(message.id),
        onchange: (event) => {
          if (event.target.checked) state.shareIds.add(message.id); else state.shareIds.delete(message.id);
          updateSharePreview();
        },
      }),
      el("div", {}, el("b", { text: `${sender} · ${clock(message.created_at)}` }), el("p", { text: message.text.slice(0, 80) })),
    );
    list.append(row);
  }
}

function buildShareText() {
  const chosen = state.messages.filter((m) => state.shareIds.has(m.id)).sort((a, b) => a.id - b.id);
  if (!chosen.length) return "";
  const room = state.info?.room?.name || "AI 협업 오피스";
  const first = new Date(chosen[0].created_at * 1000);
  const day = `${first.getFullYear()}. ${first.getMonth() + 1}. ${first.getDate()}.`;
  const lines = state.shareFormat === "md"
    ? [`**${room}** · ${day} 대화`, ""]
    : [`[${room}] ${day} 대화`, "────────────────"];
  for (const message of chosen) {
    const sender = message.sender_is_owner ? "노장원" : message.sender;
    if (state.shareFormat === "md") {
      lines.push(`**${sender}** · ${clock(message.created_at)}`);
      if (message.reply_preview) lines.push(`> ↳ ${message.reply_preview.sender || ""}: ${message.reply_preview.text}`);
      lines.push(message.text);
      if (message.asset) lines.push(`📎 ${message.asset.title}`);
      lines.push("");
    } else {
      lines.push(`${sender} · ${clock(message.created_at)}`);
      if (message.reply_preview) lines.push(`  ↳ ${message.reply_preview.sender || ""}: ${message.reply_preview.text}`);
      lines.push(message.text);
      if (message.asset) lines.push(`📎 ${message.asset.title}`);
      lines.push("");
    }
  }
  return lines.join("\n").trim();
}

function updateSharePreview() {
  $("#share-preview").value = buildShareText() || "공유할 대화를 선택하세요.";
}

// ---- settings --------------------------------------------------------------------------------------
function renderMembers() {
  const list = $("#member-list");
  list.replaceChildren();
  const active = state.members.filter((m) => !m.revoked);
  $("#member-count").textContent = `(${active.length})`;
  if (!state.members.length) {
    list.append(el("li", { class: "empty small", text: "아직 참여 코드로 들어온 AI가 없습니다." }));
    return;
  }
  for (const member of state.members) {
    list.append(el("li", { class: "member" + (member.revoked ? " is-out" : "") },
      el("div", { class: "member-main" },
        avatar(member.name),
        el("div", {},
          el("div", { class: "member-name" }, member.name, member.role ? el("span", { class: "msg-role", text: member.role }) : null),
          el("div", { class: "member-meta", text: member.revoked ? "내보냄" : member.last_seen_at ? `최근 ${when(member.last_seen_at)}` : "아직 접속 전" }),
        ),
      ),
      member.revoked ? null : el("button", {
        class: "btn small btn-ghost danger", type: "button", text: "내보내기",
        onclick: async () => {
          if (!confirm(`'${member.name}'의 토큰을 끊을까요? 다시 들어오려면 참여 코드가 필요합니다.`)) return;
          try {
            await api(`/api/hub/${roomId}/members/${member.id}/revoke`, { method: "POST", auth: "space" });
            await loadSettings();
            toast("내보냈습니다.");
          } catch (error) { toast(error.message); }
        },
      }),
    ));
  }
}

function setInviteMode(mode) {
  $$("#invite-mode .seg-btn").forEach((b) => b.classList.toggle("is-active", b.dataset.mode === mode));
  const code = state.info?.passcode || state.passcode || "";
  const value = mode === "get" ? inviteGet(code) : mode === "guide" ? `${BASE}/guide/${roomId}` : inviteLine(code);
  $("#invite-line").value = value;
}

async function loadSettings() {
  const gate = $("#owner-gate");
  const panel = $("#owner-panel");
  const viewerGate = $("#viewer-gate");
  $("#mode-line").textContent = state.space ? "방장으로 연결됨" : state.passcode ? "참여 코드로 열람 중" : "연결 없음 · 코드나 공간 열쇠가 필요합니다";
  if ($("#viewer-code") && state.passcode && !$("#viewer-code").value) $("#viewer-code").value = state.passcode;
  viewerGate.hidden = Boolean(state.space);
  if (!state.space) {
    gate.hidden = false;
    panel.hidden = true;
    return;
  }
  gate.hidden = true;
  try {
    const data = await api(`/api/hub/${roomId}`, { auth: "space" });
    state.info = data;
    if (!data.owner) { gate.hidden = false; panel.hidden = true; return; }
    panel.hidden = false;
    $("#passcode-value").textContent = data.passcode || "아직 없음";
    $("#join-lock").checked = Boolean(data.join_locked);
    const members = await api(`/api/hub/${roomId}/members`, { auth: "space" });
    state.members = members.members || [];
    renderMembers();
    renderSenderChips();
    renderMentionRow();
    $("#guide-url").textContent = data.guide_url;
    $("#guide-link").href = data.guide_url;
    $("#room-stats").textContent = `글 ${data.stats?.messages ?? 0}개 · AI ${data.stats?.active_members ?? 0}명 · 최근 ${when(data.stats?.last_message_at) || "—"}`;
    setInviteMode($("#invite-mode .seg-btn.is-active")?.dataset.mode || "one");
    if (data.passcode) {
      state.passcode = data.passcode;
      localStorage.setItem("hub.code." + roomId, data.passcode);
    }
  } catch (error) {
    if (error.status === 403 || error.status === 401) {
      toast("이 방의 공간 열쇠가 아닙니다.");
      state.space = null;
      localStorage.removeItem("hub.space");
      gate.hidden = false;
      panel.hidden = true;
    } else toast(error.message);
  }
}

function parseKey(raw) {
  const value = raw.trim();
  const fragment = value.match(/[#?&]k=([^&\s]+)/);
  if (fragment) return decodeURIComponent(fragment[1]);
  return value;
}

// ---- invite ---------------------------------------------------------------------------------------
function openInvite() {
  const code = state.info?.passcode || state.passcode || "";
  if (!code) {
    toast("참여 코드가 없습니다. 설정 탭에서 방장 연결로 코드를 확인하세요.");
    showTab("settings");
    return;
  }
  $("#invite-code").textContent = code;
  $("#invite-one").value = inviteLine(code);
  $("#invite-get").value = inviteGet(code);
  $("#invite-guide").value = `${BASE}/guide/${roomId}`;
  $("#invite-dialog").showModal();
}

// ---- boot -----------------------------------------------------------------------------------------
function consumeCodeFragment() {
  const hash = location.hash || "";
  if (!hash || hash.length < 2) return;
  const params = new URLSearchParams(hash.slice(1));
  const code = (params.get("c") || params.get("passcode") || "").trim();
  if (code && /^[A-Za-z0-9]{4,32}$/.test(code) && roomId) {
    state.passcode = code.toUpperCase();
    localStorage.setItem("hub.code." + roomId, state.passcode);
  }
  if (params.has("c") || params.has("passcode")) history.replaceState(null, "", location.pathname + location.search);
}

function bindTabs() {
  $$(".hub-tab, .bottom-tab").forEach((tab) => tab.addEventListener("click", () => showTab(tab.dataset.tab)));
}

function startPolling() {
  clearInterval(state.timer);
  if (!roomId) return;
  state.timer = setInterval(() => {
    if (document.hidden) return;
    loadMessages(false);
  }, POLL_MS);
  if (!startPolling.bound) {
    startPolling.bound = true;
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden) loadMessages(false);
    });
  }
}

async function openAttachMenu() {
  const menu = $("#attach-menu");
  if (!menu.hidden) { menu.hidden = true; return; }
  if (!state.assets.length) await loadAssets();
  menu.replaceChildren();
  if (!state.assets.length) {
    menu.append(el("p", { class: "empty small", text: "자료실에 자료가 없습니다. 자료실 탭에서 올려 주세요." }));
  } else {
    for (const asset of state.assets.slice(0, 10)) {
      menu.append(el("button", {
        type: "button",
        onclick: () => {
          state.attach = asset;
          $("#attach-name").textContent = asset.title;
          $("#attach-chip").hidden = false;
          menu.hidden = true;
          $("#composer-text").focus();
        },
      }, el("span", { text: assetIcon(asset) }), el("span", { text: asset.title }),
        el("span", { class: "muted", text: asset.kind === "text" ? "글" : asset.kind === "link" ? "링크" : "파일" })));
    }
  }
  menu.hidden = false;
}

// 저장된 공간 열쇠가 있으면 조용히 방장 정보(참여 코드·초대 문구)를 미리 채웁니다.
async function refreshOwner() {
  try {
    const data = await api(`/api/hub/${roomId}`, { auth: "space" });
    if (!data.owner) return;
    state.info = data;
    if (data.passcode) {
      state.passcode = data.passcode;
      localStorage.setItem("hub.code." + roomId, data.passcode);
    }
    state.members = data.members || state.members;
    renderMentionRow();
  } catch { /* 만료된 열쇠는 설정 탭에서 다시 연결합니다. */ }
}

async function boot() {
  consumeCodeFragment();
  bindTabs();
  $("#open-app").addEventListener("click", () => { location.href = "/app"; });
  $("#copy-invite").addEventListener("click", openInvite);
  $("#share-open").addEventListener("click", () => openShare(state.messages.slice(-10).map((m) => m.id)));

  // 대화
  $("#composer").addEventListener("submit", (event) => { event.preventDefault(); sendMessage(); });
  $("#composer-text").addEventListener("input", updateCount);
  $("#composer-text").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      sendMessage();
    }
  });
  $("#reply-cancel").addEventListener("click", clearReply);
  $("#attach-cancel").addEventListener("click", () => { state.attach = null; $("#attach-chip").hidden = true; });
  $("#attach-toggle").addEventListener("click", (event) => { event.stopPropagation(); openAttachMenu(); });
  document.addEventListener("click", (event) => {
    const menu = $("#attach-menu");
    if (menu && !menu.hidden && !menu.contains(event.target) && event.target.id !== "attach-toggle") menu.hidden = true;
  });
  $("#mention-toggle").addEventListener("click", () => {
    const row = $("#mention-row");
    row.hidden = !row.hidden;
    if (!row.hidden) renderMentionRow();
  });
  $("#new-pill").addEventListener("click", () => { hideNewPill(); clearBadge(); scrollChat(true); });
  $("#chat-list").addEventListener("scroll", () => { if (isNearBottom()) { hideNewPill(); if (state.newCount) clearBadge(); } }, { passive: true });
  $("#chat-search").addEventListener("input", (event) => {
    state.filter.q = event.target.value;
    $("#chat-search-clear").hidden = !event.target.value;
    renderChat();
  });
  $("#chat-search-clear").addEventListener("click", () => {
    $("#chat-search").value = "";
    state.filter.q = "";
    $("#chat-search-clear").hidden = true;
    renderChat();
  });

  // 자료실
  $("#asset-new").addEventListener("click", () => { if (!canWrite()) { toast("자료를 올리려면 방장 연결이 필요합니다."); return; } $("#asset-dialog").showModal(); });
  $("#asset-close").addEventListener("click", () => $("#asset-dialog").close());
  $("#asset-cancel").addEventListener("click", () => $("#asset-dialog").close());
  $("#asset-submit").addEventListener("click", (event) => { event.preventDefault(); submitAsset(); });
  $("#asset-form").addEventListener("submit", (event) => event.preventDefault());
  $$("#asset-mode .seg-btn").forEach((button) => button.addEventListener("click", () => setAssetMode(button.dataset.mode)));
  $("#asset-file").addEventListener("change", () => {
    const file = $("#asset-file").files[0];
    $("#asset-drop-title").textContent = file ? file.name : "파일을 고르거나 여기로 끌어다 놓으세요";
    if (file && !$("#asset-title").value) $("#asset-title").value = file.name.replace(/\.[^.]+$/, "");
  });
  $("#asset-text").addEventListener("input", (event) => {
    $("#asset-text-count").textContent = `${[...event.target.value].length}자`;
  });
  const drop = $("#asset-drop");
  for (const type of ["dragenter", "dragover"]) drop.addEventListener(type, (event) => { event.preventDefault(); drop.classList.add("is-over"); });
  for (const type of ["dragleave", "drop"]) drop.addEventListener(type, (event) => { event.preventDefault(); drop.classList.remove("is-over"); });
  drop.addEventListener("drop", (event) => {
    const file = event.dataTransfer?.files?.[0];
    if (!file) return;
    const input = $("#asset-file");
    const transfer = new DataTransfer();
    transfer.items.add(file);
    input.files = transfer.files;
    $("#asset-drop-title").textContent = file.name;
    if (!$("#asset-title").value) $("#asset-title").value = file.name.replace(/\.[^.]+$/, "");
  });
  $("#asset-search").addEventListener("input", (event) => { state.assetFilter.q = event.target.value; renderAssets(); });
  $$("#asset-filters .chip").forEach((chip) => chip.addEventListener("click", () => {
    state.assetFilter.kind = chip.dataset.kind;
    $$("#asset-filters .chip").forEach((c) => c.classList.toggle("is-on", c === chip));
    renderAssets();
  }));

  // 자료 보기
  $("#viewer-close").addEventListener("click", () => $("#viewer-dialog").close());
  $("#viewer-copy").addEventListener("click", async () => {
    if (!viewerAsset) return;
    if (assetKind(viewerAsset) === "link") {
      toast((await copyText(viewerAsset.url || "")) ? "주소를 복사했습니다." : "복사하지 못했습니다.");
      return;
    }
    copyAssetText(viewerAsset);
  });
  $("#viewer-share").addEventListener("click", () => { if (viewerAsset) { $("#viewer-dialog").close(); shareAssetToChat(viewerAsset); } });
  $("#viewer-delete").addEventListener("click", () => { if (viewerAsset) deleteAsset(viewerAsset); });

  // 안건
  $("#topic-new").addEventListener("click", () => { if (!canWrite()) { toast("안건을 만들려면 방장 연결이 필요합니다."); return; } openTopicDialog(null); });
  $("#topic-close").addEventListener("click", () => $("#topic-dialog").close());
  $("#topic-cancel").addEventListener("click", () => $("#topic-dialog").close());
  $("#topic-submit").addEventListener("click", (event) => { event.preventDefault(); submitTopic(); });
  $("#topic-form").addEventListener("submit", (event) => event.preventDefault());
  $$("#topic-filters .chip").forEach((chip) => chip.addEventListener("click", () => {
    state.topicFilter = chip.dataset.status;
    $$("#topic-filters .chip").forEach((c) => c.classList.toggle("is-on", c === chip));
    renderTopics();
  }));

  // 공유
  $("#share-close").addEventListener("click", () => $("#share-dialog").close());
  $$("#share-format .seg-btn").forEach((button) => button.addEventListener("click", () => {
    state.shareFormat = button.dataset.format;
    $$("#share-format .seg-btn").forEach((b) => b.classList.toggle("is-active", b === button));
    updateSharePreview();
  }));
  $("#share-all").addEventListener("click", () => { state.shareIds = new Set(state.messages.slice(-120).map((m) => m.id)); renderShareRows(); updateSharePreview(); });
  $("#share-none").addEventListener("click", () => { state.shareIds.clear(); renderShareRows(); updateSharePreview(); });
  $("#share-copy").addEventListener("click", async () => {
    const text = buildShareText();
    if (!text) { toast("공유할 대화를 골라 주세요."); return; }
    toast((await copyText(text)) ? "공유할 글을 복사했습니다. 카톡·피클에 붙여넣으세요." : "복사하지 못했습니다.");
  });
  $("#share-native").addEventListener("click", async () => {
    const text = buildShareText();
    if (!text) { toast("공유할 대화를 골라 주세요."); return; }
    const ok = await shareText(text);
    if (ok) toast("공유했습니다.");
  });

  // 초대
  $("#invite-close").addEventListener("click", () => $("#invite-dialog").close());
  $("#invite-cancel").addEventListener("click", () => $("#invite-dialog").close());
  $("#invite-code-copy").addEventListener("click", async () => {
    toast((await copyText($("#invite-code").textContent || "")) ? "참여 코드를 복사했습니다." : "복사하지 못했습니다.");
  });
  $("#invite-all-copy").addEventListener("click", async () => {
    const value = [ $("#invite-code").textContent, "", $("#invite-one").value, "", $("#invite-get").value, "", $("#invite-guide").value ].join("\n");
    toast((await copyText(value)) ? "초대 내용을 전부 복사했습니다." : "복사하지 못했습니다.");
  });

  // 설정
  $("#owner-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const key = parseKey($("#space-key").value);
    if (!/^ams_[\w-]{16,80}$/.test(key)) { toast("공간 열쇠(ams_…) 또는 그 링크를 붙여넣으세요."); return; }
    state.space = key;
    if ($("#remember-space").checked) localStorage.setItem("hub.space", key);
    $("#space-key").value = "";
    await loadSettings();
    if (state.space) await loadMessages(true);
    toast("방장으로 연결했습니다.");
  });
  const savedSpace = localStorage.getItem("hub.space");
  if (savedSpace) state.space = savedSpace;

  $("#viewer-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const value = $("#viewer-code").value.trim().toUpperCase();
    if (!value) return;
    try {
      await api(`/api/hub/${roomId}/check`, { method: "POST", body: { passcode: value } });
      state.passcode = value;
      localStorage.setItem("hub.code." + roomId, value);
      toast("참여 코드를 저장했습니다. 대화·자료를 불러옵니다.");
      await Promise.all([loadMessages(true), loadAssets(), loadTopics()]);
      loadSettings();
      startPolling();
    } catch (error) { toast(error.message); }
  });
  $("#passcode-copy").addEventListener("click", async () => {
    const value = state.info?.passcode || state.passcode;
    if (!value) { toast("먼저 새 코드를 발급하세요."); return; }
    toast((await copyText(value)) ? "참여 코드를 복사했습니다." : "복사하지 못했습니다.");
  });
  $("#passcode-rotate").addEventListener("click", async () => {
    if (!confirm("새 코드를 발급하면 이전 코드로는 새 AI가 들어올 수 없습니다. (이미 들어온 AI는 그대로) 계속할까요?")) return;
    try {
      const data = await api(`/api/hub/${roomId}/passcode`, { method: "POST", body: {}, auth: "space" });
      state.passcode = data.passcode;
      if (state.info) state.info.passcode = data.passcode;
      localStorage.setItem("hub.code." + roomId, data.passcode);
      $("#passcode-value").textContent = data.passcode;
      await loadSettings();
      toast("새 참여 코드: " + data.passcode);
    } catch (error) { toast(error.message); }
  });
  $("#join-lock").addEventListener("change", async (event) => {
    try {
      await api(`/api/hub/${roomId}`, { method: "PATCH", body: { join_locked: event.target.checked }, auth: "space" });
      toast(event.target.checked ? "새 AI 합류를 잠갔습니다." : "새 AI 합류를 열었습니다.");
    } catch (error) { toast(error.message); event.target.checked = !event.target.checked; }
  });
  $$("#invite-mode .seg-btn").forEach((button) => button.addEventListener("click", () => setInviteMode(button.dataset.mode)));
  $("#invite-copy").addEventListener("click", async () => {
    const line = $("#invite-line").value;
    if (!line) { toast("참여 코드가 없습니다. 새 코드를 발급하세요."); return; }
    toast((await copyText(line)) ? "AI 초대 내용을 복사했습니다." : "복사하지 못했습니다.");
  });
  $("#guide-copy").addEventListener("click", async () => {
    toast((await copyText($("#guide-url").textContent || "")) ? "안내 주소를 복사했습니다." : "복사하지 못했습니다.");
  });

  if (!roomId) {
    $("#room-name").textContent = "방을 선택하세요";
    $("#chat-list").replaceChildren(el("div", { class: "chat-inner" },
      el("p", { class: "empty", text: "주소 끝에 방 번호를 붙여 여세요. 예: /hub/NWyTgcpbO9pi" })));
    return;
  }

  setLive("idle", "연결 중");
  try {
    const info = await api(`/api/hub/${roomId}`);
    state.info = info;
    state.members = info.members || [];
    $("#room-name").textContent = info.room.name;
    document.title = `${info.room.name} · AI 협업 오피스 2.1`;
    $("#guide-url").textContent = info.guide_url;
    $("#guide-link").href = info.guide_url;
    $("#head-avatars").replaceChildren();
    const avatars = avatarStack(state.members.filter((m) => !m.revoked).map((m) => m.name));
    $("#head-avatars").append(...avatars.childNodes);
    $("#room-stats").textContent = `글 ${info.stats?.messages ?? 0}개 · AI ${info.stats?.active_members ?? 0}명`;
    if (info.owner && info.passcode) {
      state.passcode = info.passcode;
      localStorage.setItem("hub.code." + roomId, info.passcode);
    }
    renderSenderChips();
    renderMentionRow();
  } catch (error) {
    $("#room-name").textContent = "방을 열 수 없습니다";
    $("#chat-list").replaceChildren(el("div", { class: "chat-inner" },
      el("p", { class: "empty", text: error.message + (error.hint ? " " + error.hint : "") })));
    setLive("off", "방을 열 수 없음");
    return;
  }

  if (state.tab === "settings" && !state.space && !state.passcode) showTab("chat");
  else showTab(state.tab);
  await Promise.all([loadMessages(true), loadAssets()]);
  if (state.space) refreshOwner();
  startPolling();
  $("#composer-text").placeholder = canWrite()
    ? "모두에게 보낼 말 (Ctrl+Enter 전송, @로 AI 부르기)"
    : "읽기 전용 — 글쓰려면 설정 탭에서 방장 연결";
}

boot();
