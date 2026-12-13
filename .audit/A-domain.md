---
repo:          eddykim.github.io
stage:         A — 개인 도메인 이전 (edkim.dev)
commits:       6036ed2^..14f9867   # 이 단계의 커밋은 6036ed2(주소)·14f9867(신청서)과 이 줄을 고친 다음 커밋. 사이의 fix(post)·chore 열 개는 다른 세션(글 재정비) 것이라 범위 밖
intent:        .claude/plan/ops-improvement.md "단계 A — 개인 도메인 이전"
date:          2026-12-09
written_by:    Fable 5.2
---

# 감사 신청서: eddykim.github.io 단계 A

한 줄 요약: 블로그의 주소가 `https://edkim.dev`가 되었고, 옛 주소 `https://eddykim.github.io/…`로
들어오면 같은 경로의 새 주소로 넘어간다.

이 단계는 공개 배포라 이정표다. 앞의 두 단계 C(`.audit/C-first-tool.md`)와 B(`.audit/B-landing.md`)를
함께 묶어 받는다. 두 단계의 커밋은 `3c67144` 하나다.

## A. 의도와 범위

- 의도 문서: `.claude/plan/ops-improvement.md`의 "단계 A — 개인 도메인 이전" 표. 원문 그대로 옮긴다.
  1. A1 ~~도메인 이름 결정~~ → **edkim.dev** (완료 2026-11-08)
  2. A2 Cloudflare Registrar에서 `edkim.dev` 등록(연 $12선). DNS도 Cloudflare에 둔다 — 나중에 AI 크롤러 과금·차단을 DNS 층에서 할 수 있다 (사용자)
  3. A3 DNS: apex A 4개 `185.199.108.153` `.109.153` `.110.153` `.111.153` (+ AAAA 4개), `www` CNAME `eddykim.github.io`. Cloudflare 프록시는 **끄고**(DNS only) 시작 — GitHub Pages 인증서 발급이 먼저다 (사용자)
  4. A4 Search Console에 **새 도메인 속성**을 DNS TXT로 미리 추가 (사이트를 옮기기 전에) (사용자)
  5. A5 **A3의 DNS가 퍼진 뒤에** 레포에 `CNAME`(내용 `edkim.dev`) 추가 → GitHub Pages 설정에 도메인 입력 → 인증서 나온 뒤 Enforce HTTPS. 순서를 뒤집으면 사이트가 한동안 닫힌다 (세션+사용자)
  6. A6 `_config.yml`의 `url:`을 `https://edkim.dev`로, 로컬 빌드 + htmlproofer (세션)
  7. A7 이전 직후: 새 속성에 사이트맵 제출, GA4 데이터 스트림 URL 수정, GoatCounter 설정 (사용자)
  8. A8 점검: 구 URL 10개가 301로 새 URL에 닿는지, `/sitemap.xml`·`/license.xml`·`/robots.txt`·hreflang·giscus 댓글 (세션)
- 범위에서 뺀 것: **A4와 A7은 하지 않았다.** 둘 다 사용자 계정(Search Console, GA4, GoatCounter)에서
  사람이 하는 일로 계획에 적혀 있고, 이 세션은 그 계정에 들어가지 않았다. 사용자에게 남은 일로
  알렸다. 빼도 된다는 승인 기록은 없다 — 아직 하지 않은 것이다.
- 계획과 달라진 것:
  - **A3을 사용자 대신 세션이 했다.** 사용자가 Chrome을 연결해 주고 "아홉 줄을 넣어 달라"는 질문에
    "네"로 답했다(2026-12-09, 이 세션의 질문 창).
  - **A5의 GitHub Pages 설정도 세션이 했다.** 같은 질문 창에서 "그것도 해 달라"고 답했다. 연결된
    Chrome이 GitHub에 로그인되어 있지 않아 브라우저 대신 이 PC의 `gh` 명령(계정 `eddykim`)으로 넣었다.
  - **A5의 `CNAME` 파일을 만들지 않았다.** 배포가 GitHub Actions(`actions/deploy-pages`) 방식이라
    저장소의 `CNAME` 파일은 쓰이지 않는다. 주소는 Settings → Pages의 Custom domain 하나가 정한다.
    "DNS가 먼저, Pages 설정은 그 뒤"라는 순서는 지켰다.
  - A6에서 `_config.yml` 말고도 주소 글자가 적힌 곳 넷을 바꿨다: `_tabs/privacy.md`, `_tabs/privacy-en.md`,
    `README.md`, `ads.txt.example`.
