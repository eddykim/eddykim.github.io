"""계산 이미징과 타이코그래피 16편 그림 (한국어판·영문판). 캡션은 본문에 둔다.

입력: PTY16_RUNS 의 results16.json, fig16.npz (results16.py 가 만든다). GPU 는 쓰지 않는다.
"""
import os, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch
from scipy.ndimage import gaussian_filter
from common16 import RUNS16

SLUG = 'ptycho-deep-learning-4dstem'
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'img', 'posts', SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ('AppleGothic', 'Malgun Gothic', 'NanumGothic') if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = '#2f6690', '#c8553d', '#555555', '#6a994e', '#dd8a2c', '#7b5ea7'
plt.rcParams['axes.unicode_minus'] = False
DX, STEP = 0.2999, 0.3592
METHODS = [('narrow', BLUE), ('broad', GREEN), ('airpi', RED), ('iterative', GREY)]
TYPES = ['O_vac', 'Sr_vac', 'O_int', 'La_sub']
TMARK = {'O_vac': ('s', '#4cc9f0'), 'Sr_vac': ('o', ORANGE), 'O_int': ('^', '#ff5d8f'), 'La_sub': ('D', '#ffe66d')}

L10N = {
    'ko': dict(dir=BASE, font=KNAME,
               a_t='(가) 끝에서 끝', b_t='(나) 물리 계산 뒤 다듬기', c_t='(다) 펼친 반복',
               meas='측정한\n패턴', net='신경망', phase='위상', inv='근사 역산\n(물리)', upd='갱신', theta='학습한 값',
               fwd='갱신마다 순방향 모형을 쓰고, θ 만 학습한다', flow='AIRPI 의 흐름',
               in9='이웃한 3×3 위치의 패턴 (입력)', unet='U-Net\n(합성곱 신경망)', probe_in='+ 프로브의\n진폭·위상',
               patch='프로브가 닿은 곳의 위상 조각 (가운데 4.8 Å)', stitch='조각을 겹쳐 더한 영상',
               raw='측정한 패턴 한 장 (전자 {n:.0f} 개)', pre='0.1 제곱 뒤 표준화한 입력', counts='전자 수',
               orient='검출기 방향에 따른 참값 상관', ops=['그대로', '90°', '180°', '270°', '전치', '전치 + 90°', '전치 + 180°', '전치 + 270°'],
               corr='참값과의 상관', rec='걸음 0.1818 Å 로 이어붙임 (기록값)', cal='걸음 0.359 Å 로 이어붙임 (격자에서 잰 값)',
               iter_r='반복 복원 20 회 (15편)', ssb_r='SSB, 0.36 Å 가우스로 거름 (15편)', airpi_r='AIRPI',
               cell='단위 세포 평균', cat='양이온 기둥', ox='산소 기둥', emp='빈자리',
               truth='참값 σV (1.2 nm)', a30='AIRPI, 30 e', i30='반복 복원 20 회, 30 e', a281='AIRPI, 281 e', i281='반복 복원 20 회, 281 e',
               dose='패턴마다 전자 수', airpi='AIRPI', iter='반복 복원 20 회', ssb='SSB', zero='0 인 화소의 비율',
               nf='잡음 없는 입력', thick='두께 (nm)', slope='위상 기울기 (복원/참값)', iter60='반복 복원 한 층 (15편)',
               train='학습 범위', c_lab='상관', s_lab='기울기',
               dtruth='참값 (결함 넣은 STO, 1.2 nm)', narrow='좁은 분포 망', broad='넓은 분포 망', iterative='반복 복원 20 회',
               types=['O 빈자리', 'Sr 빈자리', '끼어든 O', 'La 치환'], frac='결함 신호 회수율', dose_t='{d} e / 패턴',
               it='반복', flat='빈 시편에서 출발', s_narrow='좁은 분포 망에서 출발', s_broad='넓은 분포 망에서 출발', s_airpi='AIRPI 에서 출발',
               ovac='O 빈자리 회수율 (281 e)', A5='5 Å'),
    'en': dict(dir=os.path.join(BASE, 'en'), font=None,
               a_t='(a) End to end', b_t='(b) Refine a physics result', c_t='(c) Unrolled iteration',
               meas='Measured\npatterns', net='Network', phase='Phase', inv='Approximate\ninverse\n(physics)', upd='Update', theta='learned',
               fwd='each update uses the forward model; only θ is learned', flow='The AIRPI pipeline',
               in9='Patterns at 3×3 neighbouring positions (input)', unet='U-Net\n(convolutional network)', probe_in='+ probe amplitude\nand phase',
               patch='Phase patch where the probe lands (central 4.8 Å)', stitch='Overlapping patches summed',
               raw='One measured pattern ({n:.0f} electrons)', pre='Input after the 0.1 power and standardization', counts='Electrons',
               orient='Correlation with truth vs detector orientation', ops=['As is', '90°', '180°', '270°', 'Transpose', 'Transpose + 90°', 'Transpose + 180°', 'Transpose + 270°'],
               corr='Correlation with truth', rec='Stitched with step 0.1818 Å (recorded)', cal='Stitched with step 0.359 Å (from the lattice)',
               iter_r='Iterative, 20 iterations (post 15)', ssb_r='SSB, 0.36 Å Gaussian filter (post 15)', airpi_r='AIRPI',
               cell='Unit-cell average', cat='Cation column', ox='Oxygen column', emp='Empty site',
               truth='Truth σV (1.2 nm)', a30='AIRPI, 30 e', i30='Iterative, 20 iterations, 30 e', a281='AIRPI, 281 e', i281='Iterative, 20 iterations, 281 e',
               dose='Electrons per pattern', airpi='AIRPI', iter='Iterative, 20 iterations', ssb='SSB', zero='Fraction of zero pixels',
               nf='Noise-free input', thick='Thickness (nm)', slope='Phase slope (recon/truth)', iter60='Iterative, single slice (post 15)',
               train='Training range', c_lab='correlation', s_lab='slope',
               dtruth='Truth (STO with defects, 1.2 nm)', narrow='Narrow-distribution net', broad='Broad-distribution net', iterative='Iterative, 20 iterations',
               types=['O vacancy', 'Sr vacancy', 'Extra O', 'La substitution'], frac='Recovered fraction of defect signal', dose_t='{d} e / pattern',
               it='Iteration', flat='Start from empty', s_narrow='Start from narrow net', s_broad='Start from broad net', s_airpi='Start from AIRPI',
               ovac='O-vacancy recovery (281 e)', A5='5 Å'),
}


