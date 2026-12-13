---
repo:          eddykim.github.io
stage:         B — 첫 화면 (도구·글·소개)
commits:       3c67144^..3c67144   # 단계 C·B가 한 커밋. 신청서 고침은 단계 A 신청서 커밋에 함께 있다. 2026-12-10 고침 커밋은 맨 아래 보완 기록
intent:        .claude/plan/ops-improvement.md "단계 B — 첫 화면 (도구 · 글 · 소개)"
date:          2026-11-08
written_by:    Opus 5
---

# 감사 신청서: eddykim.github.io 단계 B

한 줄 요약: 첫 화면이 글 목록에서 "도구 → 최신 글 → 소개"로 바뀌었고, 글 전체 목록은
시리즈를 읽는 순서로 세운 `/posts/`가 맡는다. 기존 글 URL은 하나도 바뀌지 않았다.

## A. 의도와 범위

- 의도 문서: `.claude/plan/ops-improvement.md` "단계 B — 첫 화면 (도구 · 글 · 소개)". 끝난 기준 원문:
  1. "B0 제약: 테마가 gem이라 `_layouts`가 로컬에 없다. gem 레이아웃을 복사해 덮어쓰면 테마를 올릴 때마다 손봐야 한다 → 복사하지 않고 새 레이아웃 하나만 더한다."
  2. "B1 `_data/tools.yml`을 도구 목록의 단일 출처로 둔다 (이름, 한 줄 설명, 링크, 상태, 관련 글)."
  3. "B2 `_tools/` 컬렉션 신설, `/tools/:name/`. 글과 같은 ko/en 규약(`lang`, `lang-exclusive`, `permalink`, `page_id`)."
  4. "B3 `/`를 landing으로: 도구 카드 → 최신 글 6편 → 한 단락 소개 + RSS·GitHub. 새 `_layouts/landing.html`과 `index.html`의 front matter만 건드린다."
  5. "B4 글 전체 목록은 `/posts/`(시리즈별로 묶은 Liquid 페이지)를 새로 만들어 사이드바 탭에 넣는다. 기존 `/archives/`·`/categories/`·`/tags/`는 그대로 둔다."
  6. "B5 URL 영향: 글 URL은 하나도 바뀌지 않는다. 없어지는 것은 `/page2/` 같은 목록 2페이지뿐이다(색인 가치 낮음). 사이트맵 템플릿에 `/tools/`를 넣는다."
  7. "B6 번역: landing과 `/tools/` 문구는 `_data/landing.yml`에 ko/en 키로 두고 한 템플릿에서 꺼내 쓴다."
  8. "B7 검증: 로컬 빌드 + htmlproofer, `/en/`에서도 같은 화면이 나오는지, 수식·그림이 깨지지 않는지."
- 범위에서 뺀 것: 없다.
- 계획과 달라진 것:
  - **사이드바 탭 순서를 다시 매겼다.** 계획에는 없던 일이다. 도구 1, 글 2로 넣으면서 기존
    카테고리·태그·아카이브·정보·개인정보의 `order`를 3~7로 밀었다. 이 다섯은 `_tabs/`의 기존
    파일이라 내용은 건드리지 않고 `order:` 한 줄씩만 고쳤다.
  - **`paginate: 10`을 껐다.** 계획은 "`/page2/`가 없어진다"고만 적었는데, 실제로는 설정을 그대로
    두면 jekyll-paginate가 `/page2/`~`/page4/`에 **landing을 그대로 복제**했다. 중복 콘텐츠가
    되므로 설정을 주석 처리했다. 그 결과 그 세 URL은 이제 404다.
  - `/posts/`의 묶음 기준을 **카테고리 소분류**로 삼았다. 포스트에 "시리즈" 항목이 따로 없어
    이미 손으로 분류해 둔 소분류를 쓰고, 그 안에서 날짜 오름차순으로 세웠다.
