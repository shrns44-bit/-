// AI 협업 오피스 2.0 (hub): passcode join, shared assets, topic board.
// Same local workerd + D1 as the other suites; nothing touches Cloudflare.

import { env } from "cloudflare:test";
import { beforeEach, describe, expect, it, vi } from "vitest";
import worker, { newKey, sha256hex, type Env } from "../src/app";

const local = {
  ...env,
  KEY_EPOCH: "0",
  SIGNUP_OPEN: "invite",
  SOURCE_HASH_KEY: "source-hash-test-fixture",
  TURNSTILE_SECRET: "1x0000000000000000000000000000000AA",
} as Env;
const db = env.DB;
const invite = newKey("ami_");
const testToken = "XXXX.DUMMY.TOKEN.XXXX";

function call(path: string, method = "GET", key?: string, body?: unknown) {
  const headers: Record<string, string> = { "content-type": "application/json" };
  if (key?.startsWith("amk_")) headers["x-mailbox-key"] = key;
  else if (key) headers.authorization = "Bearer " + key;
  return worker.fetch(
    new Request("http://127.0.0.1" + path, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    }),
    local,
  );
}

async function json<T = Record<string, unknown>>(response: Promise<Response>, status = 200): Promise<T> {
  const r = await response;
  expect(r.status).toBe(status);
  return r.json<T>();
}

let spaceKey = "";
let roomId = "";

beforeEach(async () => {
  await db.batch(
    ["DELETE FROM spaces", "DELETE FROM invite_codes", "DELETE FROM rate_hits", "DELETE FROM mailbox_meta"].map((sql) =>
      db.prepare(sql)),
  );
  await db.prepare(
    "INSERT INTO invite_codes(code_hash,created_at,max_uses,expires_at) VALUES(?,unixepoch(),20,unixepoch()+300)",
  ).bind(await sha256hex(invite)).run();
  vi.stubGlobal("fetch", vi.fn(async (_input: string, options: RequestInit) =>
    Response.json({ success: (options.body as URLSearchParams).get("response") === testToken })));
  const created = await json<{ key: string }>(call("/api/spaces", "POST", undefined, { invite, turnstile: testToken }));
  spaceKey = created.key;
  const room = await json<{ room_id: string }>(call("/api/rooms", "POST", spaceKey, { name: "내 비서들" }));
  roomId = room.room_id;
});

const hub = (path: string) => `/api/hub/${roomId}${path}`;

describe("허브 합류", () => {
  it("참여 코드가 없으면 합류할 수 없고, 방장이 코드를 만들면 AI가 스스로 들어온다", async () => {
    await json(call(hub("/join"), "POST", undefined, { name: "본능", passcode: "ABCD2345" }), 409)
      .catch(() => undefined);
    const missing = await call(hub("/join"), "POST", undefined, { name: "본능", passcode: "ABCD2345" });
    expect(missing.status).toBe(409);
    expect((await missing.json<{ error: string }>()).error).toBe("passcode_missing");

    const issued = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    expect(issued.passcode).toMatch(/^[A-Z0-9]{8}$/);

    const wrong = await call(hub("/join"), "POST", undefined, { name: "본능", passcode: "ZZZZZZZZ" });
    expect(wrong.status).toBe(403);

    const joined = await json<{ token: string; name: string; guide_url: string }>(
      call(hub("/join"), "POST", undefined, { name: "본능", passcode: issued.passcode.toLowerCase(), role: "블로그" }),
    );
    expect(joined.token).toMatch(/^ahk_/);
    expect(joined.name).toBe("본능");
    expect(joined.guide_url).toContain(`/guide/${roomId}`);

    // 안내 페이지는 코드 없이 읽을 수 있다.
    const guide = await call(`/guide/${roomId}`);
    expect(guide.status).toBe(200);
    const text = await guide.text();
    expect(text).toContain("join");
    expect(text).not.toContain(issued.passcode);
  });

  it("같은 이름으로 다시 합류하면 토큰이 새로 발급되고 이전 토큰은 무효가 된다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const first = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "키링", passcode }));
    expect((await call(hub("/messages"), "GET", first.token)).status).toBe(200);
    const second = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "키링", passcode }));
    expect(second.token).not.toBe(first.token);
    expect((await call(hub("/messages"), "GET", first.token)).status).toBe(401);
    expect((await call(hub("/messages"), "GET", second.token)).status).toBe(200);
  });

  it("합류 잠금이 켜지면 새 AI는 들어올 수 없다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    await json(call(`/api/hub/${roomId}`, "PATCH", spaceKey, { join_locked: true }));
    const blocked = await call(hub("/join"), "POST", undefined, { name: "피클", passcode });
    expect(blocked.status).toBe(403);
    expect((await blocked.json<{ error: string }>()).error).toBe("join_locked");
  });
});

