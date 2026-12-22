"""오늘의 전력시장: 한국전력거래소(kpx.or.kr) 메인의 '오늘의 전력정보'에서 SMP·REC·최대부하전망 숫자를 읽어
_build/pages/index.html(홈 메인) 의 <!--POWER--> ~ <!--/POWER--> 구간을 다시 쓴다. 매일 news.yml이 news.py와 함께 실행한다.
값을 하나라도 못 읽으면 기존 카드를 그대로 두고 실패로 끝난다(전력거래소 화면 구조가 바뀐 경우 → 아래 정규식 수정).
"""
import html, pathlib, re, sys, urllib.request
from datetime import datetime

URL = "https://www.kpx.or.kr/main/"
PAGE = pathlib.Path(__file__).resolve().parent / "pages" / "index.html"
N = r"([\d,.]+)"
RULES = {  # 태그를 걷어낸 본문 글자에서 찾는다
    "peak": r"최대전력은\s*" + N + r"\s*MW로 예상",
    "reserve": r"최대부하\s+[\d,]+\s*MW\s+공급예비력\s+[\d,]+\s*MW\s+공급예비율\s+" + N + r"\s*%",
    "land": r"SMP\(육지\).*?거래일\s+(\d{4}\.\d\d\.\d\d\S*)\s+최고가\s+" + N + r"\s+최소가\s+" + N + r"\s+평균가\s+" + N,
    "jeju": r"SMP\(제주\).*?거래일\s+(\d{4}\.\d\d\.\d\d\S*)\s+최고가\s+" + N + r"\s+최소가\s+" + N + r"\s+평균가\s+" + N,
    "rec": r"오늘의 REC - .*?거래일\s+(\d{4}\.\d\d\.\d\d\S*)\s+거래량\s+" + N + r"\s+평균가\s+" + N + r"\s+최고가\s+" + N + r"\s+최저가\s+" + N + r"\s+종가\s+" + N,
}

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (dasaron.com power info)"})
raw = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", " ", raw, flags=re.S))))
v = {}
for k, p in RULES.items():
    m = re.search(p, text)
    if not m:
        sys.exit(f"전력거래소 값 못 읽음: {k} — 기존 카드 유지")
    v[k] = m.groups()

e = html.escape
land, jeju, rec = v["land"], v["jeju"], v["rec"]
card = lambda label, big, unit, sub: (f'        <div class="pcard"><span class="plabel">{label}</span>'
                                      f'<b>{e(big)}<small>{unit}</small></b><span class="psub">{sub}</span></div>')
block = "\n".join([
    "<!--POWER-->",
    '      <div class="pcards">',
    card("SMP 육지 · 평균", land[3], "원/kWh", f"최고 {e(land[1])} · 최저 {e(land[2])} · {e(land[0])}"),
    card("SMP 제주 · 평균", jeju[3], "원/kWh", f"최고 {e(jeju[1])} · 최저 {e(jeju[2])} · {e(jeju[0])}"),
    card("REC 평균가", rec[2], "원/REC", f"거래량 {e(rec[1])} · 종가 {e(rec[5])} · {e(rec[0])}"),
    card("오늘 최대부하 전망", v["peak"][0], "MW", f"공급예비율 {e(v['reserve'][0])}%"),
    "      </div>",
    f'      <p class="news-note">출처: <a href="{URL}" target="_blank" rel="noopener">한국전력거래소</a> · {datetime.now():%Y.%m.%d} 아침 기준 · '
    "REC 현물시장은 화 · 목요일 개장이라 최근 거래일 값을 보여 줍니다.</p>",
    "      <!--/POWER-->"])
page = PAGE.read_text(encoding="utf-8")
PAGE.write_text(re.sub(r"<!--POWER-->.*?<!--/POWER-->", lambda _: block, page, flags=re.S), encoding="utf-8", newline="\n")
print("power", {k: x[-1] if k != "rec" else x[2] for k, x in v.items()})
