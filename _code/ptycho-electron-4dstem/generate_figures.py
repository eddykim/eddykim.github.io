"""계산 이미징과 타이코그래피 15편 그림 (한국어판·영문판). 캡션은 본문에 둔다.

입력: PTY15_RUNS 의 calib15.json, ssb15.npz, results15.json, fig_real.npz, fig_semi.npz, fig_thick_real.npz,
      ms_39_281_1.npz, ms_39_281_8.npz (results15.py 머리말의 순서로 만든다).
"""
import os, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Rectangle
from stem_core import RUNS, DK, A_STO, rotate

SLUG = 'ptycho-electron-4dstem'
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'img', 'posts', SLUG)
_have = {f.name for f in font_manager.fontManager.ttflist}
KNAME = next((n for n in ('AppleGothic', 'Malgun Gothic', 'NanumGothic') if n in _have), None)
BLUE, RED, GREY, GREEN, ORANGE, PURPLE = '#2f6690', '#c8553d', '#555555', '#6a994e', '#dd8a2c', '#7b5ea7'
plt.rcParams['axes.unicode_minus'] = False
DX = 1 / (64 * DK)

L10N = {
    'ko': dict(dir=BASE, font=KNAME,
               pacbed='평균 회절 무늬 (세기의 제곱근)', frame='측정한 56×56 화소', disc='명시야 원판 20.2 mrad',
               bf='가상 명시야 상', icom='무게중심을 적분한 위상 (iCoM)', fft='명시야 상의 푸리에 크기',
               fam='보인 반사: (100), (110), (200)', rec='기록의 걸음 0.1818 Å 라면 (100), (110) 자리',
               scan_px='주사 화소 (0.359 Å)', lune='원판 0 과 ±Q 의 겹침', lp='$+$Q 쪽 겹침', lm='$-$Q 쪽 겹침', triple='세 원판이 겹친 곳',
               kx='검출기 $k_x$ (1/Å)', ky='검출기 $k_y$ (1/Å)', c1='초점 어긋남 $C_1$ (Å)', score='일관 합 점수 (상대값)',
               ssb='SSB 위상 ($C_1$ = {c:.0f} Å 보정)', ssbf='같은 SSB 위상, 0.36 Å 가우스로 거름', truth='참값 σV (1.2 nm)', pty20='반복 복원 20 회', ssb_s='SSB', icom_s='iCoM',
               it='반복', corr='참값과의 상관', b1='β = 1 (실측 선량)', b03='β = 0.3 (실측 선량)', b03nf='β = 0.3 (잡음 없음)',
               real='실측 위상 (한 층, 20 회)', cell='단위 세포 평균 (2×2 로 이어 붙임)', probe='되찾은 프로브 진폭',
               ptylab='PtyLab ePIE 위상', cat='양이온 기둥', ox='산소 기둥', emp='빈자리',
               thick='두께 (nm)', slope='위상 기울기 (복원/참값)', one='반복 복원, 한 층', ms8='반복 복원, 8 층',
               t15='참값 σV (15 nm)', o15='한 층 복원', m15='8 층 복원',
               tz='가정한 두께 (Å)', dz='데이터 오차 변화 (%)', syn='합성 (참 두께 94 Å)', rl='실측',
               cold='빈 시편에서 출발: 8 층, 250 Å', warm='한 층 해에서 출발: 4 층, 130 Å', cell130='4 층 130 Å 의 단위 세포 평균',
               rad='rad', A5='5 Å'),
    'en': dict(dir=os.path.join(BASE, 'en'), font=None,
               pacbed='Mean diffraction pattern (sqrt of intensity)', frame='Measured 56×56 pixels', disc='Bright-field disc 20.2 mrad',
               bf='Virtual bright-field image', icom='Integrated centre of mass (iCoM)', fft='Fourier magnitude of the BF image',
               fam='Observed: (100), (110), (200)', rec='Where (100), (110) would sit for the recorded 0.1818 Å step',
               scan_px='Scan pixels (0.359 Å)', lune='Overlap of discs 0 and ±Q', lp='Overlap with $+$Q', lm='Overlap with $-$Q', triple='Triple overlap',
               kx='Detector $k_x$ (1/Å)', ky='Detector $k_y$ (1/Å)', c1='Defocus $C_1$ (Å)', score='Coherent-sum score (relative)',
               ssb='SSB phase ($C_1$ = {c:.0f} Å corrected)', ssbf='Same SSB phase, 0.36 Å Gaussian filter', truth='Truth σV (1.2 nm)', pty20='Iterative, 20 iterations', ssb_s='SSB', icom_s='iCoM',
               it='Iteration', corr='Correlation with truth', b1='β = 1 (measured dose)', b03='β = 0.3 (measured dose)', b03nf='β = 0.3 (noise-free)',
               real='Measured phase (single slice, 20 iterations)', cell='Unit-cell average (tiled 2×2)', probe='Recovered probe amplitude',
               ptylab='PtyLab ePIE phase', cat='Cation column', ox='Oxygen column', emp='Empty site',
               thick='Thickness (nm)', slope='Phase slope (recon/truth)', one='Iterative, single slice', ms8='Iterative, 8 slices',
               t15='Truth σV (15 nm)', o15='Single slice', m15='8 slices',
               tz='Assumed thickness (Å)', dz='Change in data error (%)', syn='Synthetic (true thickness 94 Å)', rl='Measured',
               cold='Started from empty: 8 slices, 250 Å', warm='Started from single slice: 4 slices, 130 Å', cell130='Unit-cell average, 4 slices 130 Å',
               rad='rad', A5='5 Å'),
}