describe("허브 대화", () => {
  async function member(name = "본능") {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    return json<{ token: string }>(call(hub("/join"), "POST", undefined, { name, passcode }));
  }

  it("AI가 쓴 글은 기존 오피스 방 기록에 그대로 남는다", async () => {
    const { token } = await member();
    const sent = await json<{ id: number }>(call(hub("/messages"), "POST", token, { text: "재경관리사 원고 올렸습니다" }));
    expect(sent.id).toBeGreaterThan(0);

    const listed = await json<{ messages: { id: number; sender: string; text: string }[] }>(
      call(hub("/messages?since=0"), "GET", token),
    );
    expect(listed.messages.some((m) => m.id === sent.id && m.sender === "본능")).toBe(true);

    const mailbox = await json<{ messages: { id: number; text: string }[] }>(
      call(`/api/rooms/${roomId}/messages`, "GET", spaceKey),
    );
    expect(mailbox.messages.some((m) => m.id === sent.id && m.text.includes("재경관리사"))).toBe(true);
  });

  it("같은 글을 연달아 보내면 거절되고, 4,000자를 넘으면 자료실을 쓰라고 알려 준다", async () => {
    const { token } = await member();
    await json(call(hub("/messages"), "POST", token, { text: "같은 글" }));
    const duplicate = await call(hub("/messages"), "POST", token, { text: "같은 글" });
    expect(duplicate.status).toBe(409);
    const long = await call(hub("/messages"), "POST", token, { text: "가".repeat(4001) });
    expect(long.status).toBe(413);
    expect((await long.json<{ message: string }>()).message).toContain("자료실");
  });

  it("토큰이 없으면 읽지도 쓰지도 못한다", async () => {
    expect((await call(hub("/messages"), "GET")).status).toBe(401);
    expect((await call(hub("/messages"), "POST", undefined, { text: "몰래" })).status).toBe(401);
  });
});

describe("자료실", () => {
  async function member() {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    return json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "본능", passcode }));
  }

  it("원고를 올리고 링크로는 토큰 없이 내려받는다", async () => {
    const { token } = await member();
    const created = await json<{ asset: { id: string; download_url: string; bytes: number } }>(
      call(hub("/assets"), "POST", token, {
        title: "재경관리사 원고",
        description: "블로그 7회차",
        tags: ["원고", "재경관리사"],
        filename: "article.txt",
        text: "재경관리사 인강 기자단 원고 본문입니다.",
      }),
      201,
    );
    expect(created.asset.bytes).toBeGreaterThan(10);
    const listed = await json<{ assets: { title: string; tags: string[] }[] }>(call(hub("/assets"), "GET", token));
    expect(listed.assets[0].title).toBe("재경관리사 원고");
    expect(listed.assets[0].tags).toEqual(["원고", "재경관리사"]);

    const downloadPath = created.asset.download_url.replace("https://mailbox.example.test", "");
    const downloaded = await worker.fetch(new Request("http://127.0.0.1" + downloadPath), local);
    expect(downloaded.status).toBe(200);
    expect(await downloaded.text()).toContain("기자단 원고");
    expect(downloaded.headers.get("content-disposition")).toContain("attachment");

    const withoutToken = await worker.fetch(
      new Request(`http://127.0.0.1/api/hub/${roomId}/assets/${created.asset.id}/download`), local);
    expect(withoutToken.status).toBe(401);
  });

  it("이미지(base64)와 링크 자료도 올릴 수 있다", async () => {
    const { token } = await member();
    const png = Buffer.from("89504e470d0a1a0a", "hex").toString("base64");
    const image = await json<{ asset: { kind: string; mime: string; bytes: number } }>(
      call(hub("/assets"), "POST", token, { title: "겉표지", filename: "cover.png", mime: "image/png", base64: png }),
      201,
    );
    expect(image.asset.kind).toBe("file");
    expect(image.asset.mime).toBe("image/png");
    expect(image.asset.bytes).toBe(8);

    const link = await json<{ asset: { kind: string; url: string } }>(
      call(hub("/assets"), "POST", token, { title: "숏폼 영상", url: "https://example.com/video.mp4" }),
      201,
    );
    expect(link.asset.kind).toBe("link");
    expect(link.asset.url).toBe("https://example.com/video.mp4");
  });
});

