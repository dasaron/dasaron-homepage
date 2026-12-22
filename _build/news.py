"""업계 뉴스 갱신: 언론사 공개 RSS에서 태양광·IT 관련 기사의 제목·날짜·언론사·링크만 모아
_build/pages/news.html 의 <!--FEED--> ~ <!--/FEED--> 구간을 다시 쓴다.
기사 본문은 가져오지 않는다. 사진은 저장하지 않고 언론사 서버의 대표 사진(og:image)을 불러오기만 한다. 실행: python _build/news.py  (그다음 build.py)
매일 GitHub Actions(.github/workflows/news.yml)가 자동 실행한다.
"""
import email.utils, html, pathlib, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from xml.etree import ElementTree as ET

FEEDS = [  # (언론사, RSS 주소)
    ("솔라투데이", "https://cdn.solartodaymag.com/rss/gn_rss_allArticle.xml"),
    ("에너지신문", "https://www.energy-news.co.kr/rss/allArticle.xml"),
    ("전기신문", "https://www.electimes.com/rss/allArticle.xml"),
    ("이투뉴스", "https://www.e2news.com/rss/allArticle.xml"),
    ("에너지데일리", "https://www.energydaily.co.kr/rss/allArticle.xml"),
    ("일렉트릭파워", "https://www.epj.co.kr/rss/allArticle.xml"),
    ("디일렉", "https://www.thelec.kr/rss/allArticle.xml"),
    ("전자신문", "https://rss.etnews.com/Section901.xml"),
]
KEYS = {  # 제목에 이 단어가 있으면 해당 분야. 태양광을 먼저 본다.
    "solar": ["태양광", "태양전지", "태양에너지", "재생에너지", "신재생", "RE100", "REC", "인버터", "솔라"],
    "it": ["PCB", "기판", "RF", "부품", "MLCC", "반도체", "메모리", "안테나", "5G", "6G", "와이파이", "Wi-Fi", "블루투스", "스마트폰"],
}
# 영문 약어는 단어 경계로만 찾는다 ("25GW" 안의 "5G" 같은 오탐 방지)
PAT = {k: re.compile("|".join(rf"(?<![A-Za-z0-9]){re.escape(w)}(?![A-Za-z0-9])" if w.isascii() else re.escape(w) for w in ws), re.I)
       for k, ws in KEYS.items()}
PER = 15  # 분야별 최대 개수
PAGE = pathlib.Path(__file__).resolve().parent / "pages" / "news.html"


def when(s):
    s = (s or "").strip()
    try:
        return datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        try:
            return email.utils.parsedate_to_datetime(s).replace(tzinfo=None)
        except (TypeError, ValueError):
            return None


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (dasaron.com news list)"})
    return urllib.request.urlopen(req, timeout=20).read()


picked, seen, ok = {"solar": [], "it": []}, set(), 0
for name, url in FEEDS:
    try:
        root = ET.fromstring(fetch(url))
        ok += 1
    except Exception as e:  # 한 곳이 막혀도 나머지는 계속
        print("skip", name, e, file=sys.stderr)
        continue
    for it in root.iter("item"):
        title = html.unescape((it.findtext("title") or "").strip())
        link = (it.findtext("link") or "").strip()
        d = when(it.findtext("pubDate"))
        if not title or not link.startswith("https://") or not d or title in seen:
            continue
        for cat, pat in PAT.items():
            if pat.search(title):
                picked[cat].append((d, name, title, link))
                seen.add(title)
                break

if ok == 0:
    sys.exit("RSS를 하나도 못 읽음 — 기존 목록 유지")


OG = re.compile(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\'](https://[^"\']+)', re.I)


def thumb(link):  # 기사 대표 사진 주소(없거나 실패하면 빈 값 → 화면에서 대체 그림)
    try:
        m = OG.search(fetch(link)[:200000].decode("utf-8", "ignore"))
        return html.unescape(m.group(1)) if m else ""
    except Exception:
        return ""


LABEL = {"solar": "태양광", "it": "IT · 부품"}


def cards(cat, items):
    items = sorted(items, reverse=True)[:PER]
    if not items:
        return '          <li class="ncard"><div class="nbody"><h3>최근 기사가 없습니다.</h3></div></li>'
    with ThreadPoolExecutor(8) as ex:
        imgs = list(ex.map(thumb, [l for *_, l in items]))
    out = []
    for k, ((d, n, t, l), im) in enumerate(zip(items, imgs)):
        img = (f'<img src="{html.escape(im)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' if im else "")
        out.append(f'          <li class="ncard{" lead" if k == 0 else ""}"><a href="{html.escape(l)}" target="_blank" rel="noopener nofollow">'
                   f'<div class="nimg {cat}" data-label="{LABEL[cat]}">{img}</div>'
                   f'<div class="nbody"><span class="nsrc">{html.escape(n)}</span><h3>{html.escape(t)}</h3><time>{d:%Y.%m.%d}</time></div></a></li>')
    return "\n".join(out)


feed = (f'<!--FEED-->\n'
        f'      <div class="panel" role="tabpanel" id="npanel-solar" aria-labelledby="ntab-solar" tabindex="0">\n'
        f'        <ul class="ncards">\n{cards("solar", picked["solar"])}\n        </ul>\n      </div>\n'
        f'      <div class="panel" role="tabpanel" id="npanel-it" aria-labelledby="ntab-it" tabindex="0" hidden>\n'
        f'        <ul class="ncards">\n{cards("it", picked["it"])}\n        </ul>\n      </div>\n'
        f'      <p class="news-note">{datetime.now():%Y.%m.%d} 기준 · 제목을 누르면 언론사 원문으로 이동합니다. 기사와 사진의 저작권은 각 언론사와 원저작자에게 있습니다.</p>\n'
        f'      <!--/FEED-->')
text = PAGE.read_text(encoding="utf-8")
text = re.sub(r"<!--FEED-->.*?<!--/FEED-->", lambda _: feed, text, flags=re.S)
PAGE.write_text(text, encoding="utf-8", newline="\n")
print("news", {k: min(len(v), PER) for k, v in picked.items()}, "feeds ok", ok, "/", len(FEEDS))
