---
repo:          eddykim.github.io
stage:         G — 라이트·다크 단추와 PWA 캐시 끄기
commits:       c800f12^..c800f12   # 코드 커밋 하나. 이 신청서는 그다음 커밋(단계 B·D·E·F와 같은 방식)
intent:        .claude/plan/ops-improvement.md "단계 G — 라이트·다크 단추와 PWA 캐시 끄기 (2026-12-14)"
date:          2026-12-14
written_by:    Opus 5.5
---

# 감사 신청서: eddykim.github.io 단계 G

한 줄 요약: 위 막대의 검색 옆에 라이트·다크 전환 단추를 넣고, Chirpy의 PWA 오프라인 캐시를 껐다. 캐시를 끄면 재방문자의 옛 캐시도 비워진다.

감사 시점: 마지막 감사(아직 없음, C·B·A 감사 대기) 뒤 D·E·F 다음 단계다. 사용자가 2026-12-14 감사를 계속 미루기로 정해,
이 신청서는 쌓아 두기만 한다.

## A. 의도와 범위

- 의도 문서: `.claude/plan/ops-improvement.md` "단계 G". 할 일 원문 요지:
  1. "G1 PWA `_config.yml`의 `pwa.cache.enabled`를 `false`로. `pwa.enabled`(설치 가능)는 둔다."
  2. "G2 단추 테마의 `_includes/topbar.html`을 저장소로 복사해 `#search-trigger`와 `<search>` 사이에 `#mode-switch`를 넣는다." 누르면 반대 모드로 바꾸고 기억, 사이드바 메뉴 선택 표시도 맞춤, 아이콘은 CSS가 `data-bs-theme`으로 고름, 좁은 화면에서 검색을 펼치면 숨김.
  3. "G3 확인 `_code/site/mode-and-pwa/check_mode_pwa.mjs`(헤드리스 Edge, CDP)" — 옛 캐시 서비스 워커가 깔린 재방문자를 흉내 내 캐시가 비는지, 단추의 동작·배치. 빌드 + htmlproofer.
  4. "G4 기록" — 이 신청서, NEXT 줄, repos.yaml, kickoff README.
- 사용자 결정(2026-12-14 채팅과 질문 창): PWA 캐시 끄기, 모드 선택 단추, 기본 모드는 운영체제 따르기(그대로), 단추 자리는 위 막대 검색 옆.
  `_config.yml`과 `_includes/`는 저장소 규칙상 사용자가 요청할 때만 고치는 파일이고, 이번 요청이 그것이다.
- 범위에서 뺀 것: 없다.
- 계획과 달라진 것 (계획서 "G 진행"에 같은 내용):
  - 아이콘을 채운 꼴(`fa-solid fa-sun`·`fa-moon`)로 했다. 사이드바의 `fa-regular fa-sun`은 작게 보면 톱니바퀴로 읽혔다.
  - 브라우저 확인을 연결된 Chrome이 아니라 이 PC의 헤드리스 Edge로 했다. 연결된 Chrome은 맥에 있어 이 PC의 127.0.0.1을 열 수 없었다.

## B. 재현 안내

1. **환경**: 단계 D 신청서 B-1과 같다(Ruby·Bundler, 윈도우는 `.claude/plan/windows-setup.md`). 확인 스크립트는 Node.js 22 이상
   (전역 `WebSocket`·`fetch`, 윈도우 26.13.1에서 돌렸다), Python 3(정적 서버), Edge나 Chrome 하나. 브라우저 경로는 윈도우·맥의 기본 자리를
   찾고, 다르면 `BROWSER` 환경 변수로 준다.
