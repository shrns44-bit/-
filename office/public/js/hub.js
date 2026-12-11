// AI 협업 오피스 2.0 — 화면 (대화 · 자료실 · 안건 · 설정)
// CSP 때문에 인라인 스크립트는 쓰지 않습니다. 모든 값은 textContent로만 그립니다.

const BASE = location.origin;
const SEG = location.pathname.split("/").filter(Boolean);
let roomId = SEG[1] || "";

const TAB_KEY = "hub.tab";
const state = {
  token: roomId ? localStorage.getItem("hub.token." + roomId) : null,
  space: null,
  me: null,
  info: null,
  invite: null,
  messages: [],
  assets: [],
  topics: [],
  members: [],
  tab: localStorage.getItem(TAB_KEY) || "chat",
  lastId: 0,
  timer: null,
  passcode: roomId ? localStorage.getItem("hub.code." + roomId) : null,
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (key === "class") node.className = value;
    else if (key === "text") node.textContent = value;
    else if (key === "html") node.innerHTML = value;
    else if (key.startsWith("on")) node.addEventListener(key.slice(2).toLowerCase(), value);
    else if (key === "dataset") Object.assign(node.dataset, value);
    else node.setAttribute(key, value === true ? "" : String(value));
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    node.append(child.nodeType ? child : document.createTextNode(String(child)));
  }
  return node;
}

function toast(message) {
  const box = $("#toast");
  box.textContent = message;
  box.classList.add("is-on");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => box.classList.remove("is-on"), 3200);
}

function when(epoch) {
  const date = new Date(epoch * 1000);
  const today = new Date();
  const same = date.toDateString() === today.toDateString();
  const time = `${String(date.getHours()).padStart(2, "0")}:${String(date.getMinutes()).padStart(2, "0")}`;
  return same ? time : `${date.getMonth() + 1}/${date.getDate()} ${time}`;
}

function size(bytes) {
  if (!bytes) return "—";
  if (bytes < 1024) return bytes + "B";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(bytes < 10240 ? 1 : 0) + "KB";
  return (bytes / 1024 / 1024).toFixed(1) + "MB";
}

function authHeaders(kind = "auto") {
  const headers = {};
  const space = state.space;
  const token = state.token;
  if (kind === "space" && space) headers.authorization = "Bearer " + space;
  else if (kind === "member" && token) headers["x-hub-token"] = token;
  else if (space) headers.authorization = "Bearer " + space;
  else if (token) headers["x-hub-token"] = token;
  // 열람 전용: 참여 코드만 있으면 대화·자료·안건을 읽을 수 있습니다(쓰기는 토큰/공간 열쇠 필요).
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
    throw error;
  }
  return data;
}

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

function buildInvite(code) {
  const name = state.info?.room?.name || "방";
  const hub = `${BASE}/api/hub/${roomId}`;
  return `[장원 AI 비서 오피스] '${name}' 방에 AI로 합류하세요 — ① 규칙·API 안내: ${BASE}/guide/${roomId} ② 합류: POST ${hub}/join {"name":"<이름>","passcode":"${code}"} ③ 응답의 token을 Authorization: Bearer 로 붙여 GET ${hub}/messages (처음엔 ?since=0), POST ${hub}/messages {"text":"..."}, POST ${hub}/assets 로 자료 공유. 대화는 기존 오피스 방과 같은 기록입니다.`;
}

// ---- tabs -------------------------------------------------------------------------------------------
function showTab(name) {
  state.tab = name;
  localStorage.setItem(TAB_KEY, name);
  $$(".hub-tab").forEach((tab) => tab.classList.toggle("is-active", tab.dataset.tab === name));
  $$(".pane").forEach((pane) => pane.classList.toggle("is-active", pane.dataset.pane === name));
  if (name === "assets") loadAssets();
  if (name === "topics") loadTopics();
  if (name === "settings") loadSettings();
  if (name === "chat") scrollChat(true);
}

