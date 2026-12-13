---
repo:          eddykim.github.io
stage:         C — 첫 계산기 도구 (박막 반사·타원계측 계산기)
commits:       3c67144^..3c67144   # 단계 C·B가 한 커밋. 신청서 고침은 단계 A 신청서 커밋에 함께 있다. 2026-12-10 고침 커밋은 맨 아래 보완 기록
intent:        .claude/plan/ops-improvement.md "단계 C — 첫 계산기 도구"
date:          2026-11-08
written_by:    Opus 5
---

# 감사 신청서: eddykim.github.io 단계 C

한 줄 요약: 다층 박막의 반사율과 타원계측량을 브라우저에서 계산하는 도구가 사이트에 생겼고,
그 값이 이 저장소의 기존 파이썬 구현 셋과 맞는지 자동으로 확인된다.

## A. 의도와 범위

- 의도 문서: `.claude/plan/ops-improvement.md` "단계 C — 첫 계산기 도구". 끝난 기준을 원문 그대로 옮긴다.
  1. "단층(공기/박막/기판)에서 `R_s`, `R_p`, `tanΨ`, `cosΔ`, `Ψ`, `Δ`. 입력은 두께·입사각·파장(단일 또는 범위)·n·k(상수 또는 Cauchy/Sellmeier 계수). 출력은 그래프 + 표 + CSV. 계산은 전부 브라우저에서 한다(서버 없음). 입력 상태를 쿼리 문자열에 담아 결과 화면을 그대로 공유·인용할 수 있게 한다."
  2. "`_code/ellipsometry-thin-film-multilayer-reflectance/`에 TMM·로아드·SMM 세 구현이 이미 있고 서로 1e-10 안에서 일치한다. JS 결과를 이 세 코드와 (두께 × 입사각 × 파장) 격자에서 맞춰 보고, 비교 스크립트와 기준표를 `_code/tools/thin-film-calculator/`에 남긴다. 상대오차 한계는 1e-9로 잡는다."
  3. "표 데이터는 재배포 권한이 걸린다. 분산식(용융실리카 Malitson Sellmeier, Cauchy)만 계수와 출처를 달아 넣고, 나머지는 사용자가 직접 넣는다."
  4. "도구 페이지에 함께: 쓰는 법, 쓰는 식과 부호 규약(Ψ·Δ 정의, 시간 규약), 한계(등방·평행 평면·산란 없음), 관련 글 링크, 결과를 인용하는 방법. 한·영 둘 다."
  5. "그래프는 inline SVG로 그려 외부 의존성을 두지 않는다."
- 범위에서 뺀 것:
  - **투과율**. 흡수 기판에서 정의가 조심스러워 v1에서 뺐다. 도구 페이지 "한계" 절에 적었다. 계획 문서에 적힌 끝난 기준에 투과율은 없으므로 축소가 아니다.
  - **표로 된 n·k 데이터**(Si 등). 기준 3이 명시적으로 v1에서 제외한 것이다. 사용자 승인: 2026-11-08 AskUserQuestion "첫 계산기 도구를 무엇으로 할까" → "박막 반사·타원계측 계산기 (권장)"로 계획 전체를 승인.
- 계획과 달라진 것:
  - 계획은 "단층"이라 적었는데 구현은 **층 수 제한 없는 다층**이다(로아드 재귀와 TMM 모두 M층). 화면에서도 박막을 더하고 지울 수 있다. 기준을 넓힌 방향이다.
  - 계획에 없던 **브라우저 안의 자기점검**을 더했다. 같은 값을 로아드와 TMM 두 경로로 구해 그 차이를 화면에 띄운다.
  - 상대오차 한계 1e-9는 **절대오차** 한계로 적용했다(반사계수의 크기가 1 이하라 더 엄한 쪽이다).
- 감사 동안 바꾸지 않을 파일:
  `assets/js/tools/thin-film.js`, `assets/js/tools/thin-film-ui.js`, `assets/css/tools.css`,
  `_tools/thin-film-calculator.md`, `_tools/thin-film-calculator-en.md`,
  `_code/tools/thin-film-calculator/` 전체, `_config.yml`의 `collections.tools`, `sitemap.xml`.