def fp(L, size=9):
    return {'family': L['font'], 'size': size} if L['font'] else {'size': size}


def save(fig, L, name, dpi=110):
    os.makedirs(L['dir'], exist_ok=True)
    path = os.path.join(L['dir'], name)
    fig.savefig(path, dpi=dpi, bbox_inches='tight', pad_inches=0.1)
    plt.close(fig)
    print('  ', path)


def img(ax, a, title, L, pix=None, cmap='gray', clip=True):
    lo, hi = np.percentile(a, [0.5, 99.5]) if clip else (None, None)
    im = ax.imshow(a, cmap=cmap, vmin=lo, vmax=hi)
    ax.set_title(title, fontsize=10, fontfamily=L['font'])
    ax.set_xticks([]); ax.set_yticks([])
    if pix:
        n = 5 / pix
        h, w = a.shape
        ax.add_patch(Rectangle((w - n - 0.04 * w, h - 0.07 * h), n, 0.022 * h, color='w'))
        ax.text(w - n / 2 - 0.04 * w, h - 0.085 * h, L['A5'], color='w', ha='center', va='bottom', fontsize=8)
    return im


def tile_cell(ax, avg, title, L):
    t = np.tile(avg, (2, 2))
    ax.imshow(t, cmap='gray', extent=(0, 2, 2, 0))
    for u in (0, 1, 2):
        for v in (0, 1, 2):
            ax.plot(v, u, 'o', mfc='none', mec=ORANGE, ms=7, mew=1.3)
    for u in (0.5, 1.5):
        for v in (0.5, 1.5):
            ax.plot(v, u, 'o', mfc='none', mec=ORANGE, ms=7, mew=1.3)
    for u, v in [(0.5, 0), (0.5, 1), (0.5, 2), (1.5, 0), (1.5, 1), (1.5, 2), (0, 0.5), (1, 0.5), (2, 0.5), (0, 1.5), (1, 1.5), (2, 1.5)]:
        ax.plot(v, u, 's', mfc='none', mec='#4cc9f0', ms=6, mew=1.2)
    for u in (0.25, 0.75, 1.25, 1.75):
        for v in (0.25, 0.75, 1.25, 1.75):
            ax.plot(v, u, 'x', color='#ff5d8f', ms=5, mew=1.0)
    ax.set_xlim(0, 2); ax.set_ylim(2, 0)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title, fontsize=10, fontfamily=L['font'])
    return [plt.Line2D([], [], ls='', marker='o', mfc='none', mec=ORANGE, label=L['cat']),
            plt.Line2D([], [], ls='', marker='s', mfc='none', mec='#4cc9f0', label=L['ox']),
            plt.Line2D([], [], ls='', marker='x', color='#ff5d8f', label=L['emp'])]


