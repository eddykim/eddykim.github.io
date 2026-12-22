# CLAUDE.md — 블로그 레포 운영 규칙

이 레포는 GitHub Pages(Jekyll) 기반 기술 블로그입니다.

- **새 글 작성** 요청 → `.claude/skills/write-post/SKILL.md`의 워크플로우를 따르세요.
- **기존 글 교정·영문판 작업** 요청 → `.claude/skills/revise-post/SKILL.md`를 따르세요.
- **자료 조사·논문/특허 수집** 요청 → `.claude/skills/research-sources/SKILL.md`를 따르세요.
- **기존 글에 웹 이미지(실물 사진·도판) 보강** 요청 → `.claude/skills/add-web-figures/SKILL.md`를 따르세요.
  절대 규칙 4의 예외로, 이미지·캡션·그림 번호·연결 문장만 고칩니다.
- **글의 사실 검증·오류 점검** 요청 → `.claude/skills/fact-check-post/SKILL.md`를 따르세요.
  절대 규칙 4의 예외로, 사용자가 항목별로 승인한 사실 오류와 거기에 딸린 수식·수치·그림만 고칩니다.
- **발행일**은 `.claude/SCHEDULE.md`가 정합니다. 여러 채팅이 동시에 글을 쓰므로, 작성 중인 글은
  날짜 없이 `_drafts/`에 두고 완성된 순서대로 그 표의 빈 슬롯을 받습니다.
- **시리즈 글은 한 편에 한 세션으로 쓴다**(2026-12-15 사용자 지시). 한 편을 푸시까지 마치면
  그 세션은 다음 편을 시작하지 않는다. 다음 편을 이어받을 프롬프트를 응답 맨 끝과
  `.claude/status/HANDOFF.md`에 쓰고 멈춘다(꼴은 `hub/plan/SESSION_HANDOFF.md`의 세로 넘김).
- **시리즈의 다음 편을 시작하는 세션은 계획을 세우기 전에 시리즈 기록부터 읽는다.**
  읽을 것은 메모리의 그 시리즈 항목, 직전 편의 `_references/<slug>/plan.md`,
  직전 편 본문 `## 정리`의 마지막 문단(다음 편 예고), `.claude/SCHEDULE.md`다.
  직전 편에서 정한 용어·기호·코드 위치·데이터 경로를 이어 쓰고, 이미 다룬 내용을 되풀이하지 않는다.

## 절대 규칙 (위반 금지)

1. **사용자의 명시적 확인 없이 `git commit` / `git push`를 실행하지 않는다.**
   "커밋해줘", "푸시해줘", "올려줘" 같은 명시적 지시가 있을 때만 실행한다.
2. **`git push --force`, 히스토리 재작성(rebase, reset --hard)은 절대 하지 않는다.**
3. `_config.yml`, 테마 파일(`_layouts/`, `_includes/`, `_sass/`)은 사용자가 직접 요청하지 않는 한 수정하지 않는다.
4. 기존 포스트를 수정·삭제하지 않는다. 새 포스트 작성이 기본이다.
5. 글 계획(outline) 승인을 받기 전에는 초안 작성을 시작하지 않는다.

## 디렉토리 구조와 저장 경로

```
_drafts/                         # 작성 중인 글 (날짜 없음)
  slug.md, slug-en.md
_posts/                          # 발행일을 받은 포스트 본문 (.claude/SCHEDULE.md)
  YYYY-MM-DD-slug.md
assets/
  img/posts/<slug>/               # 해당 포스트 전용 이미지·미디어
  files/posts/<slug>/             # 다운로드용 첨부 파일 (데이터, PDF 등)
_code/
  <slug>/                         # 포스트에 사용된 전체 코드 (실행 가능한 형태)
_references/                      # 참고자료 보관소 — git 에 올리지 않는다
  <slug>/                         # 해당 포스트가 참고한 논문·데이터·메모
```

`_references/`는 논문 PDF처럼 용량이 크거나 재배포 권한이 없는 자료를 두는 곳이다.
`.gitignore`가 내용물을 제외하고 README 만 추적하며, `_config.yml`의 `exclude`에도
들어 있어 사이트에 게시되지 않는다. 커밋 대상으로 삼지 말 것.

- `slug`는 영문 소문자와 하이픈만 사용 (예: `snapshot-ellipsometry-intro`)
- 포스트 파일명(`_posts/`)에만 날짜를 붙이고, `assets/`와 `_code/`의 slug 폴더명에는 날짜를 붙이지 않는다.
- 포스트 하나에 딸린 자산은 반드시 같은 slug 폴더에 모아 저장한다.
- 이미지 삽입은 상대 경로가 아닌 루트 기준 경로 사용:
  `![설명](/assets/img/posts/slug/figure1.png)`