2. **빌드와 링크 검사**: 단계 D 신청서 B-2의 두 명령(`JEKYLL_ENV=production bundle exec jekyll b -d C:/tmp/eddykim_site`, htmlproofer `--disable-external`).
3. **기준별 확인**

   | 기준 # | 명령 (Git Bash, 저장소 루트, `S=/c/tmp/eddykim_site`) | 무엇을 보나 | 시간 | 사람 손 |
   |---|---|---|---|---|
   | 1 | `cat $S/assets/js/data/swconf.js`, `grep -o 'app.min.js[^"]*' $S/index.html` | `const swconf = { purge: true };`, `app.min.js?baseurl=&register=false` | 10초 | 없음 |
   | 1·2 | `node _code/site/mode-and-pwa/check_mode_pwa.mjs C:/tmp/eddykim_site` | 22항목. 끝 줄 `전부 통과` | 1분 | 없음 |
   | 2 | `grep -rL 'id="mode-switch"' $S --include=*.html \| wc -l` | 단추 없는 HTML 0 | 30초 | 없음 |
   | 2 | 빌드 폴더를 `python -m http.server 4000 --bind 127.0.0.1 --directory C:/tmp/eddykim_site`로 띄워 첫 화면과 아무 글 | 단추 모양, 라이트·다크 전환, 좁은 폭 | 5분 | 브라우저 |
   | 1 | push 뒤 `https://edkim.dev`를 단계 F 이전부터 연 브라우저에서 다시 열기 | "새 버전" 알림 또는 창을 모두 닫았다 다시 연 뒤 개발자 도구 Application → Cache storage가 빔 | 5분 | 브라우저 |

   확인 스크립트가 하는 일: 빌드 폴더를 `<빌드>_sw_old`로 복사해 그쪽만 단계 G 이전처럼(`register=true`, 캐시 켠 `swconf.js`) 고친다.
   빈 프로필의 헤드리스 브라우저로 옛 판을 열어 캐시가 생긴 것을 보고, 같은 주소에서 새 판으로 바꿔 다시 연다. 새 서비스 워커가
   대기하는 것을 보고, 창을 모두 닫았다 다시 열어 캐시가 비는지 본다. 이어서 단추를 시험한다(아래 C). 끝나면 `_sw_old` 폴더를 지운다.
4. **알려진 함정**
   - 파이썬 정적 서버는 `If-Modified-Since`를 파일 수정 시각으로만 비교한다. 옛 판 `swconf.js`가 새 판보다 나중에 쓰이면 304가 돌아가
     서비스 워커가 갱신되지 않는다. 스크립트가 새 판 `swconf.js`의 시각을 지금으로 맞추므로 빌드 폴더의 그 파일 시각이 바뀐다. GitHub Pages는
     ETag로 비교해 이 일이 없다.
   - 확인 스크립트는 4011·9333 포트를 쓴다. 비어 있어야 한다.
   - 평소 쓰는 브라우저에 127.0.0.1:4000의 옛 서비스 워커가 있으면 눈으로 보는 확인에서 옛 판이 보일 수 있다. 개발자 도구에서 해제한다.
5. **감사관 혼자 할 수 없는 것**: 배포본에서의 확인(표 마지막 줄)은 단계 F 이전부터 edkim.dev를 연 적이 있는 브라우저가 있어야 뜻이 있다.

## C. 성취 주장

| 기준 # | 판정 | 수치·결과 | 증거 | 잰 날짜·환경 |
|---|---|---|---|---|
| 1 | 충족 | 빌드의 `swconf.js`가 `{ purge: true }`, 첫 화면이 `register=false`로 부른다 | 확인 스크립트 1·2번 줄 | 2026-12-14, 윈도우, Edge 헤드리스, Node 26.13.1 |
| 1 | 충족 | 옛 판에서 `chirpy-old` 캐시와 제어 중인 서비스 워커. 새 판으로 바꿔 오면 새 서비스 워커가 대기(캐시는 아직 남음). 창을 닫고 다시 오면 `caches.keys()` 빈 배열, 대기 없음 | 3~5번 줄 | 같음 |
| 2 | 충족 | 시스템 라이트에서 저장 없이 라이트, 달 아이콘. 누르면 다크로 바뀌고 `localStorage.theme = dark`, 해 아이콘, 사이드바 메뉴 선택이 dark. 다시 열어도 다크. 다시 누르면 라이트. 시스템 다크에서 저장 없이 다크. 사이드바에서 "시스템"을 고르면 저장이 지워짐 | 6~16번 줄 | 같음 |
| 2 | 충족 | 1440 px: 단추 오른쪽 끝과 검색 칸 사이 4 px, 이동 경로와 겹치지 않음. 375 px: 문서 폭 375 = 창 폭, 단추가 검색 단추 오른쪽 맨 끝. 검색을 펼치면 단추 숨김, 취소하면 다시 보임 | 9·17~19번 줄 | 같음 |
| 2 | 충족 | 한국어 라벨 "라이트·다크 모드 전환", 영문 "Switch between light and dark mode", 도구 쪽에도 단추. HTML 552개 모두에 단추 | 8·20~22번 줄, `grep` | 같음 |
| 3 | 충족 | production 빌드 통과, htmlproofer 오류 0. 확인 스크립트 22항목 전부 통과(깨끗한 빌드로 다시 돌림) | 명령 출력 | 같음 |
| 4 | 충족 | 이 파일. NEXT·repos.yaml·kickoff README는 hub 커밋 | — | 같음 |