def box(ax, x, y, w, h, text, L, fc='#e8e8e8', ec=GREY, size=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.01,rounding_size=0.02', fc=fc, ec=ec, lw=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=size, fontfamily=L['font'])


def arrow(ax, x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=12, color=GREY, lw=1.2))


def fig1(L, F):
    fig = plt.figure(figsize=(16, 7.4))
    gs = fig.add_gridspec(2, 4, height_ratios=[0.6, 1], hspace=0.12, wspace=0.16)
    ax = fig.add_subplot(gs[0, :])
    ax.set_xlim(0, 3); ax.set_ylim(0, 1); ax.axis('off')
    NET, PHY = '#cfe0ee', '#f6dfc4'
    y, h = 0.36, 0.34
    # (가)
    ax.text(0.02, 0.9, L['a_t'], fontsize=11, fontfamily=L['font'], weight='bold')
    box(ax, 0.02, y, 0.2, h, L['meas'], L); arrow(ax, 0.23, y + h / 2, 0.33, y + h / 2)
    box(ax, 0.34, y, 0.22, h, L['net'], L, fc=NET, ec=BLUE); arrow(ax, 0.57, y + h / 2, 0.67, y + h / 2)
    box(ax, 0.68, y, 0.16, h, L['phase'], L)
    # (나)
    ax.text(1.0, 0.9, L['b_t'], fontsize=11, fontfamily=L['font'], weight='bold')
    box(ax, 1.0, y, 0.17, h, L['meas'], L); arrow(ax, 1.18, y + h / 2, 1.24, y + h / 2)
    box(ax, 1.25, y, 0.22, h, L['inv'], L, fc=PHY, ec=ORANGE); arrow(ax, 1.48, y + h / 2, 1.54, y + h / 2)
    box(ax, 1.55, y, 0.17, h, L['net'], L, fc=NET, ec=BLUE); arrow(ax, 1.73, y + h / 2, 1.79, y + h / 2)
    box(ax, 1.8, y, 0.13, h, L['phase'], L)
    # (다)
    ax.text(2.02, 0.9, L['c_t'], fontsize=11, fontfamily=L['font'], weight='bold')
    box(ax, 2.02, y, 0.17, h, L['meas'], L); arrow(ax, 2.2, y + h / 2, 2.25, y + h / 2)
    def upd(x, lab, sub):
        ax.add_patch(FancyBboxPatch((x, y), 0.13, h, boxstyle='round,pad=0.01,rounding_size=0.02', fc=PHY, ec=ORANGE, lw=1.1))
        ax.text(x + 0.065, y + h * 0.68, f"{L['upd']} {lab}", ha='center', va='center', fontsize=9, fontfamily=L['font'])
        ax.add_patch(Rectangle((x + 0.035, y + 0.035), 0.06, 0.1, fc=NET, ec=BLUE, lw=0.8))
        ax.text(x + 0.065, y + 0.085, sub, fontsize=9, ha='center', va='center')
    for i, x in enumerate((2.26, 2.43)):
        upd(x, i + 1, r'$\theta_%d$' % (i + 1))
        arrow(ax, x + 0.135, y + h / 2, x + 0.165, y + h / 2)
    ax.text(2.625, y + h / 2, '···', fontsize=13, ha='center', va='center')
    arrow(ax, 2.66, y + h / 2, 2.7, y + h / 2)
    upd(2.71, 'K', r'$\theta_K$')
    arrow(ax, 2.845, y + h / 2, 2.875, y + h / 2)
    box(ax, 2.88, y, 0.11, h, L['phase'], L)
    ax.text(2.5, 0.2, L['fwd'], fontsize=9, ha='center', fontfamily=L['font'], color=GREY)
    ax.text(0.02, 0.02, L['flow'], fontsize=11, fontfamily=L['font'], weight='bold')
    # AIRPI 흐름
    a0 = fig.add_subplot(gs[1, 0])
    mos = np.block([[np.sqrt(F['cbed9'][3 * i + j]) for j in range(3)] for i in range(3)])
    a0.imshow(mos, cmap='magma')
    for k in (64, 128):
        a0.axhline(k - 0.5, color='w', lw=0.6); a0.axvline(k - 0.5, color='w', lw=0.6)
    a0.set_xticks([]); a0.set_yticks([])
    a0.set_title(L['in9'], fontsize=10, fontfamily=L['font'])
    a1 = fig.add_subplot(gs[1, 1])
    a1.set_xlim(0, 1); a1.set_ylim(0, 1); a1.axis('off')
    # U 꼴
    for i, (x, hh) in enumerate([(0.12, 0.5), (0.24, 0.36), (0.36, 0.24), (0.48, 0.14), (0.60, 0.24), (0.72, 0.36), (0.84, 0.5)]):
        a1.add_patch(Rectangle((x - 0.04, 0.55 - hh / 2), 0.08, hh, fc=NET, ec=BLUE, lw=1))
    for x0, x1, yy in [(0.16, 0.80, 0.77), (0.28, 0.68, 0.70), (0.40, 0.56, 0.64)]:
        a1.add_patch(FancyArrowPatch((x0, yy), (x1, yy), arrowstyle='-|>', mutation_scale=8, color=BLUE, lw=0.8, ls='--'))
    a1.text(0.5, 0.92, L['unet'], ha='center', va='center', fontsize=10, fontfamily=L['font'])
    a1.text(0.5, 0.13, L['probe_in'], ha='center', va='center', fontsize=9, fontfamily=L['font'], color=GREY)
    for x0, x1 in ((-0.08, 0.05), (0.91, 1.04)):
        a1.annotate('', xy=(x1, 0.55), xytext=(x0, 0.55), xycoords='axes fraction', annotation_clip=False,
                    arrowprops=dict(arrowstyle='-|>', color=GREY, lw=1.2))
    a2 = fig.add_subplot(gs[1, 2])
    c0, hw = 32, 8
    w = (F['patch_w'] / F['patch_w'].max())[c0 - hw:c0 + hw, c0 - hw:c0 + hw]
    p = F['patch'][c0 - hw:c0 + hw, c0 - hw:c0 + hw]
    p = np.where(w > 0.01, p - np.median(p[w > 0.1]), np.nan)
    cm = plt.get_cmap('gray').copy(); cm.set_bad('#3a4a5a')
    a2.imshow(p, cmap=cm)
    a2.contour(w, levels=[0.1], colors=[ORANGE], linewidths=1.3)
    a2.set_xticks([]); a2.set_yticks([])
    n1 = 1 / DX
    a2.add_patch(Rectangle((2 * hw - n1 - 1.2, 2 * hw - 1.9), n1, 0.3, color='w'))
    a2.text(2 * hw - n1 / 2 - 1.2, 2 * hw - 2.1, '1 Å', color='w', ha='center', va='bottom', fontsize=8)
    a2.set_title(L['patch'], fontsize=10, fontfamily=L['font'])
    a3 = fig.add_subplot(gs[1, 3])
    img(a3, F['real_airpi'], L['stitch'], L, pix=STEP / 2)
    save(fig, L, 'fig1-airpi.png')


