"""원/달러 매매기준율: 한국은행 ECOS 공식 API(731Y001)에서 최근 두 영업일 값을 받아
_build/pages/index.html 의 <!--FX--> ~ <!--/FX--> 카드를 다시 쓴다. 못 받으면 기존 카드를 그대로 둔다.
인증키는 환경변수 ECOS_KEY(GitHub Secrets). 파일에 적지 않는다. 서울외국환중개 사이트는 자동 수집 금지라 쓰지 않는다.
"""
import json, os, pathlib, re, sys, urllib.request
from datetime import date, datetime, timedelta

PAGE = pathlib.Path(__file__).resolve().parent / "pages" / "index.html"


def card(rows):
    (_, prev), (day, now) = [(r["TIME"], float(r["DATA_VALUE"])) for r in sorted(rows, key=lambda r: r["TIME"])[-2:]]
    d = datetime.strptime(day, "%Y%m%d")
    return (f'<!--FX--><div class="pcard"><span class="plabel">원/달러 매매기준율</span><b>{now:,.1f}<small>원</small></b>'
            f'<span class="psub">전일 대비 {now - prev:+,.1f} · {d:%Y.%m.%d}({"월화수목금토일"[d.weekday()]})</span></div><!--/FX-->')


# 자체 점검: 순서가 섞여도 마지막 날과 그 전날을 비교하는지
assert "1,337.6<" in (t := card([{"TIME": "20261223", "DATA_VALUE": "1337.6"}, {"TIME": "20261222", "DATA_VALUE": "1337.2"}])) and "+0.4 · 2026.12.23(수)" in t

if __name__ == "__main__":
    key = os.environ.get("ECOS_KEY", "").strip()
    if not key:
        sys.exit("ECOS_KEY 없음 — 기존 환율 카드 유지")
    end = date.today()
    # 시험키(sample)는 한 번에 10건까지라 10일만 조회. ponytail: 연휴로 10일간 고시가 2번 미만이면 기존 카드 유지
    url = f"https://ecos.bok.or.kr/api/StatisticSearch/{key}/json/kr/1/10/731Y001/D/{end - timedelta(9):%Y%m%d}/{end:%Y%m%d}/0000001"
    try:
        block = card(json.load(urllib.request.urlopen(url, timeout=20))["StatisticSearch"]["row"])
    except Exception as e:  # 주소에 인증키가 있으므로 오류 종류만 남긴다
        sys.exit(f"환율 못 읽음({type(e).__name__}) — 기존 카드 유지")
    page = PAGE.read_text(encoding="utf-8")
    new, n = re.subn(r"<!--FX-->.*?<!--/FX-->", lambda _: block, page, flags=re.S)
    if n != 1:
        sys.exit("index.html 에 <!--FX--> 자리가 없음")
    PAGE.write_text(new, encoding="utf-8", newline="\n")
    print("fx", re.sub(r"<[^>]+>", " ", block))
