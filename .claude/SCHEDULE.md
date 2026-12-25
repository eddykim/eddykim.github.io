# 포스트 발행 일정표

여러 채팅이 동시에 글을 쓰므로 발행일은 이 파일 하나로 정한다. `_posts/`의 파일명 날짜는
이 표를 따라야 하고, 둘이 어긋나면 이 표가 맞다.

## 규칙

1. **슬롯은 격일 20:00 KST다.** 09-24부터 이어 온 간격이다. 아래 표에 적힌 날짜만 슬롯이며,
   리듬을 바꾸려면 빈 슬롯의 날짜를 고치면 된다.
2. **완성된 순서대로 가장 이른 빈 슬롯을 받는다.** 착수 순서나 시리즈 번호 순서가 아니다.
3. **완성**은 사용자가 본문을 승인했고(write-post 7단계의 완료 신호), 영문판을 함께 낼
   글이면 영문판까지 다 쓴 상태를 말한다. 그림과 코드도 끝나 있어야 한다.
   로컬 검증은 슬롯을 받아 파일명이 정해진 뒤에 한다.
4. 작성 중인 글은 날짜 없이 `_drafts/<slug>.md`에 둔다. 영문판은 `_drafts/<slug>-en.md`다.
   `_posts/`에는 슬롯을 받은 글만 둔다.
5. **본문이 링크한 글보다 앞선 슬롯은 받을 수 없다.** 링크 대상이 아직 게시되지 않았으면
   htmlproofer가 실패해 배포 전체가 막힌다.
6. 오늘 날짜의 슬롯은 받지 않는다. 내일 이후의 빈 슬롯만 받는다. 지나간 빈 슬롯은 버린다.
7. 슬롯을 반납할 때는 행을 비우고 파일을 `_drafts/`로 되돌린다. 뒤의 글을 앞으로 당기지 않는다.

## 슬롯 받는 절차

1. **이 파일을 지금 다시 읽는다.** 다른 채팅이 그사이 슬롯을 가져갔을 수 있다.
   예전에 읽은 내용을 근거로 편집하지 않는다.
2. 링크 대상의 날짜를 확인한다. 아래로 뽑은 slug마다 `_posts/`의 날짜를 보고,
   그보다 뒤이면서 가장 이른 빈 슬롯을 고른다.
   ```bash
   grep -ohE '\]\(/posts/[a-z0-9-]+/' _drafts/<slug>*.md | sort -u
   ```
3. 그 행에 slug, 제목, 한/영, 상태 `미커밋`을 적어 저장한다. 저장 직후 다시 열어
   그 행에 자기 slug만 있는지 확인한다.
4. 파일을 옮기고 날짜를 넣는다.
   - `_drafts/<slug>.md` → `_posts/<날짜>-<slug>.md`, 영문판은 `_posts/<날짜>-<slug>-en.md`
   - 두 파일의 front matter에 `date: <날짜> 20:00:00 +0900`을 넣는다 (있으면 고친다)
   - `ls _posts/ | grep <날짜>`에 자기 파일만 나오는지 확인한다
5. "작성 중" 표에서 자기 행을 지운다.
6. 받은 날짜를 사용자에게 알린다. 이 파일은 포스트와 같은 커밋에 넣고, 푸시한 뒤 상태를
   `푸시됨`으로 바꾼다. 다른 채팅의 행이 함께 커밋되어도 괜찮다.

빈 슬롯이 셋 이하로 남으면 마지막 날짜에서 이틀씩 더해 행을 늘린다.

## 발행 일정

`푸시됨`이면서 날짜가 지난 글은 게시된 것이다. 예약 재빌드가 GitHub 사정으로 4~6시간
늦게 돌기 때문에 실제로는 다음날 새벽에 뜬다. 09-16 이전 글은 `_posts/`에서 본다.