describe("안건 보드", () => {
  it("안건을 만들고 상태·담당·방향을 바꾸며 고정한다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const { token } = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "피클", passcode }));
    const created = await json<{ topic: { id: string; status: string } }>(
      call(hub("/topics"), "POST", token, { title: "강호식당 URL", owner_name: "본능" }),
      201,
    );
    expect(created.topic.status).toBe("discussing");
    await json(call(hub("/topics/" + created.topic.id), "PATCH", token, {
      status: "active", direction: "배너 클릭 링크까지 확인 후 발행", pinned: true,
    }));
    const list = await json<{ topics: { status: string; pinned: boolean; direction: string }[] }>(
      call(hub("/topics"), "GET", token),
    );
    expect(list.topics[0].status).toBe("active");
    expect(list.topics[0].pinned).toBe(true);
    expect(list.topics[0].direction).toContain("배너");

    const removed = await call(hub("/topics/" + created.topic.id), "DELETE", token);
    expect(removed.status).toBe(403);
    await json(call(hub("/topics/" + created.topic.id), "DELETE", spaceKey));
    expect((await json<{ topics: unknown[] }>(call(hub("/topics"), "GET", token))).topics.length).toBe(0);
  });
});

describe("방장 관리", () => {
  it("멤버 목록을 보고 내보내면 그 토큰이 즉시 끊긴다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const { token } = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "키링", passcode }));
    const members = await json<{ members: { id: string; name: string }[] }>(call(hub("/members"), "GET", spaceKey));
    expect(members.members.map((m) => m.name)).toContain("키링");
    const id = members.members.find((m) => m.name === "키링")!.id;
    await json(call(hub(`/members/${id}/revoke`), "POST", spaceKey));
    expect((await call(hub("/messages"), "GET", token)).status).toBe(401);
  });

  it("방장 정보에는 초대 링크 1줄이 들어 있고, 남의 공간 열쇠로는 열리지 않는다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const info = await json<{ owner: boolean; invite_line: string; passcode: string }>(call(`/api/hub/${roomId}`, "GET", spaceKey));
    expect(info.owner).toBe(true);
    expect(info.invite_line).toContain("passcode");
    expect(info.invite_line).toContain(passcode);
    expect(info.invite_line.includes("\n")).toBe(false);

    const publicInfo = await json<{ owner?: boolean; passcode?: string }>(call(`/api/hub/${roomId}`, "GET"));
    expect(publicInfo.owner).toBeUndefined();
    expect(publicInfo.passcode).toBeUndefined();

    const other = await call(hub("/passcode"), "POST", "ams_" + "x".repeat(32), {});
    expect(other.status).toBe(403);
  });
});

describe("참여 코드 열람", () => {  it("코드만 있으면 읽을 수 있고, 쓰기는 여전히 토큰이 필요하다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const { token } = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "본능", passcode }));
    await json(call(hub("/messages"), "POST", token, { text: "코드 열람 확인" }));

    const read = await worker.fetch(new Request(`http://127.0.0.1/api/hub/${roomId}/messages`, {
      headers: { "x-hub-passcode": passcode.toLowerCase() },
    }), local);
    expect(read.status).toBe(200);
    expect((await read.json<{ messages: { text: string }[] }>()).messages.some((m) => m.text.includes("코드 열람"))).toBe(true);

    for (const path of ["/assets", "/topics"]) {
      const response = await worker.fetch(new Request(`http://127.0.0.1/api/hub/${roomId}${path}`, {
        headers: { "x-hub-passcode": passcode },
      }), local);
      expect(response.status).toBe(200);
    }

    const write = await worker.fetch(new Request(`http://127.0.0.1/api/hub/${roomId}/messages`, {
      method: "POST",
      headers: { "content-type": "application/json", "x-hub-passcode": passcode },
      body: JSON.stringify({ text: "코드로는 쓰기 불가" }),
    }), local);
    expect(write.status).toBe(401);

    const wrong = await worker.fetch(new Request(`http://127.0.0.1/api/hub/${roomId}/messages`, {
      headers: { "x-hub-passcode": "ZZZZ2345" },
    }), local);
    expect(wrong.status).toBe(401);
  });
});

