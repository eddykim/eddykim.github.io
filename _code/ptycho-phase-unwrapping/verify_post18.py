"""18편 본문의 수치를 results18.json 에서 다시 내고, 본문에 그 글자 그대로 있는지 본다.

  PTY18_RUNS=<결과 폴더> python verify_post18.py [본문 경로] [--en]
본문 경로를 주지 않으면 _drafts 를, 없으면 _posts 에서 찾는다. results18.json 은 results18.py 가 만든다.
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
SLUG = 'ptycho-phase-unwrapping'
EN = '--en' in sys.argv
args = [a for a in sys.argv[1:] if a != '--en']
if 'PTY18_RUNS' not in os.environ:
    sys.exit('PTY18_RUNS 를 주세요')


def find_post():
    if args:
        return args[0]
    suf = '-en' if EN else ''
    c = glob.glob(os.path.join(ROOT, '_drafts', f'{SLUG}{suf}.md')) + sorted(glob.glob(os.path.join(ROOT, '_posts', f'*-{SLUG}{suf}.md')))
    return c[0]


R = json.load(open(os.path.join(os.environ['PTY18_RUNS'], 'results18.json'), encoding='utf-8'))
text = open(find_post(), encoding='utf-8').read()
bad = 0


def chk(label, s):
    global bad
    ok = s in text
    bad += not ok
    print(f"  {'ok ' if ok else 'XX '} {label}: {s}")


def f(x, n):
    return f"{x:.{n}f}"


def pct(x, n):
    return f(100 * x, n) + ' %'


SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')


def sci(x, n=1):
    """1.6×10⁻⁴ 꼴."""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n) >= 10:
        m, e = m / 10, e + 1
    mm = f"{m:.{n}f}" if n else f"{m:.0f}"
    return f"{mm}×10⁻{str(-e).translate(SUP)}"


def sci_rng(lo, hi, n=1):
    """(3.7–5.7)×10⁻⁵ 꼴. 두 값의 지수는 큰 쪽에 맞춘다."""
    e = math.floor(math.log10(abs(hi)))
    return f"({lo / 10 ** e:.{n}f}–{hi / 10 ** e:.{n}f})×10⁻{str(-e).translate(SUP)}"


def rng(st, n):
    return f(st['min'], n) + '–' + f(st['max'], n)


def row(*cells):
    return '| ' + ' | '.join(cells) + ' |'


SEP = '–'
WORD = dict(keep='kept' if EN else '지킴', drop='lost' if EN else '버림')

print('── 1절 시험 장')
T = R['test']
S = T['setup']
chk('크기', f"{S['M']}×{S['M']}")
chk('언덕 높이', f(S['hill_height'], 0) + ' rad')
chk('언덕 이웃 차', f(S['hill_max_step'], 2) + ' rad')
dc = abs(S['cores'][1][1] - S['cores'][0][1])
chk('심부 간격', f(dc, 0) + (' pixels' if EN else ' 화소'))
p = T['paths']
chk('위 경로', f(p['up'], 2) + ' rad')
chk('아래 경로', f(p['down'], 2) + ' rad')
assert abs(abs(p['up'] - p['down']) - 2 * math.pi) < 1e-9
n0, n7 = T['n0'], T['n7']
assert n0['n_residues'] == 2
lab = dict(goldstein='Goldstein 분지 절단', reliability='신뢰도 순서', ls='최소자승', wls='진폭 가중 최소자승')
lab_en = dict(goldstein='Goldstein branch cut', reliability='Reliability order', ls='Least squares', wls='Amplitude-weighted least squares')
for m in ('goldstein', 'reliability', 'ls', 'wls'):
    a, b = n0[m], n7[m]
    cong = WORD['keep'] if a['congruence'] < 1e-6 else WORD['drop']
    r0 = sci(a['rms'], 0) + ' rad' if a['rms'] < 1e-6 else f(a['rms'], 2) + ' rad'
    w0 = '0 %' if a['frac_wrong'] == 0 else pct(a['frac_wrong'], 3)
    chk(f'1절 표 {m}', row((lab_en if EN else lab)[m], cong, r0, w0, f(b['rms'], 2) + ' rad', pct(b['frac_wrong'], 2)))
chk('신뢰도 틀린 화소 수', str(round(n0['reliability']['frac_wrong'] * S['M'] ** 2)) + (' pixels' if EN else ' 화소'))
chk('최소자승 접힘 불일치', f(n0['ls']['congruence'], 2) + ' rad')
chk('최소자승 범위', f(n0['ls']['range'], 1) + ' rad')
chk('참 범위', f(n0['goldstein']['range'], 1) + ' rad')
chk('잔여점 노이즈', str(n7['n_residues']))
chk('경로 방법 rms 범위', f(n7['goldstein']['rms'], 2) + SEP + f(n7['reliability']['rms'], 2) + ' rad')
chk('경로 방법 섬', f(100 * n7['goldstein']['frac_wrong'], 2) + SEP + pct(n7['reliability']['frac_wrong'], 2))
chk('PCG 대 DCT', sci(T['xcheck_wls_ones_vs_dct'], 0))

print('── 2절 토모')
Tm = R['tomo']
S2, M = Tm['setup'], Tm['methods']
chk('최대 위상', f(S2['max_proj_phase'], 1) + ' rad')
chk('π 넘는 화소', f(100 * S2['frac_over_pi'], 0) + ' %')
chk('타이코 오차 중앙값', f(S2['pty_err_c_med'], 4))
chk('타이코 오차 최대', f(S2['pty_err_c_max'], 3))
chk('잔차', f(S2['res'], 3))
chk('보정 잔차', f(S2['res_cal'], 3))
chk('가파른 각도 타이코 오차', f(min(S2['pty_err_c_at_bad']), 4) + SEP + f(max(S2['pty_err_c_at_bad']), 3))
chk('이동된 각도', str(S2['n_ptycho_shifted']))
assert S2['ptycho_shift_max'] == 1 and S2['n_ramp_fail'] == 0 and S2['object_vs_reference_max'] < 1e-12
chk('가로 이웃 차 최대', f(S2['max_grad_x'], 1) + ' rad/')
assert S2['angles_gx_over_pi'] == [0.0, 1.0, 89.0, 90.0, 91.0, 179.0] == M['rows']['bad_angles']
chk('여섯 각도', '0, 1, 89, 90, 91, 179°' if not EN else '0, 1, 89, 90, 91 and 179°')
chk('세로 π 각도 수', str(S2['n_angles_gy_over_pi']))
chk('잔여점 투영 수', str(S2['n_proj_with_residues']))
chk('잔여점 수', str(S2['n_residues']))
tot = R['tomo']['px_per_proj'] * Tm['n_angles']
ex = Tm['extra']['reproj']
names = dict(wrapped='접힌 채', rows='행별 1차원', reliability='2차원 신뢰도 순서', ls='최소자승',
             fixed='행별 + 재투영 되풀이', drop='행별 + 재투영 + 정렬 되풀이', oracle='참값으로 정한 2π')
names_en = dict(wrapped='Not unwrapped', rows='Row-wise 1D', reliability='2D reliability order', ls='Least squares',
                fixed='Row-wise + reprojection loop', drop='Row-wise + reprojection + realignment loop', oracle='2π chosen from the truth')
NM = names_en if EN else names
for k in ('wrapped', 'rows', 'reliability', 'ls'):
    chk(f'2절 표 {k}', row(NM[k], str(M[k]['n_bad_angles']), f"{round(M[k]['frac_px_wrong'] * tot):,}", f(M[k]['err'], 3)))
for k in ('fixed', 'drop'):
    h = ex[k][-1]
    chk(f'2절 표 {k}', row(NM[k], str(len(h['bad'])), f"{h['px_wrong']:,}", f(h['err'], 3)))
chk('2절 표 oracle', row(NM['oracle'], '0', '0', f(M['oracle']['err'], 3)))
chk('2절 표 참 투영', f(M['true_proj_shift_aligned']['err'], 3) + ' |')
assert abs(ex['fixed'][-1]['err'] - M['rows_reproj']['err']) < 1e-6
chk('접힌 정렬', f(M['rows_aligned_on_wrapped']['err'], 3))
chk('재투영 틀린 화소', f"{M['rows']['frac_px_wrong'] * tot:,.0f}" + (' to ' if EN else '개에서 ') + f"{ex['fixed'][-1]['px_wrong']}" + ('' if EN else '개'))
chk('정렬 갱신만', ('to ' if EN else '') + f"{ex['realign'][-1]['px_wrong']}" + ('' if EN else '개로'))
assert ex['drop'][-1]['bad'] == [0.0, 90.0]
e = Tm['extra']
chk('참값 부피 재투영 최대', f(e['oracle_reproj_max_at_bad'], 1) + ' rad')
assert e['oracle_reproj_px_over_pi'] == 0
chk('여섯 각도 뺀 재투영 화소', str(e['oracle_drop6_px_over_pi_at_bad']) + (' pixels' if EN else ' 화소'))
chk('여섯 각도 뺀 재투영 최대', f(e['oracle_drop6_reproj_max_at_bad'], 2) + ' rad')
chk('복소 기울기 누적 = 행별', sci(R['tomo']['xcheck_gradient_cumsum_vs_rows']))

print('── 3절 브래그')
Bg = R['bragg']
chk('참 εxx', sci(Bg['setup']['exx_rms']))
kn, un = Bg['known'], Bg['unknown']
chk('결정 밖 잔여점', f"{int(min(kn['n_res_all']['min'], un['n_res_all']['min'])):,}" + '–' + f"{int(max(kn['n_res_all']['max'], un['n_res_all']['max'])):,}")
chk('가린 영역', f"{Bg['support_px']:,}")
assert all(c == [[80, 140, 1]] for c in kn['cores_G1']) and kn['n_res_G2'] == [0, 0, 0] and un['n_res_G2'] == [0, 0, 0]
G1 = kn['G1']
sig = Bg['setup']['exx_rms']
b_lab = dict(complex='복소 기울기 (펼치지 않음)', glide='미끄럼면에 절단을 둔 적분', ls='최소자승', wls='진폭 가중 최소자승',
             goldstein='Goldstein 분지 절단', reliability='신뢰도 순서')
b_lab_en = dict(complex='Complex gradient (no unwrapping)', glide='Integration with the cut on the glide plane', ls='Least squares',
                wls='Amplitude-weighted least squares', goldstein='Goldstein branch cut', reliability='Reliability order')
BL = b_lab_en if EN else b_lab


def s_cell(st, n=1):
    lo, hi = st['min'], st['max']
    return sci(lo, n) if sci(lo, n) == sci(hi, n) else sci_rng(lo, hi, n)


def o_cell(st):
    lo, hi = round(100 * st['min']), round(100 * st['max'])
    return f'{lo} %' if lo == hi else f'{lo}–{hi} %'


chk('3절 표 complex', row(BL['complex'], s_cell(G1['complex']['strain']), '–'))
chk('3절 표 glide', row(BL['glide'], s_cell(G1['glide']['strain']), o_cell(G1['glide']['off_b'])))
chk('3절 표 ls', row(BL['ls'], s_cell(G1['ls']['strain'], 2), o_cell(G1['ls']['off_b'])))
chk('3절 표 wls', row(BL['wls'], s_cell(G1['wls']['strain'], 2), o_cell(G1['wls']['off_b'])))
chk('3절 표 goldstein', row(BL['goldstein'], s_cell(G1['goldstein']['strain']), o_cell(G1['goldstein']['off_b'])))
chk('3절 표 reliability', row(BL['reliability'], s_cell(G1['reliability']['strain']), o_cell(G1['reliability']['off_b'])))
chk('Goldstein 배수', f(G1['goldstein']['strain']['mean'] / sig, 0) + (' times' if EN else '배'))
assert all(v['min'] == 0 and v['max'] == 0 for v in (G1['glide']['off_b'], un['G1']['glide']['off_b']))
assert abs(G1['glide']['strain']['max'] - G1['complex']['strain']['max']) < 1e-12
chk('최소자승 변위 기울기', f(Bg['ls_disp_max'], 2) + ' $\\mathbf{b}$')
chk('모름 복소', sci_rng(un['G1']['complex']['strain']['min'], un['G1']['complex']['strain']['max']))
assert sorted(c[0][1] for c in un['cores_G1']) == [138, 138, 140]

print('── 4절 가짜 소용돌이')
V = R['vortex']
fl, ok = V['flat'], V['ok']
chk('실패 오차', rng(fl['err'], 2))
chk('성공 오차', rng(ok['err'], 3))
chk('참 위상 범위', f(V['true']['phase_range'], 2) + ' rad')
assert V['true']['n_residues'] == 0 and ok['n_res'] == [0] * 5
chk('실패 잔여점 범위', f"{int(fl['n_res_rng']['min'])}–{int(fl['n_res_rng']['max'])}")
chk('실패 잔여점 합', str(sum(fl['n_res'])))
chk('가장자리', str(fl['edge_dist_max']) + (' pixels' if EN else ' 화소'))
chk('진폭 범위', rng(fl['amp_at'], 2))
chk('참 진폭 최솟값', f(V['amp_true_min'], 2))
chk('실패 잔차', rng(fl['res'], 2))
chk('성공 잔차', rng(ok['res'], 3))
chk('앎 잔차', rng(kn['res'], 3))
chk('심부 진폭', f(Bg['core_amp'], 2))

print('── 정리')
chk('정리 0.0087', f(S2['pty_err_c_med'], 4))
chk('정리 0.152', f(ex['drop'][-1]['err'], 3))
print(f"\n{'모두 맞음' if bad == 0 else f'어긋남 {bad} 건'}")
sys.exit(1 if bad else 0)