def fig2(L, R, F):
    fig, ax = plt.subplots(1, 5, figsize=(21, 4.3), gridspec_kw=dict(width_ratios=[1, 1, 1.2, 1, 1], wspace=0.24))
    c = F['cbed9'][4]
    im = ax[0].imshow(c, cmap='viridis')
    ax[0].set_xticks([]); ax[0].set_yticks([])
    ax[0].set_title(L['raw'].format(n=R['cbed_counts']), fontsize=10, fontfamily=L['font'])
    plt.colorbar(im, ax=ax[0], fraction=0.046, pad=0.03).set_label(L['counts'], fontfamily=L['font'])
    im = ax[1].imshow(F['cbed_in'], cmap='viridis')
    ax[1].set_xticks([]); ax[1].set_yticks([])
    ax[1].set_title(L['pre'], fontsize=10, fontfamily=L['font'])
    plt.colorbar(im, ax=ax[1], fraction=0.046, pad=0.03)
    keys = ['id', 'r90', 'r180', 'r270', 'T', 'Tr90', 'Tr180', 'Tr270']
    v = [R['orient'][k] for k in keys]
    cols = [RED if x == max(v) else BLUE for x in v]
    ax[2].barh(range(8), v, color=cols)
    ax[2].set_yticks([])
    ax[2].invert_yaxis(); ax[2].set_xlim(0.4, 1.0); ax[2].grid(alpha=0.3, axis='x')
    for i, x in enumerate(v):
        ax[2].text(x + 0.008, i, f'{x:.2f}', va='center', fontsize=8)
        ax[2].text(0.408, i, L['ops'][i], va='center', fontsize=9, color='w', fontfamily=L['font'])
    ax[2].set_xlabel(L['corr'], fontfamily=L['font'])
    ax[2].set_title(L['orient'], fontsize=10, fontfamily=L['font'])
    img(ax[3], F['real_airpi_rec'], L['rec'], L, pix=STEP / 2)
    img(ax[4], F['real_airpi'], L['cal'], L, pix=STEP / 2)
    save(fig, L, 'fig2-input.png')


