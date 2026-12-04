// 장원 AI 비서 오피스 — 아이소메트릭 방 뷰
// - 모든 도형을 createElementNS로만 만든다(엄격 CSP: innerHTML·인라인 style 금지)
// - 방 구조·가구는 아이소메트릭 투영(P)으로 계산해 그리고, 비서 캐릭터만 화면 정면을 본다.
// - 말풍선은 장면 위 HTML 레이어에 두고 자리별 클래스(slot-N)로 위치를 잡는다(CSS 참고).

import { buildAvatar, el } from "./dom.js?v=2.3.0";

const NS = "http://www.w3.org/2000/svg";
let idSeq = 0;

function s(tag, attrs = null, ...kids) {
  const node = document.createElementNS(NS, tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "dataset" && typeof v === "object") {
        for (const [dk, dv] of Object.entries(v)) node.dataset[dk] = String(dv);
      } else {
        node.setAttribute(k, String(v));
      }
    }
  }
  for (const kid of kids) {
    if (kid === null || kid === undefined || kid === false) continue;
    if (kid instanceof Node) node.appendChild(kid);
    else node.appendChild(document.createTextNode(String(kid)));
  }
  return node;
}

/* ---------------------------------------------------------------------------
   투영: 바닥 x(오른쪽 아래) · y(왼쪽 아래) · z(위)
   --------------------------------------------------------------------------- */
const ROOM = { nx: 15, ny: 11, h: 4.6 };
const FULL_P = { tw: 33, th: 21, tz: 27, cx: 640, cy: 149 };
const VIEW = { x: 245, y: 10, w: 920, h: 730 };

function makeProjection(P) {
  return {
    ...P,
    pt(x, y, z = 0) {
      return [P.cx + (x - y) * P.tw, P.cy + (x + y) * P.th - z * P.tz];
    },
  };
}

function iso(P, x, y, z = 0) {
  return [P.cx + (x - y) * P.tw, P.cy + (x + y) * P.th - z * P.tz];
}

function poly(P, points, attrs = {}) {
  const dir = points.map(([x, y, z = 0]) => iso(P, x, y, z).join(",")).join(" ");
  return s("polygon", { points: dir, ...attrs });
}

function line(P, a, b, attrs = {}) {
  const [x1, y1] = iso(P, a[0], a[1], a[2] ?? 0);
  const [x2, y2] = iso(P, b[0], b[1], b[2] ?? 0);
  return s("line", { x1, y1, x2, y2, ...attrs });
}

