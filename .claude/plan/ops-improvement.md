# 블로그 운영 개선 계획 (2026-11-07 작성, 2026-11-08 승인)

## 승인된 것 (2026-11-08)

| 결정 | 값 |
|---|---|
| 도메인 | **edkim.dev** — Cloudflare Registrar에 등록, DNS도 Cloudflare. 지금 이전한다 |
| 첫 화면 | landing 신설 (단계 B 전체) |
| 첫 도구 | 박막 반사·타원계측 계산기 (단계 C) |
| `_config.yml` | 이 계획 범위에서 수정 허락 — `url`, `collections`, 사이트맵 템플릿. 고칠 때마다 diff를 보이고, 커밋·푸시는 따로 승인받는다 |

후보 12개를 RDAP로 확인했고 `eddykim.com`만 이미 등록돼 있었다. `edkim.dev`를 고른 이유는 짧고,
블로그가 다루는 광학·XPS·영상처리·ML을 이름이 가두지 않으며, `.dev`가 HSTS로 HTTPS를 강제하는 것이
이미 HTTPS인 이 사이트에 걸림돌이 아니기 때문이다.

목표(메모리 `project-blog-goals-and-direction`): **프로그램이 본체, 글은 그 지원.**
본보기 modu-print.com, teus.me. 개인 도메인으로 옮기고, 광고와 AI 피인용 수익을 노린다.

승인 전에는 `_config.yml`과 테마 파일을 고치지 않는다. 이 파일은 사이트 빌드에서 제외되는
`.claude/` 아래에 있고, 다른 채팅이 이어받을 수 있게 남겨 둔다.

## 0. 확인한 현황 (2026-11-07)

파일과 공개 사이트에서 직접 본 것만 적는다.

| 항목 | 값 |
|---|---|
| 글 | 한국어 61편 (게시 35편, 예약 26편 — 마지막 슬롯 12-29). 영문판 61편 |
| 시리즈 | 13개. ptycho 12 · ellipsometer 7 · electron 7 · wave 6 · imgproc 6 · xps 5 · optimization 5 · geometric 4 · raytracing 3 · ellipsometry 3 |
| 공개 사이트맵 | 80 URL (ko 글 34 + en 글 34 + 페이지 12). 마지막 빌드 11-07 04:02 |
| 테마 | `jekyll-theme-chirpy` 7.6 **gem** — `_layouts`·`_sass`가 로컬에 없다. 덮어쓴 것은 `_includes/metadata-hook.html`, `_includes/lang.html` 둘뿐 |
| 통계 | GA4 `G-CL3K08SH7Q` + GoatCounter `eddykim` 둘 다 붙어 있다 |
| 광고 | 애드센스 틀은 꺼진 채 준비됨 (`adsense.enabled: false`, `ads.txt.example`, metadata-hook의 조건부 스크립트) |
| AI 이용 조건 | `/license.xml`에 RSL 선언 — 학습 $0.10/문서, 추론 $0.001/호출, 출처 표기 요구. robots.txt는 AI 크롤러를 막지 않는다 |
| 도메인 | `CNAME` 없음 = 아직 `eddykim.github.io` |
| 도구 | 없다. `/`는 Chirpy의 글 목록(home) 하나뿐이고 도구 페이지·컬렉션이 없다 |

**숫자를 못 본 것:** GoatCounter 대시보드는 로그인이 필요하고(`eddykim.goatcounter.com`은 200이지만
로그인 화면), Claude Chrome 확장이 연결되어 있지 않아 Search Console도 열지 못했다. 대신 공개 검색으로
떠보니 사이트 이름을 섞은 질의와 글이 다루는 전문 질의 모두에서 이 사이트는 한 건도 나오지 않았다
(그 검색 제공자의 색인 기준). "방문자가 없다"는 체감과 어긋나지 않는다.

**그래서 한 줄:** 지금이 도메인을 옮길 가장 싼 때다. 들어오는 링크도 순위도 거의 없어 잃을 것이 없고,
애드센스·AI 과금·장기 피인용 URL이 전부 최종 도메인에서 시작해야 한다.

## 단계 A — 개인 도메인 이전

| 단계 | 할 일 | 누가 |
|---|---|---|
| A1 | ~~도메인 이름 결정~~ → **edkim.dev** | 완료 2026-11-08 |
| A2 | Cloudflare Registrar에서 `edkim.dev` 등록(연 $12선). DNS도 Cloudflare에 둔다 — 나중에 AI 크롤러 과금·차단을 DNS 층에서 할 수 있다 | 사용자 |
| A3 | DNS: apex A 4개 `185.199.108.153` `.109.153` `.110.153` `.111.153` (+ AAAA 4개), `www` CNAME `eddykim.github.io`. Cloudflare 프록시는 **끄고**(DNS only) 시작 — GitHub Pages 인증서 발급이 먼저다 | 사용자 |
| A4 | Search Console에 **새 도메인 속성**을 DNS TXT로 미리 추가 (사이트를 옮기기 전에) | 사용자 |
| A5 | **A3의 DNS가 퍼진 뒤에** 레포에 `CNAME`(내용 `edkim.dev`) 추가 → GitHub Pages 설정에 도메인 입력 → 인증서 나온 뒤 Enforce HTTPS. 순서를 뒤집으면 사이트가 한동안 닫힌다 | 세션+사용자 |
| A6 | `_config.yml`의 `url:`을 `https://edkim.dev`로, 로컬 빌드 + htmlproofer | 세션 |
| A7 | 이전 직후: 새 속성에 사이트맵 제출, GA4 데이터 스트림 URL 수정, GoatCounter 설정 | 사용자 |
| A8 | 점검: 구 URL 10개가 301로 새 URL에 닿는지, `/sitemap.xml`·`/license.xml`·`/robots.txt`·hreflang·giscus 댓글 | 세션 |

- **주소 변경 도구(Change of Address)는 보조로만 쓴다.** 구글 문서상 경로 없는 도메인 수준 속성끼리만 쓸 수 있어
  `https://eddykim.github.io/`는 자격이 되지만, 301이 깔린 뒤에는 구 속성의 메타태그 확인이 깨져 도구를
  끝내지 못할 수 있다는 보고가 있다. 이전하는 날 바로 시도하고, 안 되면 그대로 간다 — 색인 34쪽 규모에서는
  GitHub Pages가 자동으로 걸어 주는 301만으로 충분하다.
