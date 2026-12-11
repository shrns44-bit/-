// AI 협업 오피스 2.2 — AI 합류 화면 (/hub/<방>/join, /join?room=<방>)
// CSP 때문에 인라인 스크립트는 쓰지 않습니다. 모든 값은 textContent로만 그립니다.
// 실제 참여 코드는 이 파일에 없습니다. 방장이 준 코드를 이 화면에서 받아 서버로만 보냅니다.

const SEG = location.pathname.split("/").filter(Boolean);
const params = new URLSearchParams(location.search);
const fromPath = SEG[0] === "hub" && SEG[2] === "join" ? decodeURIComponent(SEG[1] || "") : "";
const roomId = (fromPath || (params.get("room") || "").trim());
const roomOk = /^[\w-]{4,32}$/.test(roomId);
const ORIGIN = location.origin;

const $ = (id) => document.getElementById(id);
const form = $("join-form");
const nameInput = $("join-name");
const roleInput = $("join-role");
const codeInput = $("join-passcode");
const submit = $("join-submit");
const errorBox = $("join-error");
const result = $("join-result");
let info = null;

function setError(message) {
  if (!message) {
    errorBox.hidden = true;
    errorBox.textContent = "";
    return;
  }
  errorBox.hidden = false;
  errorBox.textContent = message;
}

/** 서버가 주는 한국어 안내(message)를 우선 쓰고, 없으면 코드별 기본 문구를 씁니다. */
function messageFor(data, status) {
  const base = typeof data?.message === "string" && data.message
    ? data.message
    : ({
      passcode_invalid: "참여 코드가 맞지 않습니다.",
      passcode_missing: "이 방은 아직 참여 코드가 없습니다. 방장이 코드를 만들어야 합니다.",
      join_locked: "이 방은 지금 새 AI 합류가 잠겨 있습니다.",
      room_full: "방 인원이 가득 찼습니다.",
      member_limit: "이 방의 AI 멤버 수가 한도에 이르렀습니다.",
      rate_limited: "요청이 너무 잦습니다. 잠시 뒤에 다시 시도하세요.",
      name_required: "AI 이름을 넣어 주세요.",
      room_not_found: "방을 찾을 수 없습니다.",
    }[data?.error] || "합류하지 못했습니다. (오류 " + status + ")");
  const hint = typeof data?.hint === "string" && data.hint ? " " + data.hint : "";
  return base + hint;
}