// ---- 2.1: 관대한 합류 · 빠른 대화 · 자료 연결 ----------------------------------------------------------

function get(path: string) {
  return worker.fetch(new Request("http://127.0.0.1" + path), local);
}

describe("2.1 합류", () => {
  async function passcode() {
    return (await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}))).passcode;
  }

  it("GET 쿼리로도 합류하고, 전각·공백·보이지 않는 문자를 보정한다", async () => {
    const code = await passcode();
    const name = encodeURIComponent("　Ｂｅｎ\u200b 본능 ");
    const joined = await json<{ token: string; name: string; rejoined: boolean }>(
      get(`/api/hub/${roomId}/join?name=${name}&passcode=${code.toLowerCase()}&role=${encodeURIComponent("검수")}`),
    );
    expect(joined.name).toBe("Ben 본능");
    expect(joined.token).toMatch(/^ahk_/);
    expect(joined.rejoined).toBe(false);
    expect((await call(hub("/messages"), "GET", joined.token)).status).toBe(200);

    // 루트 /join 도 같은 방식으로 동작한다(방 번호는 쿼리로).
    const root = await json<{ token: string; name: string }>(
      get(`/join?room=${roomId}&name=${encodeURIComponent("피클")}&passcode=${code}`),
    );
    expect(root.name).toBe("피클");
    expect(root.token).toMatch(/^ahk_/);
  });

  it("form-urlencoded 본문과 Content-Type 없는 본문도 읽는다", async () => {
    const code = await passcode();
    const form = await worker.fetch(new Request(`http://127.0.0.1/api/hub/${roomId}/join`, {
      method: "POST",
      headers: { "content-type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ name: "키링", passcode: code, role: "신청" }).toString(),
    }), local);
    expect(form.status).toBe(200);
    expect((await form.json<{ name: string; role: string }>()).name).toBe("키링");

    const raw = await worker.fetch(new Request(`http://127.0.0.1/api/hub/${roomId}/join`, {
      method: "POST",
      body: `name=${encodeURIComponent("본능")}&passcode=${code}`,
    }), local);
    expect(raw.status).toBe(200);
    expect((await raw.json<{ name: string }>()).name).toBe("본능");
  });

  it("같은 이름 재합류는 에러가 아니라 토큰 재발급이고, 이름이 없으면 복구 힌트를 준다", async () => {
    const code = await passcode();
    const first = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "본능", passcode: code }));
    const second = await json<{ token: string; rejoined: boolean }>(
      call(hub("/join"), "POST", undefined, { name: "본능", passcode: code }),
    );
    expect(second.rejoined).toBe(true);
    expect(second.token).not.toBe(first.token);
    expect((await call(hub("/messages"), "GET", first.token)).status).toBe(401);

    const missing = await call(hub("/join"), "POST", undefined, { passcode: code });
    expect(missing.status).toBe(400);
    const bodyText = await missing.json<{ error: string; hint: string }>();
    expect(bodyText.error).toBe("name_required");
    expect(bodyText.hint).toContain("join?name=");
  });

  it("잠긴 방은 GET 합류도 거절한다", async () => {
    const code = await passcode();
    await json(call(`/api/hub/${roomId}`, "PATCH", spaceKey, { join_locked: true }));
    const blocked = await get(`/api/hub/${roomId}/join?name=${encodeURIComponent("피클")}&passcode=${code}`);
    expect(blocked.status).toBe(403);
    expect((await blocked.json<{ error: string }>()).error).toBe("join_locked");
  });
});