- 위험: 1~2주 노출이 흔들린다. PWA 캐시 때문에 기존 방문자는 하드 리로드가 필요할 수 있다.
- 애드센스: `*.github.io`로는 승인되지 않는다는 게 포럼·블로그 수준의 일관된 보고다(구글 공식 문서는 못 찾았다).
  신청은 이전 뒤로 미룬다.

## 단계 B — 첫 화면 (도구 · 글 · 소개)

목표: 들어온 사람이 3초 안에 "도구 쓰는 곳"을 본다. 글은 도구를 설명하는 자료로 뒤에 선다.

- **B0 제약**: 테마가 gem이라 `_layouts`가 로컬에 없다. gem 레이아웃을 복사해 덮어쓰면 테마를 올릴 때마다
  손봐야 한다 → 복사하지 않고 새 레이아웃 하나만 더한다.
- **B1** `_data/tools.yml`을 도구 목록의 단일 출처로 둔다 (이름, 한 줄 설명, 링크, 상태, 관련 글).
- **B2** `_tools/` 컬렉션 신설, `/tools/:name/`. 글과 같은 ko/en 규약(`lang`, `lang-exclusive`, `permalink`, `page_id`).
- **B3** `/`를 landing으로: 도구 카드 → 최신 글 6편 → 한 단락 소개 + RSS·GitHub. 새 `_layouts/landing.html`과
  `index.html`의 front matter만 건드린다.
- **B4** 글 전체 목록은 `/posts/`(시리즈별로 묶은 Liquid 페이지)를 새로 만들어 사이드바 탭에 넣는다.
  기존 `/archives/`·`/categories/`·`/tags/`는 그대로 둔다.
- **B5** URL 영향: 글 URL은 하나도 바뀌지 않는다. 없어지는 것은 `/page2/` 같은 목록 2페이지뿐이다(색인 가치 낮음).
  사이트맵 템플릿에 `/tools/`를 넣는다.
- **B6** 번역: landing과 `/tools/` 문구는 `_data/landing.yml`에 ko/en 키로 두고 한 템플릿에서 꺼내 쓴다.
- **B7** 검증: 로컬 빌드 + htmlproofer, `/en/`에서도 같은 화면이 나오는지, 수식·그림이 깨지지 않는지.

## 단계 C — 첫 계산기 도구

- **C1 무엇**: 박막 반사·타원계측 계산기. 단층(공기/박막/기판)에서 `R_s`, `R_p`, `tanΨ`, `cosΔ`, `Ψ`, `Δ`.
  입력은 두께·입사각·파장(단일 또는 범위)·n·k(상수 또는 Cauchy/Sellmeier 계수). 출력은 그래프 + 표 + CSV.
  계산은 전부 브라우저에서 한다(서버 없음). 입력 상태를 쿼리 문자열에 담아 결과 화면을 그대로 공유·인용할 수 있게 한다.
- **C2 왜 이것부터**: 사이트의 중심 주제이고 열 편 넘는 글이 이 식을 쓴다. 뒤에 올 도구(두께 피팅, ARXPS 두께,
  EUV 반사율, 타이코그래피 중첩율)가 전부 이 커널 위에 올라간다.
- **C3 교차검증**: `_code/ellipsometry-thin-film-multilayer-reflectance/`에 TMM·로아드·SMM 세 구현이 이미 있고
  서로 1e-10 안에서 일치한다. JS 결과를 이 세 코드와 (두께 × 입사각 × 파장) 격자에서 맞춰 보고, 비교 스크립트와
  기준표를 `_code/tools/thin-film-calculator/`에 남긴다. 상대오차 한계는 1e-9로 잡는다.
- **C4 n·k 데이터는 v1에 넣지 않는다.** 표 데이터는 재배포 권한이 걸린다. 분산식(용융실리카 Malitson Sellmeier,
  Cauchy)만 계수와 출처를 달아 넣고, 나머지는 사용자가 직접 넣는다. Si 같은 표 데이터는 라이선스를 확인한 뒤 v2에서.
- **C5 도구 페이지에 함께**: 쓰는 법, 쓰는 식과 부호 규약(Ψ·Δ 정의, 시간 규약), 한계(등방·평행 평면·산란 없음),
  관련 글 링크, 결과를 인용하는 방법. 한·영 둘 다.
- **C6**: 그래프는 inline SVG로 그려 외부 의존성을 두지 않는다. 광고는 도구 화면 위쪽에 넣지 않는다.

## 순서

**A → C → B**를 권한다. A가 먼저인 이유는 위에 적었고, C를 B보다 앞에 두는 이유는 첫 화면에 걸 실물 도구가
하나는 있어야 한다는 것이다. 빈 도구 칸을 먼저 만들면 공개 상태가 어정쩡해진다.

## 관문 (루트 CLAUDE.md)

단계마다 `.audit/<단계>.md` 신청서를 쓴다(양식 `hub/templates/audit_request.md`). 단계 A는 되돌리기 어렵고
공개 배포를 건드리므로 이정표로 보고 `감사 대기`로 올린다 — 이 저장소는 아직 감사를 받은 적이 없다.
단계 C·B는 신청서만 쌓고 다음으로 간다.

## 승인이 필요한 것

1. 도메인 이름과 등록 기관
2. 첫 화면 범위 — landing 신설(권장)인지, `/tools/` 탭만 더하는 최소안인지
3. 첫 도구 — 박막 반사·타원계측 계산기(권장)인지 다른 것인지
4. `_config.yml` 수정 허락 (A6의 `url`, B2의 `collections`)

## 지금 막힌 것

Search Console·GoatCounter 숫자를 못 봤다. 둘 중 하나가 필요하다.

- Chrome에 Claude 확장을 연결해 두면 내가 직접 읽는다, 또는
- 숫자 네 개만: 색인된 페이지 수 · 28일 노출 · 28일 클릭 · GoatCounter 28일 방문

숫자로 바뀌는 결정은 둘뿐이다. 주소 변경 도구에 공을 들일지(색인이 많으면 들인다), 애드센스를 언제
신청할지(월 방문이 수백 밑이면 미룬다). 나머지 계획은 숫자와 무관하게 그대로 간다.

---

# 진행 상황 (2026-11-08)

## 끝난 것

