"""17편 본문의 수치를 results17.json 에서 다시 내고, 본문에 그 글자 그대로 있는지 본다.

  PTY17_RUNS=<결과 폴더> python verify_post17.py [본문 경로] [--en]
본문 경로를 주지 않으면 _drafts 를, 없으면 _posts 에서 찾는다. results17.json 은 results17.py 가 만든다.
표는 줄 전체를 맞추고, 문장 속 수치는 앞뒤 낱말과 함께 맞춘다. 영문판은 --en 을 붙인다(표와 숫자만 본다).
표준 라이브러리만 쓴다.
"""
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
SLUG = 'ptycho-near-field-tomography-bragg'
EN = '--en' in sys.argv
args = [a for a in sys.argv[1:] if a != '--en']
if 'PTY17_RUNS' not in os.environ:
    sys.exit('PTY17_RUNS 를 주세요')


def find_post():
    if args:
        return args[0]
    suf = '-en' if EN else ''
    c = glob.glob(os.path.join(ROOT, '_drafts', f'{SLUG}{suf}.md')) + sorted(glob.glob(os.path.join(ROOT, '_posts', f'*-{SLUG}{suf}.md')))
    return c[0]


R = json.load(open(os.path.join(os.environ['PTY17_RUNS'], 'results17.json'), encoding='utf-8'))
text = open(find_post(), encoding='utf-8').read()
bad = 0


def chk(label, s):
    global bad
    ok = s in text
    bad += not ok
    print(f"  {'ok ' if ok else 'XX '} {label}: {s}")


def f(x, n):
    return f"{x:.{n}f}"


SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')


def sci(x, n=1):
    """1.6×10⁻⁴ 꼴."""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n) >= 10:
        m, e = m / 10, e + 1
    return f"{m:.{n}f}×10⁻{str(-e).translate(SUP)}" if e < 0 else f"{m:.{n}f}×10{str(e).translate(SUP)}"


def sci_rng(lo, hi, n=1):
    """(3.7–5.7)×10⁻⁵ 꼴. 두 값의 지수는 큰 쪽에 맞춘다."""
    e = math.floor(math.log10(abs(hi)))
    return f"({lo / 10 ** e:.{n}f}–{hi / 10 ** e:.{n}f})×10⁻{str(-e).translate(SUP)}"


def row(*cells):
    return '| ' + ' | '.join(cells) + ' |'


def rng(st, n):
    return f(st['min'], n) + '–' + f(st['max'], n)


N = R['nf']
print('── 2절 근접장: 배치')
fd = N['fresnel_det']
chk('검출기 반폭 프레넬 수', f(fd, 0))
assert abs(fd - (N['N'] * N['dx_um'] / 2) ** 2 / (N['wl_um'] * N['z_mm'] * 1e3)) < 1e-6
chk('흔적의 폭', f(N['spread_px'], 0) + (' pixels' if EN else ' 화소쯤'))
chk('전파 교차검증 매끈한 장', sci(N['xcheck_smooth']))
chk('전파 교차검증 확산판', f(N['xcheck_diffuser'] * 100, 0) + ' %')
chk('광자', '1만 개' if not EN else '10,000')
assert N['photons'] == 1e4 and N['n_it'] == 400 and N['step'] == 48 and N['jit'] == 4 and N['n_seeds'] == 3

print('── 2절 근접장: 위치 수 (프로브 앎)')
A = N['A']
for n in ('1', '4', '9', '16', '25'):
    p, d = A['plane'][n], A['diffuser'][n]
    chk(f'위치 {n} 줄', row(n, f(p['err']['mean'], 4), f(p['res']['mean'], 4), f(d['err']['mean'], 4), f(d['res']['mean'], 4)))
chk('평면파 0.35', '0.35')
chk('확산판 4개', f(A['diffuser']['4']['err']['mean'], 2))
chk('확산판 9개', f(A['diffuser']['9']['err']['mean'], 3))
chk('한 장 범위', f(A['plane']['1']['err']['mean'], 2) + '–' + f(A['diffuser']['1']['err']['mean'], 2))
bp, bd = A['plane']['band'], A['diffuser']['band']
chk('평면파 띠 범위', f(min(bp), 2) + '–' + f(max(bp), 2))
chk('확산판 낮은 띠', f(bd[0], 3))
chk('확산판 높은 띠', f(bd[-1], 2))
chk('기울기 안 맞춘 16개', f(A['diffuser']['16']['err_noramp']['mean'], 3))