def fig3(L, F):
    fig, ax = plt.subplots(2, 3, figsize=(13.5, 9.4), gridspec_kw=dict(hspace=0.14, wspace=0.08))
    img(ax[0, 0], F['real_iter'], L['iter_r'], L, pix=DX)
    img(ax[0, 1], gaussian_filter(F['real_ssb'], 1.0), L['ssb_r'], L, pix=STEP)
    img(ax[0, 2], F['real_airpi'], L['airpi_r'], L, pix=STEP / 2)
    for j, k in enumerate(('real_iter_avg', 'real_ssb_avg', 'real_airpi_avg')):
        h = tile_cell(ax[1, j], F[k], L['cell'], L)
    ax[1, 1].legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.02), ncol=3, frameon=False, prop=fp(L, 9))
    save(fig, L, 'fig3-real.png')


def fig4(L, R, F):
    fig = plt.figure(figsize=(18, 8.2))
    gs = fig.add_gridspec(2, 30, height_ratios=[1, 1.05], hspace=0.22, wspace=0.6)
    for i, (k, t, pix) in enumerate([('syn_truth', 'truth', DX), ('syn_airpi_30', 'a30', STEP / 2), ('syn_iter_30', 'i30', DX),
                                     ('syn_airpi_281', 'a281', STEP / 2), ('syn_iter_281', 'i281', DX)]):
        img(fig.add_subplot(gs[0, 6 * i:6 * i + 6]), F[k], L[t], L, pix=pix)
    a = fig.add_subplot(gs[1, 0:8])
    d = sorted(R['dose'], key=float)
    x = [float(k) for k in d]
    a.semilogx(x, [R['dose'][k]['airpi'] for k in d], 'o-', color=RED, label=L['airpi'])
    a.semilogx(x, [R['dose'][k]['iter'] for k in d], 'o-', color=BLUE, label=L['iter'])
    a.semilogx(x, [R['dose'][k]['ssb'] for k in d], 's-', color=GREEN, label=L['ssb'])
    a.set_xlabel(L['dose'], fontfamily=L['font']); a.set_ylabel(L['corr'], fontfamily=L['font'])
    a.set_ylim(0.4, 1.0); a.grid(alpha=0.3); a.legend(prop=fp(L), loc='lower right')
    b = fig.add_subplot(gs[1, 10:18])
    xs = x + [v['dose'] for k, v in R['hidose'].items() if k.startswith('poisson') and v['dose'] > 1e5]
    ys = [R['dose'][k]['airpi'] for k in d] + [v['corr'] for k, v in R['hidose'].items() if k.startswith('poisson') and v['dose'] > 1e5]
    b.semilogx(xs, ys, 'o-', color=RED, label=L['airpi'])
    b.axhline(R['hidose']['noisefree']['corr'], color=RED, ls=':', lw=1.2, label=L['nf'])
    b.set_xlabel(L['dose'], fontfamily=L['font']); b.set_ylabel(L['corr'], fontfamily=L['font'])
    b.set_ylim(0.4, 1.0); b.grid(alpha=0.3)
    b2 = b.twinx()
    hz = [(v['dose'], v['zero']) for k, v in R['hidose'].items() if k.startswith('poisson')]
    b2.semilogx(*zip(*hz), 's--', color=GREY, label=L['zero'])
    b2.set_ylim(0, 1); b2.set_ylabel(L['zero'], fontfamily=L['font'], color=GREY)
    h1, l1 = b.get_legend_handles_labels(); h2, l2 = b2.get_legend_handles_labels()
    b.legend(h1 + h2, l1 + l2, prop=fp(L), loc='upper right')
    c = fig.add_subplot(gs[1, 22:30])
    ks = sorted(R['thick'], key=float)
    t = [R['thick'][k]['nm'] for k in ks]
    c.axvspan(0, 3, color=GREEN, alpha=0.12, label=L['train'])
    c.plot(t, [R['thick'][k]['airpi'] for k in ks], 'o-', color=RED, label=f"{L['airpi']}, {L['c_lab']}")
    c.plot(t, [R['thick'][k]['airpi_slope'] for k in ks], 'o--', color=RED, mfc='w', label=f"{L['airpi']}, {L['s_lab']}")
    c.plot(t, [R['thick'][k]['iter'] for k in ks], 's-', color=BLUE, label=f"{L['iter60']}, {L['c_lab']}")
    c.plot(t, [R['thick'][k]['iter_slope'] for k in ks], 's--', color=BLUE, mfc='w', label=f"{L['iter60']}, {L['s_lab']}")
    c.set_xlabel(L['thick'], fontfamily=L['font']); c.set_xlim(0, 16); c.set_ylim(0, 1.55); c.grid(alpha=0.3)
    c.set_yticks(np.arange(0, 1.01, 0.2))
    c.legend(prop=fp(L, 8), loc='upper right', ncol=2, columnspacing=0.8)
    save(fig, L, 'fig4-synth.png')


