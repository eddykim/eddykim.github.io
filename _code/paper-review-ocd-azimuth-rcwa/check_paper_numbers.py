"""논문(Choi et al., Solid-State Electron. 200, 108574 (2023))의 표 2·3과 본문 수치를 다시 계산한다.

원값은 논문에 인쇄된 숫자만 옮겼다. 실행: python check_paper_numbers.py
"""

rows = [  # 이름, 45° 원값, 최적각 원값, 논문이 적은 개선률(%)
    ("FinFET Fin (80°)", 0.071, 0.095, 33.80),
    ("FinFET Gate (20°)", 0.175, 0.225, 28.57),
    ("MBCFET SD 실측 (25°)", 0.0112, 0.0123, 9.82),
    ("MBCFET SD 계산 (25°)", 0.0224, 0.0257, 14.73),
]
bad = 0
for name, asis, tobe, paper in rows:
    mine = (tobe / asis - 1) * 100
    ok = abs(mine - paper) < 0.01
    bad += not ok
    print(f"{name:22s} {asis:.4f} -> {tobe:.4f}  다시 계산 {mine:6.2f} %  논문 {paper:6.2f} %  {'OK' if ok else 'X'}")

# 본문: 45°에서 정규화 감도가 실측 0.911, 계산 0.872 (최댓값 = 1)
for name, v, paper in (("실측", 0.911, 9.82), ("계산", 0.872, 14.73)):
    print(f"정규화 값으로 {name}: 1/{v} - 1 = {(1 / v - 1) * 100:.2f} %  (표 원값으로는 {paper} %, 차이는 반올림)")

# 실측과 계산의 원값 비
print(f"원값 비(계산/실측): 45° {0.0224 / 0.0112:.3f}, 25° {0.0257 / 0.0123:.3f}")
# Fin 모듈의 45° 와 최댓값 차이(본문 0.024)
print(f"Fin 최댓값 - 45° 값 = {0.095 - 0.071:.3f}")
raise SystemExit(1 if bad else 0)
