// 김비서 AI 현황판 — 비밀번호(HTTP Basic 인증) 잠금
// 아이디·비밀번호는 Cloudflare Pages 프로젝트 환경변수 DASH_USER / DASH_PASS(암호화)에만 저장합니다.
// 코드에는 어떤 비밀값도 넣지 않습니다. (저장소가 공개라도 비밀번호는 노출되지 않음)

function timingSafeEqual(a, b) {
  const enc = new TextEncoder();
  const x = enc.encode(a);
  const y = enc.encode(b);
  let diff = x.length ^ y.length;
  const len = Math.max(x.length, y.length);
  for (let i = 0; i < len; i++) {
    diff |= (x[i] || 0) ^ (y[i] || 0);
  }
  return diff === 0;
}

function unauthorized() {
  return new Response(
    '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">' +
      '<meta name="viewport" content="width=device-width, initial-scale=1">' +
      '<meta name="robots" content="noindex, nofollow"><title>김비서 AI 현황판 · 로그인 필요</title>' +
      "<style>body{font-family:system-ui,-apple-system,'Malgun Gothic',sans-serif;background:#FFF8F1;color:#16120F;" +
      "display:flex;min-height:100vh;align-items:center;justify-content:center;margin:0;padding:24px}" +
      ".box{max-width:340px;text-align:center}h1{font-size:18px;margin:0 0 10px}p{font-size:14px;line-height:1.6;color:#6B625B}</style>" +
      '</head><body><div class="box"><h1>🔒 김비서 AI 현황판</h1>' +
      "<p>장원 님만 볼 수 있는 페이지입니다.<br>아이디와 비밀번호를 입력해 주세요.</p></div></body></html>",
    {
      status: 401,
      headers: {
        "WWW-Authenticate": 'Basic realm="김비서 AI 현황판", charset="UTF-8"',
        "Content-Type": "text/html; charset=utf-8",
        "X-Robots-Tag": "noindex, nofollow",
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
      },
    }
  );
}

export async function onRequest(context) {
  const { request, env, next } = context;
  const expectedUser = env.DASH_USER || "";
  const expectedPass = env.DASH_PASS || "";

  // 환경변수가 비어 있으면 실수로 공개되지 않도록 닫아 둔다.
  if (!expectedUser || !expectedPass) {
    return new Response("잠금 설정이 완료되지 않았습니다.", {
      status: 503,
      headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" },
    });
  }

  const header = request.headers.get("Authorization") || "";
  if (header.startsWith("Basic ")) {
    let decoded = "";
    try {
      decoded = atob(header.slice(6).trim());
    } catch (e) {
      decoded = "";
    }
    const sep = decoded.indexOf(":");
    if (sep > -1) {
      const user = decoded.slice(0, sep);
      const pass = decoded.slice(sep + 1);
      if (timingSafeEqual(user, expectedUser) && timingSafeEqual(pass, expectedPass)) {
        return next();
      }
    }
  }

  return unauthorized();
}