## D. 제작 과정과 자신 없는 곳

- **옛 캐시가 비는 때는 방문자가 정한다.** 새 서비스 워커는 열린 창이 모두 닫히거나 Chirpy의 "새 버전" 알림을 누를 때 활성화된다.
  그 전까지는 옛 서비스 워커가 옛 캐시를 계속 낸다. 브라우저가 `swconf.js`를 HTTP 캐시에서 다시 쓰면(Pages는 `max-age=600`) 갱신 확인이
  최대 10분 늦을 수 있다.
- **옛 주소 출처의 서비스 워커는 고칠 수 없다.** `eddykim.github.io`에 깔린 서비스 워커는 그 출처의 `sw.min.js`가 301로 넘어가므로
  갱신되지 않는다. 그 브라우저에서는 사이트 데이터를 지워야 한다(앞선 대화에서 사용자에게 알렸다).
- **`register=false`가 등록 해제가 아니다.** `app.min.js`는 이 값을 글자로 받아 참으로 본다. 그래서 캐시를 비우는 서비스 워커가
  계속 등록된다. 캐시는 쓰지 않으므로 결과는 같지만, 모든 요청이 서비스 워커를 한 번 거친다(캐시 조회 후 네트워크).
- **테마 파일 복사본은 업그레이드 때 손이 간다.** `_includes/topbar.html`은 Chirpy 7.6.0 원본에 단추만 더한 것이다. 머리 주석에 적었다.
- **`:has()` 선택자**로 좁은 화면 검색 펼침을 알아챈다. 이를 모르는 아주 옛 브라우저에서는 검색을 펼쳐도 단추가 남는다(기능은 그대로).
- **아이콘 판단**: 채운 해도 작게 보면 톱니바퀴와 비슷하다는 의견이 있을 수 있다. 라벨(`title`)이 붙어 있다.
- 실제 맥·아이폰 Safari에서는 보지 않았다. 헤드리스 Edge(Chromium)만 보았다.

## E. 바뀐 것 지도

| 파일 | 역할 | 새로 / 고침 |
|---|---|---|
| `_config.yml` | `pwa.cache.enabled: false`와 까닭 주석 | 고침 |
| `_includes/topbar.html` | 테마 원본 복사, `#mode-switch` 단추와 짧은 스크립트 | 새로 |
| `assets/css/jekyll-theme-chirpy.scss` | `#mode-switch` 아이콘 고르기·자리·검색 펼침 때 숨김 | 고침 |
| `_code/site/mode-and-pwa/check_mode_pwa.mjs` | 헤드리스 브라우저 확인(22항목) | 새로 |
| `_code/site/mode-and-pwa/pages_server.py` | Pages처럼 Cache-Control을 붙이는 정적 서버 | 새로 |
| `.claude/plan/ops-improvement.md` | 단계 G 계획과 진행 | 고침 |

손대지 않은 것: `_posts/` 전부, `_layouts/`, `_sass/`, 다른 `_includes/`, `assets/js/tools/`, 테마 gem.

## 보완 기록

| 날짜 | 감사실의 요청 | 고친 곳 | 커밋 |
|---|---|---|---|
