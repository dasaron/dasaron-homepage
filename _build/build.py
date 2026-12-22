"""페이지 조립: _build/pages/*.html 본문 + layout.html → 사이트 루트에 HTML 생성, sitemap.xml 갱신.
실행: python _build/build.py   (저장소 루트 어디서든)

본문 파일 맨 앞 머리말 형식:
<!--
path: business/epc            (주소. 홈은 빈칸)
title: 페이지 제목
description: 검색 설명문
-->
"""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_build"
SITE = "https://www.dasaron.com/"

layout = (SRC / "layout.html").read_text(encoding="utf-8")
today = datetime.date.today().isoformat()
urls = []

for f in sorted((SRC / "pages").glob("*.html")):
    text = f.read_text(encoding="utf-8")
    m = re.match(r"<!--(.*?)-->\s*", text, re.S)
    meta = dict(line.split(":", 1) for line in m.group(1).strip().splitlines())
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    body = text[m.end():]
    head = ""
    hm = re.search(r"<!--HEAD-->(.*?)<!--/HEAD-->\s*", body, re.S)  # 페이지 전용 <head> 내용 (JSON-LD 등)
    if hm:
        head, body = hm.group(1).strip(), body[:hm.start()] + body[hm.end():]
    qa = re.findall(r'<details class="qa">\s*<summary>(.*?)</summary>(.*?)</details>', body, re.S)
    if qa:  # 자주 묻는 질문 → 검색엔진용 FAQPage 정보 자동 생성 (본문과 항상 같게)
        txt = lambda h: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h))).strip()
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": txt(q), "acceptedAnswer": {"@type": "Answer", "text": txt(a)}} for q, a in qa]}
        head += '\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"
    path = meta.get("path", "")
    url = SITE + path

    nav_s, nav_e = layout.index("<!--NAV-->"), layout.index("<!--/NAV-->")
    nav = layout[nav_s:nav_e]
    if path:  # 현재 메뉴 표시: /business/epc 이면 /business/* 대메뉴도 표시
        top = path.split("/")[0]
        nav = nav.replace(f'class="nav-link" href="/{top}', f'class="nav-link" aria-current="page" href="/{top}')
        nav = re.sub(rf'(?<!aria-current="page" )href="/{re.escape(path)}"', f'href="/{path}" aria-current="page"', nav)
    page = layout[:nav_s] + nav + layout[nav_e:]
    for k, v in {"title": meta["title"], "description": meta["description"], "url": url, "head": head, "body": body.rstrip()}.items():
        page = page.replace("{" + k + "}", v)

    out = ROOT / ((path or "index") + ".html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8", newline="\n")
    urls.append(url)
    print("built", out.relative_to(ROOT))

urls.append(SITE + "privacy")  # 개인정보처리방침은 별도 파일
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls]
sm.append("</urlset>\n")
(ROOT / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8", newline="\n")
print("sitemap", len(urls), "urls")
