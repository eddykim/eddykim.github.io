---
repo:          eddykim.github.io
stage:         D — 검색·수익 기반
commits:       1dd4f24^..1dd4f24   # 코드 커밋 하나. 이 신청서와 C·B·A 보완 기록은 그다음 커밋(단계 B와 같은 방식)
intent:        .claude/plan/ops-improvement.md "단계 D — 검색·수익 기반 (2026-12-13 계획)"
date:          2026-12-13
written_by:    Opus 5.5
---

# 감사 신청서: eddykim.github.io 단계 D

한 줄 요약: 검색엔진과 AI 에이전트가 이 사이트를 읽을 때 쓰는 신호를 고쳤다. 도구·탭 페이지의
날짜가 매일 빌드 시각으로 바뀌던 것을 git 기록으로 고정했고, 계산기 페이지에 프로그램 표시
(`WebApplication`)를 달았다. 사이트 기본 공유 카드 그림과 `/llms.txt`를 더했다.

## A. 의도와 범위

- 의도 문서: `.claude/plan/ops-improvement.md` "단계 D — 검색·수익 기반". 할 일 표의 원문:
  1. "D1 날짜 신호: 도구·목록 페이지 front matter에 고정 `date`·`last_modified_at`. 사이트맵 템플릿은 `last_modified_at`이 없는 페이지의 `lastmod`를 내보내지 않는다"
  2. "D2 도구 페이지 구조화 데이터: `WebApplication`(이름·설명·URL·언어·무료·브라우저에서 돔·저자·관련 글) JSON-LD를 `_data/tools.yml`에서 만들어 넣는다. seo-tag의 `BlogPosting`은 `WebPage`로 낮춘다"
  3. "D3 공유 미리보기: 사이트 기본 카드 그림 1200×630 한 장(스크립트로 그림), `twitter:site` 빈 값 정리"
  4. "D4 `/llms.txt`(영문): 사이트 소개, 도구 목록, 시리즈별 글 목록, 이용 조건(RSL) 링크. Liquid로 `_data/tools.yml`과 글 목록에서 만들어 손으로 고칠 일이 없게"
  5. "D5 검증: 로컬 빌드 + htmlproofer, 바뀐 JSON-LD를 schema.org 검증기와 구글 리치 결과 테스트로(사람이 붙여 넣거나 Chrome), 사이트맵 lastmod가 두 번 빌드해도 같은지"
  6. "D6 기록: 신청서 `.audit/D-search.md`, C·B·A 신청서 보완 기록(동결 해제와 바뀐 파일), 이 절의 진행"
- 범위에서 뺀 것: 애드센스 신청과 Cloudflare 프록시·AI 크롤러 과금은 계획서가 처음부터 "사용자가 정할 것"으로
  D 밖에 두었다(사용자가 계획을 승인한 것은 2026-12-13 대화의 "응 진행해").
  D5의 schema.org 검증기·구글 리치 결과 테스트는 **아직 하지 않았다** — 배포본 URL을 넣어야 하는데 push 전이다(C·D 참고).
- 계획과 달라진 것:
  - **D1을 front matter 손 날짜가 아니라 git 기록으로 했다.** 계획은 파일마다 `date`·`last_modified_at`을 적는 것이었지만,
    손으로 적은 수정일은 파일을 고칠 때마다 함께 고쳐야 하고 잊으면 거짓 신호가 된다. 글에 이미 쓰던 방식
    (`_plugins/posts-lastmod-hook.rb`, git 마지막 커밋 날짜)을 도구·탭에 넓혀 `_plugins/pages-lastmod-hook.rb`를 새로 두었다.
    front matter에 값을 적으면 그 값이 이긴다.
  - 같은 까닭으로 사이트맵의 "lastmod를 내보내지 않는다"는 필요 없어졌다(모든 문서가 git 날짜를 갖는다).
    대신 글 목록으로 채워지는 탭(글·아카이브·카테고리·태그)은 **가장 최근 게시 글의 날짜**를 lastmod로 쓴다.
  - D2의 "`BlogPosting`을 `WebPage`로 낮춘다"를 도구뿐 아니라 **탭 전부**에 적용했다(`_config.yml` defaults).
    탭도 날짜가 생기면 seo-tag가 `BlogPosting`으로 내기 때문이다. `/about/`은 seo-tag 규칙대로 `WebSite`로 남는다.