**단계 C — 첫 계산기 (박막 반사·타원계측 계산기).** 신청서 `.audit/C-first-tool.md`.
`/tools/thin-film-calculator/`와 `/en/…`. 계산 커널은 로아드와 TMM 두 경로로 돌고, 파이썬 세
구현(로아드·TMM·SMM)의 합의값 87점과 맞춰 복소 반사계수 최대 오차 `7.0e-11`, Ψ·Δ `2.2e-9`도다.
자동 점검은 `node _code/tools/thin-film-calculator/test_kernel.mjs`와 `test_ui.mjs` 둘이다.

**단계 B — 첫 화면.** 신청서 `.audit/B-landing.md`.
`/`가 "도구 → 최신 글 6편 → 소개"로 바뀌었고, 글 전체 목록은 소분류별·날짜 오름차순인 `/posts/`가
맡는다. 사이드바는 홈·도구·글·카테고리·태그·아카이브·정보·개인정보 순이다. **기존 글 URL 35편은
하나도 바뀌지 않았다.** 빌드와 htmlproofer가 384쪽·링크 1,300개에서 깨끗하다.

계획에 없던 것 하나를 잡았다. `paginate: 10`을 그대로 두면 jekyll-paginate가 `/page2/`~`/page4/`에
**landing을 그대로 복제**한다. 설정을 껐고, 그 세 URL은 이제 404다.

**아직 커밋하지 않았다.** 절대 규칙 1에 따라 사용자 지시를 기다린다. 커밋할 때
`.audit/*.md`의 `commits:` 줄에 끝 해시를 적어야 한다. 다른 세션이 작업 중인
`.claude/skills/fact-check-post/` 두 파일은 커밋에 넣지 않는다 — `git commit -- <경로>`로 거른다.

## 남은 것 — 단계 A (도메인 이전 edkim.dev)

사람이 먼저 할 일이 있어 여기서 멈춘다.

### A2. 사용자: Cloudflare Registrar에서 `edkim.dev` 등록

RDAP로 12개 후보를 확인했을 때 비어 있었다(2026-11-08). 최종 확인은 등록 화면에서 한다.

### A3. 사용자: Cloudflare DNS에 레코드를 넣는다

프록시는 **끈다**(DNS only, 회색 구름). GitHub Pages가 인증서를 받기 전에 프록시를 켜면 발급이 막힌다.

| 종류 | 이름 | 값 |
|---|---|---|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| AAAA | `@` | `2606:50c0:8000::153` |
| AAAA | `@` | `2606:50c0:8001::153` |
| AAAA | `@` | `2606:50c0:8002::153` |
| AAAA | `@` | `2606:50c0:8003::153` |
| CNAME | `www` | `eddykim.github.io` |

### A4. 사용자: Search Console에 새 도메인 속성을 미리 추가

`edkim.dev`를 **도메인 속성**으로 추가하고 Cloudflare에 TXT 레코드를 넣어 확인한다.
사이트를 옮기기 전에 해 두는 편이 낫다.

### A5~A8. 세션이 할 일 (DNS가 퍼진 뒤)

1. `CNAME` 파일 추가(내용 `edkim.dev` 한 줄) → 사용자가 GitHub Pages 설정에 도메인 입력 →
   인증서 발급 뒤 Enforce HTTPS
2. `_config.yml`의 `url:`을 `https://edkim.dev`로
3. 로컬 빌드 + htmlproofer
4. 점검: 구 URL 10개가 301로 새 URL에 닿는지, `/sitemap.xml`·`/license.xml`·`/robots.txt`,
   hreflang, giscus 댓글(`mapping: pathname`이라 경로만 같으면 유지)
5. 사용자: 새 속성에 사이트맵 제출, GA4 데이터 스트림 URL 수정, GoatCounter 설정
6. 단계 A는 되돌리기 어려운 공개 배포라 **이정표**다. `.audit/A-domain.md`를 쓰고 NEXT.md의
   이 저장소 줄을 `감사 대기(이정표)`로 바꾼다. 그 사이 신청서 셋(C·B·A)을 묶어 받는다.

## 여전히 못 본 것

Search Console·GoatCounter 숫자. Chrome 확장이 이 세션에 연결되어 있지 않다
(`Browser extension is not connected`). 연결해 주면 직접 읽고, 아니면 네 개만 알려 주면 된다:
색인된 페이지 수 · 28일 노출 · 28일 클릭 · GoatCounter 28일 방문.

이 숫자로 바뀌는 결정은 둘뿐이다. 주소 변경 도구에 공을 들일지, 애드센스를 언제 신청할지.

## 브라우저로 눈으로 봐야 할 것 (두 신청서 D절에 적은 것)

Chrome 확장이 없어 렌더링을 확인하지 못했다. `bash tools/run.sh` 뒤
`http://127.0.0.1:4000/`·`/en/`·`/tools/thin-film-calculator/`를 열어 볼 것:

- 계산기 그래프가 그려지는지, MathJax가 식을 그리는지
- 어두운 모드에서 선·눈금·카드 테두리의 대비
- 폰 너비에서 가로 스크롤이 생기지 않는지, 도구 카드가 한 줄로 접히는지
- CSV 내려받기와 링크 복사가 브라우저 정책에 걸리지 않는지

## 단계 A 진행 (2026-11-11)

**A2 끝났다.** 사용자가 `edkim.dev`를 Cloudflare Registrar에 등록했다. 만료 2027-11-10, 자동 갱신 켬.
증거 `.claude/plan/cloudflare-edkim.dev.png`.

**A3은 아직이다.** 2026-11-11 확인:

| 물은 것 | 답 |
|---|---|
| `NS edkim.dev` | `chip.ns.cloudflare.com` · `jillian.ns.cloudflare.com` — 존이 Cloudflare에 있다 |
| `SOA edkim.dev` (권위 서버에 직접) | 응답함 — 존이 살아 있다 |
| `A`·`AAAA` `edkim.dev` (권위 서버·1.1.1.1·8.8.8.8) | **0건** |
| `CNAME www.edkim.dev` | **0건** |
| `TXT edkim.dev` | 0건 — Search Console 도메인 속성(A4)도 아직 |

권위 서버에 직접 물어도 비어 있으니 리졸버 캐시가 아니라 레코드를 아직 넣지 않은 것이다.

