---
repo:          eddykim.github.io
stage:         E — 글에서 도구로 가는 길
commits:       04394bf^..04394bf   # 코드 커밋 하나. 이 신청서는 그다음 커밋(단계 B·D와 같은 방식)
intent:        .claude/plan/ops-improvement.md "단계 E — 글에서 도구로 가는 길 (2026-12-14)"
date:          2026-12-14
written_by:    Opus 5.5
---

# 감사 신청서: eddykim.github.io 단계 E

한 줄 요약: 계산기와 같은 식을 쓰는 글 여섯 편(한·영 열두 쪽)의 도입 끝에, 그 글의 예를 그대로 연 계산기로 가는
한 줄이 붙는다. 글 파일은 고치지 않았고, 빌드 훅이 `_data/tools.yml`을 읽어 넣는다.

## A. 의도와 범위

- 의도 문서: `.claude/plan/ops-improvement.md` "단계 E". 할 일 원문:
  1. "E1 데이터: `_data/tools.yml`의 도구마다 `in_posts` 목록을 둔다 — 글 URL, 그 글의 예를 그대로 연 계산기 상태(쿼리), 예의 한 줄 설명(ko/en). 단일 출처는 계속 이 파일이다."
  2. "E2 주입: `_plugins/tool-link-hook.rb`가 `:posts, :pre_render`에서 그 글 본문의 첫 `## ` 줄 앞에 한 줄을 넣는다. 테마 레이아웃을 복사하지 않고, 글 파일(`_posts/*.md`)도 고치지 않는다(절대 규칙 4). …모양은 `<p>` 한 줄, 계산기 아이콘, 테마의 `--text-muted-color`로 본문보다 옅게. 굵은 글씨·줄표 없음."
  3. "E3 글과 예" — 표의 여섯 편과 상태. "새 글 셋(타원계측기 1편·최적화 1편·파동광학 1편)은 `related`에도 더해 `/tools/` 목록과 `subjectOf`에 함께 나오게 한다."
  4. "E4 검증: 빌드 + htmlproofer, 여섯 편 ko/en에 한 줄이 첫 `##` 앞에 한 번씩만 있는지, 다른 글에는 없는지, 링크의 계산기 상태가 글의 수치를 재현하는지(`test_ui.mjs`처럼 커널로 계산해 본문 수치와 대조), 브라우저에서 눈으로."
  5. "E5 기록: 신청서 `.audit/E-post-links.md`. 이정표가 아니다(D 다음 두 번째 단계, 되돌리기 쉽다)."
- 사용자 결정: 단계 선택, 모양(상자 없는 한 줄), 자리(도입 끝) — 2026-12-14 질문 창. 계획서 E절 머리에 적었다.
- 범위에서 뺀 것: 없다.
- 계획과 달라진 것: 아이콘은 계산기 모양이 아니라 `_data/tools.yml`의 도구 아이콘(`fas fa-layer-group`, 첫 화면 카드와 같은 것)을 쓴다.
  도구마다 다른 아이콘이 나오게 하려는 것이다.

## B. 재현 안내

1. **환경**: 단계 D 신청서 B-1과 같다. 점검 스크립트는 Node.js(윈도우 26.13.1에서 돌렸다)와, 기준값을 다시 낼 때만 Python 3 + numpy.
2. **빌드와 링크 검사**: 단계 D 신청서 B-2의 두 명령.
3. **기준별 확인**

   | 기준 # | 명령 (Git Bash, `S=/c/tmp/eddykim_site`) | 무엇을 보나 | 시간 | 사람 손 |
   |---|---|---|---|---|
   | 1·3 | `_data/tools.yml`의 `in_posts`와 `related` 읽기 | 여섯 편, 쿼리·설명, related 여섯 | 2분 | 없음 |
   | 2 | `grep -rl 'class="tool-link"' $S --include=index.html \| sort` | 정확히 열두 쪽(여섯 편 × 한·영)이고 다른 쪽은 없는지 | 1분 | 없음 |
   | 2 | 한 쪽마다 `class="tool-link"`가 한 번이고, 본문(`<div class="content">`)의 첫 `<h2` 앞에 있는지(아래 스크립트) | 자리와 횟수 | 1분 | 없음 |
   | 2 | `grep -o '<p class="tool-link".*</p>' $S/en/posts/optimization-gradient-descent/index.html \| sed 's#</p>.*#</p>#'` | 영문판은 영문 문구와 `/en/tools/…` 링크, `&`가 `&amp;`로 | 1분 | 없음 |
   | 2 | `git diff <범위 시작>^ <범위 끝> --stat -- _posts` | 글 파일 변경 0 | 1분 | 없음 |
   | 3 | `grep -c 'wave-optics-interference' $S/tools/index.html`, 계산기 쪽 `subjectOf`의 `"url"` 수 | 새 글이 `/tools/`와 JSON-LD에 나오는지 | 1분 | 없음 |
   | 4 | `node _code/tools/thin-film-calculator/check_post_links.mjs` | 링크 상태로 계산한 값이 글의 수치와 맞는지. 끝 줄 `ok`, 종료 코드 0 | 10초 | 없음 |
   | 4 | `node …/test_kernel.mjs`, `node …/test_ui.mjs` | 계산기 기존 점검이 그대로 통과하는지 | 10초 | 없음 |
   | 4 | 빌드 폴더를 `python -m http.server 4000 --bind 127.0.0.1 --directory C:/tmp/eddykim_site`로 띄워 글 하나를 연다 | 한 줄의 모양(다크·라이트), 링크를 누르면 계산기가 그 글의 예로 열리는지 | 5분 | 브라우저 |

   자리 점검 스크립트:
   ```bash
   python -I - <<'EOF'
   import glob
   for f in sorted(glob.glob('C:/tmp/eddykim_site/**/posts/*/index.html', recursive=True)):
       h = open(f, encoding='utf-8').read(); n = h.count('class="tool-link"')
       if not n: continue
       c = h.find('<div class="content">'); i = h.find('class="tool-link"'); j = h.find('<h2', c)
       print(f.split('eddykim_site')[1], 'n =', n, 'before_first_h2 =', c < i < j)
   EOF
   ```