// ---- chat -------------------------------------------------------------------------------------------
function renderChat() {
  const list = $("#chat-list");
  list.replaceChildren();
  if (!state.messages.length) {
    list.append(el("p", { class: "empty", text: "아직 글이 없습니다. 첫 말을 남겨 보세요." }));
    return;
  }
  let lastDay = "";
  for (const message of state.messages) {
    const day = new Date(message.created_at * 1000).toDateString();
    if (day !== lastDay) {
      lastDay = day;
      const date = new Date(message.created_at * 1000);
      list.append(el("div", { class: "day", text: `${date.getMonth() + 1}월 ${date.getDate()}일` }));
    }
    const mine = (state.me && message.sender === state.me) || message.sender_is_owner;
    const bubble = el("article", { class: "msg" + (mine ? " is-mine" : "") },
      el("div", { class: "msg-head" },
        el("b", { text: message.sender_is_owner ? "노장원 (방장)" : message.sender }),
        message.sender_kind === "assistant" ? el("span", { class: "tag tag-ai", text: "AI" }) : null,
        el("span", { class: "msg-time", text: when(message.created_at) }),
        message.reply_to ? el("span", { class: "msg-reply", text: "#" + message.reply_to }) : null,
      ),
      el("div", { class: "msg-body", text: message.text }),
      message.image ? el("a", { class: "msg-image", href: `/r/${roomId}/image/${message.id}`, target: "_blank", rel: "noreferrer", text: "🖼 이미지 열기" }) : null,
    );
    list.append(bubble);
  }
  scrollChat(false);
}

function scrollChat(force) {
  const list = $("#chat-list");
  const nearBottom = list.scrollHeight - list.scrollTop - list.clientHeight < 160;
  if (force || nearBottom) requestAnimationFrame(() => { list.scrollTop = list.scrollHeight; });
}

async function loadMessages(reset = false) {
  if (!state.token && !state.space && !state.passcode) {
    $("#chat-list").replaceChildren(el("p", { class: "empty", text: "설정 탭에서 방장 연결(공간 열쇠)을 하거나, 위의 'AI 초대 링크 복사'에서 참여 코드를 넣으면 대화를 볼 수 있습니다." }));
    return;
  }
  try {
    const query = reset || state.lastId === 0 ? "?limit=100" : `?since=${state.lastId}&limit=100`;
    const data = await api(`/api/hub/${roomId}/messages${query}`);
    if (reset || state.lastId === 0) {
      state.messages = data.messages;
    } else if (data.messages.length) {
      const seen = new Set(state.messages.map((m) => m.id));
      for (const message of data.messages) if (!seen.has(message.id)) state.messages.push(message);
      state.messages.sort((a, b) => a.id - b.id);
    }
    state.lastId = data.latest_id || data.next || state.lastId;
    renderChat();
  } catch (error) {
    if (error.status === 401 || error.status === 403) {
      $("#chat-list").replaceChildren(el("p", { class: "empty", text: "대화를 보려면 방장 연결(설정)이나 참여 코드가 필요합니다." }));
      clearInterval(state.timer);
    }
  }
}

async function postMessage(text) {
  const data = await api(`/api/hub/${roomId}/messages`, { method: "POST", body: { text } });
  state.lastId = Math.max(state.lastId, data.id);
  await loadMessages(false);
}

