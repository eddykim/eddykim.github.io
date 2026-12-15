"""16편 본문의 수치를 results16.json 에서 다시 내고, 본문에 그 글자 그대로 있는지 본다.

  python verify_post16.py [본문 경로]
본문 경로를 주지 않으면 _drafts 를, 없으면 _posts 에서 찾는다. results16.json 은 results16.py 가 만든다.
표는 줄 전체를 맞추고, 문장 속 수치는 앞뒤 낱말과 함께 맞춘다. 영문판은 --en 을 붙인다(표와 숫자만 본다).
"""
import glob
import json
import os
import sys

from common16 import RUNS16

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
SLUG = 'ptycho-deep-learning-4dstem'
EN = '--en' in sys.argv
args = [a for a in sys.argv[1:] if a != '--en']


def find_post():
    if args:
        return args[0]
    suf = '-en' if EN else ''
    c = glob.glob(os.path.join(ROOT, '_drafts', f'{SLUG}{suf}.md')) + sorted(glob.glob(os.path.join(ROOT, '_posts', f'*-{SLUG}{suf}.md')))
    return c[0]


R = json.load(open(os.path.join(RUNS16, 'results16.json')))
text = open(find_post(), encoding='utf-8').read()
bad = 0


def chk(label, s):
    global bad
    ok = s in text
    bad += not ok
    print(f"  {'ok ' if ok else 'XX '} {label}: {s}")


def near(label, x, shown, tol, unit=''):
    """실행마다 조금 달라지는 값(시간, GPU 반올림): 본문의 값 shown 이 있고 잰 값이 tol 안인지 본다."""
    global bad
    ok = (shown + unit) in text and abs(x - float(shown.replace('×10⁻⁶', 'e-6'))) <= tol
    bad += not ok
    print(f"  {'ok ' if ok else 'XX '} {label}: 본문 {shown}{unit}, 잰 값 {x:.3g}")


def f(x, n):
    return f"{x:.{n}f}"


def sci(x):
    m, e = f"{x:.1e}".split('e')
    return f"{m}×10⁻{str(abs(int(e))).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))}"


def row(*cells):
    return '| ' + ' | '.join(cells) + ' |'


print('── 2절 구조·대조·입력')
chk('가중치 수', f(R['n_params_airpi'] / 1e6, 2) + ' million' if EN else f(R['n_params_airpi'] / 1e4, 0) + '만 개')
near('이식본 상대 오차(상한)', R['port_max_rel'], '2×10⁻⁶', 2e-6)
chk('7 개의 0.1 제곱', f(R['input_scale']['seven_pow'], 2))
o = R['orient']
others = [v for k, v in o.items() if k != 'Tr180']
chk('맞는 방향 상관', f(o['Tr180'], 2))
chk('틀린 방향 범위', f(min(others), 2) + '–' + f(max(others), 2))
for tag in ('true', 'half'):
    w = R['wrongstep'][tag]
    chk(f'걸음 {tag} 줄', ' | '.join([f(w['corr'], 3), f(w['slope'], 2), f(w['highfreq'] * 100, 1) + ' %']))

print('── 3절 실측')
re_ = R['real']
for name, key in (('반복', 'iter'), ('SSB', 'ssb')):
    s_ = re_[key]
    chk(name + ' 줄', ' | '.join([f(s_['cat_empty'], 3), f(s_['O_empty'], 3), f(s_['O_se'], 1), f(s_['AB_se'], 2)]))
for name, key in (('AIRPI 0.359', 'airpi_calib'), ('AIRPI 0.1818', 'airpi_record')):
    s_ = re_[key]['sites']
    chk(name + ' 줄', ' | '.join([f(s_['cat_empty'], 3), f(s_['O_empty'], 3), f(s_['O_se'], 1), f(s_['AB_se'], 2)]))
near('AIRPI 시간', re_['airpi_calib']['seconds'], '1.4', 0.2, '' if EN else '초')
near('반복 시간', re_['iter_seconds'], '2.4', 0.4, '' if EN else '초')
near('TF CPU 시간', re_['tf_cpu']['0359'], '17', 2, '' if EN else '초')
chk('양이온−빈자리 AIRPI', f(re_['airpi_calib']['sites']['cat_empty'], 2) + ' rad')

print('── 4절 선량')
for d, lab in (('30', '30'), ('100', '100'), ('281', '281'), ('1000', '1000'), ('3000', '3000'), ('10000', '10000'), ('100000', '100000')):
    v = R['dose'][d]
    chk(f'선량 {d} 줄', row(lab, f(v['airpi'], 3), f(v['iter'], 3), f(v['ssb'], 3)))
chk('30 e 20 회 안 최고', f(R['dose']['30']['iter_best'], 3))
chk('30 e AIRPI 기울기', f(R['dose']['30']['airpi_slope'], 2))
ss = R['syn_sites']
chk('281 e 산소', f(ss['281']['O_empty'], 3) + ' rad')
chk('281 e 산소 se', f(ss['281']['O_se'], 1))
chk('30 e 산소', f(ss['30']['O_empty'], 3) + ' rad')
chk('30 e 산소 se', f(ss['30']['O_se'], 1))
h = R['hidose']
chk('1e5 상관', f(h['poisson_1e+05']['corr'], 3))
chk('1e6 상관', f(h['poisson_1e+06']['corr'], 3))
chk('잡음 없음 상관', f(h['noisefree']['corr'], 3))
chk('0 화소 1e5', f(h['poisson_1e+05']['zero'] * 100, 0) + ' %')
chk('0 화소 1e6', f(h['poisson_1e+06']['zero'] * 100, 0) + ' %')
chk('0 화소 잡음 없음', f(h['noisefree']['zero'] * 100, 0) + ' %')
chk('1 미만 자름', f(h['noisefree_cut1.0']['corr'], 3))
sc = R['input_scale']
chk('암시야 기댓값 281', f(sc['df_281'], 4))
chk('암시야 1e6', f(sc['df_1e6'], 1))
chk('명시야 1e6', f(sc['bf_1e6'], 0))
chk('명시야 0.1 제곱', f(sc['bf_1e6_pow'], 2))
chk('암시야 0.1 제곱', f(sc['df_1e6_pow'], 2))
print(f"  .. 명시야/암시야 비 {sc['ratio']:.0f} (본문 '500배쯤')")