4. **알려진 함정**: `check_post_links.mjs`의 최적화 1편 기준값 셋은 `_code/optimization-gradient-descent/reflectance_model.py`에서
   낸 것이다(스크립트 끝 주석의 명령). 그 파이썬 모델이 바뀌면 다시 낸다.
5. **감사관 혼자 할 수 없는 것**: 브라우저에서 눈으로 보는 확인(위 표 마지막 줄).

## C. 성취 주장

| 기준 # | 판정 | 수치·결과 | 증거 | 잰 날짜·환경 |
|---|---|---|---|---|
| 1 | 충족 | `in_posts` 여섯(쿼리 다섯, 기본 상태 하나), 예 설명 ko/en | `_data/tools.yml` | 2026-12-14, 윈도우 |
| 2 | 충족 | 한 줄이 열두 쪽에만, 쪽마다 한 번, 모두 도입 문단 뒤·첫 `<h2>` 앞. 영문판은 `/en/tools/…`. 글 파일 변경 0 | 빌드 `C:/tmp/eddykim_site`, production | 같음 |
| 3 | 충족 | `related` 여섯 → 계산기 JSON-LD `subjectOf` URL 6개, `/tools/`에 새 글이 나온다 | 같은 빌드 | 같음 |
| 4 | 충족 | `check_post_links.mjs` 14항목 `ok`: 1편 수직 입사 0.0400·브루스터각 56.31°, 3편 주기 283.247 nm·Ψ 41.209°·Δ 79.526°(100 nm와 한 주기 위), 타원계측기 1편 dΔ −0.0170°·−0.4194°·−2.8310°(글 −0.017·−0.42·−2.84), 최적화 1편 R 0.172425·0.238811·0.279393(파이썬 모델과 1e-5 안), 파동광학 1편 첫 최대 110.7 nm. htmlproofer 오류 0. `test_kernel`·`test_ui` 통과 | 스크립트 출력 | 같음 |
| 4 | 충족 | 브라우저(127.0.0.1): 다크 모드 글자색 rgb(134,134,134), 라이트 rgb(117,117,117)로 본문보다 옅고 읽힌다. 3편 링크를 누르니 계산기가 SiO2 100 nm·Si 3.88/0.02·두께 축으로 열렸다 | Chrome 확인 | 같음 |
| 5 | 충족 | 이 파일 | — | 같음 |

## D. 제작 과정과 자신 없는 곳

- **글 하나에서 수치 어긋남을 찾았다(글은 고치지 않았다).** 엘립소메트리 배경이론 3편은 "SiO2 100 nm와 383.2 nm가
  (41.21°, 79.53°)로 똑같다"고 적는다. 정확한 주기는 283.247 nm라 같은 값이 나오는 두께는 383.247 nm이고, 383.2 nm에서는
  Ψ = 41.18°다(0.03° 차이). 반올림한 주기를 더한 탓이다. 사실 정정은 fact-check-post의 승인 절차를 거쳐야 해서 보고만 했다.
  점검 스크립트는 정확한 주기로 본다.
- **타원계측기 1편의 70° 값은 허용 끝에 가깝다**(계산 −2.831°, 글 −2.84°, 차 0.009°). 글이 미분과 1 nm 차분 가운데 어느 쪽으로 냈는지에 따라
  갈린다. 허용 ±0.01°.
- **`pre_render` 훅이 본문을 바꾸므로** 글의 읽는 시간 표시(테마의 read-time)와 Atom 피드 본문에도 이 한 줄이 들어간다. 요약(description)은 front matter라 영향이 없다.
- **첫 `## `을 줄 머리에서 찾는다.** 도입에 코드 블록이 있고 그 안에 `## `로 시작하는 줄이 있으면 잘못된 자리에 들어간다. 지금 여섯 편에는 없다.
- 클릭 수를 재는 장치는 넣지 않았다. GoatCounter의 계산기 방문 수(D0: 한 달 2)를 2027-01-13에 다시 본다.

## E. 바뀐 것 지도

| 파일 | 역할 | 새로 / 고침 |
|---|---|---|
| `_plugins/tool-link-hook.rb` | 글 도입 끝에 도구로 가는 한 줄 | 새로 |
| `_data/tools.yml` | 계산기의 `in_posts` 여섯, `related`에 세 글 | 고침 |
| `_code/tools/thin-film-calculator/check_post_links.mjs` | 링크 상태가 글 수치를 재현하는지 점검 | 새로 |
| `.claude/plan/ops-improvement.md` | 단계 E 계획과 진행, D의 push 뒤 확인 | 고침 |

손대지 않은 것: `_posts/` 전부, `_layouts/`, `_includes/`, `assets/`, 테마 gem.

## 보완 기록

| 날짜 | 감사실의 요청 | 고친 곳 | 커밋 |
|---|---|---|---|