def save(fig, L, name, dpi=110):
    os.makedirs(L['dir'], exist_ok=True)
    path = os.path.join(L['dir'], name)
    fig.savefig(path, dpi=dpi, bbox_inches='tight', pad_inches=0.1)
    plt.close(fig)
    print('  ', path)


def img(ax, a, title, L, pix=None, cmap='gray', bar=True, clip=True):
    """표시 범위는 0.5–99.5 백분위로 자른다(극단값 몇 개가 회색 범위를 차지하지 않게)."""
    lo, hi = np.percentile(a, [0.5, 99.5]) if clip else (None, None)
    im = ax.imshow(a, cmap=cmap, vmin=lo, vmax=hi)
    ax.set_title(title, fontsize=10, fontfamily=L['font'])
    ax.set_xticks([]); ax.set_yticks([])
    if pix and bar:
        n = int(round(5 / pix))
        h, w = a.shape
        ax.add_patch(Rectangle((w - n - 3, h - 5), n, 1.6, color='w'))
        ax.text(w - n / 2 - 3, h - 6.5, L['A5'], color='w', ha='center', va='bottom', fontsize=8)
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
    h = [plt.Line2D([], [], ls='', marker='o', mfc='none', mec=ORANGE, label=L['cat']),
         plt.Line2D([], [], ls='', marker='s', mfc='none', mec='#4cc9f0', label=L['ox']),
         plt.Line2D([], [], ls='', marker='x', color='#ff5d8f', label=L['emp'])]
    return h