**그래서 A5를 시작하지 않았다.** `CNAME` 파일을 레포에 넣는 순간 GitHub Pages가
`eddykim.github.io`로 오는 요청을 `edkim.dev`로 301 돌리는데, 그 이름이 아직 아무 주소에도 닿지
않으므로 사이트가 통째로 닫힌다. 되돌리려면 커밋을 또 밀고 Pages 설정을 되돌리고 캐시가 빠지기를
기다려야 한다. **DNS가 퍼진 것을 확인한 뒤에만 A5로 간다.**

다음 세션이 가장 먼저 할 일 — 이 한 줄이 네 줄(A 넷)을 뱉으면 A5로 간다:

```
dig +short A edkim.dev @1.1.1.1; dig +short AAAA edkim.dev @1.1.1.1; dig +short CNAME www.edkim.dev @1.1.1.1
```

## 단계 A 진행 (2026-12-09) — 이전했다

윈도우 데스크톱에서 했다. 사용자가 Chrome을 연결해 주었고, 그 자리에서 DNS 입력과 GitHub Pages
설정을 세션이 하도록 맡겼다(질문 창의 답 둘, 2026-12-09).

| 차례 | 한 일 | 확인 |
|---|---|---|
| 0 | Cloudflare 화면을 열어 보니 레코드가 **0 / 200**이었다. 11-10에 넣던 것이 저장되지 않았다 | 화면의 "DNS 레코드를 찾을 수 없습니다" |
| A3 | Cloudflare DNS에 아홉 줄을 넣었다. 전부 DNS only | 1.1.1.1·8.8.8.8에서 A 넷·AAAA 넷, 권위 서버에서 `www` → `eddykim.github.io` |
| A5 | GitHub Pages의 Custom domain에 `edkim.dev`를 적었다 | `gh api repos/eddykim/eddykim.github.io/pages`의 `cname` |
| A5 | 인증서가 몇 분 안에 나왔다(`edkim.dev`·`www.edkim.dev`, 만료 2027-03-09). Enforce HTTPS를 켰다 | 같은 API의 `https_certificate.state: approved`, `https_enforced: true` |
| A6 | `_config.yml`의 `url`, 개인정보 페이지 둘, README, `ads.txt.example`의 주소를 바꿨다 | 빌드 결과에 `https://eddykim.github.io`가 0건 |
| A8 | 옛 주소 14개가 같은 경로의 새 주소로 301 넘어간다 | `curl -sI`로 하나씩 |

**계획과 달라진 것 둘.**

- **`CNAME` 파일을 만들지 않았다.** 배포가 GitHub Actions(`actions/deploy-pages`) 방식이라 저장소의
  `CNAME` 파일은 쓰이지 않는다. 주소를 정하는 것은 Settings → Pages의 Custom domain 하나다.
  "DNS가 먼저, 그다음 Pages 설정"이라는 순서는 그대로 지켰다.
- **Pages 설정을 브라우저가 아니라 `gh` 명령으로 넣었다.** 연결된 Chrome이 GitHub에 로그인되어
  있지 않아 설정 화면이 열리지 않았다. 이 PC의 `gh`는 `eddykim` 계정으로 로그인되어 있었다.
  `gh api -X PUT repos/eddykim/eddykim.github.io/pages -f cname=edkim.dev`, 인증서 뒤
  `-F https_enforced=true`.

**같은 날 브라우저에서 처음 본 화면에서 고친 것 둘**(단계 C·B의 것. 각 신청서의 보완 기록):
첫 화면 레이아웃 이름을 `landing` → `home`으로(탭 제목·맨 위 제목·사이드바 강조가 어긋났다),
도구 페이지의 별행 수식이 폰 너비에서 옆으로 넘치던 것.

**커밋**: `3c67144`(단계 C·B), `6036ed2`(단계 A), 그리고 신청서 `.audit/A-domain.md`를 넣은 커밋.

### 사람이 할 일이 남았다 (A4·A7)

- Search Console에 `edkim.dev`를 **도메인 속성**으로 추가(Cloudflare에 TXT 한 줄) → 사이트맵
  `https://edkim.dev/sitemap.xml` 제출. 옛 속성에서 주소 변경 도구는 되는 데까지만.
- GA4 데이터 스트림의 웹사이트 URL을 `https://edkim.dev`로.
- GoatCounter 설정의 사이트 주소(있다면).
- giscus 앱 설정에서 허용 출처를 제한해 두었다면 `https://edkim.dev`를 더한다. 댓글은 `pathname`으로
  묶여 있어 글과의 짝은 그대로다.

### 알아 둘 것

- **옛 주소의 첫 화면만 10분 남짓 늦게 넘어갔다.** CDN이 옛 응답을 쥐고 있었다. 나머지는 바로 넘어갔다.
- **`www.edkim.dev`는 1.1.1.1에서 30분쯤 "없음"으로 나왔다.** 레코드를 넣기 전에 물어본 답이
  캐시에 남았을 뿐이다(SOA의 음성 캐시 1800초). 권위 서버와 8.8.8.8은 바로 맞게 답했다.
- **글에도 수식 가로 넘침이 있을 수 있다.** 테마에 별행 수식의 넘침 처리가 없다. 도구 페이지만
  고쳤고 글은 확인하지 않았다(글은 재정비 세션의 범위다 — `.claude/plan/post-revision.md`).
- **기존 방문자의 PWA 캐시.** 옛 주소에서 서비스 워커가 깔린 브라우저는 옛 화면을 한동안 볼 수 있다.
- **`.claude/skills/`의 옛 주소 둘은 그대로 두었다**: `add-web-figures/scripts/webimg.py`의 User-Agent,
  `fact-check-post/SKILL.md`의 장부 URL 예시(이 파일은 다른 세션의 미커밋 작업이 있어 손대지 않았다).
  옛 주소가 301로 넘어가므로 동작에는 지장이 없다.

---

# 단계 D — 검색·수익 기반 (2026-12-13 계획, 같은 날 승인 "응 진행해")

**사용자 결정(2026-12-13, 질문 창)**: 감사는 한동안 없으니 다음 단계를 먼저 한다. 다음 단계는
"검색·수익 기반"이고, **감사 약속 파일(_config.yml·_layouts·_tabs·_data·assets/css·assets/js/tools·_tools)의
동결을 푼다.** 감사관이 볼 배포본이 신청서 때와 달라지므로, 바뀐 것을 C·B·A 신청서 보완 기록에 적는다.
감사 범위 커밋(`3c67144^..a8cb7e7`)은 그대로다.