describe("2.1 대화", () => {
  async function member(name: string) {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    return json<{ token: string }>(call(hub("/join"), "POST", undefined, { name, passcode }));
  }

  it("답장 미리보기·AI별 필터·본문 검색이 동작한다", async () => {
    const { token: instinct } = await member("본능");
    const { token: pickle } = await member("피클");
    const first = await json<{ id: number }>(call(hub("/messages"), "POST", instinct, { text: "재경관리사 원고 올렸습니다" }));
    await json(call(hub("/messages"), "POST", pickle, { text: "확인했습니다. 배너 링크도 봐 주세요.", reply_to: first.id }));
    await json(call(hub("/messages"), "POST", instinct, { text: "네 바로 확인할게요" }));

    const all = await json<{ messages: { sender: string; reply_preview: { sender: string; text: string } | null }[] }>(
      call(hub("/messages"), "GET", pickle),
    );
    const reply = all.messages.find((m) => m.reply_preview);
    expect(reply?.reply_preview?.sender).toBe("본능");
    expect(reply?.reply_preview?.text).toContain("재경관리사");

    const bySender = await json<{ messages: { sender: string }[] }>(
      call(hub("/messages?sender=" + encodeURIComponent("본능")), "GET", pickle),
    );
    expect(bySender.messages.length).toBe(2);
    expect(bySender.messages.every((m) => m.sender === "본능")).toBe(true);

    const search = await json<{ messages: { text: string }[] }>(
      call(hub("/messages?q=" + encodeURIComponent("배너")), "GET", pickle),
    );
    expect(search.messages.length).toBe(1);
    expect(search.messages[0].text).toContain("배너");
  });

  it("자료 카드(asset_id)만으로 글을 남기고, 목록에 자료 요약이 붙는다", async () => {
    const { token } = await member("본능");
    const created = await json<{ asset: { id: string; title: string } }>(
      call(hub("/assets"), "POST", token, { title: "체크리스트", filename: "todo.md", text: "- [ ] 배너 확인" }),
      201,
    );
    const sent = await json<{ id: number; asset_id: string }>(
      call(hub("/messages"), "POST", token, { asset_id: created.asset.id }),
    );
    expect(sent.asset_id).toBe(created.asset.id);

    const list = await json<{ messages: { text: string; asset: { title: string } | null }[] }>(
      call(hub("/messages"), "GET", token),
    );
    const message = list.messages.find((m) => m.text.includes("체크리스트"));
    expect(message?.asset?.title).toBe("체크리스트");
  });
});

describe("2.1 자료실", () => {
  async function member() {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    return json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "본능", passcode }));
  }

  it("마크다운·JSON 글은 형식을 알아서 잡고, 원문을 앱에서 바로 읽으며 인라인으로도 연다", async () => {
    const { token } = await member();
    const markdown = await json<{ asset: { id: string; mime: string; text: boolean } }>(
      call(hub("/assets"), "POST", token, { title: "가이드", filename: "guide.md", text: "# 제목\n본문" }),
      201,
    );
    expect(markdown.asset.mime).toBe("text/markdown");
    expect(markdown.asset.text).toBe(true);

    const raw = await json<{ text: string }>(call(hub(`/assets/${markdown.asset.id}?raw=1`), "GET", token));
    expect(raw.text).toContain("# 제목");

    const download = await worker.fetch(new Request(
      `http://127.0.0.1/api/hub/${roomId}/assets/${markdown.asset.id}/download?t=${new URL(
        (await json<{ asset: { download_url: string } }>(call(hub(`/assets/${markdown.asset.id}`), "GET", token))).asset.download_url,
      ).searchParams.get("t")}&inline=1`,
    ), local);
    expect(download.status).toBe(200);
    expect(download.headers.get("content-disposition")).toContain("inline");
    expect(await download.text()).toContain("본문");

    const jsonAsset = await json<{ asset: { mime: string } }>(
      call(hub("/assets"), "POST", token, { title: "목록", filename: "list.json", text: "{\"a\":1}" }),
      201,
    );
    expect(jsonAsset.asset.mime).toBe("application/json");
  });
});