- **감사 동안 바꾸지 않을 파일**: 이 단계는 이정표가 아니라 감사를 따로 기다리지 않는다. 다음 감사 묶음에 들어갈 때
  `_plugins/pages-lastmod-hook.rb`, `sitemap.xml`, `_includes/metadata-hook.html`, `_data/tools.yml`, `_config.yml`의
  defaults·`social_preview_image`·twitter 주석, `llms.txt`, `tools/social_card.py`, `assets/img/site/social-card.png`가 대상이다.
- **감사 약속 해제(사용자 결정 2026-12-13)**: C·B·A가 감사 대기인 동안 `_config.yml`·`_data` 등을 고치지 않기로 했으나,
  사용자가 "감사는 한동안 없을 것이다. 다음 작업을 먼저 해도 좋다"고 하고 질문 창에서 "약속 풀기"를 골랐다.
  이 단계가 C·B·A의 약속 파일 가운데 `_config.yml`, `_data/tools.yml`, `sitemap.xml`을 고쳤다. C·B·A 신청서 보완 기록에 적었다.

## B. 재현 안내

1. **환경**: 단계 C 신청서 B-1(`.audit/C-first-tool.md`)과 같다. 윈도우는 `.claude/plan/windows-setup.md`
   (Ruby 3.4, `vendor/bundle`, 빌드 결과는 Dropbox 밖 `C:/tmp/…`). 공유 카드를 다시 그릴 때만 Python 3 + matplotlib·numpy.
   git 기록이 전부 있어야 한다(얕은 clone이면 날짜가 달라진다 — CI는 `fetch-depth: 0`).
2. **빌드와 링크 검사**
   ```bash
   JEKYLL_ENV=production bundle exec jekyll b -d C:/tmp/eddykim_site
   bundle exec htmlproofer C:/tmp/eddykim_site --disable-external \
     --ignore-urls "/^http:\/\/127.0.0.1/,/^http:\/\/0.0.0.0/,/^http:\/\/localhost/"
   ```
   htmlproofer 경로는 슬래시로 쓰고, 끝의 파일 수를 본다(0이면 경로가 틀린 것).