## D0. 기준선 (2026-12-13, Chrome으로 직접 읽음)

| 출처 | 기간 | 값 |
|---|---|---|
| Search Console `sc-domain:edkim.dev` | 12-08~12-11 (4일, 새 속성) | 노출 226 · 클릭 0 · 평균 순위 13.7 |
| 같은 곳, 위 검색어 | 같은 기간 | reflection formula 28 · geometrical optics 27 · inverse problem 26 · spherical aberration 5 (전부 클릭 0) |
| 같은 곳, 페이지 색인 | — | "데이터 처리 중" — 아직 숫자 없음 |
| GoatCounter `eddykim` | 11-13~12-13 | 방문 36 (첫 화면 18, 계산기 2) |
| 옛 속성 `eddykim.github.io` | — | 이 Chrome 계정(dudwns398)은 권한 없음. eddyoptics 계정에 있다 |

한 줄로: 검색에는 나오기 시작했지만(평균 2쪽 위쪽) 아무도 누르지 않고, 방문은 월 수십이다.
지금 돈을 버는 장치를 다는 것보다 **검색이 이 사이트를 바르게 읽게 하는 것**이 먼저다.

## D0'. 배포본에서 찾은 결함 (2026-12-13, `curl`로 확인)

1. **날짜 신호가 매일 바뀐다.** `/tools/`, 계산기(ko·en) 등 날짜가 없는 페이지의 사이트맵 `lastmod`와
   JSON-LD `datePublished`·`dateModified`가 빌드 시각(매일 cron)이다. 검색엔진은 늘 바뀌는 lastmod를
   믿지 않게 되고, 그러면 글의 진짜 수정일 신호까지 무시당한다.
2. **도구 페이지가 검색엔진에 "블로그 글"(`BlogPosting`)로 보인다.** 프로그램이라는 표시가 없다.
3. **공유 미리보기 그림이 없다.** `social_preview_image`가 비어 있고 글마다 `image`도 거의 없어
   링크를 붙이면 그림 없는 카드가 된다. `twitter:site`가 빈 `@`로 나간다.
4. `/llms.txt` 없음, `/ads.txt` 없음(애드센스 전이라 정상).

## D 할 일

| 번호 | 할 일 | 건드리는 파일 |
|---|---|---|
| D1 | 날짜 신호: 도구·목록 페이지 front matter에 고정 `date`·`last_modified_at`. 사이트맵 템플릿은 `last_modified_at`이 없는 페이지의 `lastmod`를 내보내지 않는다 | `_tools/*.md`, `_tabs/*.md`, `sitemap.xml` |
| D2 | 도구 페이지 구조화 데이터: `WebApplication`(이름·설명·URL·언어·무료·브라우저에서 돔·저자·관련 글) JSON-LD를 `_data/tools.yml`에서 만들어 넣는다. seo-tag의 `BlogPosting`은 `WebPage`로 낮춘다 | `_includes/metadata-hook.html`, `_tools/*.md`, `_data/tools.yml` |
| D3 | 공유 미리보기: 사이트 기본 카드 그림 1200×630 한 장(스크립트로 그림), `twitter:site` 빈 값 정리 | `_config.yml`, `assets/img/` |
| D4 | `/llms.txt`(영문): 사이트 소개, 도구 목록, 시리즈별 글 목록, 이용 조건(RSL) 링크. Liquid로 `_data/tools.yml`과 글 목록에서 만들어 손으로 고칠 일이 없게 | 새 파일 `llms.txt` |
| D5 | 검증: 로컬 빌드 + htmlproofer, 바뀐 JSON-LD를 schema.org 검증기와 구글 리치 결과 테스트로(사람이 붙여 넣거나 Chrome), 사이트맵 lastmod가 두 번 빌드해도 같은지 | — |
| D6 | 기록: 신청서 `.audit/D-search.md`, C·B·A 신청서 보완 기록(동결 해제와 바뀐 파일), 이 절의 진행 | — |

**관문**: D는 이정표가 아니다(사이트 갱신이고 커밋 하나로 되돌릴 수 있다). 신청서만 쌓고 NEXT 줄에
`신청서 있음`을 더한다. 커밋·push는 사용자 지시가 있을 때.

## 사용자가 정할 것 (D에서 하지 않는다. 기준선을 보고 권고만)

- **애드센스 신청 — 권고: 지금은 미룬다.** 월 방문 36이면 수익은 사실상 0이고, 광고 스크립트가 도구
  화면을 무겁게 한다. 2027-01-13 기준선을 다시 읽어 월 방문이 몇백을 넘으면 신청한다. 틀(꺼진 스위치,
  `ads.txt.example`)은 이미 있다.
- **Cloudflare 프록시와 AI 크롤러 과금 — 권고: 켜지 않는다.** 과금·차단은 프록시(주황 구름)를 켜야 되는데,
  프록시 뒤에서는 GitHub Pages 인증서 자동 갱신(지금 것 만료 2027-03-09)이 막힐 수 있다. 크롤 양을
  재는 것부터가 프록시를 켜야 되므로, 켜기 전에 갱신 문제를 따로 시험해야 한다. 별도 단계로 둔다.

## D 밖으로 둔 후보 (다음 단계감)

- **위 검색어에 걸린 글의 제목·설명 손보기**: 순위 13~14쪽인데 클릭이 0이다. 글을 고치는 일이라
  revise-post 범위이고 사용자 요청이 있어야 한다.
- **글에서 도구로 가는 길**: 계산기와 관련된 글 세 편(`_data/tools.yml`의 related)에 "이 식을 돌려 보는
  도구" 상자를 레이아웃 쪽에서 자동으로 붙인다. 테마 gem의 post 레이아웃을 건드려야 해서 따로 판다.
- **두 번째 도구**(두께 피팅, ARXPS, 중첩율 점검기).

## D 진행 (2026-12-13, 윈도우) — D1~D4·D6 끝, D5는 push 뒤 외부 검증기 둘이 남았다

신청서 `.audit/D-search.md`. 계획과 달라진 것 둘:

- **D1을 손 날짜 대신 git 기록으로 했다.** `_plugins/pages-lastmod-hook.rb`가 도구·탭 문서에 git 첫 커밋 날짜(`date`)와
  마지막 커밋 날짜(`last_modified_at`)를 준다. 글의 기존 훅과 같은 방식이고, front matter에 적으면 그 값이 이긴다.
  목록 탭(글·아카이브·카테고리·태그)의 사이트맵 lastmod는 최신 게시 글 날짜.