- 감사 동안 바꾸지 않을 파일: `_layouts/home.html`(11-08에는 landing.html), `index.html`, `assets/css/landing.css`,
  `_data/landing.yml`, `_data/locales/ko-KR.yml`, `_data/locales/en.yml`(2026-12-10 더함),
  `_tabs/tools.md`, `_tabs/tools-en.md`, `_tabs/posts.md`, `_tabs/posts-en.md`,
  `_tabs/`의 order만 고친 다섯 쌍, `_config.yml`의 `paginate` 주석.

## B. 재현 안내

1. **환경**: 단계 C 신청서 B-1과 같다(`.audit/C-first-tool.md`). 추가로 필요한 것은 없다.
   윈도우에서 확인할 때 바꿀 것도 그 B-1에 적었다. 아래에서 `_site`는 윈도우에서는
   `C:/tmp/…`에 쓴 빌드 폴더로, `ls`·`grep`은 Git Bash로 읽는다.
   **첫 화면 레이아웃 파일은 `_layouts/home.html`이다**(11-08에는 `landing.html`이었다. 맨 아래
   보완 기록). 본문을 감싼 클래스 이름 `landing`과 `_data/landing.yml`·`assets/css/landing.css`는
   그대로다.

2. **빌드와 링크 검사** (CI와 같은 조건)
   ```bash
   export PATH="$HOME/.rbenv/shims:$PATH"
   rm -rf _site
   JEKYLL_ENV=production bundle exec jekyll b -d _site
   bundle exec htmlproofer _site --disable-external \
     --ignore-urls "/^http:\/\/127.0.0.1/,/^http:\/\/0.0.0.0/,/^http:\/\/localhost/"
   ```

3. **첫 화면이 바뀌었는지**
   - `_site/index.html`과 `_site/en/index.html`에 `class="px-1 landing"`이 있는지
   - 두 파일에서 `tool-card-title`이 세 번 나오고, 그 가운데 링크가 걸린 것은 하나인지
     (나머지 둘은 `_data/tools.yml`에서 `status: planned`다)
   - `landing-post-title` 링크가 6개인지, 한국어판은 `/posts/…`, 영문판은 `/en/posts/…`인지
   - `landing-about` 구역과 RSS·GitHub 링크가 있는지
   - `<title>`이 `| `로 시작하지 않는지, `id="topbar-title"` 안의 글자가 사이트 이름인지,
     사이드바의 `<li class="nav-item active">`가 `/`를 가리키는지. 테마는 `page.layout`이
     `home`일 때만 이 셋을 첫 화면답게 채운다(gem의 `head.html`·`topbar.html`·`sidebar.html`)
   - (2026-12-10 더함) 탭 페이지마다 `<title>`이 `| `로 시작하지 않는지. 볼 파일은
     `_site/{tools,posts,about,privacy,categories}/index.html`과 `_site/en/` 아래 같은 다섯.
     테마의 `head.html`은 탭의 `<title>`을 `site.data.locales[lang].tabs[page.title | downcase]`로만
     찾고 `page.title`로 물러서지 않는다. 손으로 `title:`을 적은 탭은 그 키가 말꼴에 있어야 한다.
     말꼴을 더한 뒤에도 테마의 나머지 말꼴이 살아 있는지 — 검색 칸의 `placeholder`가
     한국어판 `검색...`, 영문판 `Search...`인지, 사이드바 메뉴 글자가 배포본과 같은지 — 함께 본다

4. **글 목록 페이지**
   - `_site/posts/index.html`, `_site/en/posts/index.html`이 있는지
   - 대분류 제목은 테마의 `refactor-content`가 `<h2 id="cat-N"><span class="me-2">이름</span>` 꼴로
     감싼다. 그 꼴로 찾아야 보인다
   - 한 묶음 안의 글이 **날짜 오름차순**인지(`series-date`를 읽어 확인)
   - 예약 발행 때문에 아직 게시되지 않은 글은 `site.posts`에 없어 여기 나오지 않는다. 지금
     `_posts/`에 있는 한국어 글 수와, 그 가운데 날짜가 지난 글 수를 세어 비교하면 맞는지 알 수 있다:
     ```bash
     ls _posts | grep -v -- '-en.md' | wc -l
     ls _posts | grep -v -- '-en.md' | awk -F- '{print $1"-"$2"-"$3}' | awk '$0<="'"$(date +%F)"'"' | wc -l
     ```

