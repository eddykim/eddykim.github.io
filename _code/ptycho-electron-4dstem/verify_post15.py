"""15편 본문의 수치를 results15.json 과 물리 상수에서 다시 내고, 본문에 그 글자 그대로 있는지 본다.

  python verify_post15.py [본문 경로]
본문 경로를 주지 않으면 _drafts 를, 없으면 _posts 에서 찾는다. results15.json 은 results15.py 가 만든다.
"""
import glob
import json
import os
import sys

import numpy as np

from stem_core import RUNS, wavelength, sigma

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')


def find_post():
    if len(sys.argv) > 1:
        return sys.argv[1]
    c = glob.glob(os.path.join(ROOT, '_drafts', 'ptycho-electron-4dstem.md')) + \
        sorted(glob.glob(os.path.join(ROOT, '_posts', '*-ptycho-electron-4dstem.md')))
    return c[0]


R = json.load(open(os.path.join(RUNS, 'results15.json')))
text = open(find_post(), encoding='utf-8').read()
bad = 0


def chk(label, s):
    """s 가 본문에 그대로 있는지 본다."""
    global bad
    ok = s in text
    bad += not ok
    print(f"  {'ok ' if ok else 'XX '} {label}: {s}")


def f(x, n):
    return f"{x:.{n}f}"


def mag(d, a, b):
    return float(np.hypot(d[a], d[b]))


print("── 1절 상수")
lam = wavelength(300e3)
chk('300 kV 파장 pm', f(lam * 100, 3))
chk('σ mrad/(V·Å)', f(sigma(300e3) * 1e3, 3))
chk('반각 mrad', f(R['alpha_mrad'], 1))
chk('0.61λ/α Å', f(0.61 * R['lambda_pm'] / 100 / (R['alpha_mrad'] * 1e-3), 2))
chk('패턴당 전자', f(R['counts_mean'], 0))
chk('표준편차', f(R['counts_std'], 0))
chk('최댓값', f(R['max_count'], 0))
print(f"  .. 선량 {R['dose_e_per_A2']:.0f} e/Å² (본문 '2,200 e/Å²쯤')")
vb = R['vproj_blur015']
chk('Sr 0.15 Å 번짐 V·Å', f(vb['Sr'], 0))
chk('한 겹 위상 rad', f(vb['Sr'] * R['sigma'], 2))
print(f"  .. π 를 넘는 겹 수 {np.pi / (vb['Sr'] * R['sigma']):.1f}")

print("── 2절 보정")
chk('검출기 화소 Å⁻¹', f(R['k_alpha'] / R['r_bf'], 4))
chk('원판 반지름 px', f(R['r_bf'], 2))
chk('복원 화소 Å', f(R['dx'], 2))
chk('격자상수 걸음', f(R['a_px'], 2))
chk('걸음 Å', f(R['step'], 3))
chk('회전 °', f(R['theta'], 1))
chk('영역 Å', f(R['field_A'], 1))

print("── 3절 SSB")
chk('C1 Å', f(R['ab_ssb']['C1'], 0) + ' Å')
chk('A1 Å', f(mag(R['ab_ssb'], 'A1a', 'A1b'), 0) + ' Å')

print("── 4절 반-수렴")
for k, it_s in (('b1', '7회'), ('b03', '17회')):
    h = np.array(R['semi'][k])
    print(f"  .. {k}: 정점 {h.max():.3f} ({h.argmax() + 1}회), 20회 {h[19]:.3f}, 60회 {h[-1]:.3f}")
    chk(f'{k} 정점 반복', it_s)
    chk(f'{k} 정점', f(h.max(), 3))
chk('b1 60회', f(R['semi']['b1'][-1], 3))
chk('b03 20회', f(R['semi']['b03'][19], 3))
chk('b03 60회', f(R['semi']['b03'][-1], 3))
chk('잡음 없음 정점', f(max(R['semi']['b03_nf']), 3))
chk('SSB', f(R['semi_ssb'], 3))
chk('iCoM', f(R['semi_icom'], 3))

print("── 4절 자리 통계")
for k in ('real', 'ssb', 'icom'):
    s = R[k + '_sites']
    chk(k + ' 양이온−빈자리', f(s['cat_empty'], 3) if s['cat_empty'] < 1 else f(s['cat_empty'], 2))
    chk(k + ' 산소−빈자리', f(s['O_empty'], 3))
    chk(k + ' se', f(s['O_se'], 1))
