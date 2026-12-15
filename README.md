# 다사론 홈페이지 리뉴얼 시안 — 정적 사이트

Wix로 운영 중인 `https://www.dasaron.com/` 의 공개 내용을 그대로 옮겨, 프레임워크 없이
단일 HTML + 이미지 몇 장으로 다시 만든 리뉴얼 시안입니다.

## 파일 구성

```
dasaron-site/
├─ index.html          # 전체 페이지(스타일·스크립트 인라인, 외부 요청 0건)
└─ assets/
   ├─ hero.webp        # 히어로 배경(석양 태양광 어레이) 1600×760
   ├─ epc-wide.webp    # EPC사업부 상단 이미지 1400×533
   ├─ tech-wide.webp   # 인재채용 패널 이미지 1400×533
   ├─ logo-dark.webp   # 밝은 배경용 로고(검정 워드마크 + 주황 링)
   ├─ logo-light.webp  # 어두운 배경용 로고(흰 워드마크 + 주황 링)
   └─ logo-*.png       # 같은 로고의 PNG 원본(외부 공유·OG 이미지용)
```

- 폰트·아이콘·지도 스크립트 등 외부 리소스를 부르지 않습니다. 내려받으면 그대로 뜹니다.
- 이미지 총 용량 약 260KB, HTML 약 84KB.

## 배포

> **현재 배포 상태 (2026-12-15)**
> 이 시안은 GitHub Pages로 실제 게시되어 있습니다.
> - 주소: https://coldkwang.github.io/dasaron-homepage/
> - 저장소: https://github.com/coldkwang/dasaron-homepage (Public)
> - 게시 소스: `gh-pages` 브랜치 / `root` (Pages API 권한이 없어 `main`이 아니라 `gh-pages`로 게시됨)
> - 내용을 고친 뒤에는 두 브랜치 모두 밀어야 사이트에 반영됩니다.
>   `git push origin main && git push origin main:gh-pages`

### GitHub Pages
```bash
cd dasaron-site
git init && git add . && git commit -m "dasaron renewal draft"
git branch -M main
git remote add origin https://github.com/<계정>/<저장소>.git
git push -u origin main
```
저장소 Settings → Pages → Source: `Deploy from a branch` → Branch: `main` / `/ (root)` → Save.
1~2분 뒤 `https://<계정>.github.io/<저장소>/` 에서 열립니다.
(사용자·조직 사이트로 쓰려면 저장소 이름을 `<계정>.github.io` 로 만들고 파일을 루트에 두면 됩니다.)

### Cloudflare Pages
1. Cloudflare 대시보드 → Workers & Pages → Create → Pages → `Upload assets`
2. `dasaron-site` 폴더를 통째로 끌어다 놓고 Deploy.
3. 빌드 설정은 비워 둡니다(빌드 과정 없음).

### 도메인 연결
`dasaron.com` 을 그대로 옮길 경우, 기존 Wix DNS 레코드를 지우고 호스팅이 안내하는
A/CNAME 레코드로 바꿔야 합니다. 기존 사이트를 유지한 채로 먼저 확인하려면
`new.dasaron.com` 같은 서브도메인으로 붙여 보는 편이 안전합니다.

## 내용을 고칠 때

- 모든 문구는 `index.html` 안에 그대로 들어 있습니다. `<!-- SECTION -->` 주석을 따라가면 됩니다.
- 시공실적은 `.rows` 안의 `<button class="row" data-name data-date data-place data-kw>` 를
  복사해 한 줄 추가하면 목록과 상세 팝업이 함께 늘어납니다. 2019~2023 집계는 `.yearcard`.
- 연혁은 `.hist` 안의 `<li class="hist-item">` 목록입니다.
- 색은 `:root` 의 CSS 변수(`--amber`, `--orange`, `--navy` …)만 바꾸면 전체에 반영됩니다.
- 연락처·주소는 푸터, 고객지원, 오시는 길 세 곳에 나옵니다. 함께 바꿔 주세요.

## 원본과 다른 점(의도된 변경)

- Wix 페이지 11개를 한 페이지 안 섹션·탭으로 합쳤습니다. 메뉴 구조(기업정보/사업영역/인재채용/고객지원)와
  하위 항목은 원본과 같습니다.
- 원본 `지원하기` 링크는 `dasaron.com` 홈으로 연결돼 동작하지 않았습니다. 시안에서는
  `dasaron@dasaron.com` 으로 지원 메일을 보내는 링크로 바꿨습니다.
- 원본 `공지사항`·`회사소식` 게시판은 글이 0건이라 시안에 넣지 않았습니다. 게시글이 생기면
  섹션을 추가하는 편이 좋습니다.
- 원본 문의 양식은 Wix 폼으로 전송됩니다. 정적 사이트에는 서버가 없어, 입력 내용을 메일 본문
  형태로 정리해 주고 `mailto:` 로 보내는 방식으로 바꿨습니다. 실제 접수 자동화가 필요하면
  Formspree·Google Forms·자체 API 중 하나를 붙이면 됩니다.
- 실적·인증·파트너사·연혁은 원본에 있는 것만 썼습니다. 새 수치를 넣지 않았습니다.