5. **도구 목록 탭**
   - `_site/tools/index.html`, `_site/en/tools/index.html`이 있는지
   - "관련 글" 줄이 **글이 하나라도 있을 때만** 나오는지. 준비 중인 도구 하나는 관련 글이 모두
     미래 날짜라 그 줄이 아예 없어야 한다
   - 관련 글이 날짜 오름차순인지

6. **기존 URL이 살아 있는지** (가장 중요한 확인)
   ```bash
   for s in $(ls _posts | grep -v -- '-en.md' | sed -E 's/^[0-9-]{11}//; s/\.md$//'); do
     [ -f "_site/posts/$s/index.html" ] || echo "빠짐 $s"
   done
   ```
   아무것도 찍히지 않아야 한다(미래 날짜 글은 애초에 빌드되지 않으므로 함께 찍힌다 — 날짜로 걸러 읽는다).

7. **없어진 URL 확인**
   `ls -d _site/page*`가 아무것도 찾지 못해야 한다. 그리고 그 전 상태를 보려면
   `git stash` 뒤 다시 빌드해 `_site/page2/index.html`이 무엇을 담고 있었는지 비교할 수 있다.

8. **사이트맵**
   `_site/sitemap.xml`에서 `<loc>` 개수를 세고, `/tools/`·`/en/tools/`·`/posts/`·`/en/posts/`가
   들어갔는지 본다.

9. **브라우저에서** (이번 단계에서 하지 못한 확인)
   `bash tools/run.sh` 뒤 `http://127.0.0.1:4000/`과 `/en/`을 연다. 볼 것: 도구 카드가 줄줄이
   늘어서는지, 폰 너비에서 한 줄로 바뀌는지, 어두운 모드에서 카드 테두리와 글자가 보이는지,
   사이드바 탭 순서가 홈·도구·글·카테고리·태그·아카이브·정보·개인정보인지.

## C. 성취 주장

- **기준 1 충족, 다만 12-09에 모양이 바뀌었다.** gem의 레이아웃을 복사하지 않았다. 레이아웃
  한 파일만 더했고 그 파일은 `layout: default`로 테마 기본 레이아웃 위에 얹힌다. 11-08에는 그
  파일이 `_layouts/landing.html`이었고, 12-09에 `_layouts/home.html`로 이름을 바꿨다. **이름이
  같아서 gem의 `home` 레이아웃(글 목록)을 대신한다** — 내용은 gem 것을 베낀 것이 아니라 새로
  쓴 것이다. 바꾼 까닭은 맨 아래 보완 기록에 있다. `_includes/`·`_sass/`·
  `assets/css/jekyll-theme-chirpy.scss`를 건드리지 않았다.
- **기준 2 충족.** `_data/tools.yml`에 공개 1개와 준비 중 2개를 담았고, landing과 `/tools/`가
  같은 파일을 읽는다. 항목마다 이름·설명·링크·상태·관련 글이 들어 있다.
- **기준 3 충족.** `collections.tools`를 켜고 `_tools/thin-film-calculator.md`·`-en.md`를 두었다.
  두 파일이 `page_id`로 짝지어져 `/tools/thin-film-calculator/`와
  `/en/tools/thin-film-calculator/`로 나가고 서로를 `hreflang`으로 가리킨다.
- **기준 4 충족.** `/`와 `/en/` 모두 landing으로 바뀌었다. 도구 카드 3개, 최신 글 6편,
  소개 한 단락과 RSS·GitHub·LinkedIn 링크가 나온다. `index.html`에서 고친 것은 front matter뿐이다.
- **기준 5 충족.** `/posts/`가 대분류 5개(계산과 알고리즘·광학·잡담·전자현미경·표면분석),
  소분류 16묶음, 글 35편을 담았다. 영문판도 같은 5·16·35다. `/archives/`·`/categories/`·`/tags/`는
  그대로 돈다.