| 날짜 | 요일 | slug | 제목 | 한/영 | 상태 |
|---|---|---|---|---|---|
| 2026-09-24 | 목 | ellipsometer-oblique-rotating-element | 타원계측기(엘립소미터) 1편 | 한·영 | 푸시됨 |
| 2026-09-26 | 토 | ellipsometer-components | 타원계측기 2편 | 한·영 | 푸시됨 |
| 2026-09-28 | 월 | electron-microscopy-why-electrons | 전자현미경 배경이론 1편 | 한·영 | 푸시됨 |
| 2026-09-30 | 수 | imgproc-sampling-noise-model | 계측 영상처리 1편 | 한·영 | 푸시됨 |
| 2026-10-02 | 금 | xps-photoemission-binding-energy | XPS 기초 1편 | 한·영 | 푸시됨 |
| 2026-10-04 | 일 | electron-microscopy-electron-optics | 전자현미경 배경이론 2편 | 한·영 | 푸시됨 |
| 2026-10-06 | 화 | imgproc-convolution-kernels | 계측 영상처리 2편 | 한·영 | 푸시됨 |
| 2026-10-08 | 목 | electron-microscopy-beam-specimen-interaction | 전자현미경 배경이론 3편 | 한·영 | 푸시됨 |
| 2026-10-10 | 토 | ellipsometer-dual-rotating-compensator-mme | 타원계측기 3편 | 한·영 | 푸시됨 |
| 2026-10-12 | 월 | xps-surface-sensitivity-imfp | XPS 기초 2편 | 한·영 | 푸시됨 |
| 2026-10-14 | 수 | imgproc-frequency-domain-filtering | 계측 영상처리 3편 | 한·영 | 푸시됨 |
| 2026-10-16 | 금 | xps-spectrum-structure-satellites | XPS 기초 3편 | 한·영 | 푸시됨 |
| 2026-10-18 | 일 | electron-microscopy-sem-imaging | 전자현미경 배경이론 4편 | 한·영 | 푸시됨 |
| 2026-10-20 | 화 | imgproc-edge-subpixel | 계측 영상처리 4편 | 한·영 | 푸시됨 |
| 2026-10-22 | 목 | xps-quantification-peak-fitting | XPS 기초 4편 | 한·영 | 푸시됨 |
| 2026-10-24 | 토 | ellipsometer-calibration | 타원계측기 4편 | 한·영 | 푸시됨 |
| 2026-10-26 | 월 | electron-microscopy-tem-diffraction-contrast | 전자현미경 배경이론 5편 | 한·영 | 푸시됨 |
| 2026-10-28 | 수 | imgproc-geometric-fitting | 계측 영상처리 5편 | 한·영 | 푸시됨 |
| 2026-10-30 | 금 | xps-thickness-arxps-pitfalls | XPS 기초 5편 | 한·영 | 푸시됨 |
| 2026-11-01 | 일 | electron-microscopy-tem-phase-contrast-ctf | 전자현미경 배경이론 6편 | 한·영 | 푸시됨 |
| 2026-11-03 | 화 | imgproc-phase-hilbert-unwrapping | 계측 영상처리 6편(완결) | 한·영 | 푸시됨 |
| 2026-11-05 | 목 | electron-microscopy-stem-analytical | 전자현미경 배경이론 7편 | 한·영 | 푸시됨 |
| 2026-11-07 | 토 | ellipsometer-channeled-spectroscopic | 타원계측기 5편 | 한·영 | 푸시됨 |
| 2026-11-09 | 월 | ellipsometer-back-focal-plane-micro | 타원계측기 6편(완결) | 한·영 | 푸시됨 |
| 2026-11-11 | 수 | geometric-optics-fermat-eikonal | 기하광학 배경이론 1편 | 한·영 | 푸시됨 |
| 2026-11-13 | 금 | geometric-optics-paraxial-abcd | 기하광학 배경이론 2편 | 한·영 | 푸시됨 |
| 2026-11-15 | 일 | ptycho-computational-imaging-inverse-problem | 계산 이미징과 타이코그래피 1편 | 한·영 | 푸시됨 |
| 2026-11-17 | 화 | geometric-optics-stops-pupils-etendue | 기하광학 배경이론 3편 | 한·영 | 푸시됨 |
| 2026-11-19 | 목 | ptycho-phase-problem-iterative-retrieval | 계산 이미징과 타이코그래피 2편 | 한·영 | 푸시됨 |
| 2026-11-21 | 토 | ptycho-overlap-pie-epie | 계산 이미징과 타이코그래피 3편 | 한·영 | 푸시됨 |
| 2026-11-23 | 월 | geometric-optics-aberrations | 기하광학 배경이론 4편 | 한·영 | 푸시됨 |
| 2026-11-25 | 수 | wave-optics-interference | 파동광학 배경이론 1편 | 한·영 | 푸시됨 |
| 2026-11-27 | 금 | ptycho-probe-ambiguity-raster-rpie | 계산 이미징과 타이코그래피 4편 | 한·영 | 푸시됨 |
| 2026-11-29 | 일 | wave-optics-coherence | 파동광학 배경이론 2편 | 한·영 | 푸시됨 |
| 2026-12-01 | 화 | ptycho-momentum-difference-map | 계산 이미징과 타이코그래피 5편 | 한·영 | 푸시됨 |
| 2026-12-03 | 목 | ptycho-noise-maximum-likelihood | 계산 이미징과 타이코그래피 6편 | 한·영 | 푸시됨 |
| 2026-12-05 | 토 | wave-optics-diffraction | 파동광학 배경이론 3편 | 한·영 | 푸시됨 |
| 2026-12-07 | 월 | ptycho-position-correction-mixed-states | 계산 이미징과 타이코그래피 7편 | 한·영 | 푸시됨 |
| 2026-12-09 | 수 | wave-optics-fourier-imaging | 파동광학 배경이론 4편 | 한·영 | 푸시됨 |
| 2026-12-11 | 금 | ptycho-fourier-ptychography | 계산 이미징과 타이코그래피 8편 | 한·영 | 푸시됨 |
| 2026-12-13 | 일 | wave-optics-gaussian-beams | 파동광학 배경이론 5편 | 한·영 | 푸시됨 |
| 2026-12-15 | 화 | wave-optics-high-na-vector-focusing | 파동광학 배경이론 6편(완결) | 한·영 | 푸시됨 |
| 2026-12-17 | 목 | ptycho-autodiff-multislice | 계산 이미징과 타이코그래피 9편 | 한·영 | 푸시됨 |
| 2026-12-19 | 토 | ptycho-euv-imaging-reflectometry | 계산 이미징과 타이코그래피 10편(완결) | 한·영 | 푸시됨 |
| 2026-12-21 | 월 | ptycho-experimental-fpm | 계산 이미징과 타이코그래피 11편 | 한·영 | 푸시됨 |
| 2026-12-23 | 수 | mac-windows-ssh-setup | 맥에서 집 윈도우 PC로 SSH 접속하기 (잡담) | 한·영 | 푸시됨 |
| 2026-12-25 | 금 | synergy-mac-windows-setup | 맥북과 윈도우 데스크탑을 키보드 하나로 쓰기 (잡담) | 한·영 | 푸시됨 |
| 2026-12-27 | 일 | ellipsometer-snapshot-acse-system | 타원계측기 7편(완결) | 한·영 | 푸시됨 |
| 2026-12-29 | 화 | ptycho-experimental-cpm | 계산 이미징과 타이코그래피 12편 | 한·영 | 푸시됨 |
| 2026-12-31 | 목 | ptycho-experimental-distance-layers | 계산 이미징과 타이코그래피 13편 | 한·영 | 푸시됨 |
| 2027-01-02 | 토 | ptycho-experimental-multispectral | 계산 이미징과 타이코그래피 14편 | 한·영 | 푸시됨 |
| 2027-01-04 | 월 | ptycho-electron-4dstem | 계산 이미징과 타이코그래피 15편 | 한·영 | 푸시됨 |
| 2027-01-06 | 수 | ptycho-deep-learning-4dstem | 계산 이미징과 타이코그래피 16편 | 한·영 | 푸시됨 |
| 2027-01-08 | 금 | paper-review-ocd-azimuth-rcwa | 논문 리뷰 1편 | 한·영 | 푸시됨 |
| 2027-01-10 | 일 | ocd-subwavelength-grating | 광학 임계치수 계측(OCD) 1편 | 한·영 | 푸시됨 |
| 2027-01-12 | 화 | ptycho-near-field-tomography-bragg | 계산 이미징과 타이코그래피 17편 | 한·영 | 푸시됨 |
| 2027-01-14 | 목 | ocd-rcwa-fourier-modes | 광학 임계치수 계측(OCD) 2편 | 한·영 | 푸시됨 |
| 2027-01-16 | 토 | ptycho-phase-unwrapping | 계산 이미징과 타이코그래피 18편(마지막) | 한·영 | 푸시됨 |
| 2027-01-18 | 월 | ocd-rcwa-tm-factorization | 광학 임계치수 계측(OCD) 3편 | 한·영 | 푸시됨 |
| 2027-01-20 | 수 | ocd-profile-staircase | 광학 임계치수 계측(OCD) 4편 | 한·영 | 푸시됨 |
| 2027-01-22 | 금 | ocd-sensitivity-correlation | 광학 임계치수 계측(OCD) 6편 | 한·영 | 푸시됨 |
| 2027-01-24 | 일 | | | | |
| 2027-01-26 | 화 | | | | |
| 2027-01-28 | 목 | | | | |
| 2027-01-30 | 토 | | | | |

## 작성 중

계획 승인(write-post 5단계)을 받으면 여기에 등록하고, 슬롯을 받으면 지운다.
새 글을 계획하기 전에 같은 주제를 다른 채팅이 쓰고 있지 않은지 이 표로 확인한다.

| slug | 글 | 등록일 | 남은 일 |
|---|---|---|---|
| paper-review-sipe-holographic-ellipsometry | 논문 리뷰 2편 (SIPE) | 2026-12-16 | 한국어 초안 검토, 영문판 |