print('── 2절 근접장: 프로브 모름')
B = N['B']
lab = {'0.25': '참값 + 0.25 rad 섞음', '0.5': '참값 + 0.5 rad 섞음', '1.0': '참값 + 1.0 rad 섞음', '1.5': '참값 + 1.5 rad 섞음',
       '2.0': '참값 + 2.0 rad 섞음', 'empty': '빈 빔', 'flat': '평평한 원판'}
for k in ('0.25', '0.5', '1.0', '2.0', 'empty', 'flat'):
    chk(f'출발 {k} 줄', row(lab[k] if not EN else '', f(B[k]['err']['mean'], 4), f(B[k]['res']['mean'], 4)) if not EN
        else ' | '.join([f(B[k]['err']['mean'], 4), f(B[k]['res']['mean'], 4)]))
chk('출발 1.5 줄', ' | '.join([rng(B['1.5']['err'], 4), rng(B['1.5']['res'], 4)]))
h = B['flat']['hist0']
chk('평평한 출발 50회 잔차', f(h[0], 3))
chk('평평한 출발 400회 잔차', f(h[-1], 3))
ok_max = max(B[k]['res']['max'] for k in ('0.25', '0.5', '1.0'))
fail_min = min(B[k]['res']['min'] for k in ('2.0', 'empty', 'flat'))
chk('성공 잔차 상한', f(math.ceil(ok_max * 1000) / 1000, 3))
chk('실패 잔차 하한', f(math.floor(fail_min * 1000) / 1000, 3))
fails = [B[k]['err']['mean'] for k in ('2.0', 'empty', 'flat')]
chk('실패 오차 범위', f(min(fails), 2) + '–' + f(max(fails), 2))
C = N['C']
for key, lab_ in (('0.5', '0.5 rad'), ('1', '1 rad'), ('pi', 'π rad')):
    c = C[key]
    chk(f'확산판 {key} 줄', row(lab_, f(c['known_err']['mean'], 4), f(c['unknown_err']['mean'], 4), f(c['unknown_res']['mean'], 4)))
chk('약한 확산판 범위', f(C['1']['unknown_err']['mean'], 2) + '–' + f(C['0.5']['unknown_err']['mean'], 2))

print('── 3절 타이코-토모')
T = R['tomo']
chk('지름', str(T['D']) + (' pixels' if EN else ' 화소'))
chk('크라우더', f(T['crowther'], 0) + ('' if EN else '개'))
chk('최대 투영 위상', f(T['max_proj_phase'], 2) + ' rad')
chk('각도 수 표', row('부피 오차' if not EN else 'Volume error', *[f(T['T0'][n], 3) for n in ('23', '45', '90', '180', '360')]))
chk('역투영 교차검증', '10⁻¹⁴')
assert T['xcheck_fbp']['mine_vs_iradon'] < 1e-14 and max(T['xcheck_reg'].values()) < 1e-12
chk('잔차', f(T['res'], 3))
chk('보정 잔차', f(T['res_cal'], 4))
chk('타이코 오차 중앙값', f(T['pty_err_med'], 3))
chk('기울기 상관', f(T['ramp_vs_tilt_corr'], 3))
chk('빔 기울기 rms', f(T['tilt_rms'], 3) + ' rad/')
chk('시편 기울기 rms', f(T['ramp_rms'], 4) + ' rad/')
chk('상수 표준편차', f(T['offset_std'], 3) + ' rad')
g = T['reg']
for k, lab_ in (('ideal', '참 투영 (기준)'), ('raw', '보정 없음'), ('fixed', '상수·기울기 제거'), ('aligned', '상수·기울기 제거 뒤 정렬'),
                ('raw_aligned', '제거 없이 정렬만'), ('shift_aligned', '(참고) 흔들림만 있는 참 투영을 정렬')):
    chk(f'부피 {k} 줄', row(lab_, f(g[k], 3)) if not EN else f(g[k], 3))