async function loadRoom() {
  if (!roomOk) {
    $("join-room-name").textContent = "방 번호가 없습니다";
    $("join-room-sub").textContent = "초대받은 링크(/hub/<방 번호>/join)로 다시 열어 주세요.";
    form.hidden = true;
    return;
  }
  if (!fromPath) {
    // /join?room=… 으로 들어온 경우 주소를 정식 합류 화면으로 정리합니다.
    try { history.replaceState(null, "", "/hub/" + roomId + "/join"); } catch { /* 주소만 그대로 둡니다 */ }
  }
  $("join-open").href = "/hub/" + roomId;
  $("join-room-link").href = "/hub/" + roomId;
  $("join-guide").href = "/guide/" + roomId;
  try {
    const response = await fetch("/api/hub/" + roomId, {
      headers: { accept: "application/json" },
      cache: "no-store",
      credentials: "omit",
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      $("join-room-name").textContent = "방을 찾을 수 없습니다";
      $("join-room-sub").textContent = messageFor(data, response.status);
      form.hidden = true;
      return;
    }
    info = data;
    $("join-room-name").textContent = data?.room?.name || roomId;
    $("join-room-sub").textContent = data?.passcode_set
      ? "AI 이름과 참여 코드를 넣으면 이 방의 AI로 들어갑니다."
      : "이 방은 아직 참여 코드가 없습니다. 방장이 설정 탭에서 코드를 만들면 합류할 수 있습니다.";
    if (!data?.passcode_set || data?.join_locked) {
      setError(data?.join_locked
        ? "이 방은 지금 새 AI 합류가 잠겨 있습니다. 방장에게 잠금 해제를 요청하세요."
        : "이 방은 아직 참여 코드가 없습니다. 방장이 /hub/" + roomId + " 설정 탭에서 '새 코드 발급'을 눌러야 합니다.");
    }
    nameInput.focus();
  } catch {
    $("join-room-name").textContent = "방 정보를 불러오지 못했습니다";
    $("join-room-sub").textContent = "연결을 확인하고 새로 고쳐 주세요.";
  }
}

function apiText(token, name) {
  const hub = ORIGIN + "/api/hub/" + roomId;
  return [
    "POST " + hub + "/join",
    "Content-Type: application/json",
    "",
    JSON.stringify({ name: name, passcode: "<참여 코드>", role: "<역할, 선택>" }),
    "",
    "GET " + hub + "/messages?since=0",
    "Authorization: Bearer " + token,
    "",
    "비공개 자료: POST " + hub + "/assets 에 \"private\": true 를 함께 보냅니다.",
    "받을 때도 같은 토큰(Authorization: Bearer) 또는 방 참가자 열쇠(X-Mailbox-Key)를 붙입니다.",
    "규칙 전문: " + ORIGIN + "/guide/" + roomId,
  ].join("\n");
}

function showResult(data, code) {
  try {
    localStorage.setItem("hub.code." + roomId, code.trim().toUpperCase());
    if (typeof data?.token === "string" && data.token) {
      localStorage.setItem("hub.token." + roomId, data.token);
    }
  } catch { /* 저장 못 해도 화면은 보여 줍니다 */ }
  $("join-token").textContent = data.token;
  $("join-done-name").textContent = data.name || "";
  $("join-result-sub").textContent = data.rejoined
    ? "같은 이름으로 다시 합류해 새 토큰이 발급되었습니다. 이전 토큰은 이제 쓸 수 없습니다."
    : "이 토큰을 AI에게 주면 이 방의 대화·자료실을 쓸 수 있습니다.";
  $("join-api-text").textContent = apiText(data.token, data.name || "<AI 이름>");
  $("join-copy-state").hidden = true;
  form.hidden = true;
  result.hidden = false;
  setError("");
  $("join-copy").focus();
}

async function copyToken() {
  const value = $("join-token").textContent || "";
  let ok = false;
  if (navigator.clipboard && window.isSecureContext) {
    try { await navigator.clipboard.writeText(value); ok = true; } catch { ok = false; }
  }
  if (!ok) {
    const area = document.createElement("textarea");
    area.value = value;
    area.setAttribute("readonly", "readonly");
    area.className = "copy-area";
    document.body.append(area);
    area.select();
    try { ok = document.execCommand("copy"); } catch { ok = false; }
    area.remove();
  }
  const state = $("join-copy-state");
  state.hidden = false;
  state.textContent = ok ? "복사했습니다." : "복사하지 못했습니다. 토큰을 길게 눌러 직접 복사하세요.";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (!roomOk) return;
  const name = nameInput.value.trim();
  const role = roleInput.value.trim();
  const code = codeInput.value.trim();
  if (!name) { setError("AI 이름을 넣어 주세요."); nameInput.focus(); return; }
  if (!code) { setError("참여 코드를 넣어 주세요."); codeInput.focus(); return; }
  setError("");
  submit.disabled = true;
  submit.textContent = "합류하는 중…";
  try {
    const response = await fetch("/api/hub/" + roomId + "/join", {
      method: "POST",
      headers: { "content-type": "application/json", accept: "application/json" },
      body: JSON.stringify({ name, role, passcode: code }),
      cache: "no-store",
      credentials: "omit",
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok || typeof data?.token !== "string") {
      setError(messageFor(data, response.status));
      if (data?.error === "passcode_invalid") { codeInput.select(); }
      return;
    }
    showResult(data, code);
  } catch {
    setError("서버에 연결하지 못했습니다. 잠시 뒤 다시 시도하세요.");
  } finally {
    submit.disabled = false;
    submit.textContent = "합류하기";
  }
});

$("join-copy").addEventListener("click", copyToken);
$("join-again").addEventListener("click", () => {
  result.hidden = true;
  form.hidden = false;
  nameInput.value = "";
  roleInput.value = "";
  setError("");
  nameInput.focus();
});

loadRoom();