- **감사 동안 바꾸지 않을 파일**: `_config.yml`, `_tabs/privacy.md`, `_tabs/privacy-en.md`, `README.md`,
  `ads.txt.example`, `_layouts/home.html`, `assets/css/tools.css`, `assets/css/landing.css`,
  `assets/js/tools/thin-film.js`, `assets/js/tools/thin-film-ui.js`, `_data/tools.yml`, `_data/landing.yml`,
  `index.html`, `sitemap.xml`. 그리고 저장소 밖의 Cloudflare `edkim.dev` 존 레코드와 GitHub Pages 설정.
  - 같은 작업 트리에서 다른 세션이 **글**(`_posts/`)을 고치고 있다(`.claude/plan/post-revision.md`).
    글은 이 단계의 범위가 아니고 이 약속에 들지 않는다. 예약 발행 글은 매일 cron 배포로 계속 나간다.
  - **`commits:` 범위 안에 다른 세션의 커밋 열 개가 끼어 있다**(`7b15755`~`3985557`, 시리즈별 글 형식
    통일과 재정비 계획서). 이 단계와 무관하다. 이 단계의 것만 보려면
    `git show 6036ed2 14f9867`과 그 다음의 `commits:` 고침 커밋을 본다.

## B. 재현 안내

결과 수치는 여기 쓰지 않는다. 방법만 적는다.

1. **환경**: 윈도우 11 데스크톱, PowerShell 5.1과 Git Bash. 빌드 환경은 `.claude/plan/windows-setup.md`
   (Ruby 3.4, `vendor/bundle`). DNS와 HTTP 확인에는 `Resolve-DnsName`(또는 `nslookup`)과 `curl.exe`만
   쓴다. GitHub Pages 설정을 읽으려면 `gh`가 그 저장소를 읽을 수 있는 계정으로 로그인되어 있어야
   한다(읽기만 한다. 감사관은 설정을 바꾸지 않는다). 키는 필요 없다.

2. **DNS** (공개 정보라 누구나 볼 수 있다)
   ```powershell
   foreach ($t in 'NS','A','AAAA') { Resolve-DnsName edkim.dev -Type $t -Server 8.8.8.8 -DnsOnly | Format-Table Name,Type,IPAddress,NameHost }
   Resolve-DnsName www.edkim.dev -Type CNAME -Server 8.8.8.8 -DnsOnly
   Resolve-DnsName edkim.dev -Type A -Server chip.ns.cloudflare.com -DnsOnly   # 권위 서버
   ```
   볼 것: A 넷·AAAA 넷이 기준 3의 값과 같은지, `www`가 `eddykim.github.io`를 가리키는지.
   **프록시가 꺼져 있는지**는 A 레코드가 GitHub 주소(185.199.x.153)로 나오는 것으로 안다. 켜져 있으면
   Cloudflare 주소(104.x, 172.x)가 나온다.

3. **GitHub Pages 설정** (읽기만)
   ```powershell
   gh api repos/eddykim/eddykim.github.io/pages
   ```
   볼 것: `cname`, `https_enforced`, `https_certificate.state`·`domains`·`expires_at`, `build_type`.