## B. 재현 안내

결과 수치는 여기 쓰지 않는다. 방법만 적는다.

1. **환경**
   - macOS (Darwin 27.2.0), Apple Silicon. 원격 장비는 쓰지 않는다. 키도 필요 없다.
   - Ruby는 rbenv 3.4.10. 비대화형 셸에서는 shim을 PATH에 직접 넣어야 한다:
     `export PATH="$HOME/.rbenv/shims:$PATH"`. 의존성은 `vendor/bundle`에 이미 깔려 있다.
   - Python은 **`python3.13`**을 써야 한다. 이 맥의 기본 `python3`에는 numpy가 없다.
   - Node는 22.x(`node --version`으로 확인). 설치할 패키지는 없다.
   - 무거운 실행은 `nice -n 10`으로 감싼다. **`taskpolicy -b`를 쓰면 안 된다** — Dropbox 폴더의
     디스크 I/O가 막혀 빌드가 멈춘다.
   - **윈도우에서 확인할 때(2026-11-15부터 이 저장소는 윈도우 데스크톱에서 진행한다)**: 아래
     명령의 맥 전용 부분(`export PATH…`, `nice`, `python3.13`, `_site`)을 윈도우 것으로 바꾼다.
     바꿀 값과 함정은 `.claude/plan/windows-setup.md`에 있다. 요점 셋 — 빌드 결과는 Dropbox 밖
     (`C:/tmp/…`)에 쓴다, htmlproofer 경로는 슬래시로 쓴다(역슬래시면 `Ran on 0 files!`로
     "성공"한다), 파이썬은 `python`이다.

2. **파이썬 기준표를 다시 뽑는다**
   ```bash
   cd _code/tools/thin-film-calculator
   nice -n 10 python3.13 make_reference.py
   ```
   이 스크립트는 `_code/ellipsometry-thin-film-multilayer-reflectance/`의 `rouard.py`·`tmm.py`·
   `smm_tensor.py`를 불러 같은 점에서 세 값을 구하고, 서로 `1e-12`보다 벌어지면 `SystemExit`로
   멈춘다. 멈추지 않으면 `reference.json`을 덮어쓴다. 기준점에 들어 있는 경우는 파일 안
   `CASES` 목록에 이름과 함께 적혀 있다(박막 없는 맨 기판, 흡수성 박막, 3층, 전반사, 분산식 둘).
   같은 구현을 쓰므로 `_code/ellipsometry-thin-film-multilayer-reflectance/verify_methods.py`도
   함께 돌려 보면 그 세 구현 자체를 따로 확인할 수 있다.

3. **JS 계산 커널을 기준표와 맞춰 본다**
   ```bash
   cd _code/tools/thin-film-calculator
   node test_kernel.mjs
   ```
   `assets/js/tools/thin-film.js`의 **두 경로(로아드·TMM)를 각각** 87개 기준점에서 비교한다.
   한계를 넘으면 종료 코드 1과 함께 어긋난 점을 찍는다. 한계값과 그 근거(임계각의 자리수 소실)는
   파일 머리 주석에 적어 두었다.

4. **화면을 최소 DOM 대역 위에서 돌려 본다**
   ```bash
   cd _code/tools/thin-film-calculator
   node test_ui.mjs
   ```
   브라우저 없이 도는 점검이라 **모양은 보지 못한다**. 보는 것은 `mount()`가 끝까지 도는지,
   SVG 선에 좌표가 들어가는지, 입력(두께·훑는 축)을 바꾸면 값이 다시 계산되는지, 링크로
   담았다 되읽으면 같은 값이 나오는지, 자기점검 값이 한계 안인지, 한·영 두 문구가 다 나오는지다.
   종료 코드로 성패를 알린다.

