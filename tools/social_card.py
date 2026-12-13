"""사이트 기본 공유 카드(og:image, 1200x630)를 그린다.

글이나 도구 페이지에 `image`가 없을 때 링크 미리보기에 이 그림이 붙는다
(_config.yml 의 social_preview_image). 2026-12-13 운영 개선 단계 D3.

    python tools/social_card.py            # assets/img/site/social-card.png 를 새로 쓴다

오른쪽 곡선은 장식이지만 실제 계산이다: 실리콘 기판 위 SiO2 박막의 수직 입사 반사율 R(λ),
두께 세 가지. SiO2 는 Malitson(1965) Sellmeier, Si 는 가시광 근사 n = 3.9 + 0.02i 상수.
카드에는 수치를 적지 않는다.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img" / "site" / "social-card.png"

# 윈도우·맥 어느 쪽에서 돌려도 한글이 나오게 있는 글꼴을 고른다.
FONT_CANDIDATES = {
    "regular": [
        "C:/Windows/Fonts/malgun.ttf",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    ],
    "bold": [
        "C:/Windows/Fonts/malgunbd.ttf",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    ],
}

INK = "#1f2328"
MUTED = "#57606a"
BG = "#f6f6f3"
ACCENT = "#2a6f97"
CURVES = ["#2a6f97", "#c0504d", "#4f8a3c"]


def font(kind: str) -> font_manager.FontProperties:
    for p in FONT_CANDIDATES[kind]:
        if Path(p).exists():
            return font_manager.FontProperties(fname=p)
    raise SystemExit(f"한글 글꼴을 찾지 못했다: {FONT_CANDIDATES[kind]}")


def n_sio2(lam_um: np.ndarray) -> np.ndarray:
    """Malitson 1965, 용융 실리카 Sellmeier."""
    l2 = lam_um**2
    return np.sqrt(
        1
        + 0.6961663 * l2 / (l2 - 0.0684043**2)
        + 0.4079426 * l2 / (l2 - 0.1162414**2)
        + 0.8974794 * l2 / (l2 - 9.896161**2)
    )


def reflectance(lam_nm: np.ndarray, d_nm: float) -> np.ndarray:
    """공기 / SiO2(d) / Si, 수직 입사."""
    n0, n1, n2 = 1.0, n_sio2(lam_nm / 1000), 3.9 + 0.02j
    r01 = (n0 - n1) / (n0 + n1)
    r12 = (n1 - n2) / (n1 + n2)
    beta = 2 * np.pi * n1 * d_nm / lam_nm
    r = (r01 + r12 * np.exp(2j * beta)) / (1 + r01 * r12 * np.exp(2j * beta))
    return np.abs(r) ** 2


def main() -> None:
    reg, bold = font("regular"), font("bold")
    fig = plt.figure(figsize=(12, 6.3), dpi=100, facecolor=BG)

    # 왼쪽: 글
    fig.text(0.06, 0.80, "edkim.dev", fontproperties=bold, fontsize=26, color=ACCENT)
    fig.text(0.06, 0.60, "광학 계측 연구노트", fontproperties=bold, fontsize=50, color=INK)
    fig.text(0.06, 0.49, "Optical metrology notes & tools", fontproperties=reg, fontsize=26, color=INK)
    fig.text(0.06, 0.30, "박막 · 타원계측 · 계산 이미징", fontproperties=reg, fontsize=21, color=MUTED)
    fig.text(0.06, 0.23, "전자현미경 · XPS · 영상처리", fontproperties=reg, fontsize=21, color=MUTED)
    fig.text(0.06, 0.09, "Ed Kim", fontproperties=bold, fontsize=20, color=INK)

    # 오른쪽: 박막 반사율 곡선
    ax = fig.add_axes([0.60, 0.16, 0.35, 0.66])
    ax.set_facecolor(BG)
    lam = np.linspace(400, 800, 600)
    for d, c in zip((120, 480, 1100), CURVES):
        ax.plot(lam, reflectance(lam, d), color=c, lw=3.2, alpha=0.95)
    ax.set_xlim(400, 800)
    ax.set_ylim(0, 0.6)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(MUTED)
        ax.spines[s].set_linewidth(1.5)
    ax.set_xlabel("λ", fontproperties=reg, fontsize=22, color=MUTED, labelpad=6)
    ax.set_ylabel("R", fontproperties=reg, fontsize=22, color=MUTED, rotation=0, labelpad=16)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=100, facecolor=BG)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