def fig5(L, R, F):
    fig = plt.figure(figsize=(19, 8.8))
    gs = fig.add_gridspec(2, 15, height_ratios=[1, 0.95], hspace=0.22, wspace=0.5)
    names = [('narrow_truth', 'dtruth'), ('narrow', 'narrow'), ('broad', 'broad'), ('airpi', 'airpi'), ('iterative', 'iterative')]
    for i, (k, t) in enumerate(names):
        a = fig.add_subplot(gs[0, 3 * i:3 * i + 3])
        org = F['def_' + ('narrow' if k == 'narrow_truth' else k) + '_org']
        im = F['def_' + k]
        img(a, im, L[t], L, pix=float(org[2]))
        for dft in R['defect_list']:
            ty = next(tt for tt in TYPES if dft['name'].startswith(tt))
            m, col = TMARK[ty]
            a.plot((dft['x'] - org[1]) / org[2], (dft['y'] - org[0]) / org[2], m, mfc='none', mec=col, ms=11, mew=1.3)
        a.set_xlim(-0.5, im.shape[1] - 0.5); a.set_ylim(im.shape[0] - 0.5, -0.5)
        if i == 2:
            h = [plt.Line2D([], [], ls='', marker=TMARK[t_][0], mfc='none', mec=TMARK[t_][1], label=lab) for t_, lab in zip(TYPES, L['types'])]
            a.legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.01), ncol=4, frameon=False, prop=fp(L, 9))
    for j, dose in enumerate(('30', '281', '3000')):
        a = fig.add_subplot(gs[1, 5 * j:5 * j + 5])
        for m, (k, col) in enumerate(METHODS):
            fr = R['defect'][dose][k]['frac']
            a.bar(np.arange(4) + (m - 1.5) * 0.2, [fr[t]['mean'] for t in TYPES], 0.19, yerr=[fr[t]['sd'] for t in TYPES],
                  color=col, error_kw=dict(lw=0.9, capsize=2), label=L[k])
        a.axhline(1, color='k', lw=0.8, ls=':'); a.axhline(0, color='k', lw=0.6)
        a.set_xticks(range(4)); a.set_xticklabels(L['types'], fontfamily=L['font'])
        a.set_ylim(-0.45, 2.45); a.grid(alpha=0.3, axis='y')
        a.set_title(L['dose_t'].format(d=dose), fontsize=10, fontfamily=L['font'])
        if j == 0:
            a.set_ylabel(L['frac'], fontfamily=L['font'])
            a.legend(prop=fp(L, 8), loc='upper left', ncol=2)
    save(fig, L, 'fig5-defect.png')