- **`WebPage`로 낮춘 것은 도구만이 아니라 탭 전부다**(`_config.yml` defaults). 날짜가 생기면 seo-tag가 `BlogPosting`으로 내서다.

확인한 것: production 빌드 두 번의 `sitemap.xml`·`llms.txt`·도구 페이지가 바이트까지 같다. ld+json 550블록 파싱 실패 0.
htmlproofer 550파일 오류 0. 글 페이지는 `BlogPosting` 그대로이고, 그림 없던 글에 카드가 `og:image`로 붙는다.

**push 뒤 할 일**: validator.schema.org와 구글 리치 결과 테스트에 계산기 URL을 넣어 본다(리치 결과는 평점이 없어
안 나오는 것이 정상). Search Console에서 사이트맵을 다시 제출할 필요는 없다(같은 주소).
**2027-01-13**: D0 기준선을 다시 읽고 애드센스 신청 여부를 정한다.

**push 뒤 확인(2026-12-14)**: 배포본에서 `/llms.txt`·카드 그림 200, 계산기의 `WebApplication`, 사이트맵의 git 날짜를
`curl`로 확인했다(CI 빌드도 로컬과 같은 날짜). validator.schema.org에서 계산기 페이지의 `WebPage`·`WebApplication`
모두 오류 0·경고 0(Chrome). 구글 리치 결과 테스트는 돌리지 않았다.

---

# 단계 E — 글에서 도구로 가는 길 (2026-12-14)

**사용자 결정(2026-12-14)**: D 밖 후보 가운데 이것을 골랐다. 질문 창에서 모양은 **상자 없는 한 줄**(글 문체의
"상자 없음"과 맞춘다), 자리는 **도입 끝**(첫 `##` 바로 앞)을 골랐다.

## 왜

D0 기준선에서 계산기 방문은 한 달 2회다. 계산기와 같은 식을 쓰는 글은 여럿인데 글에서 계산기로 가는 링크가 없다.
"프로그램이 본체, 글은 그 지원"이라면 글이 도구로 사람을 보내야 한다.

## 어떻게

- **E1 데이터**: `_data/tools.yml`의 도구마다 `in_posts` 목록을 둔다 — 글 URL, 그 글의 예를 그대로 연 계산기 상태(쿼리),
  예의 한 줄 설명(ko/en). 단일 출처는 계속 이 파일이다.
- **E2 주입**: `_plugins/tool-link-hook.rb`가 `:posts, :pre_render`에서 그 글 본문의 첫 `## ` 줄 앞에 한 줄을 넣는다.
  테마 레이아웃을 복사하지 않고, 글 파일(`_posts/*.md`)도 고치지 않는다(절대 규칙 4). 한국어판·영문판이 같은 URL로 짝을
  이루므로 `lang`에 따라 문구와 링크(`/en/tools/…`)를 고른다. 모양은 `<p>` 한 줄, 계산기 아이콘, 테마의
  `--text-muted-color`로 본문보다 옅게. 굵은 글씨·줄표 없음.
- **E3 글과 예** (값은 각 글 본문과 `_code`에서 확인):

  | 글 | 계산기 상태 |
  |---|---|
  | 엘립소메트리 배경이론 1편 `ellipsometry-electromagnetic-fresnel` | 공기→유리(n = 1.5), 입사각 0~89°, 633 nm (그림3, 브루스터각 56.3°) |
  | 엘립소메트리 배경이론 2편 `ellipsometry-polarization-mueller-matrix` | 기본 상태(Si 위 SiO2 300 nm). 이 글은 시편 예가 없다 |
  | 엘립소메트리 배경이론 3편 `ellipsometry-thin-film-multilayer-reflectance` | Si(3.88−0.02j) 위 SiO2(1.46), 633 nm, 70°, 두께 0~600 nm (주기 283.2 nm) |
  | 타원계측기 1편 `ellipsometer-oblique-rotating-element` | Si(3.882−0.019j) 위 SiO2(1.457) 2 nm, 632.8 nm, 입사각 0~89° |
  | 최적화 방법론 1편 `optimization-gradient-descent` | Si(3.9−0.02j) 위 SiO2(1.46) 1490 nm, 450~750 nm 300점, 수직 입사(`_code/…/reflectance_model.py`) |
  | 파동광학 배경이론 1편 `wave-optics-interference` | 공기 중 물막(n = 1.33), 589 nm, 수직 입사, 두께 0~600 nm (그림5(a)) |

  새 글 셋(타원계측기 1편·최적화 1편·파동광학 1편)은 `related`에도 더해 `/tools/` 목록과 `subjectOf`에 함께 나오게 한다.
- **E4 검증**: 빌드 + htmlproofer, 여섯 편 ko/en에 한 줄이 첫 `##` 앞에 한 번씩만 있는지, 다른 글에는 없는지, 링크의 계산기
  상태가 글의 수치를 재현하는지(`test_ui.mjs`처럼 커널로 계산해 본문 수치와 대조), 브라우저에서 눈으로.
- **E5 기록**: 신청서 `.audit/E-post-links.md`. 이정표가 아니다(D 다음 두 번째 단계, 되돌리기 쉽다).

## E 진행 (2026-12-14, 윈도우) — E1~E5 끝

한 줄이 여섯 편 × 한·영 열두 쪽에만, 쪽마다 한 번, 도입 끝에 들어갔다. `check_post_links.mjs` 14항목 통과, htmlproofer 오류 0,
브라우저(다크·라이트)에서 모양과 링크 동작을 보았다. 아이콘은 도구 데이터의 아이콘을 쓴다.

**찾은 것 — 글 정정 후보(고치지 않았다)**: 엘립소메트리 배경이론 3편의 "100 nm와 383.2 nm가 (41.21°, 79.53°)로 똑같다"는
반올림한 주기를 더한 값이다. 정확한 주기 283.247 nm로는 383.247 nm에서 같고, 383.2 nm에서는 Ψ = 41.18°다. 고치려면
fact-check-post 절차로 승인받는다(한·영 둘 다).