## Front matter 템플릿

```yaml
---
layout: post
title: "포스트 제목"
date: YYYY-MM-DD HH:MM:SS +0900
categories: [대분류, 소분류]  # categories.yaml 참고, 소분류 없으면 대분류만
tags: [태그1, 태그2]        # 소문자, 3~6개
description: "검색·미리보기용 한 줄 요약 (80자 이내)"
image: /assets/img/posts/slug/thumbnail.png   # 있을 경우만
---
```

카테고리 체계는 `categories.yaml`이 단일 출처(source of truth)다. 대분류·소분류·분류별 질문 세트가
여기 정의되어 있으며, 새 대분류를 추가할 때는 `categories.yaml`의 `fallback.new_category_checklist`를
거쳐 사용자 승인 후 이 파일에 반영한다. 분류 판단·질의응답 절차는
`.claude/skills/write-post/SKILL.md`를 따른다.

## 글 스타일

- 언어: 한국어 본문 + 기술 용어는 영문 병기 (예: "후초점면(back focal plane, BFP)")
- 어조: 평서문("~이다"), 과장 없이 담백하게
- 구조: 도입(왜 이 주제인가) → 본문(번호를 붙인 소제목 `##`, 물음표 없음) → `## 정리`(다음 편 예고는
  이 절의 마지막 문단) → `## 참고자료`
- 형식: 캡션은 `_그림N. 완결된 문장._`, 영문판은 `_Fig N. …_`이고 본문 참조도 `Fig N`으로 쓴다
  (`Figure N`, `Fig. N`은 쓰지 않는다). 숫자와 단위는 띄운다(`1540 nm`, `35 %`). 굵은 글씨는 용어를
  처음 정의할 때만, 줄표(—)는 제목에만 쓴다. 점검은
  `python .claude/skills/revise-post/scripts/formatcheck.py check`
- 분량 기준: 일반 포스트 1,500~3,000자, 튜토리얼은 코드 포함 유동적
- 수식은 MathJax 문법 (`$...$`, `$$...$$`)
- 코드는 언어 지정 코드 블록 사용. **30줄이 넘는 코드는 본문에 전부 넣지 말고**
  핵심 부분만 발췌하고 전체는 `_code/slug/`에 저장 후 링크한다.
- 참고자료는 글 말미에 "참고자료" 섹션으로 출처(제목, 링크) 명시
- 외부 자료의 문장을 그대로 옮기지 않는다. 반드시 자신의 문장으로 재구성한다.

## 영문판 작성 (jekyll-polyglot)

한국어가 기본 언어이며 루트(`/posts/...`)를 쓴다. 영문판은 `/en/posts/...`에 생성된다.
기존 한국어 URL은 바뀌지 않는다.

- **번역이 없는 한국어 글은 아무것도 손대지 않는다.** `_config.yml`의 defaults가
  `lang: ko`와 `lang-exclusive: ["ko"]`를 자동으로 넣어 `/en/`에 노출되지 않게 한다.
- **영문판을 새로 쓸 때**는 파일명을 `YYYY-MM-DD-<slug>-en.md`로 하고 front matter에
  아래 네 줄을 반드시 넣는다.

```yaml
lang: en
lang-exclusive: ["en"]          # 빠뜨리면 기본값 ko가 남아 /en/ 에서 사라진다
permalink: /posts/<slug>/       # 파일명의 -en 접미사가 URL에 새지 않게 고정
page_id: <slug>                 # 한국어판과 짝을 맺는 식별자
```

- **그리고 한국어 원문에도 같은 `page_id: <slug>` 한 줄을 추가한다.** 이게 있어야
  두 글이 서로의 번역본으로 인식되어 hreflang이 붙는다. 없으면 검색엔진이 두 글을
  중복 콘텐츠로 보고 서로 순위를 깎는다.

`_includes/metadata-hook.html`이 `page.available_languages`를 보고 hreflang을 자동 생성하므로
직접 손댈 일은 없다. canonical은 jekyll-seo-tag가 담당하므로 polyglot의 `I18n_Headers`
태그는 쓰지 않는다 (쓰면 canonical이 중복된다).

## 커밋 컨벤션

- 포스트 추가: `post: <포스트 제목>`
- 포스트 수정: `fix(post): <slug> — 수정 내용 한 줄`
- 자산만 추가: `assets: <slug> 이미지/코드 추가`
- 커밋 전 반드시 `git status`와 `git diff --stat`을 사용자에게 보여주고 확인받는다.
- 커밋 대상 파일은 개별 지정한다 (`git add <파일>...`). `git add -A` 금지.