chk('평행 이동 안 맞춤', f(T['unreg_aligned'], 3))
chk('정렬 잔차 세로', f(T['align_resid']['dy_rms'], 3) + (' pixels' if EN else ' 화소'))
chk('정렬 잔차 가로', f(T['align_resid']['dx_rms'], 2) + (' pixels' if EN else ' 화소'))
chk('실패 각도 수', str(T['n_fail']) + ('' if EN else '개 각도'))
fa = T['fail_angles']
assert fa == [0.0, 1.0, 2.0, 3.0, 88.0, 89.0, 90.0, 91.0]
chk('실패 각도 범위', '0–3°')
chk('실패 각도 범위 2', '88–91°')
chk('경계 기울기', f(T['max_edge_gradient'], 2) + ' rad')
th = T['thick']
chk('두꺼운 최대 위상', f(th['max_proj_phase'], 1) + ' rad')
chk('감긴 비율', f(th['frac_wrapped'] * 100, 0) + ' %')
chk('감긴 역투영 오차', f(th['reg_wrapped'], 2))

print('── 4절 브래그')
Bg = R['bragg']
chk('섬 크기', f"{Bg['island'][0]}×{Bg['island'][1]}")
chk('간격/화소', f(Bg['setup']['d_px'], 2))
chk('푸아송 비', f(Bg['setup']['nu'], 1))
chk('팽창 위상', f(Bg['true']['max_phase_incl'], 1) + ' rad')
tr = Bg['true']
chk('참 εxx', sci(tr['exx_rms']))
chk('참 εyy', sci(tr['eyy_rms']))
chk('참 εxy', sci(tr['exy_rms']))
kn, un = Bg['known'], Bg['unknown']
chk('앎 잔차', f(kn['res']['mean'], 3))
for i, nm in enumerate(('εxx', 'εyy', 'εxy')):
    chk(f'앎 오차 {nm}', sci(kn['err_oracle'][i]['mean']))
rels = [kn['err_oracle'][i]['mean'] / tr[k] for i, k in enumerate(('exx_rms', 'eyy_rms', 'exy_rms'))]
chk('앎 오차/신호 범위', f(min(rels) * 100, 0) + '–' + f(max(rels) * 100, 0) + ' %')
chk('앎 남은 기울기', sci(kn['ramp_strain']['max']))
assert kn['winding_G1'] == [-1.0] and un['winding_G1'] == [-1.0] and kn['winding_G2'] == [0.0] and un['winding_G2'] == [0.0]
assert abs(tr['winding_G1'] + 1) < 1e-9 and abs(tr['winding_G2']) < 1e-9
chk('감김 −1', '−1번' if not EN else 'winding number is −1')
chk('모름 잔차 범위', rng(un['res'], 3))
chk('모름 균일 변형', sci_rng(un['ramp_strain']['min'], un['ramp_strain']['max']))
for i, nm in enumerate(('εxx', 'εyy', 'εxy')):
    chk(f'모름 기준 영역 {nm}', sci_rng(un['err_ref'][i]['min'], un['err_ref'][i]['max']))
chk('기준 영역 실제 변형', sci(tr['ref_strain_true']))
chk('앎 + 기준 영역 εxy', sci(kn['err_ref'][2]['mean']))
assert max(Bg['xcheck_strain']) < 1e-17 and max(Bg['xcheck_oracle']) < 1e-12
chk('변형률 교차검증', '10⁻¹⁸')
chk('반복 앎', f"({Bg['n_it_known']}" + ('' if EN else '회)'))
chk('반복 모름', f"({Bg['n_it_unknown']}" + ('' if EN else '회)'))

print('── 정리')
chk('정리 0.0098', f(A['diffuser']['16']['err']['mean'], 4))
chk('정리 0.998', f(T['ramp_vs_tilt_corr'], 3))
chk('정리 0.66', f(g['raw_aligned'], 2))
print(f"\n{'모두 맞음' if bad == 0 else f'어긋남 {bad} 건'}")
sys.exit(1 if bad else 0)
