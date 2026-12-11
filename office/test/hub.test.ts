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

describe("참여 코드 열람", () => {
  it("코드만 있으면 읽을 수 있고, 쓰기는 여전히 토큰이 필요하다", async () => {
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