- **기준 6 충족, 그리고 계획이 놓친 것을 하나 잡았다.** 한국어 글 35편의 URL을 하나씩 확인해
  전부 그대로 있었다. 영문판도 같다. 계획은 `/page2/`가 "없어진다"고 적었지만 실제로는 landing이
  복제되고 있었고, `paginate`를 끄자 `/page2/`~`/page4/`가 사라졌다. 사이트맵에 `/tools/`를 넣었다.
- **기준 7 충족.** landing·`/tools/`·`/posts/` 세 화면의 문구가 모두 `_data/landing.yml`의
  ko/en 키에서 나온다. 템플릿은 언어마다 하나씩이 아니라 공통이다.
- **기준 8 충족.** production 빌드가 15초에 끝났고, htmlproofer는 **384쪽·내부 링크 1,300개에서
  오류 없이** 끝났다. 사이트맵의 `<loc>`은 88개다.
- **2026-12-09 윈도우에서 다시 돌린 값.** 빌드 36초, htmlproofer **524쪽·내부 링크 1,914개에서
  오류 없음**, 사이트맵 `<loc>` 118개(그사이 게시된 글이 늘었다). `/page2/`는 생기지 않았다.
  첫 화면의 `<title>`은 사이트 이름 그대로이고, `topbar-title`도 사이트 이름이며, 사이드바의
  `active` 항목은 `/` 하나다.
- **2026-12-09 브라우저에서 본 것.** 첫 화면이 어두운 모드와 밝은 모드에서 모두 읽힌다. 너비
  702px에서 도구 카드가 두 칸, 371px에서 한 칸으로 놓이고 두 너비 모두 가로 넘침이 없다
  (문서 너비 687px, 356px).

## D. 제작 과정과 자신 없는 곳

- **`/page2/` 복제는 빌드 결과를 뒤져서 찾았다.** 계획을 믿고 넘어갔으면 중복 콘텐츠 세 쪽을
  그대로 올렸을 것이다. 남은 교훈: 레이아웃을 바꾼 뒤에는 `_site`에 무엇이 더 생겼는지
  목록으로 확인해야 한다.
- **`/posts/` 묶음의 순서.** 대분류·소분류를 이름으로 정렬했다. 한국어 가나다순이라 "계산과
  알고리즘"이 먼저 오고 "표면분석"이 끝에 온다. 읽는 사람에게 좋은 순서인지는 모르겠다.
  손으로 정한 순서를 `_data/landing.yml`에 두는 쪽이 나을 수 있다.
- **소분류를 시리즈로 삼은 것이 늘 맞지는 않는다.** "기하광학" 묶음에는 기하광학 배경이론
  시리즈와 레이트레이싱 시리즈가 섞여 날짜순으로 한 줄에 놓인다. 읽는 순서로는 통하지만
  "시리즈 하나"는 아니다.
- **(2026-12-09 일부 해소, 12-10 더 해소 — 아래 보완 기록.)** 첫 화면은 브라우저에서 보았고, 거기서
  결함 하나를 찾아 고쳤다. 12-10에 넓은 화면(1440px)의 첫 화면과 `/tools/` 탭을 보았고, 거기서
  탭 제목 결함을 찾아 고쳤다. **아직 보지 못한 것**: `/posts/` 탭을 넓은 화면에서 눈으로 본 것
  (제목과 머리 글자만 HTML로 보았다). 아래는 11-08에 쓴 원문이다.
- **자신 없는 곳 — 브라우저에서 보지 못했다.** 단계 C와 같은 이유(Chrome 확장 미연결)다.
  카드 격자가 실제로 어떻게 접히는지, 어두운 모드 대비, 사이드바에 탭이 여덟 개로 늘어난
  모양을 눈으로 확인하지 못했다. B-9가 그 절차다.
- **색인에 끼칠 영향은 재지 못했다.** `/page2/`~`/page4/`가 색인되어 있었는지 모른다
  (Search Console을 열지 못했다). 색인되어 있었다면 404 세 개가 한동안 보고될 것이다.