5. **한 점을 손으로 교차 확인한다** (대역 점검을 믿지 않으려면)
   화면 기본값은 SiO2(n=1.46) 300 nm / Si(3.88 − 0.02i), 파장 400~1000 nm를 301점으로 훑고
   입사각 70도다. 표에 뜨는 "한 점 값"은 그 가운데 점이라 700 nm다. 같은 조건을 파이썬으로:
   ```bash
   cd _code/ellipsometry-thin-film-multilayer-reflectance
   nice -n 10 python3.13 -c "
   import numpy as np; from rouard import rouard_r
   n=[1.0,1.46,3.88-0.02j]; d=[300.0]; wl=700.0; th=np.radians(70.0)
   rs=rouard_r(n,d,wl,th,'s'); rp=rouard_r(n,d,wl,th,'p'); rho=rp/rs
   print(abs(rs)**2, np.degrees(np.arctan(abs(rho))))"
   ```
   그리고 `node test_ui.mjs`가 찍는 "기본 상태에서 Rs/Ψ" 줄과 대조한다.

6. **사이트가 깨지지 않는지 (CI와 같은 조건)**
   ```bash
   export PATH="$HOME/.rbenv/shims:$PATH"
   JEKYLL_ENV=production bundle exec jekyll b -d _site
   bundle exec htmlproofer _site --disable-external \
     --ignore-urls "/^http:\/\/127.0.0.1/,/^http:\/\/0.0.0.0/,/^http:\/\/localhost/"
   ```
   그 뒤 볼 곳:
   - `_site/tools/thin-film-calculator/index.html`과 `_site/en/tools/thin-film-calculator/index.html`이 생겼는지
   - 그 두 파일의 `<script src>`·`<link href>`가 가리키는 `_site/assets/js/tools/*.js`·`_site/assets/css/tools.css`가 실제로 있는지
   - `_site/sitemap.xml`에 두 URL이 들어갔는지, 서로를 가리키는 `hreflang`이 붙었는지
   - 수식이 `\(…\)`·`\[…\]`로 변환되었는지(`$$…$$`가 그대로 남아 있으면 안 된다).
     kramdown이 인라인 수식을 건드리는 문제 때문에 본문은 인라인도 `$$…$$`로 적었고,
     절댓값은 `\lvert`·`\rvert`로 적었다(세로 막대를 쓰면 표로 오인된다).

7. **브라우저에서 실제로 보려면** (이번 단계에서 하지 못한 확인)
   ```bash
   export PATH="$HOME/.rbenv/shims:$PATH"; bash tools/run.sh
   ```
   뒤 `http://127.0.0.1:4000/tools/thin-film-calculator/`를 연다. 볼 것: 그래프가 그려지는지,
   밝은 모드와 어두운 모드에서 선과 눈금이 보이는지, 폰 너비에서 가로 스크롤이 생기지 않는지,
   CSV 단추가 파일을 주는지, 링크 복사가 되는지.
   - (2026-12-10 더함) CSV는 실제로 내려받지 않고도 볼 수 있다. 개발자 도구 콘솔에서
     `URL.createObjectURL`을 감싸 넘겨받은 Blob을 모아 둔 뒤 단추를 누르고 `await blob.text()`로
     읽는다. 링크 복사도 `navigator.clipboard.writeText`를 감싸 넘겨받은 글을 `location.href`와
     견준다. 볼 것: CSV 머리줄에 같은 이름의 열이 없는지(첫 열은 훑은 축이라 `sweep_`로
     시작한다), 줄 수가 점 개수 + 1인지, 복사된 주소가 지금 주소와 같은지.
   - `node test_kernel.mjs`가 세 축(파장·입사각·두께)의 CSV 머리줄도 본다(열 이름 겹침, 줄 수, 열 수).

## C. 성취 주장

- **기준 1 충족, 넓혀서.** 단층뿐 아니라 층 수 제한 없는 다층을 계산한다. `R_s`, `R_p`, `Ψ`, `Δ`,
  `tanΨ`, `cosΔ`와 복소 `r_s`, `r_p`를 낸다. 훑는 축은 파장·입사각·첫 박막 두께 셋이다.
  계산은 모두 브라우저에서 일어난다(네트워크 호출이 없다). 설정은 쿼리 문자열에 담기고
  `history.replaceState`로 주소창에 반영된다.
