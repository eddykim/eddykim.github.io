"""두께 피팅 도구의 예제 데이터를 만든다.

최적화 방법론 1~5편이 쓴 합성 측정값을 그대로 다시 만든다. 1편의
_code/optimization-gradient-descent/generate_figures.py 와 같은 순서로 난수를 뽑으므로
값이 비트 단위로 같다.

  · 시료: 공기 / SiO2 (n = 1.46) 1490 nm / Si (3.9 - 0.02i), 수직 입사
  · 파장: 450~750 nm, 300점
  · 노이즈: 표준편차 0.004 의 가우시안, np.random.seed(0)

실행: python make_example.py   (저장소 어디서 돌려도 된다)
"""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "_code" / "optimization-gradient-descent"))

from reflectance_model import reflectance  # noqa: E402

OUT = REPO / "assets" / "files" / "tools" / "thickness-fit" / "sio2-1490-synthetic.csv"


def main():
    np.random.seed(0)
    wavelength_nm = np.linspace(450, 750, 300)
    true_thickness = 1490.0
    noise_std = 0.004
    r_true = reflectance(true_thickness, wavelength_nm)
    r_measured = r_true + np.random.normal(0, noise_std, size=wavelength_nm.shape)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# synthetic reflectance: air / SiO2 (n=1.46) 1490 nm / Si (3.9-0.02i), normal incidence",
        "# noise: gaussian, std 0.004, numpy seed 0 (same data as the optimization series on edkim.dev)",
        "wavelength_nm,R",
    ]
    lines += [f"{w:.6f},{r:.10f}" for w, r in zip(wavelength_nm, r_measured)]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(REPO)}  ({len(wavelength_nm)} rows)")


if __name__ == "__main__":
    main()