- `_tabs/`의 기존 다섯 쌍은 `order:` 한 줄씩만 고쳤다. 다른 세션의 미커밋 작업과 겹치지
  않는지 `git status`로 확인했고, 그 세션이 건드린 것은 `.claude/skills/fact-check-post/` 둘뿐이었다.

## E. 바뀐 것 지도

| 파일 | 무엇 |
|---|---|
| `_layouts/home.html` (새 파일. 11-08에는 `landing.html`) | 첫 화면 레이아웃. `layout: default` 위에 얹는다. gem의 `home`을 대신한다 |
| `index.html` | front matter의 주석만. `layout: home`은 그대로이고 가리키는 파일이 gem 것에서 이 저장소 것으로 바뀌었다 |
| `assets/css/landing.css` (새 파일) | landing·도구 목록·글 목록 스타일 |
| `_data/landing.yml` (새 파일) | 세 화면의 문구. ko/en 키 |
| `_tabs/tools.md`, `_tabs/tools-en.md` (새 파일) | 도구 목록 탭 `/tools/`. 본문은 두 언어가 같고 `L`만 다르다 |
| `_tabs/posts.md`, `_tabs/posts-en.md` (새 파일) | 글 목록 탭 `/posts/`. 소분류 묶음, 날짜 오름차순 |
| `_tabs/categories.md`, `tags.md`, `archives.md`, `about.md`, `about-en.md`, `privacy.md`, `privacy-en.md` | `order:` 한 줄씩만 3~7로 |
| `_config.yml` | `paginate: 10`을 주석 처리하고 이유를 적었다. 사용자 승인 2026-11-08 |
| `_data/locales/ko-KR.yml`, `_data/locales/en.yml` (새 파일, 2026-12-10) | 테마 말꼴에 탭 이름만 더한다. 손으로 `title:`을 적은 탭의 브라우저 탭 제목이 비던 것을 고친다 |

단계 C에서 함께 바뀐 `_config.yml`의 `collections.tools`와 `sitemap.xml`은 `.audit/C-first-tool.md`에 적었다.

손대지 않은 것: 기존 포스트 본문, `_includes/`, `_sass/`, 테마 gem,
`assets/css/jekyll-theme-chirpy.scss`, 다른 세션이 작업 중인 `.claude/skills/fact-check-post/`.

## 보완 기록

- **2026-12-09** (커밋 전, 윈도우 데스크톱에서). 신청서를 쓴 11-08에는 커밋하지 않았고, 그사이
  다른 세션의 커밋 셋(`e2ed713`, `22734bb`, `91f0a45`)이 먼저 들어갔다. 이 단계의 코드는 커밋
  `3c67144` 하나에 다 들어 있어(단계 C와 함께) `commits:`를 `3c67144^..3c67144`로 적는다.
  그 뒤 이 신청서의 `commits:` 줄과 이 보완 기록은 단계 A 신청서를 넣는 커밋에서 고쳤다.
  - **레이아웃 이름을 `landing` → `home`으로 바꿨다.** 브라우저에서 처음 열어 보니 셋이
    어긋나 있었다 — 탭 제목이 `| Ed Kim…`으로 시작했고, 맨 위 제목 자리에 `Landing`이라는
    글자가 나왔고, 사이드바의 '홈'이 강조되지 않았다. 테마가 `page.layout == 'home'`일 때만
    그 셋을 첫 화면답게 채우기 때문이다. `_includes/`를 덮어쓰지 않고 고치는 길은 레이아웃
    이름을 `home`으로 두는 것뿐이었다. 11-08의 DOM 대역 점검과 htmlproofer는 이 셋을 보지
    않아 잡지 못했다.
  - 이 바꿈으로 `page.layout`이 `home`이 되어 테마가 `home.min.js`와 lazy-load 스타일을 함께
    싣는다(전에는 `commons.min.js`). 첫 화면에 그림이 없어 동작 차이는 보이지 않았다.
  - `_config.yml`의 `paginate` 주석을 새 이름에 맞게 고쳤다. B-1·B-3·C·D·E를 위에 적은 대로 고쳤다.
  - 이 커밋 뒤 단계 A(도메인 이전)가 같은 날 이어진다. `_config.yml`의 `url`과 `_tabs/privacy*.md`의
    도메인 글자는 단계 A의 커밋에 있다.