print('── 4절 두께')
for c in ('3', '9', '15', '24', '39'):
    v = R['thick'][c]
    chk(f'두께 {v["nm"]:.1f} 줄', row(f(v['nm'], 1), f(v['truth_range'], 1), f(v['airpi'], 3), f(v['airpi_slope'], 2), f(v['iter'], 3), f(v['iter_slope'], 2)))

print('── 5절 결함')
D = R['defect']
names = {'narrow': '좁은 분포 망', 'broad': '넓은 분포 망', 'airpi': '공개 AIRPI', 'iterative': '반복 복원 20회'}
pm = lambda v: f"{v['mean']:.2f} ± {v['sd']:.2f}"
for k in names:
    v = D['281'][k]
    chk(f'281 {k} 줄', ' | '.join([f(v['corr'], 3)] + [pm(v['frac'][t]) for t in ('O_vac', 'Sr_vac', 'O_int', 'La_sub')]))
dc = R['defect_contrast']
chk('Sr 빈자리 신호', f(abs(dc['Sr_vac_1']), 2) + ' rad')
chk('O 빈자리 신호', f(abs(dc['O_vac_1']), 2) + ' rad')
chk('빈 자리 수', str(R['empty_n']['narrow']))
for k in ('narrow', 'broad', 'iterative'):
    chk(f'빈 자리 sd {k}', f(D['281'][k]['empty_sd'], 2))
    chk(f'빈 자리 max {k}', f(D['281'][k]['empty_max'], 2))
for k in ('narrow', 'broad'):
    chk(f'O 빈자리 선량 계열 {k}', ', '.join(f(D[d][k]['frac']['O_vac']['mean'], 2) for d in ('30', '281', '3000')) if k == 'broad' else f(D['30'][k]['frac']['O_vac']['mean'], 2))
chk('30 e 반복', pm(D['30']['iterative']['frac']['O_vac']))
chk('30 e 좁은 망', pm(D['30']['narrow']['frac']['O_vac']))
chk('AIRPI La 281', f(D['281']['airpi']['frac']['La_sub']['mean'], 2))
chk('AIRPI 3000 상관', f(D['3000']['airpi']['corr'], 2))
chk('AIRPI 3000 La', f(D['3000']['airpi']['frac']['La_sub']['mean'], 2).replace('-', '−'))
chk('반복 3000 O 빈자리', f(D['3000']['iterative']['frac']['O_vac']['mean'], 2))
dv = R['deviance_truth']
chk('참 위상 편차 평균', f(dv['mean'], 0))
chk('편차 표준편차', f(dv['sd'], 0))
for k in ('narrow', 'broad'):
    chk(f'초과 편차 먼 곳 {k}', f(D['281'][k]['dev_far'], 2))
    chk(f'초과 편차 O 빈자리 {k}', f(D['281'][k]['dev_near']['O_vac']['mean'], 2))
chk('AIRPI La 근처', f(D['281']['airpi']['dev_near']['La_sub']['mean'], 1))
chk('AIRPI 먼 곳', f(D['281']['airpi']['dev_far'], 1))
tr = R['train_narrow']
chk('학습 표본(만)', f(tr['steps'] * 64 / 1e4, 1).replace('.', '만 ') + '천' if not EN else f"{tr['steps'] * 64:,}")
print(f"  .. 학습 시간 {tr['sec'] / 60:.1f} 분, {R['train_broad']['sec'] / 60:.1f} 분 (본문 '17분쯤')")

print('── 6절 혼합')
H = R['hybrid']
e40 = [H['281'][k]['hist'][40] for k in ('flat', 'narrow', 'broad', 'airpi')]
chk('281 e 40 회 상관 범위', f(min(e40), 3) + '–' + f(max(e40), 3))
o40 = [H['281'][k]['frac']['O_vac']['mean'] for k in ('flat', 'narrow', 'broad', 'airpi')]
chk('281 e 40 회 O 빈자리 범위', f(min(o40), 2) + '–' + f(max(o40), 2))
chk('30 e 망 출력', f(H['30']['narrow']['hist'][0], 3))
chk('30 e 40 회', f(H['30']['narrow']['hist'][40], 3))
chk('30 e 빈 출발 40 회', f(H['30']['flat']['hist'][40], 3))
hn = H['281']['narrow']['hist']
pk = max(range(41), key=lambda i: hn[i])
chk('281 e 정점 회', f"{pk}" + ('' if EN else '회'))
chk('281 e 정점 상관', f(hn[pk], 3))
chk('281 e 망만', f(hn[0], 3))
chk('281 e 반복만', f(H['281']['flat']['hist'][40], 3))
for it in ('5', '10', '20'):
    chk(f'O 빈자리 {it} 회', f(H['281']['narrow']['frac_at'][it]['O_vac']['mean'], 2))

chk('빈 출발 5 회 O 빈자리', f(H['281']['flat']['frac_at']['5']['O_vac']['mean'], 2))
print(f"\n{'모두 맞음' if bad == 0 else f'어긋남 {bad} 건'}")
sys.exit(1 if bad else 0)