def fig6(L, R):
    fig, ax = plt.subplots(1, 4, figsize=(19, 4.3), gridspec_kw=dict(wspace=0.25))
    starts = [('flat', GREY, 'flat'), ('narrow', BLUE, 's_narrow'), ('broad', GREEN, 's_broad'), ('airpi', RED, 's_airpi')]
    for j, dose in enumerate(('30', '100', '281')):
        for k, col, lab in starts:
            hst = np.array([np.nan if v is None else v for v in R['hybrid'][dose][k]['hist']], float)
            ax[j].plot(np.arange(len(hst)), hst, color=col, label=L[lab], marker='o' if k != 'flat' else None, ms=3, markevery=[0])
        ax[j].set_xlabel(L['it'], fontfamily=L['font']); ax[j].grid(alpha=0.3)
        ax[j].set_title(L['dose_t'].format(d=dose), fontsize=10, fontfamily=L['font'])
        lo = min(R['hybrid'][dose]['flat']['hist'][3:])
        ax[j].set_ylim(lo - 0.04, min(1.0, max(R['hybrid'][dose]['narrow']['hist']) + 0.02))
    ax[0].set_ylabel(L['corr'], fontfamily=L['font'])
    ax[2].legend(prop=fp(L, 8), loc='lower right')
    for k, col, lab in starts:
        h = R['hybrid']['281'][k]
        xs = [5, 10, 20, 40]
        ys = [h['frac_at'][str(i)]['O_vac']['mean'] for i in (5, 10, 20)] + [h['frac']['O_vac']['mean']]
        if k != 'flat':
            xs, ys = [0] + xs, [R['defect']['281'][k]['frac']['O_vac']['mean']] + ys
        ax[3].plot(xs, ys, 'o-', color=col, label=L[lab])
    ax[3].axhline(1, color='k', lw=0.8, ls=':')
    ax[3].set_xlabel(L['it'], fontfamily=L['font']); ax[3].set_title(L['ovac'], fontsize=10, fontfamily=L['font'])
    ax[3].set_ylim(0, 1.3); ax[3].grid(alpha=0.3)
    save(fig, L, 'fig6-hybrid.png')


if __name__ == '__main__':
    R = json.load(open(os.path.join(RUNS16, 'results16.json')))
    F = np.load(os.path.join(RUNS16, 'fig16.npz'))
    for lang, L in L10N.items():
        print(lang)
        fig1(L, F)
        fig2(L, R, F)
        fig3(L, F)
        fig4(L, R, F)
        fig5(L, R, F)
        fig6(L, R)
