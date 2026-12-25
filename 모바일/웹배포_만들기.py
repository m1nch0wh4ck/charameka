# -*- coding: utf-8 -*-
"""모바일/미리보기.html 로 웹 배포용 폴더(모바일/웹배포)를 만듭니다.

  모바일/웹배포/html/ → HTML 미리보기   https://m1nch0wh4ck.github.io/charameka/html/
  모바일/웹배포/      → html/ 로 넘겨 주는 안내 페이지 + 예전 앱의 서비스워커를 지우는 sw.js

아이콘 PNG 는 배포 폴더에 미리 들어 있습니다.
만든 뒤 main 에 올리면 GitHub Actions(.github/workflows/pages.yml)가 자동으로 배포합니다.
(저장 키 'melloy-writer:preview' 는 기존 기기 데이터를 잇기 위해 그대로 둡니다.)
실행: python 모바일/웹배포_만들기.py   (저장소 폴더에서)
"""
import json
from pathlib import Path

SRC = Path("모바일/미리보기.html")
OUT = Path("모바일/웹배포")
VERSION = "13"  # 내용이 바뀌면 올려서 휴대폰의 옛 캐시를 비웁니다

APP = {
    "title": "상태창·소개문 HTML 미리보기",
    "short": "HTML 미리보기",
    "apple": "HTML 미리보기",
    "desc": "멜로이·루모의 상태창·소개문 HTML을 붙여넣어 폭·배경·변수를 바꿔 보고 막히는 태그를 확인하는 도구",
    "theme": "#16456b",
    "id": "/charameka/html/",
    "icon": "-html",
    "cache": "charameka-html",
}


def head():
    a = APP
    """배포본 머리말 (제목·색·아이콘·manifest)."""
    up = "../"
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="{a["theme"]}">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{a["apple"]}">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="192x192" href="{up}icon{a["icon"]}-192.png">
<link rel="apple-touch-icon" href="{up}apple-touch-icon{a["icon"]}.png">
<style>:root{{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}}body{{margin:0}}img{{max-width:100%}}[hidden]{{display:none!important}}</style>
<script>if ("serviceWorker" in navigator && window.isSecureContext) addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(() => {{}}));</script>
</head>
<body>
"""


def manifest():
    a = APP
    up = "../"
    return {
        "id": a["id"],
        "name": a["title"],
        "short_name": a["short"],
        "description": a["desc"],
        "lang": "ko",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": "#f2f5f4",
        "theme_color": a["theme"],
        "icons": [
            {"src": f"{up}icon{a['icon']}-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": f"{up}icon{a['icon']}-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": f"{up}icon{a['icon']}-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }


# 인터넷이 될 때는 항상 최신 파일을 받고, 안 될 때만 저장해 둔 파일로 엽니다.
SW = """const CACHE = "__CACHE__-v__VERSION__";
const FILES = __FILES__;
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  e.respondWith(fetch(req).then((res) => {
    if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
    return res;
  }).catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || caches.match("./"))));
});
"""


def sw():
    a = APP
    up = "../"
    files = ["./", "./index.html", "./manifest.webmanifest"]
    files += [f"{up}icon{a['icon']}-192.png", f"{up}icon{a['icon']}-512.png",
              f"{up}icon{a['icon']}-maskable-512.png", f"{up}apple-touch-icon{a['icon']}.png"]
    return (SW.replace("__CACHE__", a["cache"]).replace("__VERSION__", VERSION)
            .replace("__FILES__", json.dumps(files))
            .replace("keys.filter((k) => k !== CACHE)", f'keys.filter((k) => k !== CACHE && k.startsWith("{a["cache"]}-"))'))


# 예전 앱(/charameka/ 범위)을 정리하는 서비스워커. 이미 설치된 기기에서 예전 캐시를 지우고 스스로 등록을 풉니다.
ROOT_SW = """self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith("charameka-writer-")) await caches.delete(k);
  await self.registration.unregister();
  for (const c of await self.clients.matchAll({ type: "window" })) c.navigate(c.url);
})()));
"""

ROOT_INDEX = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HTML 미리보기로 이동</title>
<meta http-equiv="refresh" content="0; url=./html/">
<style>body{font:16px/1.6 system-ui,sans-serif;margin:0;padding:32px 20px;background:#f2f5f4;color:#14201d}a{color:#0d6b63}</style>
</head>
<body>
<p><a href="./html/">HTML 미리보기로 이동합니다.</a></p>
<script>location.replace("./html/");</script>
</body>
</html>
"""


def main():
    page = SRC.read_text(encoding="utf-8")
    d = OUT / "html"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(head() + page + "\n</body>\n</html>\n", encoding="utf-8")
    (d / "manifest.webmanifest").write_text(json.dumps(manifest(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (d / "sw.js").write_text(sw(), encoding="utf-8")
    (OUT / "index.html").write_text(ROOT_INDEX, encoding="utf-8")
    (OUT / "sw.js").write_text(ROOT_SW, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"{OUT} 에 웹 배포 파일을 만들었습니다. (./html/)")


if __name__ == "__main__":
    main()