- **기준 2 충족.** 파이썬 세 구현은 서로 `3.511e-16` 안에서 일치했다(한계 1e-12). 그 합의값
  87점에 대해 JS 두 경로의 최대 오차는 복소 반사계수 `6.963e-11`, `Ψ`·`Δ` `2.216e-9`도였다
  (한계 1e-9, 1e-7도). 브라우저 자기점검(로아드 vs TMM)은 `3.856e-16`이었다.
  오차가 1e-11 수준인 점은 **전반사 임계각 한 점뿐**이고, 나머지는 모두 `7.6e-14` 아래,
  중간값은 `6.1e-15`였다.
- **기준 3 충족.** 분산식은 용융실리카 Sellmeier(Malitson 1965, doi 10.1364/JOSA.55.001205)와
  Cauchy뿐이고, 계수와 출처를 화면과 `MATERIALS`에 함께 담았다. 표로 된 n·k 데이터는 넣지 않았다.
  Si는 "633 nm 근처 예시값"이라고 이름에 적고 출처를 이 블로그 글로 밝혔다.
- **기준 4 충족.** `_tools/thin-film-calculator.md`와 `-en.md`에 쓰는 법·식과 부호 규약·검증 결과·
  한계 여섯 가지·관련 글 셋·인용 방법을 담았다. 두 파일은 `page_id`로 짝지어져 `hreflang`이 붙는다.
- **기준 5 충족.** 외부 스크립트·스타일을 하나도 불러오지 않는다. 그래프는 `createElementNS`로
  직접 만든 인라인 SVG다.
- 사이트 빌드는 production으로 15초에 끝났고, htmlproofer는 384쪽·내부 링크 1,300개에서
  오류 없이 끝났다.
- `node test_kernel.mjs`와 `node test_ui.mjs` 둘 다 종료 코드 0이다.
- **2026-12-09 윈도우에서 다시 돌린 값.** 두 시험 모두 종료 코드 0이고 수치는 위와 같다
  (복소 반사계수 `6.963e-11`, `Ψ`·`Δ` `2.216e-9`도, 자기점검 `3.856e-16`). 빌드는 36초,
  htmlproofer는 524쪽·내부 링크 1,914개에서 오류 없이 끝났다(그사이 게시된 글이 늘었다).
- **2026-12-09 브라우저에서 본 것.** 그래프 셋이 그려지고(SVG 3개, 선 4개), MathJax가 식 33개를
  그렸다. 어두운 모드와 밝은 모드 모두 선·눈금·글자가 보인다. 너비 371px에서 가로 넘침이
  **있었다**(문서 너비 499px, 원인은 별행 수식 하나의 너비 481px). `assets/css/tools.css`에
  수식 상자 안에서만 스크롤하는 규칙을 넣은 뒤 같은 너비에서 문서 너비가 356px이 되었다.
- **2026-12-10 배포본(edkim.dev)에서 단추 둘을 눌러 본 것.** 링크 복사는 지금 주소와 똑같은 글을
  넘겼다(쿼리 키 일곱 `axis·from·to·pts·wl·aoi·stack`, 단추 글자가 "복사했다"로 바뀐다).
  CSV는 `thin-film-wavelength.csv`, 형식 `text/csv;charset=utf-8`, 머리줄 + 301줄이었다.
  **결함 하나**: 머리줄 첫 두 열 이름이 둘 다 `wavelength_nm`이었다(축이 입사각·두께면
  `aoi_deg`·`thickness_nm`이 겹친다). 첫 열 이름에 `sweep_`을 붙여 고쳤고, `test_kernel.mjs`에
  세 축의 머리줄 점검을 더했다. 옛 머리줄을 되살리면 그 점검이 여섯 건을 내며 실패하고
  (종료 코드 1), 고친 코드에서는 통과한다. 고친 뒤 두 시험 모두 종료 코드 0, 위의 오차 값은 그대로다.
  같은 날 너비 1440px에서 계산기 화면(사이드바·본문·오른쪽 칸 세 단)도 보았다. 가로 넘침은 없었다.

## D. 제작 과정과 자신 없는 곳

- **부호 규약을 먼저 맞췄다.** 기존 `tmm.py`가 p편광에서 Born-Wolf 규약을 주고 `-1`을 곱해
  Fresnel 규약으로 돌리는 것을 읽고, JS의 `tmmR`에도 같은 부호 뒤집기를 넣었다. 이것을 빼면
  `R`은 같고 `Δ`만 180도 어긋나므로, 반사율만 보면 못 잡는 종류의 실수다.