3. **기준별 확인**

   | 기준 # | 명령 (Git Bash, 빌드 폴더 `S=/c/tmp/eddykim_site`) | 무엇을 보나 | 시간 | 사람 손 |
   |---|---|---|---|---|
   | 1 | `grep -A1 '<loc>https://edkim.dev/\(en/\)\?\(tools\|about\|posts\)/' $S/sitemap.xml` | 도구·탭의 lastmod가 빌드 시각이 아니라 git 날짜인지. 대조: `git log -1 --format=%ad --date=iso -- _tools/thin-film-calculator.md` | 1분 | 없음 |
   | 1 | 같은 커밋으로 두 번 빌드(`-d …_site`와 `-d …_site2`)한 뒤 `cmp $S/sitemap.xml $S2/sitemap.xml`, 도구 페이지·`llms.txt`도 | 두 빌드가 같은지 | 3분 | 없음 |
   | 2 | `grep -o '<script type="application/ld+json">[^<]*</script>' $S/tools/thin-film-calculator/index.html` (영문은 `$S/en/tools/…`) | 블록 둘: seo-tag의 `WebPage`와 새 `WebApplication`. 이름·설명이 `_data/tools.yml`의 그 언어 값인지, URL·저자 URL에 영문판은 `/en`이 붙는지, `subjectOf`가 related 세 글인지 | 1분 | 없음 |
   | 2 | 빌드 폴더의 모든 ld+json을 `json.loads`로 파싱(아래 스크립트) | 파싱 실패가 없는지 | 1분 | 없음 |
   | 2 | `grep -o '"@type":"[A-Za-z]*"' $S/{tools,posts,archives}/index.html $S/posts/optimization-gradient-descent/index.html \| head` | 탭은 `WebPage`, 글은 그대로 `BlogPosting`인지 | 1분 | 없음 |
   | 3 | `grep -oE '<meta (property\|name)="(og:image\|twitter:[a-z]+)"[^>]*>' $S/tools/thin-film-calculator/index.html` | `og:image`가 카드 그림, `twitter:card`가 `summary_large_image`, `twitter:site`가 없는지 | 1분 | 없음 |
   | 3 | `python tools/social_card.py` 뒤 `git diff --stat assets/img/site/` | 같은 그림이 다시 나오는지(글꼴이 다른 PC에서는 픽셀이 달라질 수 있다) | 1분 | 그림을 눈으로 |
   | 4 | `head -20 $S/llms.txt; grep -c '^- \[' $S/llms.txt; ls $S/en/llms.txt` | 머리·도구·분류별 글 목록·Optional 절, 영문판이 있는 글에 English edition 링크, `/en/llms.txt`는 없음 | 1분 | 없음 |
   | 5 | 위 2번 | htmlproofer 오류 없음 | 2분 | 없음 |
   | 5 | push 뒤 https://validator.schema.org/ 와 https://search.google.com/test/rich-results 에 `https://edkim.dev/tools/thin-film-calculator/` | 오류 여부 | 5분 | 브라우저 |

   ld+json 파싱 스크립트:
   ```bash
   python -I - <<'EOF'
   import json, re, glob
   n = bad = 0
   for f in glob.glob('C:/tmp/eddykim_site/**/index.html', recursive=True):
       html = open(f, encoding='utf-8').read()
       for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
           n += 1
           try: json.loads(m)
           except Exception as e: bad += 1; print(f, e)
   print('blocks', n, 'bad', bad)
   EOF
   ```
4. **알려진 함정**: 커밋하지 않은 새 도구·탭 파일은 git 기록이 없어 날짜가 빌드 시각으로 남는다(훅 설계상).
   빌드 결과를 저장소 안 `_site`에 쓰면 Dropbox가 잡아 지우기에 실패한다.
5. **감사관 혼자 할 수 없는 것**: 기준 5의 외부 검증기 둘(브라우저), 공유 카드가 실제 메신저·SNS 미리보기에 뜨는지.

## C. 성취 주장

| 기준 # | 판정 | 수치·결과 | 증거 | 잰 날짜·환경 |
|---|---|---|---|---|
| 1 | 충족(방법은 A의 "달라진 것") | 도구·탭의 lastmod가 git 날짜(예: 계산기 `2026-12-09T15:01:24+09:00`, `/privacy/` `2026-12-09T15:02:40`), 목록 탭은 최신 글 날짜(`2026-12-13T20:00:00`). 두 번 빌드한 `sitemap.xml`·`llms.txt`·계산기 ko/en·`/tools/`의 해시가 같다 | 빌드 `C:/tmp/eddykim_site`와 `_site2` | 2026-12-13, 윈도우, production |
| 2 | 충족 | 계산기 ko/en에 `WebApplication` 한 블록씩. ld+json **550블록 파싱 실패 0**. 탭·도구의 seo-tag 블록은 `WebPage`, 글은 `BlogPosting` 그대로. `/about/`의 datePublished는 git 첫 커밋 `2026-08-07` | 같은 빌드 | 같음 |
| 3 | 충족 | `assets/img/site/social-card.png` 1200×630, 71,869바이트. 그림이 없던 글·도구에 `og:image`로 붙고 `twitter:card`가 `summary_large_image`, `twitter:site` 0건 | 같은 빌드, 그림 파일 | 같음 |
| 4 | 충족 | `/llms.txt` 124줄. 도구 1, 게시된 한국어 글 53편(분류 18묶음), Optional 5줄. `/en/llms.txt` 없음 | 같은 빌드 | 같음 |
| 5 | **부분** | 로컬 빌드 55~69초, htmlproofer **550파일·오류 0**. 외부 검증기 둘은 push 전이라 못 했다 | 같은 빌드 | 같음 |
| 6 | 충족 | 이 파일, C·B·A 보완 기록, 계획서 D절 진행 | `.audit/`, `.claude/plan/ops-improvement.md` | 같음 |