**다음 단계 후보**: 두 번째 도구(두께 피팅이 이 계산기와 최적화 시리즈를 잇는다), 검색어에 걸린 글의 제목·설명. E가 D 다음
두 번째 단계라, 그다음 단계가 감사 규칙상 이정표(마지막 감사 뒤 세 번째)에 걸리는지는 C·B·A 감사가 아직 없어 따로 물어야 한다.

---

# 단계 F — 두 번째 도구: 박막 두께 피팅 (2026-12-14)

**사용자 결정(2026-12-14)**: "감사는 계속 미루고 두께 피팅 도구로 진행해". D·E 다음 세 번째 단계라 감사 규칙으로는
이정표지만, 사용자가 감사를 계속 미루기로 했다. NEXT 줄에 그대로 적고 신청서만 쌓는다.

## 왜

계산기는 순방향(구조 → 신호)만 한다. 측정하는 사람이 실제로 원하는 것은 그 반대, 신호 → 두께다. 최적화 방법론 1~5편이
바로 이 역문제(같은 1490 nm 합성 데이터)를 다루는데, 글에서 손으로 해 보는 곳이 없다. 피팅 도구가 계산기와 최적화
시리즈를 잇는다.

## 어떻게

- **F1 코어** `assets/js/tools/thickness-fit.js` (DOM 없음, `thin-film.js` 커널을 그대로 쓴다)
  - 표 읽기: 쉼표·탭·세미콜론·공백, 머리줄 자동 인식, `#` 줄 건너뜀. 열 고르기(머리 이름으로 짐작, 계산기 CSV 인식).
  - 모드: 반사율 R(s·p·무편광 평균), 타원계측량 Ψ·Δ(Δ 잔차는 ±180°로 감는다). 축은 파장(입사각 고정)이나 입사각(파장 고정).
  - 자유 변수: 박막 두께, 상수 박막의 n·k, Cauchy 박막의 A·B. 주위 매질·기판은 고정.
  - 전역 단계: 첫 자유 두께를 격자로 훑어(간격은 무늬 주기의 1/12 이하, 최대 2001점) 국소 최소 상위 여섯 곳과 사용자의
    초기값에서 LM을 각각 출발 → 가장 작은 SSR. 두 번째로 좋은 다른 해의 SSR 비가 1.5 아래면 모호하다고 알린다.
  - LM: Marquardt 대각 척도, 이득비로 μ 조정(Madsen 2004), 중심차분 야코비안. 두께는 0 아래로 내려가지 않게 묶는다.
  - 불확도: $$s^2 (J^T J)^{-1}$$, $$s^2 = \mathrm{SSR}/(N-p)$$. 상관 행렬. 잔차가 노이즈뿐이라는 가정을 화면과 문서에 적는다.
- **F2 화면** `assets/js/tools/thickness-fit-ui.js`
  - 붙여넣기 칸과 파일 고르기(브라우저 안에서만 읽는다, 업로드 없음), 예제 단추.
  - 구조 편집(층마다 "맞춤" 표시), 훑을 두께 범위, 피팅 단추.
  - 결과: 값 ± σ 표, 잔차 크기, 모호성 알림, 그래프 셋(데이터와 피팅, 잔차, 두께에 따른 SSR 지형), CSV, 설정 링크(데이터는 넣지 않는다).
  - `?example=sio2-1490`이면 최적화 1~5편의 합성 데이터를 연다. 쿼리 없이 열면 그 예제로 시작한다.
  - 스타일은 `tools.css`를 다시 쓰고 필요한 것만 덧붙인다. 계산기 파일(`thin-film*.js`)은 고치지 않는다.
- **F3 쪽** `_tools/thickness-fit.md`·`-en.md` — 쓰는 법, 식(SSR, LM, 공분산), 검증, 한계, 관련 글, 인용.
  `_data/tools.yml`에 공개 항목을 더하고, 최적화 1~5편을 `in_posts`로 잇는다. 1편은 계산기에서 피팅 도구로 옮긴다
  (훅이 한 글에 한 도구만 쓴다).
- **F4 검증** `_code/tools/thickness-fit/`
  - `make_example.py`: 1편 `generate_figures.py`와 같은 seed·식으로 예제 CSV를 만든다(`assets/files/tools/thickness-fit/`).
  - `cross_check.py`: 독립 경로(numpy 전달행렬 + scipy `least_squares`)로 기준 사례 셋(R 단층, Ψ·Δ Cauchy, R 2층)의
    해와 σ를 `reference.json`에 낸다.
  - `test_fit.mjs`: 코어가 기준값을 되찾는지, 예제가 글의 1490.12 nm를 내는지, 모호성 알림이 단일 파장에서 켜지는지.
  - `test_ui.mjs`: DOM 대역 위에서 화면이 끝까지 그려지는지, 링크 왕복.
  - 빌드 + htmlproofer, 브라우저 확인.
- **F5 기록**: 신청서 `.audit/F-thickness-fit.md`, NEXT 줄(감사 계속 미루기), repos.yaml, kickoff README.

## F 진행 (2026-12-14, 윈도우) — F1~F4 끝, F5 기록 중

- **코어가 독립 경로와 맞는다.** 사례 셋(예제 R, Ψ·Δ Cauchy 세 값, 무편광 R 2층)에서 해의 차이가 σ의 1e-5 이하, σ 차이 0.001 % 미만,
  SSR 상대 차 1e-9 이하. 예제는 1490.122 ± 0.079 nm(글 1490.12), 이웃 골짜기 1293.12·1688.55 nm의 J = 0.867·1.059(4편과 같다),
  노이즈 바닥 J = 0.002386(5편 표의 2.386e-03과 같다). `test_fit.mjs` 39항목, `test_ui.mjs`, `check_post_links.mjs`(새, 12항목) 통과.
- **계획과 달라진 것**
  - LM 이 훑은 범위 밖(666 nm)으로 나가는 것을 시험에서 보고, 훑은 두께를 범위 안에 묶었다. 해가 범위 끝에 붙으면 알린다(4편의
    "탐색 범위를 묶어 두면 이탈이 막힌다"와 같은 처리).
  - 모호성: SSR 비만으로는 노이즈 없는 데이터에서 뜻이 없어(두 해 모두 0 근처), 두 해 모두 잔차 RMS 1e-6 아래면 모호하다고 본다.
  - 계산기 쪽 `check_post_links.mjs`의 최적화 1편 점검(파이썬 기준값 셋)을 피팅 도구 쪽 점검으로 옮겼다. 1편 링크가 이 도구로 갔기 때문이다.
  - `tools.css`에 `.tkf-*` 규칙을 더했고, 새 쪽은 `tools.css?v=2026-12-14`로 부른다. Chirpy 의 캐시 우선 Service Worker 가 옛
    `tools.css`를 계속 내주는 것을 브라우저에서 보았다(파일 고르기 단추가 날것으로 보였다). 계산기 쪽은 새 규칙이 필요 없어 그대로 둔다.