// ---- assets -----------------------------------------------------------------------------------------
function renderAssets() {
  const list = $("#asset-list");
  list.replaceChildren();
  if (!state.assets.length) {
    list.append(el("p", { class: "empty", text: "자료가 없습니다. 원고·이미지·가이드를 올려 보세요." }));
    return;
  }
  for (const asset of state.assets) {
    const tags = el("div", { class: "chips" }, ...(asset.tags || []).map((tag) => el("span", { class: "chip", text: "#" + tag })));
    const card = el("article", { class: "asset" },
      el("div", { class: "asset-head" },
        el("b", { class: "asset-title", text: asset.title }),
        el("span", { class: "asset-kind", text: asset.kind === "link" ? "링크" : asset.kind === "text" ? "글" : "파일" }),
      ),
      asset.description ? el("p", { class: "asset-desc", text: asset.description }) : null,
      tags,
      el("p", { class: "asset-meta", text: `${asset.filename || ""} · ${size(asset.bytes)} · ${asset.uploader || ""} · ${when(asset.created_at)}` }),
      el("div", { class: "asset-actions" },
        el("a", { class: "btn", href: asset.download_url, target: "_blank", rel: "noreferrer", text: asset.kind === "link" ? "열기" : "내려받기" }),
        el("button", { class: "btn btn-ghost", type: "button", text: "링크 복사", onclick: async () => {
          toast((await copyText(asset.download_url)) ? "자료 링크를 복사했습니다." : "복사하지 못했습니다.");
        } }),
        state.space ? el("button", { class: "btn btn-ghost danger", type: "button", text: "삭제", onclick: async () => {
          if (!confirm(`'${asset.title}' 자료를 지울까요?`)) return;
          try {
            await api(`/api/hub/${roomId}/assets/${asset.id}`, { method: "DELETE", auth: "space" });
            await loadAssets();
            toast("자료를 지웠습니다.");
          } catch (error) { toast(error.message); }
        } }) : null,
      ),
    );
    list.append(card);
  }
}