def fig1(L, cal, z):
    fig, ax = plt.subplots(1, 4, figsize=(17, 4.4))
    p = z['pacbed']
    ax[0].imshow(np.sqrt(p), cmap='magma')
    ax[0].add_patch(Rectangle((3.5, 3.5), 56, 56, fill=False, ec='w', ls='--', lw=1))
    ax[0].add_patch(Circle((cal['center'][1], cal['center'][0]), cal['r_bf'], fill=False, ec='c', lw=1))
    ax[0].text(4.5, 2.6, L['frame'], color='w', fontsize=8, fontfamily=L['font'])
    ax[0].text(cal['center'][1], cal['center'][0] + cal['r_bf'] + 3.2, L['disc'], color='c', fontsize=8, ha='center', fontfamily=L['font'])
    ax[0].set_xticks([]); ax[0].set_yticks([])
    ax[0].set_title(L['pacbed'], fontsize=10, fontfamily=L['font'])
    img(ax[1], z['BF'], L['bf'], L, pix=cal['step'])
    img(ax[2], z['icom'], L['icom'], L, pix=cal['step'])
    bf = z['BF'] - z['BF'].mean()
    w = np.outer(np.hanning(60), np.hanning(60))
    F = np.abs(np.fft.fftshift(np.fft.fft2(bf * w, s=(240, 240))))
    ext = (-30, 30, 30, -30)
    ax[3].imshow(np.log1p(F / F.max() * 50), cmap='magma', extent=ext)
    a = cal['a_px']
    for r, lab in [(60 / a, '(100)'), (60 * np.sqrt(2) / a, '(110)'), (120 / a, '(200)')]:
        ax[3].add_patch(Circle((0, 0), r, fill=False, ec='c', ls='--', lw=0.9))
    ar = A_STO / 0.1818
    for r in (60 / ar, 60 * np.sqrt(2) / ar):
        ax[3].add_patch(Circle((0, 0), r, fill=False, ec=RED, ls=':', lw=1.4))
    ax[3].set_xlim(-16, 16); ax[3].set_ylim(16, -16)
    ax[3].set_xticks([]); ax[3].set_yticks([])
    ax[3].set_title(L['fft'], fontsize=10, fontfamily=L['font'])
    h = [plt.Line2D([], [], color='c', ls='--', label=L['fam']), plt.Line2D([], [], color=RED, ls=':', lw=1.4, label=L['rec'])]
    ax[3].legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.02), fontsize=8, frameon=False,
                 prop={'family': L['font'], 'size': 8} if L['font'] else {'size': 8})
    save(fig, L, 'fig1-data.png')


def fig2(L, cal, z):
    fig, ax = plt.subplots(1, 4, figsize=(19, 4.4), gridspec_kw=dict(width_ratios=[1, 1.15, 1, 1]))
    R = cal['k_alpha']
    q = 2 / A_STO          # (200) 반사
    yy, xx = np.mgrid[-2.2:2.2:400j, -2.2:2.2:400j]
    d0 = np.hypot(yy, xx) < R
    dp = np.hypot(yy, xx - q) < R
    dm = np.hypot(yy, xx + q) < R
    lab = np.zeros(d0.shape)
    lab[d0] = 0.15
    lab[d0 & dp & ~dm] = 0.8
    lab[d0 & dm & ~dp] = 0.5
    lab[d0 & dp & dm] = 0.3
    ax[0].imshow(lab, cmap='Blues', extent=(-2.2, 2.2, 2.2, -2.2), vmin=0, vmax=1)
    for c, col in [(0, 'k'), (q, BLUE), (-q, RED)]:
        ax[0].add_patch(Circle((c, 0), R, fill=False, ec=col, lw=1.2))
    arr = dict(arrowstyle='->', color=GREY, lw=0.8)
    for x_t, y_t, x_p, key in [(-1.45, 1.95, -0.78, 'lm'), (0.0, 1.55, 0.0, 'triple'), (1.45, 1.95, 0.78, 'lp')]:
        ax[0].annotate(L[key], xy=(x_p, 0.35), xytext=(x_t, y_t), fontsize=7.5, ha='center', arrowprops=arr,
                       fontfamily=L['font'])
    ax[0].annotate('', xy=(q, -R - 0.15), xytext=(0, -R - 0.15), arrowprops=dict(arrowstyle='->', color=BLUE))
    ax[0].text(q / 2, -R - 0.3, 'Q (200)', fontsize=8, ha='center', color=BLUE)
    ax[0].set_xlabel(L['kx'], fontfamily=L['font']); ax[0].set_ylabel(L['ky'], fontfamily=L['font'])
    ax[0].set_title(L['lune'], fontsize=10, fontfamily=L['font'])
    pr = z['prof']
    ax[1].plot(pr[:, 0], pr[:, 1] / pr[:, 1].max(), color=BLUE)
    ax[1].axvline(cal['ab']['C1'], color=GREY, ls=':', lw=1)
    ax[1].set_xlabel(L['c1'], fontfamily=L['font']); ax[1].set_ylabel(L['score'], fontfamily=L['font'])
    ax[1].grid(alpha=0.3)
    img(ax[2], z['ssb'], L['ssb'].format(c=cal['ab']['C1']), L, pix=cal['step'])
    from scipy.ndimage import gaussian_filter
    img(ax[3], gaussian_filter(z['ssb'], 1.0, mode='wrap'), L['ssbf'], L, pix=cal['step'])
    save(fig, L, 'fig2-ssb.png')