## D. 제작 과정과 자신 없는 곳

- **`:documents` 훅이 front matter를 이기지 않는지**: Jekyll은 `post_init` 뒤에 front matter를 깊게 합쳐 덮는다고 보고 짰다.
  front matter에 `date`를 적은 도구·탭이 지금은 없어 실제로 이긴다는 것을 빌드로 확인하지는 않았다.
- **`WebApplication`으로 구글 리치 결과는 나오지 않을 것이다.** 구글의 소프트웨어 앱 리치 결과는 평점(`aggregateRating`)이나
  리뷰를 요구하는데, 지어낼 수 없어 넣지 않았다. 목적은 리치 결과가 아니라 "이 페이지는 프로그램"이라는 의미 표시다.
  `applicationCategory`는 구글 목록 값 `EducationalApplication`으로 두었다(도구별로 `schema_category`로 바꿀 수 있다).
- **카드의 곡선**: SiO2(Malitson Sellmeier)/Si(n = 3.9 + 0.02i 상수) 수직 입사 반사율 계산이다. Si를 상수로 둔 근사라
  카드에 수치를 적지 않았다. 글꼴은 맑은 고딕(윈도우), 맥에서는 AppleSDGothicNeo를 쓴다 — 맥에서 다시 그리면 픽셀이 달라진다.
- **`llms.txt`의 글 제목과 분류명은 한국어다.** 한국어 빌드의 `site.posts`에는 한국어 글만 있어 영문 제목을 꺼낼 수 없다.
  영문판 URL은 짝이 있는 글에만 붙였다. 머리말·이용 조건은 영문이다.
- **사이트맵의 목록 탭 lastmod는 최신 글 날짜**라, 글이 매일 게시되는 동안은 매일 바뀐다. 그것은 실제 내용 변화다.
- 뒤로 넘긴 것: 외부 검증기 둘(push 뒤), Search Console의 사이트맵 다시 읽기, 2027-01-13 기준선 재측정.

## E. 바뀐 것 지도

| 파일 | 역할 | 새로 / 고침 |
|---|---|---|
| `_plugins/pages-lastmod-hook.rb` | 도구·탭 문서에 git 첫 커밋 날짜(`date`)와 마지막 커밋 날짜(`last_modified_at`) | 새로 |
| `sitemap.xml` | 목록 탭은 최신 게시 글 날짜를 lastmod로 | 고침 |
| `_config.yml` | 탭·도구 defaults에 `seo.type: WebPage`, `social_preview_image`, 빈 `twitter:` 블록을 주석으로 | 고침 |
| `_includes/metadata-hook.html` | 도구 페이지 `WebApplication` JSON-LD | 고침 |
| `_data/tools.yml` | 머리 주석(구조화 데이터의 출처라는 설명)만 | 고침 |
| `llms.txt` | `/llms.txt` 템플릿 | 새로 |
| `tools/social_card.py` | 공유 카드 그리는 스크립트(사이트 빌드에서 제외되는 `tools/`) | 새로 |
| `assets/img/site/social-card.png` | 공유 카드 그림 | 새로 |
| `.claude/plan/ops-improvement.md` | 단계 D 계획과 진행 | 고침 |
| `.audit/C-first-tool.md`, `B-landing.md`, `A-domain.md` | 보완 기록에 약속 해제와 바뀐 파일 | 고침 |

손대지 않은 것: 기존 포스트, `_layouts/`, `_tabs/`, `assets/css`, `assets/js/tools`, `_tools/`, 테마 gem.

## 보완 기록

| 날짜 | 감사실의 요청 | 고친 곳 | 커밋 |
|---|---|---|---|
