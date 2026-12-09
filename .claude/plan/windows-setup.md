# 윈도우 데스크톱 작업 환경 (2026-11-15 정비)

2026-11-15부터 이 저장소는 맥이 아니라 윈도우 데스크톱(Youngjoons-Desktop)에서 진행한다
(`hub/config/repos.yaml`의 `host: remote`). 아래는 그날 실제로 돌려서 통과한 명령이다.

## 설치된 것

| 무엇 | 버전 | 위치 |
|---|---|---|
| Ruby + MSYS2 DevKit | 3.4.11 (CI의 `ruby-version: 3.4`와 같다) | `C:\Ruby34-x64` |
| MSYS2 UCRT64 툴체인 + libcurl | — | `C:\Ruby34-x64\msys64\ucrt64` |
| Node.js LTS | 26.13.1 | `C:\Program Files\nodejs` |
| Python | 3.14.3 (`python`, `python3` 둘 다 됨) | 기존 |
| gem 65개 | Bundler 4.0.20 (Gemfile.lock 기준) | `vendor/bundle` (`.bundle/config`) |

## 새 PC에서 처음부터 (PowerShell)

```powershell
# 1. Ruby 3.4 + DevKit, Node LTS
winget install --id RubyInstallerTeam.RubyWithDevKit.3.4 -e --scope user --silent --accept-package-agreements --accept-source-agreements
winget install --id OpenJS.NodeJS.LTS -e --silent --accept-package-agreements --accept-source-agreements

# 새 창을 열거나 PATH를 다시 읽는다
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')

# 2. 네이티브 gem을 빌드할 MSYS2 툴체인
ridk install 3

# 3. htmlproofer(typhoeus/ethon)가 쓰는 libcurl.
#    ethon은 'libcurl'이라는 이름만 찾으므로 libcurl.dll 사본을 둔다
ridk exec pacman -S --noconfirm --needed mingw-w64-ucrt-x86_64-curl
Copy-Item C:\Ruby34-x64\msys64\ucrt64\bin\libcurl-4.dll C:\Ruby34-x64\msys64\ucrt64\bin\libcurl.dll

# 4. 저장소에서
cd "C:\Users\eddy\Yjedward.kim Dropbox\Kim Youngjoon\Repository\eddykim.github.io"
git config --local core.fileMode false    # 윈도우에서 실행 권한(755→644) 잡음을 끈다
bundle install
```

### 맥에서 만든 gem 실행 파일 (한 번만)

`vendor/bundle`은 Dropbox로 맥과 같이 쓴다. 맥이 만든 `vendor/bundle/ruby/3.4.0/bin/*`에는
`.bat`이 없어서 윈도우의 `bundle exec jekyll`이 `command not found: jekyll`로 실패한다.
RubyGems가 윈도우에서 만드는 것과 같은 한 줄짜리 `.bat`을 더해 두었다(맥 쪽 파일은 그대로).
새 gem이 실행 파일을 더하면 다시 돌린다 (Git Bash):

```bash
cd vendor/bundle/ruby/3.4.0/bin && for f in *; do case "$f" in *.bat) continue;; esac; \
  [ -e "$f.bat" ] || printf '@ECHO OFF\r\n@ruby.exe "%%~dpn0" %%*\r\n' > "$f.bat"; done
```

## 검증 명령

빌드 결과는 **Dropbox 밖(`C:\tmp`)**에 쓴다. 저장소 안의 `_site`는 Dropbox 동기화가 잡고 있어
`tools/test.sh`의 `rm -rf _site`가 `Device or resource busy`로 실패한다.

```powershell
# 사이트 빌드 (약 50초) + htmlproofer (약 16초)
$env:JEKYLL_ENV = 'production'
bundle exec jekyll b -d C:/tmp/eddykim_site
bundle exec htmlproofer C:/tmp/eddykim_site --disable-external --ignore-urls "/^http:\/\/127.0.0.1/,/^http:\/\/0.0.0.0/,/^http:\/\/localhost/"
```

- htmlproofer 경로는 **슬래시(`C:/...`)**로 쓴다. 역슬래시면 글롭이 아무것도 못 찾고
  `Ran on 0 files!`인 채로 "성공"한다. 파일 수를 꼭 본다.
- 2026-11-15 결과: 빌드 통과, htmlproofer 424쪽·내부 링크 1,464개 통과.

```powershell
# 로컬 미리보기 (렌더링을 눈으로 볼 때)
bundle exec jekyll s -l -H 127.0.0.1 -d C:/tmp/eddykim_serve

# 계산기 자동 점검
node _code/tools/thin-film-calculator/test_kernel.mjs
node _code/tools/thin-film-calculator/test_ui.mjs
```

두 `.mjs`는 동적 `import()`에 윈도우 경로(`C:\...`)를 그대로 넘겨 `ERR_UNSUPPORTED_ESM_URL_SCHEME`로
죽었다. `pathToFileURL(...).href`로 고쳐 맥·윈도우 둘 다 돈다(2026-11-15). 결과는 11-08 기록과 같다
(Ψ·Δ 최대 오차 2.2e-9 도).

## 맥 전용이라 여기서는 다르게 하는 것

| 맥 | 윈도우 |
|---|---|
| `dig +short A edkim.dev @1.1.1.1` | `Resolve-DnsName edkim.dev -Type A -Server 1.1.1.1` 또는 `nslookup -type=A edkim.dev 1.1.1.1` |
| `ssh winpc` (무거운 계산) | 이 PC가 그 장비다. `D:\repo_ptycho`에서 바로 돌린다 |
| `taskpolicy -b` | 없음. 무거운 계산은 `start /low` 또는 작업 관리자에서 우선순위를 낮춘다 |
| 키체인 | Windows 자격 증명 관리자. 비밀을 파일로 두지 않는 규칙은 그대로 |
| `~/Library/CloudStorage/OneDrive-Personal/Documents/Research Library` (fact-check-post) | 이 PC의 OneDrive 경로를 확인해서 쓴다 |
| `~/.claude/skills/fact-check` (공통 스킬) | 이 PC에는 없다. 원본 `hub/skills/fact-check/`를 직접 읽는다 |

## 알아 둘 것

- `vendor/bundle`(약 270 MB)이 Dropbox 안에 있어 동기화된다. git은 무시하지만 Dropbox는 무시하지 않는다.
  맥 gem(`*-arm64-darwin`)과 윈도우 gem(`*-x64-mingw-ucrt`)은 플랫폼별 폴더로 나뉘어 함께 있다.
- Gemfile.lock은 바뀌지 않았다. PLATFORMS에 윈도우가 없어도 `bundle install`이 통과했다.