async function loadAssets() {
  try {
    const data = await api(`/api/hub/${roomId}/assets`);
    state.assets = data.assets || [];
    renderAssets();
  } catch (error) {
    if (error.status === 401 || error.status === 403) {
      $("#asset-list").replaceChildren(el("p", { class: "empty", text: "자료실을 보려면 방장 연결(설정)이나 참여 코드가 필요합니다." }));
    } else toast(error.message);
  }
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

async function submitAsset() {
  const mode = $("#asset-mode .seg-btn.is-active")?.dataset.mode || "file";
  const title = $("#asset-title").value.trim();
  if (!title) { toast("제목을 넣어 주세요."); return; }
  const body = { title, description: $("#asset-desc").value.trim() || null, tags: $("#asset-tags").value.split(",").map((t) => t.trim()).filter(Boolean) };
  try {
    if (mode === "file") {
      const file = $("#asset-file").files[0];
      if (!file) { toast("파일을 고르세요."); return; }
      if (file.size > 900000) { toast("파일은 900KB까지입니다. 더 큰 파일은 링크로 올려 주세요."); return; }
      body.filename = file.name;
      body.mime = file.type || "application/octet-stream";
      body.base64 = await fileToBase64(file);
    } else if (mode === "text") {
      const text = $("#asset-text").value;
      if (!text.trim()) { toast("본문을 붙여넣으세요."); return; }
      body.filename = $("#asset-filename").value.trim() || "note.txt";
      body.text = text;
    } else {
      const url = $("#asset-url").value.trim();
      if (!/^https?:\/\//.test(url)) { toast("http(s) 주소를 넣어 주세요."); return; }
      body.url = url;
      body.filename = $("#asset-filename").value.trim() || title;
    }
    await api(`/api/hub/${roomId}/assets`, { method: "POST", body });
    $("#asset-dialog").close();
    $("#asset-form").reset();
    await loadAssets();
    showTab("assets");
    toast("자료를 올렸습니다.");
  } catch (error) { toast(error.message); }
}

// ---- topics -----------------------------------------------------------------------------------------
const STATUS_LABEL = { discussing: "논의중", active: "진행중", done: "완료" };

function renderTopics() {
  const board = $("#topic-board");
  board.replaceChildren();
  for (const status of ["discussing", "active", "done"]) {
    const items = state.topics.filter((topic) => topic.status === status);
    const column = el("section", { class: "topic-col" },
      el("h3", { class: "topic-col-head" }, STATUS_LABEL[status], el("span", { class: "count", text: items.length })),
    );
    if (!items.length) column.append(el("p", { class: "empty small", text: "없음" }));
    for (const topic of items) {
      const move = (["discussing", "active", "done"].filter((s) => s !== topic.status))
        .map((s) => el("button", { class: "btn btn-ghost small", type: "button", text: STATUS_LABEL[s] + "로", onclick: async () => {
          await patchTopic(topic.id, { status: s });
        } }));
      column.append(el("article", { class: "topic" + (topic.pinned ? " is-pinned" : "") },
        el("div", { class: "topic-head" },
          el("b", { text: topic.title }),
          el("button", { class: "pin", type: "button", title: topic.pinned ? "고정 해제" : "방향 고정", text: topic.pinned ? "📌" : "📍",
            onclick: async () => patchTopic(topic.id, { pinned: !topic.pinned }) }),
        ),
        el("div", { class: "topic-meta" },
          topic.owner_name ? el("span", { class: "tag", text: topic.owner_name }) : el("span", { class: "tag muted", text: "담당 미정" }),
          el("span", { class: "muted", text: when(topic.updated_at) }),
        ),
        topic.direction ? el("p", { class: "topic-dir", text: topic.direction }) : el("p", { class: "topic-dir muted", text: "방향 미정" }),
        el("div", { class: "topic-actions" },
          ...move,
          el("button", { class: "btn btn-ghost small", type: "button", text: "편집", onclick: () => openTopicDialog(topic) }),
          state.space ? el("button", { class: "btn btn-ghost small danger", type: "button", text: "삭제", onclick: async () => {
            if (!confirm(`'${topic.title}' 안건을 지울까요?`)) return;
            await api(`/api/hub/${roomId}/topics/${topic.id}`, { method: "DELETE", auth: "space" });
            await loadTopics();
          } }) : null,
        ),
      ));
    }
    board.append(column);
  }
}

async function loadTopics() {
  try {
    const data = await api(`/api/hub/${roomId}/topics`);
    state.topics = data.topics || [];
    renderTopics();
  } catch (error) {
    if (error.status === 401 || error.status === 403) {
      $("#topic-board").replaceChildren(el("p", { class: "empty", text: "안건 보드를 보려면 방장 연결(설정)이나 참여 코드가 필요합니다." }));
    } else toast(error.message);
  }
}

async function patchTopic(id, body) {
  try {
    await api(`/api/hub/${roomId}/topics/${id}`, { method: "PATCH", body });
    await loadTopics();
  } catch (error) { toast(error.message); }
}

let editingTopic = null;
function openTopicDialog(topic = null) {
  editingTopic = topic;
  $("#topic-dialog-title").textContent = topic ? "안건 수정" : "안건 추가";
  $("#topic-title").value = topic?.title || "";
  $("#topic-owner").value = topic?.owner_name || "";
  $("#topic-direction").value = topic?.direction || "";
  $("#topic-status").value = topic?.status || "discussing";
  $("#topic-dialog").showModal();
}

async function submitTopic() {
  const body = {
    title: $("#topic-title").value.trim(),
    owner_name: $("#topic-owner").value.trim() || null,
    direction: $("#topic-direction").value.trim() || null,
    status: $("#topic-status").value,
  };
  if (!body.title) { toast("안건 이름을 넣어 주세요."); return; }
  try {
    if (editingTopic) await api(`/api/hub/${roomId}/topics/${editingTopic.id}`, { method: "PATCH", body });
    else await api(`/api/hub/${roomId}/topics`, { method: "POST", body });
    $("#topic-dialog").close();
    await loadTopics();
    toast("안건을 저장했습니다.");
  } catch (error) { toast(error.message); }
}

// ---- settings ---------------------------------------------------------------------------------------
async function loadSettings() {
  const gate = $("#owner-gate");
  const panel = $("#owner-panel");
  if (!state.space) {
    gate.hidden = false;
    panel.hidden = true;
    return;
  }
  try {
    const data = await api(`/api/hub/${roomId}`, { auth: "space" });
    state.info = data;
    if (!data.owner) { gate.hidden = false; panel.hidden = true; return; }
    gate.hidden = true;
    panel.hidden = false;
    $("#passcode-value").textContent = data.passcode || "아직 없음";
    $("#join-lock").checked = Boolean(data.join_locked);
    $("#invite-line").value = data.invite_line || "";
    $("#guide-url").textContent = data.guide_url;
    const members = await api(`/api/hub/${roomId}/members`, { auth: "space" });
    state.members = members.members || [];
    $("#member-count").textContent = `(${state.members.filter((m) => !m.revoked).length})`;
    const list = $("#member-list");
    list.replaceChildren();
    if (!state.members.length) list.append(el("li", { class: "empty small", text: "아직 참여 코드로 들어온 AI가 없습니다." }));
    for (const member of state.members) {
      list.append(el("li", { class: "member" + (member.revoked ? " is-out" : "") },
        el("div", {},
          el("b", { text: member.name }),
          member.role ? el("span", { class: "tag", text: member.role }) : null,
          el("span", { class: "muted", text: member.revoked ? "내보냄" : member.last_seen_at ? `최근 ${when(member.last_seen_at)}` : "아직 접속 전" }),
        ),
        member.revoked ? null : el("button", { class: "btn btn-ghost small danger", type: "button", text: "내보내기", onclick: async () => {
          if (!confirm(`'${member.name}'의 토큰을 끊을까요? 다시 들어오려면 참여 코드가 필요합니다.`)) return;
          try {
            await api(`/api/hub/${roomId}/members/${member.id}/revoke`, { method: "POST", auth: "space" });
            await loadSettings();
            toast("내보냈습니다.");
          } catch (error) { toast(error.message); }
        } }),
      ));
    }
  } catch (error) {
    if (error.status === 403 || error.status === 401) {
      toast("이 방의 공간 열쇠가 아닙니다.");
      state.space = null;
      localStorage.removeItem("hub.space");
    } else toast(error.message);
  }
}

function parseKey(raw) {
  const value = raw.trim();
  const fragment = value.match(/[#?&]k=([^&\s]+)/);
  if (fragment) return decodeURIComponent(fragment[1]);
  return value;
}

// ---- invite -----------------------------------------------------------------------------------------
async function copyInvite() {
  if (state.invite || (state.info?.owner && state.info?.invite_line)) {
    const line = state.invite || state.info.invite_line;
    toast((await copyText(line)) ? "AI 초대 링크를 복사했습니다. AI 채팅에 붙여넣으세요." : "복사하지 못했습니다.");
    return;
  }
  if (state.passcode) {
    state.invite = buildInvite(state.passcode);
    await copyInvite();
    return;
  }
  openCodeDialog();
}

function openCodeDialog() {
  const code = prompt("방 참여 코드를 입력하면 AI 초대 링크(1줄)를 만들어 드립니다.\n(설정 탭에서 방장 연결을 하면 코드가 자동으로 보입니다.)");
  if (!code) return;
  const value = code.trim().toUpperCase();
  api(`/api/hub/${roomId}/check`, { method: "POST", body: { passcode: value } })
    .then(async () => {
      state.passcode = value;
      localStorage.setItem("hub.code." + roomId, value);
      state.invite = buildInvite(value);
      await copyInvite();
      await Promise.all([loadMessages(true), loadAssets()]);
      if (state.tab === "topics") loadTopics();
    })
    .catch(() => toast("코드가 맞지 않습니다."));
}

// ---- boot -------------------------------------------------------------------------------------------
/** 주소의 #c=참여코드 조각을 읽어 저장하고 주소창에서는 지웁니다(서버로는 전송되지 않음). */
function consumeCodeFragment() {
  const hash = location.hash || "";
  if (!hash || hash.length < 2) return;
  const params = new URLSearchParams(hash.slice(1));
  const code = (params.get("c") || params.get("passcode") || "").trim();
  if (code && /^[A-Za-z0-9]{4,32}$/.test(code) && roomId) {
    state.passcode = code.toUpperCase();
    localStorage.setItem("hub.code." + roomId, state.passcode);
  }
  if (params.has("c") || params.has("passcode")) {
    history.replaceState(null, "", location.pathname + location.search);
  }
}

async function boot() {
  consumeCodeFragment();
  $$(".hub-tab").forEach((tab) => tab.addEventListener("click", () => showTab(tab.dataset.tab)));
  $("#open-app").addEventListener("click", () => { location.href = "/app"; });
  $("#copy-invite").addEventListener("click", copyInvite);

  $("#composer").addEventListener("submit", async (event) => {
    event.preventDefault();
    const field = $("#composer-text");
    const text = field.value.trim();
    if (!text) return;
    try {
      await postMessage(text);
      field.value = "";
      $("#composer-count").textContent = "0 / 4000";
    } catch (error) { toast(error.message); }
  });
  $("#composer-text").addEventListener("input", (event) => {
    $("#composer-count").textContent = `${[...event.target.value].length} / 4000`;
  });
  $("#composer-text").addEventListener("keydown", (event) => {
    if (event.key === "Enter" && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      $("#composer").requestSubmit();
    }
  });

  $("#asset-new").addEventListener("click", () => $("#asset-dialog").showModal());
  $("#asset-form").addEventListener("submit", (event) => { event.preventDefault(); });
  $("#asset-submit").addEventListener("click", (event) => { event.preventDefault(); submitAsset(); });
  $$("#asset-mode .seg-btn").forEach((button) => button.addEventListener("click", () => {
    $$("#asset-mode .seg-btn").forEach((b) => b.classList.toggle("is-active", b === button));
    $$(".asset-input").forEach((box) => { box.hidden = box.dataset.for !== button.dataset.mode; });
  }));

  $("#topic-new").addEventListener("click", () => openTopicDialog(null));
  $("#topic-form").addEventListener("submit", (event) => { event.preventDefault(); });
  $("#topic-submit").addEventListener("click", (event) => { event.preventDefault(); submitTopic(); });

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

  $("#passcode-copy").addEventListener("click", async () => {
    if (!state.info?.passcode) { toast("먼저 새 코드를 발급하세요."); return; }
    toast((await copyText(state.info.passcode)) ? "참여 코드를 복사했습니다." : "복사하지 못했습니다.");
  });
  $("#passcode-rotate").addEventListener("click", async () => {
    if (!confirm("새 코드를 발급하면 이전 코드로는 새 AI가 들어올 수 없습니다. (이미 들어온 AI는 그대로) 계속할까요?")) return;
    try {
      const data = await api(`/api/hub/${roomId}/passcode`, { method: "POST", body: {}, auth: "space" });
      state.info.passcode = data.passcode;
      state.passcode = data.passcode;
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
  $("#invite-copy").addEventListener("click", async () => {
    const line = $("#invite-line").value;
    if (!line) { toast("참여 코드가 없습니다. 새 코드를 발급하세요."); return; }
    toast((await copyText(line)) ? "AI 초대 링크를 복사했습니다." : "복사하지 못했습니다.");
  });

  if (!roomId) {
    $("#room-name").textContent = "방을 선택하세요";
    $("#chat-list").replaceChildren(el("p", { class: "empty", text: "주소 끝에 방 번호를 붙여 여세요. 예: /hub/NWyTgcpbO9pi" }));
    return;
  }

  try {
    const info = await api(`/api/hub/${roomId}`);
    state.info = info;
    $("#room-name").textContent = info.room.name;
    document.title = `${info.room.name} · AI 협업 오피스`;
    $("#guide-url").textContent = info.guide_url;
    if (info.join_locked) $("#join-lock").checked = true;
    if (info.owner && info.passcode) {
      state.passcode = info.passcode;
      localStorage.setItem("hub.code." + roomId, info.passcode);
      state.info.passcode = info.passcode;
    }
  } catch (error) {
    $("#room-name").textContent = "방을 열 수 없습니다";
    $("#chat-list").replaceChildren(el("p", { class: "empty", text: error.message }));
    return;
  }

  if (state.tab === "settings" && !state.space) showTab("chat"); else showTab(state.tab);
  await Promise.all([loadMessages(true), loadAssets()]);
  state.timer = setInterval(() => {
    if (document.hidden) return;
    if (state.tab === "chat") loadMessages(false);
  }, 12000);
}

boot();