- **2026-12-10** (감사 대기 중, 감사가 시작되기 전. 사용자 지시 "지금 고쳐줘"). 남아 있던 브라우저
  확인(넓은 화면, 두 탭)을 배포본 edkim.dev에서 하다가 **탭 페이지의 브라우저 탭 제목이 비어 있는
  것**을 찾았다. `/tools/`·`/posts/`·`/about/`·`/privacy/`와 영문판 `/en/tools/`·`/en/posts/`·
  `/en/privacy/`의 `<title>`이 `| Ed Kim — …`으로 시작했다(본문 제목과 `og:title`은 맞았다).
  - **까닭**: 테마의 `head.html`이 탭의 `<title>`을 말꼴의 `tabs[page.title | downcase]`로만 찾는다.
    말꼴의 키는 파일 이름(`home`, `categories`, `about` …)이라, `title:`을 손으로 적은 탭은 빈 값을
    받는다. 본문 제목(`page.html`)과 상단 막대(`topbar.html`)는 `| default: page.title`로 물러서서
    드러나지 않았다. `/tools/`·`/posts/`는 이 단계가 만든 탭이라 이 단계의 결함이다. `/about/`·
    `/privacy/`는 그 전부터 그랬다(`title: 정보`는 `0d2df50`부터) — 같은 고침으로 함께 닫혔다.
    11-08의 점검과 12-09의 브라우저 확인은 첫 화면의 `<title>`만 보았다.
  - **고친 것**: `_data/locales/ko-KR.yml`·`en.yml`을 새로 두어 탭 이름 키만 더했다. Jekyll은 테마
    `_data` 위에 저장소 `_data`를 깊게 합치므로(`jekyll-4.4.1/lib/jekyll/reader.rb`의 `read_data`)
    테마의 나머지 말꼴은 그대로다. `_includes/`는 덮어쓰지 않았다. 탭 파일은 고치지 않았다.
  - **고침 커밋**은 이 보완 기록이 들어간 커밋 자신이다. 해시는
    `git log -1 --format=%h -- _data/locales/ko-KR.yml`로 얻는다.
  - "감사 동안 바꾸지 않을 파일"에 새 두 파일을 더했다. B-3에 탭 제목 점검을, D·E를 위와 같이 고쳤다.

- **2026-12-13** (감사 대기 중, 감사 시작 전. 감사실 요청이 아니라 사용자 결정). 사용자가 "감사는 한동안
  없을 것이다. 다음 작업을 먼저 해도 좋다"고 하고 질문 창에서 **감사 약속 파일의 동결을 풀었다**. 다음 단계 D
  (검색·수익 기반, 신청서 `.audit/D-search.md`)가 약속 파일 가운데 `_config.yml`(탭·도구 defaults의 `seo.type`,
  `social_preview_image`, 빈 `twitter:` 블록 주석), `sitemap.xml`(목록 탭의 lastmod), `_data/tools.yml`(머리 주석만)을
  고쳤고, 새 파일 `_plugins/pages-lastmod-hook.rb`가 도구·탭의 날짜를 git 기록으로 바꾼다.
  - **이 단계의 감사 범위 커밋은 그대로다.** 바뀐 것은 범위 뒤의 커밋에 있다(`.audit/D-search.md`의 `commits:`).
  - **배포본은 신청서 때와 다르다.** 도구·탭 페이지의 `<head>`(JSON-LD 종류와 날짜, `og:image`, `twitter:*`)와
    사이트맵의 lastmod가 바뀌었다. 화면에 보이는 본문·레이아웃·계산기 동작은 바뀌지 않았다.
    감사 범위 그대로의 결과를 보려면 범위 끝 커밋을 따로 받아 빌드한다(`git worktree add <폴더> a8cb7e7`).