- **복소 제곱근의 분지를 numpy에 맞췄다.** 허수부가 정확히 0이고 실수부가 음수일 때
  (전반사가 그 경우다) numpy는 `+i` 쪽을 준다. JS의 `csqrt`에 그 경우를 따로 적었다.
- **(2026-12-09 일부 해소, 12-10 더 해소 — 아래 보완 기록.)** 그래프·MathJax·두 색 모드·폰 너비·
  넓은 화면은 브라우저에서 보았고, CSV와 링크 복사 단추도 12-10에 눌러 보았다.
  **아직 보지 못한 것**: `<link rel="stylesheet">`를 `<body>` 안에 둔 것의 깜빡임, CSV를 실제
  파일로 받아 엑셀에서 여는 것(내용은 Blob에서 읽었다). 아래는 11-08에 쓴 원문이다.
- **자신 없는 곳 — 브라우저에서 눈으로 본 적이 없다.** Chrome 확장이 이 세션에 연결되어 있지
  않아 실제 렌더링을 확인하지 못했다. 최소 DOM 대역으로 논리는 확인했지만, 다음은 확인하지
  못했다: 어두운 모드에서의 대비, 폰 너비 레이아웃, MathJax가 이 페이지에서 실제로 식을
  그리는지, CSV 내려받기와 클립보드 복사가 브라우저 정책에 걸리지 않는지,
  `<link rel="stylesheet">`를 `<body>` 안에 둔 것이 깜빡임을 일으키지 않는지. B-7이 그 절차다.
- **자신 없는 곳 — 임계각 근처.** 식의 조건수 때문이지 구현 탓이 아니라고 보지만, 임계각
  바로 위아래에서 어느 정도까지 믿을 수 있는지는 재지 않았다. 도구 페이지에 한계로 적었다.
- **자신 없는 곳 — 기준표의 범위.** 87점은 손으로 고른 경우들이다. 아주 얇은 막(1 nm 아래),
  아주 두꺼운 막(수십 µm), 금속처럼 k가 큰 재료, 입사각 89.9도 같은 자리는 넣지 않았다.
- 성능은 재지 않았다. 점 개수 상한을 2001로 둔 것은 경험이 아니라 짐작이다.

## E. 바뀐 것 지도

| 파일 | 무엇 |
|---|---|
| `assets/js/tools/thin-film.js` (새 파일) | 계산 커널. 복소수 연산, 분산식, 프레넬, 로아드 재귀, TMM, 훑기, CSV |
| `assets/js/tools/thin-film-ui.js` (새 파일) | 폼·SVG 그래프·CSV·링크 공유. 계산은 하지 않는다 |
| `assets/css/tools.css` (새 파일) | 도구 화면 스타일. 색은 Chirpy 변수를 쓰고 그래프 선 넷만 따로 둔다 |
| `_tools/thin-film-calculator.md` (새 파일) | 한국어 도구 페이지 |
| `_tools/thin-film-calculator-en.md` (새 파일) | 영문 도구 페이지 |
| `_code/tools/thin-film-calculator/make_reference.py` (새 파일) | 파이썬 세 구현에서 기준표를 뽑는다 |
| `_code/tools/thin-film-calculator/reference.json` (새 파일) | 기준표 87점 |
| `_code/tools/thin-film-calculator/test_kernel.mjs` (새 파일) | JS 두 경로를 기준표와 비교. 2026-12-10부터 CSV 머리줄도 본다 |
| `_code/tools/thin-film-calculator/test_ui.mjs` (새 파일) | 최소 DOM 대역 위에서 화면을 돌린다 |
| `_data/tools.yml` (새 파일) | 도구 목록의 단일 출처. 공개 1개 + 준비 중 2개 |
| `_config.yml` | `collections.tools` 추가. 사용자 승인 2026-11-08 |
| `sitemap.xml` | `site.tools`를 사이트맵 대상에 더했다 |

손대지 않은 것: 기존 포스트, `_includes/`, `_sass/`, 테마 gem, `assets/css/jekyll-theme-chirpy.scss`.

## 보완 기록