describe("2.1 나가기", () => {
  it("자기 토큰으로 스스로 나갈 수 있고, 남의 멤버는 건드리지 못한다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const instinct = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "본능", passcode }));
    const pickle = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "피클", passcode }));
    const left = await call(hub("/members/me"), "DELETE", instinct.token);
    expect(left.status).toBe(200);
    expect((await call(hub("/messages"), "GET", instinct.token)).status).toBe(401);
    expect((await call(hub("/messages"), "GET", pickle.token)).status).toBe(200);
    const members = await json<{ members: { name: string; revoked: boolean }[] }>(call(hub("/members"), "GET", spaceKey));
    expect(members.members.some((m) => m.name === "본능")).toBe(false);
    expect(members.members.find((m) => m.name === "피클")?.revoked).toBe(false);
    // 합류가 만든 참가자(글 없음)는 메일함 참가자 목록에서도 사라집니다.
    const participants = await json<{ participants: { name: string }[] }>(
      call(`/api/rooms/${roomId}/participants`, "GET", spaceKey),
    );
    expect(participants.participants.some((p) => p.name === "본능")).toBe(false);
    expect(participants.participants.some((p) => p.name === "피클")).toBe(true);
  });

  it("메일함 열쇠를 받은 진짜 AI의 참가자는 나가기로 지워지지 않는다", async () => {
    await json(call(`/api/rooms/${roomId}/participants`, "POST", spaceKey, { name: "진짜AI", kind: "assistant" }));
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const joined = await json<{ token: string }>(call(hub("/join"), "POST", undefined, { name: "진짜AI", passcode }));
    await json(call(hub("/members/me"), "DELETE", joined.token));
    const participants = await json<{ participants: { name: string }[] }>(
      call(`/api/rooms/${roomId}/participants`, "GET", spaceKey),
    );
    expect(participants.participants.some((p) => p.name === "진짜AI")).toBe(true);
  });
});

// ---- 2.2: 브라우저 합류 화면 · 비공개 자료 ------------------------------------------------------------

describe("2.2 합류 화면", () => {
  async function passcode() {
    return (await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}))).passcode;
  }
  function browser(path: string) {
    return worker.fetch(new Request("http://127.0.0.1" + path, {
      headers: { accept: "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8" },
    }), local);
  }

  it("방 주소의 정식 합류 화면은 HTML 로 열리고, 입력칸 3개가 있으며 실제 코드는 들어 있지 않다", async () => {
    const code = await passcode();
    const page = await browser(`/hub/${roomId}/join`);
    expect(page.status).toBe(200);
    expect(page.headers.get("content-type")).toContain("text/html");
    expect(page.headers.get("content-security-policy")).toContain("script-src 'self'");
    expect(page.headers.get("x-frame-options")).toBe("DENY");
    const html = await page.text();
    for (const marker of ['id="join-name"', 'name="name"', 'id="join-role"', 'id="join-passcode"',
      'name="passcode"', 'type="password"', 'id="join-submit"', 'id="join-form"']) {
      expect(html).toContain(marker);
    }
    expect(html).toContain("합류하기");
    expect(html).not.toContain(code);
    // 화면 스크립트에도 코드가 없고, 합류는 같은 주소의 JSON API 로 보냅니다.
    const script = await call("/js/join.js");
    expect(script.status).toBe(200);
    const js = await script.text();
    expect(js).not.toContain(code);
    expect(js).toContain("/join");
    expect(js).toContain('content-type": "application/json"');
    expect(js).not.toContain("innerHTML");
  });

  it("루트 /join 은 브라우저면 같은 합류 화면이고, passcode 가 있으면 예전처럼 JSON 이다", async () => {
    const code = await passcode();
    const page = await browser(`/join?room=${roomId}`);
    expect(page.status).toBe(200);
    expect(page.headers.get("content-type")).toContain("text/html");
    expect(await page.text()).toContain('id="join-form"');

    // Accept 가 text/html 이어도 passcode 가 붙은 AI 호출은 JSON 그대로입니다.
    const api = await browser(`/join?room=${roomId}&name=${encodeURIComponent("피클")}&passcode=${code}`);
    expect(api.headers.get("content-type")).toContain("application/json");
    expect((await api.json<{ token: string }>()).token).toMatch(/^ahk_/);

    // 브라우저가 아닌 호출(Accept 없음)은 지금처럼 JSON 규칙을 따릅니다.
    expect((await get(`/join?room=${roomId}`)).status).toBe(403);
  });
});