4. **옛 주소의 넘김** (기준 8)
   ```powershell
   $paths = '/','/en/','/posts/ellipsometry-electromagnetic-fresnel/','/en/posts/ellipsometry-electromagnetic-fresnel/','/posts/optimization-levenberg-marquardt/','/posts/xps-photoemission-binding-energy/','/en/posts/ptycho-probe-ambiguity-raster-rpie/','/categories/','/about/','/sitemap.xml','/feed.xml','/license.xml','/robots.txt','/assets/img/avatar.jpg'
   foreach ($p in $paths) { "$p -> " + (curl.exe -s -I -o NUL -w "%{http_code} %{redirect_url}" "https://eddykim.github.io$p") }
   ```
   볼 것: 각 줄이 `301 https://edkim.dev<같은 경로>`인지. 넘어간 끝이 200인지는 `-L`을 붙여 본다.
   `http://edkim.dev/`와 `https://www.edkim.dev/`가 `https://edkim.dev/`로 넘어가는지도 같은 꼴로 본다.

5. **새 주소의 내용** (기준 6·8)
   ```powershell
   $h = (curl.exe -s https://edkim.dev/) -join "`n"
   [regex]::Match($h,'<link rel="canonical" href="([^"]+)"').Groups[1].Value
   $sm = (curl.exe -s https://edkim.dev/sitemap.xml) -join ''
   [regex]::Matches($sm,'<loc>').Count; [regex]::Matches($sm,'eddykim\.github\.io').Count
   curl.exe -s https://edkim.dev/robots.txt | Select-String '^Sitemap'
   curl.exe -s https://edkim.dev/license.xml | Select-String 'edkim|github\.io'
   ```
   hreflang은 짝이 있는 글 한 편(`/posts/ellipsometry-thin-film-multilayer-reflectance/`)과 도구 페이지
   (`/tools/thin-film-calculator/`)의 `<link rel="alternate" hreflang=…>`이 `https://edkim.dev/…`인지 본다.
   **첫 화면에는 hreflang이 없다** — 주소를 옮기기 전 공개본에도 없었다(아래 D).

6. **로컬 빌드** (기준 6, CI와 같은 조건)
   ```powershell
   $env:JEKYLL_ENV = 'production'
   bundle exec jekyll b -d C:/tmp/eddykim_site_audit
   bundle exec htmlproofer C:/tmp/eddykim_site_audit --disable-external --ignore-urls "/^http:\/\/127.0.0.1/,/^http:\/\/0.0.0.0/,/^http:\/\/localhost/"
   Get-ChildItem C:/tmp/eddykim_site_audit -Recurse -Include *.html,*.xml,*.txt,*.json | Select-String 'https?://eddykim\.github\.io' | Measure-Object
   ```
   htmlproofer 경로는 슬래시로 쓴다(역슬래시면 `Ran on 0 files!`로 "성공"한다). 파일 수를 본다.
   빌드 결과는 Dropbox 밖에 쓴다(`_site`는 Dropbox가 잡고 있어 지우기가 실패한다).

7. **댓글(giscus)**: `_config.yml`의 `comments.giscus.mapping`과, 공개 글 HTML 안의 giscus 스크립트
   객체에 든 `'data-mapping'` 값을 본다. 속성이 아니라 스크립트가 만드는 객체에 들어 있어
   `data-mapping="…"`으로 찾으면 나오지 않는다(`curl`로 받아 `'data-mapping'`으로 찾는다).
   실제 댓글이 붙어 있는 글이 있는지는 GitHub Discussions에서 본다.

8. **공유 자원과 충돌**: 이 저장소는 매일 cron(`pages-deploy.yml`의 schedule)으로 배포된다. 감사관은
   push하지 않으므로 겹칠 일이 없다. 같은 작업 트리에서 글 재정비 세션이 일하고 있다 — 감사관은
   스냅샷 폴더에서 빌드한다.

9. **알려진 함정**
   - **DNS 음성 캐시**: 레코드를 넣기 전에 물어본 리졸버는 "없음"을 SOA의 음성 TTL(1800초)만큼
     쥐고 있다. 결과가 리졸버마다 다르면 권위 서버(`chip.ns.cloudflare.com`)에 직접 묻는다.
   - **CDN 캐시**: 옛 주소의 첫 화면이 설정 뒤 한동안(10분 남짓) 옛 응답(200)을 냈다. 쿼리를 붙이면
     (`/?x=1`) 캐시를 피해 실제 응답을 볼 수 있다.
   - **PowerShell의 `Invoke-WebRequest -MaximumRedirection 0`**은 301에서 예외를 내 상태 코드를
     읽기 번거롭다. `curl.exe`(PowerShell 별칭 `curl`이 아니라 실행 파일)를 쓴다.

10. **감사관 혼자 할 수 없는 것**: Cloudflare 대시보드의 프록시 표시(회색 구름)를 눈으로 보는 것은
    사용자 계정이 있어야 한다 — 2번의 A 레코드 값으로 대신 판단할 수 있다. Search Console·GA4는
    사용자 계정이다.

## C. 성취 주장

| 기준 # | 판정 | 수치·결과 | 증거 | 잰 때 |
|---|---|---|---|---|
| 1 (A1) | 충족 | `edkim.dev` | 계획 문서 "승인된 것" | 2026-11-08 |
| 2 (A2) | 충족 | Cloudflare Registrar 등록, 만료 2027-11-10, 자동 갱신. NS `chip`·`jillian.ns.cloudflare.com` | `.claude/plan/cloudflare-edkim.dev.png`, B-2 | 2026-11-10 등록, 12-09 확인 |
| 3 (A3) | 충족 | A 넷 `185.199.108~111.153`, AAAA 넷 `2606:50c0:8000~8003::153`, `www` CNAME `eddykim.github.io`. 아홉 줄 전부 DNS only. 1.1.1.1·8.8.8.8 모두 같은 값 | B-2 | 2026-12-09 14:3x |
| 4 (A4) | **미충족** | 하지 않았다. 사람의 일로 남았다 | — | — |
| 5 (A5) | 충족(바꿔서) | `cname: edkim.dev`, 인증서 `approved`(도메인 `edkim.dev`·`www.edkim.dev`, 만료 2027-03-09), `https_enforced: true`. `CNAME` 파일은 만들지 않았다(A절) | B-3 | 2026-12-09 14:4x |
| 6 (A6) | 충족 | `url: "https://edkim.dev"`. 로컬 빌드 36초, htmlproofer 524쪽·내부 링크 1,914개 오류 없음, 빌드 결과에 옛 사이트 주소 0건. CI 실행 48240639047 성공(1분 20초) | `_config.yml`, B-6 | 2026-12-09 |
| 7 (A7) | **미충족** | 하지 않았다. 사람의 일로 남았다 | — | — |
| 8 (A8) | 충족 | 옛 주소 14개 모두 `301 https://edkim.dev<같은 경로>`(첫 화면은 CDN 캐시가 빠진 뒤). 넘어간 끝 셋 모두 200. `http://`·`www`도 `https://edkim.dev/`로 301. 사이트맵 `<loc>` 118개 모두 새 주소, 옛 주소 0. `robots.txt`의 `Sitemap:`과 `license.xml`의 `terms`가 새 주소. 글·도구의 hreflang이 새 주소. 공개 글의 giscus 스크립트가 `'data-mapping': 'pathname'`, `data-repo`는 그대로 | B-4·5·7 | 2026-12-09 15:0x |

- 공개 사이트에서 첫 화면(도구 카드 3, 최신 글 6)과 `/tools/thin-film-calculator/`(그래프 SVG 3, MathJax 33,
  자기점검 `3.43e-16`)가 새 주소로 뜨는 것을 브라우저로 보았다. `/page2/`는 404다.

## D. 제작 과정과 자신 없는 곳

- **11-10에 사용자가 넣던 DNS가 저장되지 않았었다.** 12-09에 Cloudflare 화면을 열어 보니 레코드가
  0 / 200이었다. 사용자는 넣은 것으로 기억하고 있었다. 그래서 이번에는 넣은 뒤 화면의 표와 공개
  리졸버 둘, 권위 서버로 세 번 확인했다.
- **순서.** 사이트를 닫을 수 있는 것은 Pages 설정에 도메인을 넣는 순간이다(그때부터 옛 주소가 새
  주소로 넘어가는데, 새 주소가 어디에도 닿지 않으면 사이트가 닫힌다). DNS 두 리졸버가 모두 맞게
  답한 것을 본 뒤에 넣었다. 넣고 곧바로 `http://edkim.dev/`가 200(GitHub)이었다.
- **`url` 커밋은 HTTPS 강제 뒤에 했다.** canonical과 사이트맵이 `https://edkim.dev`를 가리키기 전에
  그 주소가 인증서를 가진 상태여야 해서다. 인증서는 도메인을 넣고 몇 분 안에 나왔다.
- **자신 없는 곳 — 검색 노출.** 옛 주소의 색인이 새 주소로 옮겨 가는 데는 시간이 걸리고, A4·A7을
  아직 하지 않았다. 1~2주 노출이 흔들릴 수 있다(계획 문서의 위험). 재지 않았다.
- **자신 없는 곳 — 기존 방문자의 PWA 캐시.** 테마의 서비스 워커가 옛 주소에 깔린 브라우저는 옛
  화면을 한동안 볼 수 있다. 시험하지 않았다.
- **자신 없는 곳 — giscus 허용 출처.** giscus 앱에서 출처를 제한해 두었다면 새 주소에서 댓글 창이
  막힐 수 있다. 설정 파일(`giscus.json`)이 저장소에 없어 제한이 없을 것으로 보지만, 새 주소의 글에서
  댓글 창이 실제로 뜨는지는 보지 않았다.
- **첫 화면에 hreflang이 없다.** 주소를 옮기기 전 공개본에도 없었다(`curl`로 확인, 0개). 첫 화면이
  `index.html` 하나로 두 언어를 내기 때문에 `page_id` 짝이 없다. 이 단계의 범위 밖이라 두었다.
- **`.claude/skills/`의 옛 주소 둘**(User-Agent 문자열, 장부 URL 예시)은 그대로다. 하나는 다른 세션의
  미커밋 작업이 있는 파일이다. 301이 있어 동작에는 지장이 없다.

## E. 바뀐 것 지도

| 파일·설정 | 무엇 | 새로 / 고침 |
|---|---|---|
| `_config.yml` | `url`을 `https://edkim.dev`로, 옮긴 날과 넘김 방식을 주석으로 | 고침 |
| `_tabs/privacy.md`, `_tabs/privacy-en.md` | 본문에 적힌 사이트 주소 | 고침 |
| `README.md` | 첫 줄의 사이트 주소 | 고침 |
| `ads.txt.example` | 확인 주소 | 고침 |
| `.claude/plan/ops-improvement.md` | "단계 A 진행 (2026-12-09)" 절 | 고침 |
| `.audit/A-domain.md` | 이 신청서 | 새로 |
| Cloudflare `edkim.dev` 존 (저장소 밖) | A 넷·AAAA 넷·`www` CNAME, 전부 DNS only | 새로 |
| GitHub Pages 설정 (저장소 밖) | Custom domain `edkim.dev`, Enforce HTTPS 켬 | 고침 |

## 보완 기록

| 날짜 | 감사실의 요청 | 고친 곳 | 커밋 |
|---|---|---|---|
| 2026-12-13 | 없음(사용자 결정: 감사 약속 해제) | 다음 단계 D가 약속 파일 `_config.yml`·`sitemap.xml`·`_data/tools.yml`을 고쳤다. 이 단계의 범위 커밋은 그대로이고, 배포본의 `<head>` 메타와 사이트맵 lastmod가 신청서 때와 다르다. 범위 그대로 보려면 `git worktree add <폴더> a8cb7e7`로 받아 빌드한다. 자세한 것은 `.audit/D-search.md` A절 | `1dd4f24` (D 코드), 이 기록은 그다음 커밋 |