def fig3(L, R, s):
    fig = plt.figure(figsize=(16, 7.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1, 0.85], hspace=0.32)
    for i, (k, t, pix) in enumerate([('truth', 'truth', DX), ('ptycho20', 'pty20', DX), ('ssb', 'ssb_s', R['step']), ('icom', 'icom_s', R['step'])]):
        a = fig.add_subplot(gs[0, i])
        img(a, s[k], L[t], L, pix=pix if k in ('truth', 'ptycho20') else 0.355)
    a = fig.add_subplot(gs[1, :])
    it = np.arange(1, 61)
    for key, col, lab in [('b1', RED, 'b1'), ('b03', BLUE, 'b03'), ('b03_nf', GREY, 'b03nf')]:
        a.plot(it, R['semi'][key], color=col, label=L[lab], ls='--' if key == 'b03_nf' else '-')
    a.axhline(R['semi_ssb'], color=GREEN, ls=':', label=L['ssb_s'])
    a.axhline(R['semi_icom'], color=ORANGE, ls=':', label=L['icom_s'])
    a.set_xlabel(L['it'], fontfamily=L['font']); a.set_ylabel(L['corr'], fontfamily=L['font'])
    a.grid(alpha=0.3)
    a.set_ylim(0.8, 1.0)
    a.legend(ncol=5, fontsize=9, prop={'family': L['font'], 'size': 9} if L['font'] else {'size': 9}, loc='upper center',
             bbox_to_anchor=(0.5, -0.2), frameon=False)
    save(fig, L, 'fig3-semi.png')


def fig4(L, R, f):
    fig, ax = plt.subplots(1, 4, figsize=(17, 4.5))
    img(ax[0], f['phase'], L['real'], L, pix=DX)
    h = tile_cell(ax[1], f['avg'], L['cell'], L)
    ax[1].legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=8, frameon=False,
                 prop={'family': L['font'], 'size': 8} if L['font'] else {'size': 8})
    P = np.abs(f['probe'])
    c = P.shape[0] // 2
    img(ax[2], P[c - 12:c + 12, c - 12:c + 12], L['probe'], L, cmap='viridis', bar=False, clip=False)
    n = int(round(2 / DX))
    ax[2].add_patch(Rectangle((24 - n - 1.5, 21.5), n, 0.6, color='w'))
    ax[2].text(24 - n / 2 - 1.5, 21, '2 Å', color='w', ha='center', va='bottom', fontsize=8)
    img(ax[3], f['ptylab'], L['ptylab'], L, pix=DX)
    save(fig, L, 'fig4-real.png')