- **브라우저에서 고친 것**: 실제 DOM 의 `replaceChildren(null)`이 글자 "null"을 넣었다(시험 대역은 null 을 걸러 놓쳤다 → 대역을 브라우저처럼
  고치고 점검 항목을 더했다). 체크 상자 노드를 설명 글로 받아 "[object Object]"가 되던 것. 층 카드 사이 간격, 로그 눈금 표기, 데이터 점을 선 위에.
- **확인**: production 빌드, htmlproofer 552쪽 오류 0. 링크 한 줄이 최적화 1~5편 한·영 열 쪽에 한 번씩, 첫 `<h2>` 앞. 새 쪽의 WebApplication
  JSON-LD(subjectOf 5), hreflang 짝, sitemap 두 줄, llms.txt 한 줄, `/tools/`와 첫 화면 카드. Chrome: 예제 1490.122 ± 0.079, Ψ·Δ 붙여넣기 300 nm,
  375 px 폭에서 옆 넘침 없음(문서 폭 358), 영문 쪽.

# 단계 G — 라이트·다크 단추와 PWA 캐시 끄기 (2026-12-14)

사용자 요청(2026-12-14 채팅): "PWA 캐시 끄기로 진행해 그리고 사이트가 어두침침한데 라이트모드 다크모드 선택가능하도록 하자".
질문 창에서 고른 것: 기본 모드는 **운영체제 따르기(지금 그대로)**, 단추 자리는 **위 막대, 검색 옆**. 감사는 계속 미룬다(12-14 결정).

## 왜

- Chirpy 는 운영체제가 다크면 다크로 그린다. 모드 메뉴가 사이드바 맨 아래 작은 아이콘 하나라 사용자도 찾지 못했다.
- Chirpy 의 Service Worker 는 캐시 우선이다. 한 번 받은 파일을 계속 내주어, 단계 F 에서 옛 `tools.css`가 보였고
  옛 주소에서 넘어온 방문자에게도 옛 화면이 남는다. 오프라인 읽기는 이 블로그에 쓸모가 적다.

## 어떻게

- **G1 PWA** `_config.yml`의 `pwa.cache.enabled`를 `false`로. `pwa.enabled`(설치 가능)는 둔다. 끄면 `swconf.js`가
  `{ purge: true }`가 되어, 새 서비스 워커가 활성화될 때 캐시를 모두 지우고 그 뒤로는 네트워크만 쓴다.
  `pwa.enabled`까지 끄면 `app.min.js`가 나가지 않아 이미 깔린 옛 서비스 워커를 바꿀 길이 없다.
- **G2 단추** 테마의 `_includes/topbar.html`을 저장소로 복사해 `#search-trigger`와 `<search>` 사이에 `#mode-switch`를 넣는다.
  누르면 `Theme.update(반대 모드)`(기억됨), 사이드바 메뉴의 선택 표시도 맞춘다. 아이콘은 CSS 가 `data-bs-theme`으로 고른다
  (라이트면 달, 다크면 해). 넓은 화면은 검색 칸 바로 왼쪽, 좁은 화면은 검색 단추 오른쪽, 좁은 화면에서 검색을 펼치면 숨긴다.
  `theme_mode`가 고정이면 단추를 내지 않는다(사이드바 메뉴와 같은 조건).
- **G3 확인** `_code/site/mode-and-pwa/check_mode_pwa.mjs`(헤드리스 Edge, CDP): 옛 캐시 서비스 워커가 깔린 재방문자를 흉내 내
  새 빌드로 바꾼 뒤 캐시가 비는지, 단추의 동작·배치. 빌드 + htmlproofer.
- **G4 기록** 신청서 `.audit/G-mode-pwa.md`, NEXT 줄, repos.yaml, kickoff README.

## G 진행 (2026-12-14, 윈도우) — G1~G3 끝

- **캐시**: 빌드의 `swconf.js`는 `const swconf = { purge: true };`. 옛 서비스 워커가 깔린 프로필에서 새 빌드로 오면 새 서비스 워커가
  대기하고, 창을 모두 닫았다 다시 오면 활성화되며 `chirpy-old` 캐시가 사라진다(`caches.keys()` 빈 배열). 창을 닫기 전에는 Chirpy 의
  "새 버전" 알림이 뜨고, 누르면 바로 바뀐다.
  - `register=false`라는 글자는 `app.min.js`에서 참으로 읽혀 서비스 워커를 등록한다. 그래서 등록 해제가 아니라 "캐시를 비우는
    서비스 워커로 교체"가 일어난다. 결과는 같다(캐시 없음, 네트워크만).
- **단추**: 기본 시스템(저장 없음), 누르면 반대 모드로 바뀌고 저장, 다시 열어도 유지, 사이드바 메뉴 선택 표시가 따라감, 사이드바에서
  "시스템"을 고르면 저장이 지워짐. 1440 px 폭에서 검색 칸 왼쪽 4 px, 375 px 폭에서 맨 오른쪽(문서 폭 375 = 창 폭), 검색 펼치면 숨김.
  한·영 라벨, 도구 쪽. 552쪽 모두에 단추.
- **계획과 달라진 것**
  - 아이콘을 채운 꼴(`fa-solid`)로 했다. 사이드바와 같은 `fa-regular fa-sun`은 작게 보면 톱니바퀴(설정)로 읽혔다.
  - 연결된 Chrome 이 맥에 있어 이 PC 의 로컬 빌드를 열 수 없었다. 이 PC 의 Edge 를 헤드리스로 CDP 로 몰았다.
  - 시험의 함정: 파이썬 정적 서버는 수정 시각만 비교해, 옛 판 `swconf.js`가 새 판보다 나중에 쓰이면 304 를 내 서비스 워커가 갱신되지
    않았다. Pages 는 ETag 로 비교한다. 스크립트가 새 판의 시각을 지금으로 맞춘다.