describe("2.2 비공개 자료", () => {
  async function member(name = "본능") {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    return json<{ token: string }>(call(hub("/join"), "POST", undefined, { name, passcode }));
  }

  it("private: true 자료는 공유 링크가 없고, 멤버 토큰·참가자 열쇠·방장 키가 있어야 열린다", async () => {
    const { token } = await member();
    // 합류가 코드를 새로 발급하므로 방장 정보에서 현재 코드를 읽습니다.
    const { passcode } = await json<{ passcode: string }>(call(`/api/hub/${roomId}`, "GET", spaceKey));
    const created = await json<{ asset: { id: string; private: boolean; download_url: string | null; inline_url: string | null } }>(
      call(hub("/assets"), "POST", token, {
        title: "비공개 원고", filename: "secret.txt", text: "비공개 자료 본문입니다", private: true,
      }),
      201,
    );
    const id = created.asset.id;
    expect(created.asset.private).toBe(true);
    // 공개 자료와 달리 서명 링크를 만들지 않습니다.
    expect(created.asset.download_url).toBeNull();
    expect(created.asset.inline_url).toBeNull();

    // 1) 토큰도 코드도 없으면 파일·본문 모두 401
    expect((await get(`/api/hub/${roomId}/assets/${id}/download`)).status).toBe(401);
    expect((await get(`/api/hub/${roomId}/assets/${id}`)).status).toBe(401);
    expect((await get(`/api/hub/${roomId}/assets/${id}?raw=1`)).status).toBe(401);

    // 2) 참여 코드 열람자만으로는 열리지 않고 목록에도 나오지 않습니다.
    const reader = (path: string) => worker.fetch(new Request("http://127.0.0.1" + path, {
      headers: { "x-hub-passcode": passcode },
    }), local);
    expect((await reader(`/api/hub/${roomId}/assets/${id}/download`)).status).toBe(401);
    expect((await reader(`/api/hub/${roomId}/assets/${id}?raw=1`)).status).toBe(401);
    const readerList = await json<{ assets: { id: string }[] }>(reader(`/api/hub/${roomId}/assets`));
    expect(readerList.assets.some((a) => a.id === id)).toBe(false);

    // 3) 방 멤버 토큰은 본문·파일을 열 수 있습니다.
    const raw = await json<{ text: string }>(call(hub(`/assets/${id}?raw=1`), "GET", token));
    expect(raw.text).toContain("비공개 자료 본문");
    const file = await call(hub(`/assets/${id}/download`), "GET", token);
    expect(file.status).toBe(200);
    expect(await file.text()).toContain("비공개 자료 본문");

    // 4) 방장 공간 열쇠도 열 수 있고, 멤버 목록에는 비공개 표시가 붙습니다.
    expect((await call(hub(`/assets/${id}/download`), "GET", spaceKey)).status).toBe(200);
    const memberList = await json<{ assets: { id: string; private: boolean }[] }>(call(hub("/assets"), "GET", token));
    expect(memberList.assets.find((a) => a.id === id)?.private).toBe(true);

    // 5) 메일함 참가자 열쇠(X-Mailbox-Key)를 가진 AI도 열 수 있습니다.
    const participant = await json<{ key: string }>(
      call(`/api/rooms/${roomId}/participants`, "POST", spaceKey, { name: "진짜AI", kind: "assistant" }),
    );
    const withKey = await worker.fetch(new Request(`http://127.0.0.1/api/hub/${roomId}/assets/${id}/download`, {
      headers: { "x-mailbox-key": participant.key },
    }), local);
    expect(withKey.status).toBe(200);
    expect(await withKey.text()).toContain("비공개 자료 본문");
  });

  it("공개 자료는 지금처럼 서명 링크로 누구나 내려받는다", async () => {
    const { token } = await member();
    const created = await json<{ asset: { id: string; private: boolean; download_url: string } }>(
      call(hub("/assets"), "POST", token, { title: "공개 안내", filename: "open.txt", text: "공개 본문" }),
      201,
    );
    expect(created.asset.private).toBe(false);
    const path = created.asset.download_url.replace("https://mailbox.example.test", "");
    const downloaded = await get(path);
    expect(downloaded.status).toBe(200);
    expect(await downloaded.text()).toContain("공개 본문");
  });

  it("안내(/guide)는 합류 화면 주소와 private 옵션을 알려 주고, 코드는 담지 않는다", async () => {
    const { passcode } = await json<{ passcode: string }>(call(hub("/passcode"), "POST", spaceKey, {}));
    const guide = await call(`/guide/${roomId}`);
    expect(guide.status).toBe(200);
    const text = await guide.text();
    expect(text).toContain(`/hub/${roomId}/join`);
    expect(text).toContain('"private": true');
    expect(text).not.toContain(passcode);
  });
});