chk('격자 맞춤 Å', f(R['real_sites']['a'][0], 2) + ' Å와 ' + f(R['real_sites']['a'][1], 2))
chk('Sr/TiO se', f(R['real_sites']['AB_se'], 2))
chk('SSB 양이온 비', f(R['ssb_sites']['cat_empty'] / R['real_sites']['cat_empty'], 2))
chk('O/양이온 비', f(R['real_sites']['O_empty'] / R['real_sites']['cat_empty'], 2))
vf = R['vproj_fine']
for k in ('Sr', 'TiO', 'O'):
    chk(k + ' 고운 격자', f(vf[k], 0))
    chk(k + ' 번짐', f(vb[k], 0))
pa = R['probe_ab']
chk('프로브 C1', f(pa['C1'], 1))
chk('프로브 A1', f(mag(pa, 'A1a', 'A1b'), 1))
chk('프로브 A2', f(mag(pa, 'A2a', 'A2b'), 0))
chk('프로브 B2', f(mag(pa, 'B2a', 'B2b'), 0))
chk('A2 위상 rad', f(R['A2_phase_at_alpha'], 2))
chk('PtyLab 상관', f(R['ptylab_corr'], 3))
chk('PtyLab se', f(R['ptylab_sites']['O_se'], 1))

print("── 5절 두께 계열")
for k in sorted(R['series'], key=float):
    s = R['series'][k]
    row = (f"| {s['nm']:.1f} | {s['truth_range']:.1f} | {s['ptycho_hist'][-1]:.3f} | {s['ptycho_slope']:.2f} | "
           f"{s['ssb_corr']:.3f} | {s['icom_corr']:.3f} |").replace('-0.', '−0.')
    chk(f'{k}셀 행', row.replace('−0.00 ', '0.00 ').replace('| −0.00 |', '| 0.00 |'))
for t, key in (('9.4 nm', 'ms24'), ('15 nm', 'ms39')):
    c = key[2:]
    v = [R[key][f'{c}_281_{n}'] for n in (1, 4, 8)]
    chk(t + ' 다층 행', f"| {t} | " + ' | '.join(f"{x['last']:.3f} / {x['slope']:.2f}" for x in v) + ' |')
    chk(t + ' 잡음 없음 8층', f(R[key][f'{c}_inf_8']['last'], 3))
    chk(t + ' 열 배 선량 8층', f(R[key][f'{c}_2810_8']['last'], 3))

print("── 5절 실측 두께")
ts = dict((int(t), e) for t, e in R['thick_synth'])
tr = dict((int(t), e) for t, e in R['thick_real'])
chk('합성 0 Å', f(ts[0], 4))
chk('합성 94 Å', f(ts[94], 4))
chk('합성 250 Å', f(ts[250], 4))
chk('합성 골 깊이 %', f((1 - ts[94] / ts[0]) * 100, 1) + ' %')
chk('실측 0 Å', f(tr[0], 5))
chk('실측 130 Å', f(tr[130], 5))
chk('실측 94·180 Å', f(tr[94], 5))
print(f"  .. 180 Å {tr[180]:.5f}, 최솟값과 {(tr[94] / tr[130] - 1) * 100:.3f} %, {(tr[180] / tr[130] - 1) * 100:.3f} %")
chk('실측 골 깊이 %', f((1 - tr[130] / tr[0]) * 100, 1) + ' %')
chk('빈 출발 오차', f(R['cold_err'], 4))
chk('빈 출발 격자', f(R['cold_sites']['a'][0], 2) + ' Å와 ' + f(R['cold_sites']['a'][1], 2))
chk('빈 출발 se', f(R['cold_sites']['O_se'], 1).replace('-', '−'))
w0, w1 = R['warm0_sites'], R['warm130_sites']
chk('130 Å 양이온', f(w1['cat_empty'], 2))
chk('130 Å 산소', f(w1['O_empty'], 2))
chk('130 Å se', f(w1['O_se'], 1))
chk('0 Å 양이온, 산소', f'({w0["cat_empty"]:.2f}, {w0["O_empty"]:.2f})')
chk('실측 최저 오차', f(min(tr.values()), 3))
chk('합성 최저 오차', f(min(ts.values()), 3))

print(f"\n본문에서 못 찾은 값 {bad}개")
sys.exit(1 if bad else 0)