- **2026-12-09** (커밋 전, 윈도우 데스크톱에서). 신청서를 쓴 11-08에는 커밋하지 않았고, 그사이
  다른 세션의 커밋 셋(`e2ed713`, `22734bb`, `91f0a45`)이 먼저 들어갔다. 이 단계의 코드는 커밋
  `3c67144` 하나에 다 들어 있어(단계 B와 함께) `commits:`를 `3c67144^..3c67144`로 적는다.
  그 뒤 이 신청서의 `commits:` 줄과 이 보완 기록은 단계 A 신청서를 넣는 커밋에서 고쳤다.
  - B-1에 윈도우에서 확인하는 법을 더했다. C에 12-09 재실행 값과 브라우저에서 본 것을 더했다.
  - **바뀐 코드 둘**: `test_kernel.mjs`·`test_ui.mjs`가 동적 `import()`에 윈도우 경로를 그대로
    넘겨 죽던 것을 `pathToFileURL(...).href`로 고쳤다(2026-11-15, 환경 정비 세션).
    `assets/css/tools.css` 끝에 별행 수식의 가로 넘침을 막는 규칙을 더했다(2026-12-09).
  - 글에도 같은 넘침이 있을 수 있다(테마에 그 처리가 없다). 이 단계에서는 글을 건드리지
    않았고 확인하지도 않았다.
- **2026-12-10** (감사 대기 중, 감사가 시작되기 전. 사용자 지시 "지금 고쳐줘"). 남아 있던 브라우저
  확인(CSV·링크 복사 단추, 넓은 화면)을 배포본에서 하다가 CSV 머리줄의 열 이름 겹침을 찾았다.
  "감사 동안 바꾸지 않을 파일" 가운데 `assets/js/tools/thin-film.js`를 고친 것이다 — 감사가 아직
  시작되지 않았고, 감사관이 고친 판을 보게 하려고 사용자 확인을 받아 지금 고쳤다.
  - **바뀐 코드 둘**: `assets/js/tools/thin-film.js`의 `toCsv` 머리줄 첫 열(`sweep_` 접두),
    `_code/tools/thin-film-calculator/test_kernel.mjs`의 CSV 머리줄 점검. 열의 수와 순서, 값은 그대로다.
  - **고침 커밋**은 이 보완 기록이 들어간 커밋 자신이다. 해시는
    `git log -1 --format=%h -- assets/js/tools/thin-film.js`로 얻는다. 감사 범위는
    `3c67144^..3c67144`에 그 커밋을 더한 것이다(허브 NEXT.md 그 줄의 커밋 범위가 둘을 함께 덮는다).
  - B-7에 단추 둘을 내려받기 없이 확인하는 법을, C에 12-10에 본 것을, D·E를 위와 같이 고쳤다.

- **2026-12-13** (감사 대기 중, 감사 시작 전. 감사실 요청이 아니라 사용자 결정). 사용자가 "감사는 한동안
  없을 것이다. 다음 작업을 먼저 해도 좋다"고 하고 질문 창에서 **감사 약속 파일의 동결을 풀었다**. 다음 단계 D
  (검색·수익 기반, 신청서 `.audit/D-search.md`)가 약속 파일 가운데 `_config.yml`(탭·도구 defaults의 `seo.type`,
  `social_preview_image`, 빈 `twitter:` 블록 주석), `sitemap.xml`(목록 탭의 lastmod), `_data/tools.yml`(머리 주석만)을
  고쳤고, 새 파일 `_plugins/pages-lastmod-hook.rb`가 도구·탭의 날짜를 git 기록으로 바꾼다.
  - **이 단계의 감사 범위 커밋은 그대로다.** 바뀐 것은 범위 뒤의 커밋에 있다(`.audit/D-search.md`의 `commits:`).
  - **배포본은 신청서 때와 다르다.** 도구·탭 페이지의 `<head>`(JSON-LD 종류와 날짜, `og:image`, `twitter:*`)와
    사이트맵의 lastmod가 바뀌었다. 화면에 보이는 본문·레이아웃·계산기 동작은 바뀌지 않았다.
    감사 범위 그대로의 결과를 보려면 범위 끝 커밋을 따로 받아 빌드한다(`git worktree add <폴더> a8cb7e7`).