/** 아이소메트릭 상자: 윗면 + 오른쪽(x+)면 + 왼쪽(y+)면 */
function box(P, x0, y0, z0, x1, y1, z1, colors = {}) {
  const top = colors.top || "#F7DCC8";
  const right = colors.right || "#E9BCA6";
  const left = colors.left || "#F1CDB8";
  const stroke = colors.stroke || null;
  const common = stroke ? { stroke, "stroke-width": colors.strokeWidth || 1 } : {};
  return s(
    "g",
    null,
    poly(P, [[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], { fill: left, ...common }),
    poly(P, [[x1, y1, z0], [x1, y0, z0], [x1, y0, z1], [x1, y1, z1]], { fill: right, ...common }),
    poly(P, [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], { fill: top, ...common }),
  );
}

/* ---------------------------------------------------------------------------
   색 팔레트 — 따뜻한 우드 + 코랄 핑크
   --------------------------------------------------------------------------- */
const C = {
  wallLeft: "#F3A9A6",
  wallRight: "#EE9494",
  wallCap: "#D97E80",
  base: "#E7B49E",
  floorLight: "#F7D7B4",
  floorDark: "#EFC69E",
  floorLine: "#E4B489",
  wood: "#F0C8A4",
  woodTop: "#F8DCBE",
  woodSide: "#E0AE86",
  woodDark: "#C99168",
  cream: "#FDF3E7",
  creamDeep: "#F6E3D2",
  blush: "#F4B7B1",
  blushDeep: "#E79A97",
  rose: "#F7CFC9",
  coral: "#F08D86",
  mocha: "#B98872",
  charcoal: "#6E5A57",
  screen: "#CFE6EC",
  screenDeep: "#A9CBD8",
  green: "#8CBE8E",
  greenDeep: "#6E9E76",
  sky: "#DCEFF3",
  skyDeep: "#BEE0EA",
  glow: "#FFE2B8",
  plum: "#4E1F37",
};

const KIND_COLORS = {
  claude: ["#F3A469", "#E68B51"],
  chatgpt: ["#8FCFAB", "#6FB08C"],
  gemini: ["#9AB8F0", "#7A9BDE"],
  pickle: ["#9BCE8B", "#7CB06D"],
  hark: ["#DDA9E4", "#C289CB"],
  vooy: ["#A5CBEF", "#84ACD8"],
  cue: ["#8DD0C6", "#6FB2A9"],
  keyring: ["#EAC579", "#D2A856"],
  muse: ["#BBA9EC", "#9C88D6"],
  instinct: ["#E9A3BE", "#CE86A3"],
  human: ["#F2B98F", "#DB9B70"],
  other: ["#D3C0A6", "#B9A387"],
};

const CHATTER = [
  "오늘도 좋은 하루예요!",
  "커피 한 잔 하실래요?",
  "회의실 정리해 뒀어요.",
  "새 소식 있으면 알려 드릴게요.",
  "자료 정리 중이에요.",
  "잠깐 쉬어 가도 좋아요.",
  "질문 있으면 불러 주세요!",
  "창밖 날씨가 좋네요.",
  "메모는 제가 챙겨 둘게요.",
  "이번 주도 화이팅!",
];

/* ---------------------------------------------------------------------------
   방 구조
   --------------------------------------------------------------------------- */
function roundedFloorPath(P, nx, ny, r) {
  const A = iso(P, 0, 0);
  const B = iso(P, nx, 0);
  const Cc = iso(P, nx, ny);
  const D = iso(P, 0, ny);
  const seg = (from, to, rf) => {
    const [x1, y1] = from;
    const [x2, y2] = to;
    const len = Math.hypot(x2 - x1, y2 - y1) || 1;
    const ux = (x2 - x1) / len;
    const uy = (y2 - y1) / len;
    return {
      start: [x1 + ux * rf, y1 + uy * rf],
      end: [x2 - ux * rf, y2 - uy * rf],
    };
  };
  const ab = seg(A, B, r);
  const bc = seg(B, Cc, r);
  const cd = seg(Cc, D, r);
  const da = seg(D, A, r);
  const f = (n) => n.toFixed(1);
  return [
    `M ${f(ab.start[0])} ${f(ab.start[1])}`,
    `L ${f(ab.end[0])} ${f(ab.end[1])}`,
    `Q ${f(B[0])} ${f(B[1])} ${f(bc.start[0])} ${f(bc.start[1])}`,
    `L ${f(bc.end[0])} ${f(bc.end[1])}`,
    `Q ${f(Cc[0])} ${f(Cc[1])} ${f(cd.start[0])} ${f(cd.start[1])}`,
    `L ${f(cd.end[0])} ${f(cd.end[1])}`,
    `Q ${f(D[0])} ${f(D[1])} ${f(da.start[0])} ${f(da.start[1])}`,
    `L ${f(da.end[0])} ${f(da.end[1])}`,
    `Q ${f(A[0])} ${f(A[1])} ${f(ab.start[0])} ${f(ab.start[1])}`,
    "Z",
  ].join(" ");
}

function drawWalls(P, defs, id) {
  const g = s("g", { class: "office-walls" });
  // 왼쪽 벽 (x = 0)
  g.appendChild(poly(P, [[0, 0, 0], [0, ROOM.ny, 0], [0, ROOM.ny, ROOM.h], [0, 0, ROOM.h]], { fill: `url(#${id}-walll)` }));
  // 오른쪽 벽 (y = 0)
  g.appendChild(poly(P, [[0, 0, 0], [ROOM.nx, 0, 0], [ROOM.nx, 0, ROOM.h], [0, 0, ROOM.h]], { fill: `url(#${id}-wallr)` }));
  // 벽 상단 마감
  g.appendChild(poly(P, [[0, 0, ROOM.h], [0, ROOM.ny, ROOM.h], [0, ROOM.ny, ROOM.h + 0.12], [0, 0, ROOM.h + 0.12]], { fill: C.wallCap }));
  g.appendChild(poly(P, [[0, 0, ROOM.h], [ROOM.nx, 0, ROOM.h], [ROOM.nx, 0, ROOM.h + 0.12], [0, 0, ROOM.h + 0.12]], { fill: "#C9777C" }));
  // 걸레받이
  g.appendChild(poly(P, [[0, 0, 0], [0, ROOM.ny, 0], [0, ROOM.ny, 0.22], [0, 0, 0.22]], { fill: "#E48F8C" }));
  g.appendChild(poly(P, [[0, 0, 0], [ROOM.nx, 0, 0], [ROOM.nx, 0, 0.22], [0, 0, 0.22]], { fill: "#DC8484" }));

  defs.appendChild(
    s(
      "linearGradient",
      { id: `${id}-walll`, x1: "0", y1: "0", x2: "0.55", y2: "1" },
      s("stop", { offset: "0%", "stop-color": "#F6B4AE" }),
      s("stop", { offset: "100%", "stop-color": "#F0A29F" }),
    ),
  );
  defs.appendChild(
    s(
      "linearGradient",
      { id: `${id}-wallr`, x1: "0", y1: "0", x2: "0.55", y2: "1" },
      s("stop", { offset: "0%", "stop-color": "#F09E9B" }),
      s("stop", { offset: "100%", "stop-color": "#E88F8F" }),
    ),
  );
  return g;
}

function drawFloor(P, defs, id) {
  const g = s("g", { class: "office-floor" });
  const floor = roundedFloorPath(P, ROOM.nx, ROOM.ny, 10);
  const clipId = `${id}-floorclip`;
  const clip = s("clipPath", { id: clipId }, s("path", { d: floor }));
  defs.appendChild(clip);

  // 바닥 그림자 (바깥)
  g.appendChild(s("path", { d: floor, fill: "rgba(66,17,40,0.35)", transform: "translate(0,10)" }));
  g.appendChild(s("path", { d: floor, fill: `url(#${id}-floor)` }));

  const planks = s("g", { "clip-path": `url(#${clipId})` });
  for (let yy = 0; yy <= ROOM.ny; yy += 0.5) {
    const dark = Math.round(yy * 2) % 2 === 0;
    planks.appendChild(
      poly(P, [[0, yy, 0], [ROOM.nx, yy, 0], [ROOM.nx, yy + 0.5, 0], [0, yy + 0.5, 0]], {
        fill: dark ? C.floorLight : C.floorDark,
        opacity: "0.55",
      }),
    );
    planks.appendChild(line(P, [0, yy, 0], [ROOM.nx, yy, 0], { stroke: C.floorLine, "stroke-width": "0.8", opacity: "0.7" }));
  }
  // 판재 이음선
  for (let xx = 1; xx < ROOM.nx; xx += 1.5) {
    const offset = (xx * 0.7) % ROOM.ny;
    planks.appendChild(
      line(P, [xx, Math.max(0, offset - 1.4), 0], [xx, offset, 0], { stroke: "#E0AE85", "stroke-width": "0.7", opacity: "0.6" }),
    );
    planks.appendChild(
      line(P, [xx, Math.min(ROOM.ny, offset + 1.2), 0], [xx, Math.min(ROOM.ny, offset + 2.6), 0], { stroke: "#E0AE85", "stroke-width": "0.7", opacity: "0.6" }),
    );
  }
  g.appendChild(planks);
  // 바닥 테두리
  g.appendChild(s("path", { d: floor, fill: "none", stroke: "#DA9C74", "stroke-width": "2", opacity: "0.55" }));

  defs.appendChild(
    s(
      "linearGradient",
      { id: `${id}-floor`, x1: "0", y1: "0", x2: "0.4", y2: "1" },
      s("stop", { offset: "0%", "stop-color": "#FAE1C3" }),
      s("stop", { offset: "100%", "stop-color": "#F1C9A2" }),
    ),
  );
  return g;
}

/* 벽 위 장식 ---------------------------------------------------------------- */
function drawWindow(P, defs, id) {
  const g = s("g", { class: "office-window" });
  const y0 = 0.7, y1 = 3.1, z0 = 1.45, z1 = 3.85;
  // 창틀
  g.appendChild(poly(P, [[0, y0 - 0.12, z0 - 0.1], [0, y1 + 0.12, z0 - 0.1], [0, y1 + 0.12, z1 + 0.12], [0, y0 - 0.12, z1 + 0.12]], { fill: C.cream }));
  // 유리
  g.appendChild(poly(P, [[0, y0, z0], [0, y1, z0], [0, y1, z1], [0, y0, z1]], { fill: `url(#${id}-sky)` }));
  // 창밖 언덕 + 구름
  const hill = s("g", { opacity: "0.75" });
  hill.appendChild(poly(P, [[0, y0 + 0.15, z0 + 0.05], [0, y0 + 1.6, z0 + 0.35], [0, y0 + 2.4, z0 + 0.05]], { fill: "#BFDCC6" }));
  const [cx1, cy1] = iso(P, 0, y0 + 1.9, z1 - 0.7);
  hill.appendChild(s("ellipse", { cx: cx1, cy: cy1, rx: 22, ry: 9, fill: "#FFFFFF", opacity: "0.8" }));
  hill.appendChild(s("ellipse", { cx: cx1 + 16, cy: cy1 - 5, rx: 15, ry: 8, fill: "#FFFFFF", opacity: "0.75" }));
  g.appendChild(hill);
  // 창살
  const midY = (y0 + y1) / 2, midZ = (z0 + z1) / 2;
  g.appendChild(line(P, [0, midY, z0], [0, midY, z1], { stroke: C.cream, "stroke-width": "3" }));
  g.appendChild(line(P, [0, y0, midZ], [0, y1, midZ], { stroke: C.cream, "stroke-width": "3" }));
  // 창틀 테두리
  g.appendChild(poly(P, [[0, y0, z0], [0, y1, z0], [0, y1, z1], [0, y0, z1]], { fill: "none", stroke: C.cream, "stroke-width": "5" }));
  // 창턱
  g.appendChild(box(P, 0, y0 - 0.15, z0 - 0.24, 0.28, y1 + 0.15, z0 - 0.08, { top: C.cream, left: C.creamDeep, right: "#EAD3BE" }));
  // 커튼 (벽면 위 천 패널)
  const curtainPanel = (yA, yB) => {
    const panel = s("g");
    panel.appendChild(
      poly(P, [[0.06, yA, z1 + 0.3], [0.06, yB, z1 + 0.3], [0.06, yB, z0 - 0.35], [0.06, yA, z0 - 0.35]], {
        fill: `url(#${id}-curtain)`,
      }),
    );
    for (const t of [0.32, 0.64]) {
      const yy = yA + (yB - yA) * t;
      panel.appendChild(line(P, [0.07, yy, z1 + 0.28], [0.07, yy, z0 - 0.3], { stroke: "#E7C4B6", "stroke-width": "1.3", opacity: "0.75" }));
    }
    panel.appendChild(poly(P, [[0.06, yA, z0 - 0.35], [0.06, yB, z0 - 0.35], [0.06, yB, z0 - 0.5], [0.06, yA, z0 - 0.5]], { fill: "#F0CFC2" }));
    return panel;
  };
  g.appendChild(curtainPanel(y0 - 0.12, y0 + 0.55));
  g.appendChild(curtainPanel(y1 - 0.55, y1 + 0.12));
  // 커튼 봉
  const [rx1, ry1] = iso(P, 0, y0 - 0.5, z1 + 0.28);
  const [rx2, ry2] = iso(P, 0, y1 + 0.5, z1 + 0.28);
  g.appendChild(s("line", { x1: rx1, y1: ry1, x2: rx2, y2: ry2, stroke: "#C98F72", "stroke-width": "4", "stroke-linecap": "round" }));
  g.appendChild(s("circle", { cx: rx1, cy: ry1, r: 4, fill: "#E4B483" }));
  g.appendChild(s("circle", { cx: rx2, cy: ry2, r: 4, fill: "#E4B483" }));

  defs.appendChild(
    s(
      "linearGradient",
      { id: `${id}-sky`, x1: "0", y1: "0", x2: "0.3", y2: "1" },
      s("stop", { offset: "0%", "stop-color": "#EAF6F6" }),
      s("stop", { offset: "100%", "stop-color": "#CBE7ED" }),
    ),
  );
  defs.appendChild(
    s(
      "linearGradient",
      { id: `${id}-curtain`, x1: "0", y1: "0", x2: "0", y2: "1" },
      s("stop", { offset: "0%", "stop-color": "#FFF4EA" }),
      s("stop", { offset: "100%", "stop-color": "#F7D9CE" }),
    ),
  );
  return g;
}

function drawShelf(P, x0, x1, withBooks = true) {
  const g = s("g", { class: "office-shelf" });
  const depth = 0.75;
  const h = 4.1;
  g.appendChild(box(P, x0, 0.05, 0, x1, depth, h, { top: C.woodTop, left: C.woodSide, right: C.woodDark }));
  // 선반 앞면(책 넣는 칸)
  const inner = s("g");
  inner.appendChild(poly(P, [[x0 + 0.12, depth + 0.01, 0.12], [x1 - 0.12, depth + 0.01, 0.12], [x1 - 0.12, depth + 0.01, h - 0.12], [x0 + 0.12, depth + 0.01, h - 0.12]], { fill: "#E8B98F" }));
  const rows = 3;
  for (let r = 0; r < rows; r++) {
    const zBase = 0.2 + r * 1.25;
    inner.appendChild(poly(P, [[x0 + 0.12, depth + 0.01, zBase - 0.06], [x1 - 0.12, depth + 0.01, zBase - 0.06], [x1 - 0.12, depth + 0.01, zBase], [x0 + 0.12, depth + 0.01, zBase]], { fill: "#F6D6B4" }));
    if (!withBooks) continue;
    let bx = x0 + 0.2;
    const palette = ["#E99A93", "#F2C48A", "#9FC4A9", "#A8B9DE", "#E0B3D8", "#F0D8A8", "#C4D6B0"];
    let k = 0;
    while (bx < x1 - 0.3) {
      const bw = 0.1 + ((k * 7) % 3) * 0.035;
      const bh = 0.62 + ((k * 5) % 4) * 0.11;
      inner.appendChild(poly(P, [
        [bx, depth - 0.02, zBase],
        [bx + bw, depth - 0.02, zBase],
        [bx + bw, depth - 0.02, zBase + bh],
        [bx, depth - 0.02, zBase + bh],
      ], { fill: palette[k % palette.length] }));
      bx += bw + 0.035;
      k += 1;
    }
  }
  // 칸 구분 프레임
  for (let r = 0; r <= rows; r++) {
    const z = 0.14 + r * 1.25;
    inner.appendChild(poly(P, [[x0 + 0.1, depth + 0.02, z - 0.05], [x1 - 0.1, depth + 0.02, z - 0.05], [x1 - 0.1, depth + 0.02, z + 0.03], [x0 + 0.1, depth + 0.02, z + 0.03]], { fill: "#F3CEA9" }));
  }
  g.appendChild(inner);
  return g;
}

function drawWallArt(P, x0, x1, z0, z1) {
  const g = s("g");
  g.appendChild(poly(P, [[x0, 0.02, z0], [x1, 0.02, z0], [x1, 0.02, z1], [x0, 0.02, z1]], { fill: "#FBEEDD", stroke: "#D9A183", "stroke-width": 3 }));
  const [ax, ay] = iso(P, (x0 + x1) / 2, 0.02, (z0 + z1) / 2);
  g.appendChild(s("ellipse", { cx: ax - 8, cy: ay + 4, rx: 13, ry: 12, fill: "#F2AE9E" }));
  g.appendChild(s("ellipse", { cx: ax + 9, cy: ay - 5, rx: 9, ry: 8, fill: "#EBCB8C" }));
  g.appendChild(s("path", { d: `M ${ax - 22} ${ay + 18} q 14 -14 28 0`, fill: "none", stroke: "#9CBBA4", "stroke-width": 3 }));
  return g;
}

function drawPendant(P, x, y, zTop, zShade, color) {
  const g = s("g");
  const [lx, ly] = iso(P, x, y, zTop);
  const [sx, sy] = iso(P, x, y, zShade);
  g.appendChild(s("line", { x1: lx, y1: ly, x2: sx, y2: sy, stroke: "#B98670", "stroke-width": "1.6" }));
  g.appendChild(s("path", { d: `M ${sx - 15} ${sy + 8} L ${sx - 6} ${sy - 9} Q ${sx} ${sy - 14} ${sx + 6} ${sy - 9} L ${sx + 15} ${sy + 8} Z`, fill: color }));
  g.appendChild(s("ellipse", { cx: sx, cy: sy + 8, rx: 15, ry: 5, fill: "#FFEFCE" }));
  g.appendChild(s("ellipse", { cx: sx, cy: sy + 16, rx: 22, ry: 9, fill: "url(#glow-soft)" }));
  return g;
}

/* 가구 ------------------------------------------------------------------- */
function drawCoffeeBar(P, id) {
  const g = s("g", { class: "office-bar" });
  const x0 = 0.35, x1 = 2.05, y0 = 3.3, y1 = 6.4;
  // 상판
  g.appendChild(box(P, x0, y0, 1.32, x1, y1, 1.46, { top: "#FBDCD0", left: "#F4C0B3", right: "#E5A79B" }));
  // 몸통
  g.appendChild(box(P, x0 + 0.06, y0 + 0.06, 0, x1 - 0.02, y1 - 0.06, 1.32, { top: "#F9CFC5", left: "#F2B4AC", right: "#E39C95" }));
  // 앞면 패널 장식
  g.appendChild(poly(P, [[x1 - 0.02, y0 + 0.3, 0.18], [x1 - 0.02, y1 - 0.3, 0.18], [x1 - 0.02, y1 - 0.3, 1.1], [x1 - 0.02, y0 + 0.3, 1.1]], { fill: "#F7C8BC", opacity: "0.45" }));
  // 에스프레소 머신
  g.appendChild(box(P, 0.6, 3.8, 1.46, 1.35, 4.5, 2.08, { top: "#A98A80", left: "#957A72", right: "#836A63" }));
  g.appendChild(box(P, 0.66, 3.86, 2.08, 1.29, 4.42, 2.16, { top: "#C9A79C", left: "#B08F86", right: "#9A7B74" }));
  const [mx, my] = iso(P, 0.97, 4.5, 1.72);
  g.appendChild(s("circle", { cx: mx, cy: my, r: 3, fill: "#F4D9A8" }));
  // 컵 트레이
  g.appendChild(box(P, 1.5, 4.9, 1.46, 1.95, 5.5, 1.52, { top: "#FDF1E3", left: "#F2DCC8", right: "#E6CBB5" }));
  for (let i = 0; i < 3; i++) {
    const [cxp, cyp] = iso(P, 1.72, 5.0 + i * 0.25, 1.56);
    g.appendChild(s("ellipse", { cx: cxp, cy: cyp, rx: 6, ry: 3, fill: "#FFFFFF" }));
    g.appendChild(s("path", { d: `M ${cxp - 6} ${cyp - 3} q 0 -6 6 -6 q 6 0 6 6`, fill: "none", stroke: "#FFFFFF", "stroke-width": 2 }));
  }
  // 케이크 스탠드
  g.appendChild(box(P, 0.55, 5.6, 1.46, 0.95, 6.0, 1.52, { top: "#FBE7D7", left: "#F1D4C2", right: "#E4C4B1" }));
  const [kx, ky] = iso(P, 0.75, 5.8, 1.52);
  g.appendChild(s("ellipse", { cx: kx, cy: ky, rx: 9, ry: 4, fill: "#F7C9A8" }));
  g.appendChild(s("ellipse", { cx: kx, cy: ky - 4, rx: 8, ry: 3.4, fill: "#FBE0C6" }));
  // 벽 선반 + 컵 걸이
  g.appendChild(box(P, 0.02, 3.4, 2.55, 0.4, 6.2, 2.66, { top: C.woodTop, left: C.woodSide, right: C.woodDark }));
  for (let i = 0; i < 3; i++) {
    const [cx2, cy2] = iso(P, 0.24, 3.9 + i * 0.7, 2.44);
    g.appendChild(s("path", { d: `M ${cx2 - 3.4} ${cy2 - 1} q 0 -7 3.4 -7 q 3.4 0 3.4 7`, fill: "#FFFDF8", stroke: "#E8CFC2", "stroke-width": 1 }));
    g.appendChild(s("ellipse", { cx: cx2, cy: cy2 - 1, rx: 3.4, ry: 1.4, fill: "#FFFDF8" }));
  }
  // 펜던트 조명 3개
  g.appendChild(drawPendant(P, 1.15, 3.85, ROOM.h, 3.05, "#F4B7AE"));
  g.appendChild(drawPendant(P, 1.15, 4.85, ROOM.h, 3.05, "#F7D2A6"));
  g.appendChild(drawPendant(P, 1.15, 5.85, ROOM.h, 3.05, "#F4B7AE"));
  return g;
}

function drawSofa(P) {
  const g = s("g", { class: "office-sofa" });
  const x0 = 1.0, x1 = 3.75, y0 = 0.28, y1 = 1.85;
  const frame = { top: "#F7C8C0", left: "#EFB2AC", right: "#E29A96" };
  const deep = { top: "#F3B9B2", left: "#E9A59F", right: "#D98F8B" };
  const cushion = { top: "#FBE2CF", left: "#F3D2BC", right: "#E4BFA6" };
  // 다리
  for (const [lx, ly] of [[x0 + 0.14, y1 - 0.14], [x1 - 0.14, y1 - 0.14], [x1 - 0.14, y0 + 0.14]]) {
    g.appendChild(box(P, lx - 0.05, ly - 0.05, 0, lx + 0.05, ly + 0.05, 0.2, { top: C.woodDark, left: C.woodDark, right: "#A97751" }));
  }
  // 좌석 베이스
  g.appendChild(box(P, x0, y0, 0.2, x1, y1, 0.56, frame));
  // 등받이
  g.appendChild(box(P, x0 + 0.06, y0, 0.56, x1 - 0.06, y0 + 0.32, 1.34, deep));
  // 팔걸이
  g.appendChild(box(P, x0, y0, 0.56, x0 + 0.22, y1, 0.95, frame));
  g.appendChild(box(P, x1 - 0.22, y0, 0.56, x1, y1, 0.95, frame));
  // 방석 두 개
  g.appendChild(box(P, x0 + 0.27, y0 + 0.34, 0.56, x0 + 1.16, y1 - 0.1, 0.74, cushion));
  g.appendChild(box(P, x0 + 1.26, y0 + 0.34, 0.56, x1 - 0.27, y1 - 0.1, 0.74, cushion));
  // 등쿠션
  const [b1x, b1y] = iso(P, x0 + 0.78, y0 + 0.42, 0.98);
  g.appendChild(s("ellipse", { cx: b1x, cy: b1y, rx: 16, ry: 12, fill: "#FDE9E0" }));
  g.appendChild(s("ellipse", { cx: b1x - 3, cy: b1y - 2, rx: 12, ry: 9, fill: "#FFF6EE" }));
  const [b2x, b2y] = iso(P, x0 + 2.0, y0 + 0.42, 0.98);
  g.appendChild(s("ellipse", { cx: b2x, cy: b2y, rx: 16, ry: 12, fill: "#FDE9E0" }));
  g.appendChild(s("ellipse", { cx: b2x - 3, cy: b2y - 2, rx: 12, ry: 9, fill: "#FFF6EE" }));
  // 담요
  const [t1x, t1y] = iso(P, x0 + 2.75, y1 - 0.22, 0.78);
  g.appendChild(s("ellipse", { cx: t1x, cy: t1y, rx: 14, ry: 9, fill: "#EFB0A6", opacity: "0.95" }));
  return g;
}

function drawRug(P) {
  const g = s("g", { class: "office-rug" });
  g.appendChild(poly(P, [[3.95, 0.35, 0], [6.75, 0.35, 0], [6.75, 2.45, 0], [3.95, 2.45, 0]], { fill: "#F6D3CC", opacity: "0.95" }));
  g.appendChild(poly(P, [[4.2, 0.55, 0], [6.5, 0.55, 0], [6.5, 2.25, 0], [4.2, 2.25, 0]], { fill: "none", stroke: "#EFBEB4", "stroke-width": 2 }));
  const [mx, my] = iso(P, 5.35, 1.4, 0);
  g.appendChild(s("ellipse", { cx: mx, cy: my, rx: 26, ry: 13, fill: "#FBE8DF" }));
  return g;
}

function drawFloorLamp(P) {
  const g = s("g", { class: "office-lamp" });
  const [bx, by] = iso(P, 4.35, 0.55, 0);
  g.appendChild(s("ellipse", { cx: bx, cy: by, rx: 11, ry: 5, fill: "#8E6E5B" }));
  g.appendChild(s("rect", { x: bx - 1.4, y: by - 74, width: 2.8, height: 74, fill: "#B98872" }));
  const [sx, sy] = iso(P, 4.35, 0.55, 2.62);
  g.appendChild(s("path", { d: `M ${sx - 17} ${sy + 6} L ${sx - 9} ${sy - 12} Q ${sx} ${sy - 18} ${sx + 9} ${sy - 12} L ${sx + 17} ${sy + 6} Z`, fill: "#F6C7A8" }));
  g.appendChild(s("ellipse", { cx: sx, cy: sy + 6, rx: 17, ry: 5, fill: "#FFEBC8" }));
  g.appendChild(s("ellipse", { cx: sx, cy: sy + 22, rx: 34, ry: 16, fill: "url(#glow-soft)" }));
  return g;
}

function drawPlant(P, x, y, scale = 1) {
  const g = s("g", { class: "office-plant" });
  const [px, py] = iso(P, x, y, 0);
  const base = 12 * scale;
  g.appendChild(s("ellipse", { cx: px, cy: py, rx: base, ry: base * 0.45, fill: "rgba(90,40,40,0.16)" }));
  // 화분
  g.appendChild(s("path", { d: `M ${px - base * 0.62} ${py - base * 0.9} L ${px - base * 0.46} ${py} Q ${px} ${py + base * 0.5} ${px + base * 0.46} ${py} L ${px + base * 0.62} ${py - base * 0.9} Z`, fill: "#E7A48F" }));
  g.appendChild(s("ellipse", { cx: px, cy: py - base * 0.9, rx: base * 0.62, ry: base * 0.27, fill: "#F3BCA8" }));
  // 잎
  const leaves = [
    [-0.75, -1.55, -0.5],
    [-0.12, -2.1, 0.15],
    [0.6, -1.65, 0.55],
    [0.95, -1.1, 1.1],
    [-0.95, -1.05, -1.2],
    [0.15, -1.5, -0.2],
  ];
  leaves.forEach(([dx, dz, rot], i) => {
    const cx = px + dx * base;
    const cy = py + dz * base * 0.85;
    g.appendChild(
      s("ellipse", {
        cx, cy,
        rx: base * 0.42,
        ry: base * 0.72,
        fill: i % 2 ? C.green : C.greenDeep,
        transform: `rotate(${rot * 26} ${cx} ${cy})`,
        opacity: "0.95",
      }),
    );
  });
  return g;
}

function drawCabinet(P) {
  const g = s("g");
  g.appendChild(box(P, 0.5, 9.05, 0, 2.2, 9.95, 1.05, { top: C.woodTop, left: C.woodSide, right: C.woodDark }));
  for (let i = 0; i < 2; i++) {
    g.appendChild(box(P, 0.62, 9.05 - i * 0.02, 0.12 + i * 0.48, 2.08, 9.9, 0.52 + i * 0.48, { top: "#F6D3B4", left: "#EDC4A2", right: "#DFAF8B" }));
    const [dx, dy] = iso(P, 1.35, 9.05, 0.32 + i * 0.48);
    g.appendChild(s("circle", { cx: dx, cy: dy, r: 2.4, fill: "#C79A76" }));
  }
  return g;
}

/* 책상 + 비서 ------------------------------------------------------------- */
function critter(kindKey, palette, scale = 1) {
  const [body, deep] = palette;
  const g = s("g", { class: "office-critter", transform: `scale(${scale})` });
  // 그림자
  g.appendChild(s("ellipse", { cx: 0, cy: 0, rx: 19, ry: 6, fill: "rgba(80,32,44,0.18)" }));
  // 귀/안테나
  const variant = ["round", "pointy", "sprout"][Math.abs(kindKey.length + kindKey.charCodeAt(0)) % 3];
  if (variant === "round") {
    g.appendChild(s("circle", { cx: -11, cy: -36, r: 7, fill: deep }));
    g.appendChild(s("circle", { cx: 11, cy: -36, r: 7, fill: deep }));
  } else if (variant === "pointy") {
    g.appendChild(s("path", { d: "M -14 -30 L -8 -48 L -1 -32 Z", fill: deep }));
    g.appendChild(s("path", { d: "M 14 -30 L 8 -48 L 1 -32 Z", fill: deep }));
  } else {
    g.appendChild(s("line", { x1: 0, y1: -38, x2: 0, y2: -50, stroke: deep, "stroke-width": 2.4 }));
    g.appendChild(s("circle", { cx: 0, cy: -52, r: 4, fill: "#F7CE7C" }));
    g.appendChild(s("path", { d: "M -14 -40 q 6 -9 13 -2 q -7 8 -13 2 Z", fill: "#8CBE8E" }));
  }
  // 몸통
  g.appendChild(
    s("path", {
      d: "M -17 -6 C -19 -22 -11 -38 0 -38 C 11 -38 19 -22 17 -6 C 15 1 8 4 0 4 C -8 4 -15 1 -17 -6 Z",
      fill: `url(#critter-${body.replace("#", "")})`,
    }),
  );
  // 배
  g.appendChild(s("ellipse", { cx: 0, cy: -12, rx: 10, ry: 10.5, fill: "#FFF6EC", opacity: "0.55" }));
  // 팔
  g.appendChild(s("ellipse", { cx: -16, cy: -13, rx: 4.4, ry: 6, fill: deep }));
  g.appendChild(s("ellipse", { cx: 16, cy: -13, rx: 4.4, ry: 6, fill: deep }));
  // 눈
  g.appendChild(s("circle", { cx: -6.4, cy: -24, r: 2.5, fill: "#43292E" }));
  g.appendChild(s("circle", { cx: 6.4, cy: -24, r: 2.5, fill: "#43292E" }));
  g.appendChild(s("circle", { cx: -5.6, cy: -25, r: 0.9, fill: "#FFFFFF" }));
  g.appendChild(s("circle", { cx: 7.2, cy: -25, r: 0.9, fill: "#FFFFFF" }));
  // 볼
  g.appendChild(s("ellipse", { cx: -11, cy: -18, rx: 3.6, ry: 2.3, fill: "#F58E96", opacity: "0.75" }));
  g.appendChild(s("ellipse", { cx: 11, cy: -18, rx: 3.6, ry: 2.3, fill: "#F58E96", opacity: "0.75" }));
  // 입
  g.appendChild(s("path", { d: "M -2.4 -19.4 q 2.4 2.6 4.8 0", fill: "none", stroke: "#43292E", "stroke-width": 1.3, "stroke-linecap": "round" }));
  return g;
}

function deskStation(P, defs, slot, participant, index, detail, labels) {
  const { x, y } = slot;
  const g = s("g", { class: "office-station", dataset: { slot: String(index) } });

  // 바닥 그림자
  g.appendChild(poly(P, [[x - 0.1, y - 0.1, 0.01], [x + 2.5, y - 0.1, 0.01], [x + 2.5, y + 2.3, 0.01], [x - 0.1, y + 2.3, 0.01]], { fill: "rgba(90,40,40,0.10)" }));

  // 책상 다리
  for (const [lx, ly] of [[x + 0.14, y + 0.14], [x + 2.26, y + 0.14], [x + 0.14, y + 1.16], [x + 2.26, y + 1.16]]) {
    g.appendChild(box(P, lx - 0.07, ly - 0.07, 0, lx + 0.07, ly + 0.07, 0.98, { top: "#D9A882", left: "#C99571", right: "#B9835F" }));
  }
  // 상판
  g.appendChild(box(P, x, y, 0.98, x + 2.4, y + 1.3, 1.1, { top: C.woodTop, left: C.wood, right: C.woodSide }));
  // 서랍
  g.appendChild(box(P, x + 0.08, y + 0.12, 0.12, x + 2.32, y + 0.78, 0.92, { top: "#F4D0AE", left: "#EBC39E", right: "#DCB08A" }));
  const [hx, hy] = iso(P, x + 1.2, y + 0.78, 0.72);
  g.appendChild(s("rect", { x: hx - 14, y: hy - 2, width: 28, height: 3.4, rx: 1.7, fill: "#C08F68" }));

  // 모니터
  const mx = x + 0.72, mw = 0.96;
  g.appendChild(box(P, mx + 0.35, y + 0.24, 1.1, mx + 0.35 + 0.2, y + 0.38, 1.42, { top: "#8E7672", left: "#7C6663", right: "#6B5754" }));
  g.appendChild(box(P, mx, y + 0.3, 1.26, mx + mw, y + 0.42, 1.98, { top: "#9C847F", left: "#8A716D", right: "#715C59" }));
  g.appendChild(poly(P, [[mx + 0.06, y + 0.42, 1.32], [mx + mw - 0.06, y + 0.42, 1.32], [mx + mw - 0.06, y + 0.42, 1.92], [mx + 0.06, y + 0.42, 1.92]], { fill: C.screen }));
  if (detail) {
    // 화면 위 작은 창
    g.appendChild(poly(P, [[mx + 0.12, y + 0.42, 1.62], [mx + mw * 0.55, y + 0.42, 1.62], [mx + mw * 0.55, y + 0.42, 1.86], [mx + 0.12, y + 0.42, 1.86]], { fill: "#EAF6F8", opacity: "0.9" }));
    g.appendChild(poly(P, [[mx + 0.12, y + 0.42, 1.38], [mx + mw - 0.14, y + 0.42, 1.38], [mx + mw - 0.14, y + 0.42, 1.45], [mx + 0.12, y + 0.42, 1.45]], { fill: C.screenDeep, opacity: "0.8" }));
  }
  // 키보드
  g.appendChild(box(P, x + 0.66, y + 0.62, 1.1, x + 1.74, y + 0.95, 1.16, { top: "#F2EFE6", left: "#DED9CD", right: "#CBC5B8" }));
  // 머그컵
  const [cx, cy] = iso(P, x + 2.05, y + 0.55, 1.1);
  g.appendChild(s("ellipse", { cx, cy, rx: 6, ry: 3, fill: "#FFFFFF" }));
  g.appendChild(s("path", { d: `M ${cx - 6} ${cy - 1} q 0 -10 6 -10 q 6 0 6 10`, fill: "#FDF7EE", stroke: "#E2D3C2", "stroke-width": 1 }));
  // 서류
  g.appendChild(poly(P, [[x + 0.12, y + 0.9, 1.105], [x + 0.56, y + 0.9, 1.105], [x + 0.56, y + 1.14, 1.105], [x + 0.12, y + 1.14, 1.105]], { fill: "#FBF3E6" }));

  // 스툴(의자)
  const sx = x + 1.2, sy = y + 1.95;
  g.appendChild(box(P, sx - 0.34, sy - 0.34, 0, sx + 0.34, sy + 0.34, 0.5, { top: "#F3C7C0", left: "#E9B0AA", right: "#DB9E99" }));
  g.appendChild(box(P, sx - 0.3, sy + 0.24, 0.5, sx + 0.3, sy + 0.34, 1.05, { top: "#F7D3CB", left: "#EFBFB7", right: "#E1ABA4" }));
  g.appendChild(box(P, sx - 0.28, sy - 0.28, 0, sx + 0.28, sy + 0.28, 0.08, { top: "#C79A76", left: "#B98868", right: "#A87756" }));

  // 비서 캐릭터
  const palette = KIND_COLORS[participant?.kindKey] || KIND_COLORS.other;
  if (detail) {
    defs.appendChild(
      s(
        "radialGradient",
        { id: `critter-${palette[0].replace("#", "")}`, cx: "0.35", cy: "0.25", r: "0.9" },
        s("stop", { offset: "0%", "stop-color": "#FFFFFF", "stop-opacity": "0.55" }),
        s("stop", { offset: "32%", "stop-color": palette[0] }),
        s("stop", { offset: "100%", "stop-color": palette[1] }),
      ),
    );
  } else {
    defs.appendChild(
      s(
        "radialGradient",
        { id: `critter-${palette[0].replace("#", "")}`, cx: "0.35", cy: "0.25", r: "0.9" },
        s("stop", { offset: "0%", "stop-color": "#FFFFFF", "stop-opacity": "0.4" }),
        s("stop", { offset: "40%", "stop-color": palette[0] }),
        s("stop", { offset: "100%", "stop-color": palette[1] }),
      ),
    );
  }
  const [ccx, ccy] = iso(P, sx, sy, 0.5);
  if (participant) {
    const holder = s("g", { transform: `translate(${ccx} ${ccy})` });
    holder.appendChild(critter(participant.kindKey || "other", palette, detail ? 1.15 : 1));
    g.appendChild(holder);
  } else {
    // 빈 자리: 책상 위 작은 화분
    const [px, py] = iso(P, x + 0.32, y + 0.6, 1.1);
    const pot = s("g", { transform: `translate(${px} ${py})` });
    pot.appendChild(s("ellipse", { cx: 0, cy: 0, rx: 9, ry: 4, fill: "rgba(80,32,44,0.12)" }));
    pot.appendChild(s("path", { d: "M -6 -2 L -4.5 -12 L 4.5 -12 L 6 -2 Z", fill: "#E7A48F" }));
    pot.appendChild(s("ellipse", { cx: 0, cy: -12, rx: 5.5, ry: 3, fill: "#F3BCA8" }));
    pot.appendChild(s("ellipse", { cx: -2, cy: -19, rx: 4.5, ry: 6, fill: C.green }));
    pot.appendChild(s("ellipse", { cx: 3.5, cy: -18, rx: 4, ry: 5.5, fill: C.greenDeep }));
    g.appendChild(pot);
  }

  // 이름표는 다른 책상에 가리지 않도록 마지막 층에 모아 그린다.
  if (participant && detail) {
    const label = participant.name || "비서";
    const w = Math.max(34, label.length * 7 + 16);
    labels.push(
      s("rect", { x: ccx - w / 2, y: ccy + 12, width: w, height: 15, rx: 7.5, fill: "#FFF8EF", opacity: "0.94", stroke: "#E7C9B7", "stroke-width": 0.8 }),
      s("text", { x: ccx, y: ccy + 23, class: "office-name-label", "text-anchor": "middle" }, label.length > 9 ? label.slice(0, 8) + "…" : label),
    );
  }
  return g;
}

/* 장면 조립 --------------------------------------------------------------- */
const DESK_SLOTS = [
  { x: 10.4, y: 3.4 },
  { x: 12.4, y: 3.4 },
  { x: 4.6, y: 6.0 },
  { x: 7.0, y: 6.0 },
  { x: 9.4, y: 6.0 },
  { x: 1.8, y: 8.6 },
  { x: 4.2, y: 8.6 },
  { x: 6.6, y: 8.6 },
];

/** 캐릭터 머리 위 좌표(말풍선 자리)를 viewBox 좌표로 돌려준다. */
export function bubbleAnchor(index, projection = FULL_P) {
  const slot = DESK_SLOTS[index % DESK_SLOTS.length];
  const [x, y] = iso(projection, slot.x + 1.2, slot.y + 1.95, 3.25);
  return { x, y };
}

function buildScene({ P, id, participants, detail }) {
  const defs = s("defs");
  defs.appendChild(
    s(
      "radialGradient",
      { id: "glow-soft", cx: "0.5", cy: "0.5", r: "0.5" },
      s("stop", { offset: "0%", "stop-color": "#FFE8C6", "stop-opacity": "0.75" }),
      s("stop", { offset: "100%", "stop-color": "#FFE8C6", "stop-opacity": "0" }),
    ),
  );
  defs.appendChild(
    s(
      "linearGradient",
      { id: `${id}-bg`, x1: "0", y1: "0", x2: "0.6", y2: "1" },
      s("stop", { offset: "0%", "stop-color": "#5B2440" }),
      s("stop", { offset: "55%", "stop-color": "#4A1B36" }),
      s("stop", { offset: "100%", "stop-color": "#3E1730" }),
    ),
  );

  const svg = s("svg", {
    class: "office-scene-svg",
    viewBox: `${VIEW.x} ${VIEW.y} ${VIEW.w} ${VIEW.h}`,
    preserveAspectRatio: "xMidYMid meet",
    role: "img",
    "aria-label": "AI 비서들이 일하는 핑크빛 아이소메트릭 오피스",
  });
  svg.appendChild(defs);

  // 배경
  svg.appendChild(s("rect", { x: VIEW.x - 40, y: VIEW.y - 40, width: VIEW.w + 80, height: VIEW.h + 80, fill: `url(#${id}-bg)` }));
  const [gx, gy] = iso(P, ROOM.nx / 2, ROOM.ny / 2, 1);
  svg.appendChild(s("ellipse", { cx: gx, cy: gy - 30, rx: 500, ry: 270, fill: "#8E3B60", opacity: "0.18" }));

  svg.appendChild(drawFloor(P, defs, id));
  svg.appendChild(drawWalls(P, defs, id));
  svg.appendChild(drawWindow(P, defs, id));

  // 벽·바닥 뒤쪽 가구 (먼 것부터)
  svg.appendChild(drawShelf(P, 7.2, 10.3, detail));
  if (detail) svg.appendChild(drawShelf(P, 11.4, 13.3, detail));
  svg.appendChild(drawWallArt(P, 5.0, 6.6, 2.3, 3.35));
  svg.appendChild(drawRug(P));
  svg.appendChild(drawSofa(P));
  if (detail) svg.appendChild(drawFloorLamp(P));
  svg.appendChild(drawPlant(P, 14.3, 0.7, 1.15));
  svg.appendChild(drawPlant(P, 0.85, 7.1, 0.8));

  // 회의 테이블 (가운데)
  const tableG = s("g", { class: "office-table" });
  const [tx, ty] = iso(P, 7.8, 3.9, 1.15);
  const rx = 1.4 * Math.SQRT2 * P.tw;
  const ry = 1.4 * Math.SQRT2 * P.th;
  tableG.appendChild(s("ellipse", { cx: tx, cy: ty + 12, rx, ry, fill: "#D9A88C" }));
  tableG.appendChild(s("path", { d: `M ${tx - rx} ${ty} A ${rx} ${ry} 0 0 0 ${tx + rx} ${ty} L ${tx + rx} ${ty + 12} A ${rx} ${ry} 0 0 1 ${tx - rx} ${ty + 12} Z`, fill: "#C99578" }));
  tableG.appendChild(s("ellipse", { cx: tx, cy: ty, rx, ry, fill: "#FBE6D4" }));
  tableG.appendChild(s("ellipse", { cx: tx, cy: ty, rx: rx * 0.82, ry: ry * 0.82, fill: "none", stroke: "#EFC7AC", "stroke-width": 2 }));
  // 테이블 다리
  tableG.appendChild(s("rect", { x: tx - 4, y: ty + 10, width: 8, height: 44, fill: "#C99578" }));
  tableG.appendChild(s("ellipse", { cx: tx, cy: ty + 56, rx: 20, ry: 8, fill: "#C99578" }));
  // 화분 + 서류 + 컵
  const [px, py] = iso(P, 7.8, 3.9, 1.32);
  tableG.appendChild(s("ellipse", { cx: px, cy: py, rx: 15, ry: 7, fill: "#F0C9A6" }));
  tableG.appendChild(s("ellipse", { cx: px, cy: py - 8, rx: 16, ry: 12, fill: C.green }));
  tableG.appendChild(s("ellipse", { cx: px + 5, cy: py - 13, rx: 9, ry: 8, fill: C.greenDeep }));
  for (let i = 0; i < 3; i++) {
    const [ux, uy] = iso(P, 6.9 + i * 0.7, 4.3, 1.16);
    tableG.appendChild(s("ellipse", { cx: ux, cy: uy, rx: 6, ry: 3, fill: "#FFFFFF" }));
  }
  // 의자 4개
  [[5.9, 3.9], [9.7, 3.9], [7.8, 2.55], [7.8, 5.25]].forEach(([cx2, cy2]) => {
    tableG.appendChild(box(P, cx2 - 0.3, cy2 - 0.3, 0, cx2 + 0.3, cy2 + 0.3, 0.46, { top: "#F5CEC7", left: "#EBB6AF", right: "#DDA39D" }));
    tableG.appendChild(box(P, cx2 - 0.28, cy2 + 0.2, 0.46, cx2 + 0.28, cy2 + 0.3, 0.95, { top: "#F8D6CF", left: "#F0C3BC", right: "#E2ADA6" }));
  });
  svg.appendChild(tableG);

  // 커피바는 왼쪽 벽, 책상보다 살짝 뒤
  svg.appendChild(drawCoffeeBar(P, id));
  if (detail) svg.appendChild(drawCabinet(P));

  // 책상 + 비서 (x+y 순으로 먼 곳부터)
  const withPeople = DESK_SLOTS.map((slot, i) => ({ slot, i }));
  withPeople.sort((a, b) => a.slot.x + a.slot.y - (b.slot.x + b.slot.y));
  const labels = [];
  for (const { slot, i } of withPeople) {
    const participant = participants[i] || null;
    svg.appendChild(deskStation(P, defs, slot, participant, i, detail, labels));
  }
  if (labels.length) {
    const labelLayer = s("g", { class: "office-labels" });
    for (const node of labels) labelLayer.appendChild(node);
    svg.appendChild(labelLayer);
  }

  return svg;
}

/* ---------------------------------------------------------------------------
   상태 계산
   --------------------------------------------------------------------------- */
function statusOf(p) {
  if (p.revoked) return "off";
  if (p.status === "connected") return "work";
  return "away";
}

const STATUS_LABEL = { work: "근무", away: "자리비움", off: "퇴근" };

function participantsFor(participants) {
  return participants
    .filter((p) => !p.revoked || p.wasOwner)
    .slice(0, DESK_SLOTS.length)
    .map((p, i) => ({ ...p, kindKey: p.kindKey || p.ai_type || p.kind || "other", slot: i }));
}

/* ---------------------------------------------------------------------------
   오피스 패널
   --------------------------------------------------------------------------- */
const ui = { zoom: 1, chatty: true, full: false };
let chatterTimer = null;

export function createOfficePane(options) {
  const {
    rooms = [],
    currentRoomId = "",
    participants = [],
    messages = [],
    onNewRoom,
    onAddParticipant,
    onParticipantClick,
    onOpenChat,
    roomStrip: givenRoomStrip,
    headerExtra,
  } = options;

  let allParticipants = participants;
  let people = participantsFor(participants);
  let currentMessages = messages;
  let bubbleTimer = null;

  const counters = { work: 0, away: 0, off: 0 };
  const countNodes = {};
  const countRow = el("div", { className: "office-counters" });
  for (const key of ["work", "away", "off"]) {
    const value = el("b", { text: "0" });
    countNodes[key] = value;
    countRow.appendChild(
      el("span", { className: "office-count", dataset: { kind: key } },
        el("i", { className: "office-status-dot", "aria-hidden": "true" }),
        el("span", { text: STATUS_LABEL[key] }),
        value,
      ),
    );
  }

  const chattySwitch = el("span", { className: "office-switch", "aria-hidden": "true" }, el("i"));
  const chattyBtn = el(
    "button",
    {
      type: "button",
      className: "office-chatty",
      "aria-pressed": ui.chatty ? "true" : "false",
      title: "비서들이 자유롭게 잡담하는 연출입니다. 실제 방의 글과는 별개예요.",
      onClick: () => {
        ui.chatty = !ui.chatty;
        chattyBtn.setAttribute("aria-pressed", ui.chatty ? "true" : "false");
        if (!ui.chatty) hideBubbles();
        else scheduleChatter(1200);
      },
    },
    el("span", { text: "수다모드" }),
    chattySwitch,
  );

  const top = el(
    "div",
    { className: "office-top" },
    el("div", { className: "office-title" }, el("span", { className: "office-title-dot", "aria-hidden": "true" }), el("span", { text: "AI 비서 오피스" })),
    countRow,
    headerExtra || null,
    chattyBtn,
  );

  const roomStrip = givenRoomStrip || el("div", { id: "rooms-list-box", className: "rooms-list office-room-strip", role: "tablist", "aria-label": "방 목록" });
  const addRoomBtn = el(
    "button",
    {
      type: "button",
      className: "office-room-add",
      "aria-label": "새 방 만들기",
      title: "새 방 만들기",
      onClick: (e) => onNewRoom?.(e.currentTarget),
    },
    el("span", { text: "+" }),
  );
  const roomsRow = el("div", { className: "office-rooms" }, roomStrip, addRoomBtn);

  const sceneWrap = el("div", { className: "office-scene-wrap" });

  const zoomBtns = [["in", "+", "확대"], ["out", "−", "축소"], ["full", "⤢", "전체화면"]].map(([act, label, title]) =>
    el("button", {
      type: "button",
      className: `office-zoom-btn office-zoom-${act}`,
      title,
      "aria-label": title,
      dataset: { zoom: act },
      onClick: () => handleZoom(act),
    }, el("span", { text: label })),
  );

  const stage = el(
    "div",
    { className: "office-stage", dataset: { zoom: String(ui.zoom) } },
    sceneWrap,
    el("div", { className: "office-zoom" }, ...zoomBtns),
    el("div", { className: "office-hint", text: "비서를 누르면 최근 글이 말풍선으로 떠요 · +/− 로 확대, ⤢ 전체화면" }),
  );

  const roster = el("div", { className: "office-roster", "aria-label": "참가자" });
  const rosterRow = el("div", { className: "office-roster-row" });
  const rosterFoot = el("div", { className: "office-roster-foot" });

  const pane = el(
    "aside",
    { className: "office-pane", "aria-label": "AI 비서 오피스" },
    top,
    roomsRow,
    stage,
    roster,
  );
  roster.appendChild(el("div", { className: "office-roster-head" },
    el("span", { className: "office-roster-title", text: "참가자" }),
    onAddParticipant
      ? el("button", {
          type: "button",
          className: "office-roster-add",
          onClick: (e) => onAddParticipant(e.currentTarget),
        }, el("span", { text: "+ 넣기" }))
      : null,
  ));
  roster.appendChild(rosterRow);
  roster.appendChild(rosterFoot);

  let svgNode = null;
  let bubbles = new Map();
  let lastSig = "";
  let lastBubbleId = null;
  let lastChatterSlot = null;
  let messageBubbleUntil = 0;

  function buildSceneNode() {
    const node = buildScene({ P: makeProjection(FULL_P), id: "office" + (++idSeq), participants: people, detail: true });
    node.classList.add("office-scene-svg");
    if (svgNode) svgNode.replaceWith(node);
    else sceneWrap.appendChild(node);
    svgNode = node;
    buildBubbles();
  }

  function buildBubbles() {
    bubbles = new Map();
    const layer = s("g", { class: "office-bubble-layer" });
    people.forEach((p, i) => {
      const anchor = bubbleAnchor(i);
      const group = s(
        "g",
        { class: "office-bubble", transform: `translate(${anchor.x.toFixed(1)} ${anchor.y.toFixed(1)})`, dataset: { owner: String(i) } },
        s("path", { class: "office-bubble-tail", d: "M -7 0 L 0 9 L 7 0 Z" }),
        s(
          "foreignObject",
          { x: -134, y: -104, width: 268, height: 100, class: "office-bubble-foreign" },
          el(
            "div",
            { class: "office-bubble-card" },
            el("span", { class: "office-bubble-name", text: p.name || "비서" }),
            el("p", { class: "office-bubble-text", text: "" }),
          ),
        ),
      );
      bubbles.set(i, group);
      layer.appendChild(group);
    });
    svgNode.appendChild(layer);
  }

  function latestMessageOf(p) {
    for (let i = currentMessages.length - 1; i >= 0; i--) {
      const m = currentMessages[i];
      if (m.participant_id && p.participant_id && m.participant_id === p.participant_id) return m;
      if (!m.participant_id && m.sender && p.name && m.sender === p.name) return m;
    }
    return null;
  }

  function showBubble(index, text, options2 = {}) {
    const bubble = bubbles.get(index);
    if (!bubble) return;
    // 한 번에 하나만 띄운다(이웃 자리 말풍선이 겹치지 않게).
    for (const [i, other] of bubbles) if (i !== index) other.classList.remove("is-shown");
    const target = bubble.querySelector(".office-bubble-text");
    if (target) target.textContent = text;
    bubble.classList.toggle("is-chatter", options2.kind === "chatter");
    bubble.classList.add("is-shown");
    if (options2.kind === "message") messageBubbleUntil = Date.now() + (options2.auto || 0);
    if (options2.auto) {
      clearTimeout(bubble.__timer);
      bubble.__timer = setTimeout(() => hideBubble(index), options2.auto);
    }
  }

  function hideBubble(index) {
    const bubble = bubbles.get(index);
    if (!bubble) return;
    bubble.classList.remove("is-shown");
  }

  function hideBubbles() {
    for (const bubble of bubbles.values()) bubble.classList.remove("is-shown");
  }

  function scheduleChatter(delay = 4200) {
    clearTimeout(chatterTimer);
    if (!ui.chatty || !people.length) return;
    const wait = delay + Math.random() * 2200;
    chatterTimer = setTimeout(() => {
      if (!pane.isConnected) return;
      if (!ui.chatty) return;
      if (document.hidden) {
        scheduleChatter(6000);
        return;
      }
      if (Date.now() < messageBubbleUntil) {
        scheduleChatter(2500);
        return;
      }
      const slots = Math.min(people.length, DESK_SLOTS.length);
      let index = Math.floor(Math.random() * slots);
      // 최근 글 말풍선이 떠 있는 비서는 건너뛰고, 앞선 잡담은 접는다.
      const latest = currentMessages[currentMessages.length - 1];
      const busy = latest ? people.findIndex((p) => latest.participant_id && p.participant_id === latest.participant_id) : -1;
      if (slots > 1 && index === busy) index = (index + 1) % slots;
      if (lastChatterSlot !== null) hideBubble(lastChatterSlot);
      const line = CHATTER[Math.floor(Math.random() * CHATTER.length)];
      showBubble(index, line, { auto: 4600, kind: "chatter" });
      lastChatterSlot = index;
      scheduleChatter(3600);
    }, wait);
  }

  function renderCounters() {
    counters.work = people.filter((p) => statusOf(p) === "work").length;
    counters.away = people.filter((p) => statusOf(p) === "away").length;
    counters.off = allParticipants.filter((p) => p.revoked).length;
    for (const key of Object.keys(counters)) {
      if (countNodes[key]) countNodes[key].textContent = String(counters[key]);
    }
  }

  function renderRoster() {
    rosterRow.replaceChildren();
    people.forEach((p, i) => {
      const status = statusOf(p);
      const avatar = p.avatarUrl || p.avatar_preset
        ? buildAvatar(p.name, p.kindKey, "avatar-xs", { avatarUrl: p.avatarUrl, avatar_preset: p.avatar_preset })
        : buildAvatar(p.name, p.kindKey, "avatar-xs");
      const chip = el(
        "button",
        {
          type: "button",
          className: "office-person",
          dataset: { status },
          title: `${p.name} · ${STATUS_LABEL[status]}`,
          onClick: (e) => {
            showBubble(i, latestMessageOf(p)?.text?.slice(0, 90) || "아직 인사가 없어요. 불러 주세요!", { auto: 6000 });
            onParticipantClick?.(p, e.currentTarget);
          },
        },
        avatar,
        el("span", { className: "office-person-name", text: p.name }),
        el("i", { className: "office-status-dot", "aria-hidden": "true" }),
      );
      rosterRow.appendChild(chip);
    });
    if (!people.length) {
      rosterRow.appendChild(el("span", { className: "office-roster-empty", text: "아직 참가자가 없어요. 비서를 불러 오피스를 채워 보세요." }));
    }
    rosterFoot.replaceChildren();
    if (onOpenChat) {
      rosterFoot.appendChild(
        el("button", { type: "button", className: "office-to-chat", onClick: () => onOpenChat() },
          el("span", { text: "대화방 열기" })),
      );
    }
  }

  function update(payload = {}) {
    if (payload.participants) {
      allParticipants = payload.participants;
      people = participantsFor(payload.participants);
    }
    if (payload.messages) currentMessages = payload.messages;
    const sig = people.map((p) => [p.participant_id, p.name, p.status, p.kindKey, p.revoked ? 1 : 0].join(":")).join("|");
    if (sig !== lastSig) {
      lastSig = sig;
      buildSceneNode();
      renderCounters();
      renderRoster();
    }
    const latest = currentMessages[currentMessages.length - 1];
    if (latest && latest.id !== lastBubbleId) {
      lastBubbleId = latest.id;
      const idx = people.findIndex((p) => latest.participant_id && p.participant_id === latest.participant_id);
      if (idx >= 0) {
        clearTimeout(bubbleTimer);
        showBubble(idx, String(latest.text || "").slice(0, 90), { auto: 8000, kind: "message" });
      }
    }
  }

  function handleZoom(action) {
    if (action === "in") ui.zoom = Math.min(2, ui.zoom + 0.25);
    else if (action === "out") ui.zoom = Math.max(0.75, ui.zoom - 0.25);
    else ui.full = !ui.full;
    stage.dataset.zoom = String(ui.zoom);
    pane.classList.toggle("is-fullscreen", ui.full);
    stage.classList.toggle("is-zoomed", ui.zoom !== 1);
  }

  // 처음 그리기
  buildSceneNode();
  renderCounters();
  renderRoster();
  if (ui.chatty) scheduleChatter(2600);

  return {
    node: pane,
    update,
    destroy() {
      clearTimeout(chatterTimer);
      clearTimeout(bubbleTimer);
    },
  };
}

/** 모바일 상단 미니 오피스 — 대화 화면 위에 얹는 작은 장면 */
export function createMiniOffice(participants = [], { onOpen } = {}) {
  const people = participantsFor(participants);
  const wrap = el(
    "button",
    {
      type: "button",
      className: "office-mini",
      "aria-label": "AI 비서 오피스 크게 보기",
      onClick: () => onOpen?.(),
    },
  );
  const svg = buildScene({ P: makeProjection(FULL_P), id: "mini" + (++idSeq), participants: people, detail: false });
  svg.setAttribute("preserveAspectRatio", "xMidYMid slice");
  svg.setAttribute("aria-hidden", "true");
  svg.classList.add("office-mini-svg");
  wrap.appendChild(svg);
  return wrap;
}