def fig5(L, R):
    fig = plt.figure(figsize=(16, 8))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1], hspace=0.3, wspace=0.25)
    se = R['series']
    ks = sorted(se, key=lambda k: float(k))
    t = np.array([se[k]['nm'] for k in ks])
    a = fig.add_subplot(gs[0, 0:2])
    a.plot(t, [se[k]['ptycho_hist'][-1] for k in ks], 'o-', color=BLUE, label=L['one'])
    a.plot(t, [se[k]['ssb_corr'] for k in ks], 's-', color=GREEN, label=L['ssb_s'])
    a.plot(t, [se[k]['icom_corr'] for k in ks], '^-', color=ORANGE, label=L['icom_s'])
    ms = [(24 * A_STO / 10, R['ms24']['24_281_8']['last']), (39 * A_STO / 10, R['ms39']['39_281_8']['last'])]
    a.plot(*zip(*ms), 'D', color=RED, ms=8, label=L['ms8'])
    a.set_xlabel(L['thick'], fontfamily=L['font']); a.set_ylabel(L['corr'], fontfamily=L['font'])
    a.set_ylim(-0.1, 1.0); a.grid(alpha=0.3)
    a.legend(fontsize=9, prop={'family': L['font'], 'size': 9} if L['font'] else {'size': 9})
    b = fig.add_subplot(gs[0, 2])
    b.plot(t, [se[k]['ptycho_slope'] for k in ks], 'o-', color=BLUE, label=L['one'])
    b.plot(t, [se[k]['ssb_slope'] for k in ks], 's-', color=GREEN, label=L['ssb_s'])
    msl = [(24 * A_STO / 10, R['ms24']['24_281_8']['slope']), (39 * A_STO / 10, R['ms39']['39_281_8']['slope'])]
    b.plot(*zip(*msl), 'D', color=RED, ms=8, label=L['ms8'])
    b.set_xlabel(L['thick'], fontfamily=L['font']); b.set_ylabel(L['slope'], fontfamily=L['font'])
    b.grid(alpha=0.3)
    m1 = np.load(os.path.join(RUNS, 'ms_39_281_1.npz'))
    m8 = np.load(os.path.join(RUNS, 'ms_39_281_8.npz'))
    msk = m1['mask']
    ys, xs = np.nonzero(msk)
    cr = lambda q: q[ys.min():ys.max(), xs.min():xs.max()]
    for i, (arr, key) in enumerate([(m1['truth'], 't15'), (m1['phase'], 'o15'), (m8['phase'], 'm15')]):
        c = fig.add_subplot(gs[1, i])
        im = img(c, cr(arr), L[key], L, pix=DX)
        plt.colorbar(im, ax=c, fraction=0.046, pad=0.03).set_label(L['rad'])
    save(fig, L, 'fig5-thick.png')


def fig6(L, R, f):
    fig, ax = plt.subplots(1, 4, figsize=(18, 4.5), gridspec_kw=dict(width_ratios=[1.25, 1, 1, 1]))
    for rows, col, key in [(R['thick_synth'], GREY, 'syn'), (R['thick_real'], BLUE, 'rl')]:
        t, e = np.array(rows).T
        ax[0].plot(t, (e / e[0] - 1) * 100, 'o-', color=col, label=L[key])
    ax[0].axvline(24 * A_STO, color=GREY, ls=':', lw=1)
    ax[0].set_xlabel(L['tz'], fontfamily=L['font']); ax[0].set_ylabel(L['dz'], fontfamily=L['font'])
    ax[0].grid(alpha=0.3)
    ax[0].legend(fontsize=9, prop={'family': L['font'], 'size': 9} if L['font'] else {'size': 9})
    img(ax[1], f['cold'], L['cold'], L, pix=DX)
    img(ax[2], f['warm130'], L['warm'], L, pix=DX)
    h = tile_cell(ax[3], f['avg130'], L['cell130'], L)
    ax[3].legend(handles=h, loc='upper center', bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=8, frameon=False,
                 prop={'family': L['font'], 'size': 8} if L['font'] else {'size': 8})
    save(fig, L, 'fig6-thick-real.png')


if __name__ == '__main__':
    cal = json.load(open(os.path.join(RUNS, 'calib15.json')))
    z = np.load(os.path.join(RUNS, 'ssb15.npz'))
    R = json.load(open(os.path.join(RUNS, 'results15.json')))
    f = np.load(os.path.join(RUNS, 'fig_real.npz'))
    s = np.load(os.path.join(RUNS, 'fig_semi.npz'))
    tr = np.load(os.path.join(RUNS, 'fig_thick_real.npz'))
    for lang, L in L10N.items():
        print(lang)
        fig1(L, cal, z)
        fig2(L, cal, z)
        fig3(L, R, s)
        fig4(L, R, f)
        fig5(L, R)
        fig6(L, R, tr)
