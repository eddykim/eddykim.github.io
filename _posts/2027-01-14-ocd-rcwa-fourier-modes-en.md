---
layout: post
title: "Optical Critical Dimension Metrology 2 — How Can the Light Inside a Grating Be Solved as a Few Plane Waves?"
date: 2027-01-14 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ocd-rcwa-fourier-modes/
page_id: ocd-rcwa-fourier-modes
categories: [Optics, Scatterometry]
tags: [ocd, rcwa, scatterometry, fourier-modal-method, diffraction-grating]
description: "Fourier-expanding a grating layer's permittivity turns Maxwell's equations into an eigenvalue problem. Building and checking s-polarized RCWA from scratch."
math: true
---

In [post 1](/en/posts/ocd-subwavelength-grating/) I replaced a silicon grating of 100 nm pitch with a thin film of average refractive index. That effective-medium film missed $\Psi$ by about 4° even at long wavelengths, and it could not reproduce at all the dip at 400–450 nm where the line-width signal is concentrated. The conclusion was that the light inside the grating has to be solved properly. That calculation is rigorous coupled-wave analysis (RCWA). Every figure and number in post 1 already came from RCWA, but what it actually solves was left for later.

This post builds that calculator from scratch. It asks one question: in a layer whose permittivity jumps up and down across its width, how can the light be split into a countable handful of plane waves and solved?

The answer first. Because the grating is periodic, the directions of the plane waves that the light inside it can mix into are fixed in advance. They are exactly the diffraction orders given by the grating equation of post 1. Keep $2M + 1$ orders, from $-M$ to $+M$, and Maxwell's equations for one layer become a single eigenvalue problem for a $(2M + 1) \times (2M + 1)$ matrix. Joining the layers works the same way as folding up the reflection coefficient of a thin-film stack from the bottom layer; only matrices are folded instead of numbers. RCWA was put into its standard form by Moharam and Gaylord in the 1980s and is also called the Fourier modal method.

This post deals only with s polarization, whose electric field lies along the lines. Its equations are the simplest, and that is why ten orders on each side already bring the reflection coefficient to the $10^{-5}$ level. Why p polarization is not so well behaved is the subject of post 3. Notation and reference target are those of post 1: $x$ is the direction of periodicity, $y$ runs along the lines, $z$ is the depth toward the substrate, and the plane of incidence is perpendicular to the lines. The complex refractive index is written $N = n + ik$.

## 1. Why Does the Thin-Film Method Stop Working in a Grating

First recall how a thin film was solved ([Ellipsometry Theory 3](/en/posts/ellipsometry-thin-film-multilayer-reflectance/)). In each layer the permittivity changes only with depth and is constant across the layer. The transverse wavenumber $$k_x$$ of the light is then the same in every layer; that is what Snell's law says. So the light in one layer is fully described by two plane waves, one going down and one coming up (Fig 1(a)). The unknowns are two amplitudes per layer, and two boundary conditions at each interface fix them.

<img src="/assets/img/posts/ocd-rcwa-fourier-modes/en/fig1-orders-ladder.png" alt="A pair of plane waves in a thin film, plane waves of each order in a grating layer, and the ladder of transverse wavenumbers" width="900">
_Fig 1. (a) In a thin film the transverse wavenumber is the same in every layer, so one pair of plane waves per layer suffices. (b) In a grating layer the light splits into plane waves of different directions, one for each diffraction order. (c) At a pitch of 100 nm and an angle of incidence of 65°, the transverse wavenumbers of the orders sit on a ladder with spacing $\lambda/P$. At 600 nm only the zeroth order propagates inside silicon; at 400 nm the $\pm 1$ orders propagate as well._

In a grating layer this picture breaks down. The permittivity $\varepsilon(x)$ changes across the layer, taking the value of silicon in the lines and that of air in the gaps. A single plane wave sent in bends differently in the line and in the gap, so one plane wave is not a solution. The effective medium of post 1 covered this unevenness with an average.

Not every direction can mix in, however. Shifting the grating by one period $P$ leaves the structure unchanged, so shifting the light by one period may change only its phase, and by a fixed amount. The only plane waves that satisfy this have transverse wavenumbers that differ from that of the incident light by integer multiples of $2\pi/P$ (Floquet's theorem). Normalized by $$k_0 = 2\pi/\lambda$$, they are

$$ k_m = \sin\theta - m\frac{\lambda}{P}, \qquad m = 0, \pm 1, \pm 2, \ldots $$

These are exactly the diffraction orders of the grating equation in section 2 of post 1. As Fig 1(c) shows, the values sit on a ladder with spacing $\lambda/P$. At a pitch of 100 nm and a wavelength of 600 nm the spacing is 6, so apart from the zeroth order (0.91) no order can propagate either in air (transverse wavenumber within 1) or in silicon (within 3.95). At 400 nm the spacing narrows to 4 and the index of silicon rises to 5.57, so the $\pm 1$ orders enter silicon. These are the thresholds post 1 found at 514 nm and 420 nm.

The light in a grating layer can therefore be written as a sum of the plane waves on this ladder. The ladder has no end, but high orders decay quickly, so it is cut somewhere. Two tasks remain: to write down how the permittivity mixes these plane waves, and to extract the solution of the layer from the mixed result.

## 2. Why Does a Periodic Structure Move the Transverse Wavenumber Only in Whole Steps

The mixing is done by the permittivity. $\varepsilon(x)$ also has period $P$, so it can be expanded in a Fourier series.

$$ \varepsilon(x) = \sum_p \varepsilon_p \, e^{i 2\pi p x / P} $$

If a line of width $fP$ (fill factor $f$) sits in the middle of the period, the coefficients come out in closed form.

$$ \varepsilon_0 = f\varepsilon_\mathrm{Si} + (1 - f), \qquad \varepsilon_p = (\varepsilon_\mathrm{Si} - 1)\frac{\sin(\pi p f)}{\pi p} \quad (p \ne 0) $$

The zeroth coefficient $$\varepsilon_0$$ is the arithmetic mean $$\varepsilon_\parallel$$ of post 1 itself. At 600 nm the permittivity of silicon is $15.6 + 0.2i$, and with a fill factor of 0.45, $$\varepsilon_0 = 7.6$$, $$\varepsilon_{\pm 1} = 4.6$$ and $$\varepsilon_{\pm 2} = 0.7$$. The coefficients fall off slowly, as $1/p$ (Fig 2(b)), because the function is a step with abrupt jumps.

<img src="/assets/img/posts/ocd-rcwa-fourier-modes/en/fig2-fourier-series.png" alt="Permittivity synthesized from a few terms, magnitude of the Fourier coefficients, and the convolution matrix" width="900">
_Fig 2. (a) The permittivity of a silicon grating with fill factor 0.45 (600 nm) synthesized from 3, 11 and 61 terms. Adding terms does not remove the ripple at the corners of the step. (b) The coefficients fall off slowly, as $1/p$. (c) The convolution matrix for 21 orders ($M = 10$). Equal values lie along each diagonal._

Now multiply the permittivity by a single plane wave $$e^{i k_0 k_n x}$$. Its product with the $p$-th term of the series is a plane wave whose transverse wavenumber is shifted by $2\pi p/P$. On the ladder, light on rung $n$ moves to rung $n - p$. The coefficient $$\varepsilon_p$$ is thus the strength of a shift by $p$ rungs. The grating never sends light off the ladder; it only moves light from rung to rung. This is why a few orders are enough to describe the field.

Write the field as a set of amplitudes $$S_m$$, one per order, and multiplying by the permittivity becomes multiplying the amplitude vector by a matrix.

$$ \left(\varepsilon E_y\right)_m = \sum_n \varepsilon_{n-m} S_n \quad\Longrightarrow\quad [\![\varepsilon]\!]_{mn} = \varepsilon_{n-m} $$

This matrix $$[\![\varepsilon]\!]$$ is called the **convolution matrix**. It is a Toeplitz matrix, with equal elements along each diagonal (Fig 2(c)); the main diagonal holds the mean $$\varepsilon_0$$ and the diagonals next to it hold $$\varepsilon_{\pm 1}$$. Cutting the orders to $2M + 1$ cuts this matrix to the same size.

Fig 2(a) shows how closely the truncated series resembles the step. With 3 terms it is a wave; with 61 terms it is a step, but a ripple of a little over 9 % (the Gibbs phenomenon) stays at every corner however many terms are added. For s polarization this ripple does almost no harm; for p polarization it causes trouble. That split is where post 3 starts.

## 3. What Eigenvalue Problem Do Maxwell's Equations Become in One Grating Layer

In s polarization the electric field lies along the lines. The field is described by $$E_y(x, z)$$ alone, and with the plane of incidence perpendicular to the lines nothing changes along $y$. Maxwell's equations then reduce to a single Helmholtz equation.

$$ \frac{\partial^2 E_y}{\partial x^2} + \frac{\partial^2 E_y}{\partial z^2} + k_0^2\,\varepsilon(x)\,E_y = 0 $$

There is a reason this equation is so clean. Because the electric field is parallel to the walls, it does not break when it crosses one, and no extra term appears where the permittivity changes. p polarization does not reduce this way.

Expand the field in the plane waves of the ladder and substitute.

$$ E_y(x, z) = \sum_{m=-M}^{M} S_m(z)\, e^{i k_0 k_m x} $$

Differentiating twice in $x$ multiplies each order by $$-k_0^2 k_m^2$$, and the product with the permittivity becomes the matrix of section 2. Collecting terms order by order leaves an ordinary differential equation for the amplitude vector $\mathbf{S}$.

$$ \frac{d^2 \mathbf{S}}{d z^2} = -k_0^2 \left([\![\varepsilon]\!] - \mathbf{K}^2\right) \mathbf{S}, \qquad \mathbf{K} = \mathrm{diag}(k_m) $$

Every derivative in $x$ has disappeared. A partial differential equation has turned into $2M + 1$ coupled ordinary differential equations, and these are solved by diagonalizing the matrix $$[\![\varepsilon]\!] - \mathbf{K}^2$$.

$$ \left([\![\varepsilon]\!] - \mathbf{K}^2\right) \mathbf{w}_j = q_j^2\, \mathbf{w}_j $$

Each eigenvector $$\mathbf{w}_j$$ is one **eigenmode** of the layer. A mode keeps its transverse shape (the ratios of its order amplitudes) and travels in depth as $$e^{\pm i k_0 q_j z}$$. The field in the layer is a sum of these modes.

$$ \mathbf{S}(z) = \sum_j \mathbf{w}_j \left(c_j^+ e^{i k_0 q_j z} + c_j^- e^{-i k_0 q_j z}\right) $$

$$c_j^+$$ is the amplitude going down and $$c_j^-$$ the amplitude coming up. Of the two possible square roots $$q_j$$, choosing the one with a positive imaginary part makes the $$c_j^+$$ term decay as it goes down and the $$c_j^-$$ term decay as it comes up.

The meaning of the equation shows in a uniform layer. If the permittivity is a constant $\varepsilon$, $$[\![\varepsilon]\!]$$ becomes $\varepsilon\mathbf{I}$, which is already diagonal. The eigenvalues are $$q_m^2 = \varepsilon - k_m^2$$, and each mode is a single order. $$k_0 q_m$$ is the depth wavenumber $$\sqrt{k_0^2\varepsilon - k_x^2}$$ of the $m$-th order plane wave, the $$k_0 N\cos\theta$$ used for thin films. All a grating does is fill this diagonal matrix with off-diagonal elements that mix the orders. A mode that comes out of this mixing is not a plane wave but a bundle of a few plane waves tied together in fixed proportions.

## 4. What Kind of Light Is an Eigenmode of a Grating Layer

To see what a mode is, take the rectangular version of the reference grating (fill factor 0.45, vertical walls).

First try the most extreme cut and keep only the zeroth order ($M = 0$). The matrix becomes $1 \times 1$ and holds only $$\varepsilon_0$$. The eigenvalue is $$q^2 = \varepsilon_0 - \sin^2\theta$$, which is the equation of a thin film whose permittivity is the arithmetic mean $$\varepsilon_\parallel$$. The effective-medium film of post 1 (for s polarization) is RCWA with a single order. Indeed, slicing the reference target into 32 layers and solving with $M = 0$ gives the same reflection coefficient as the effective-medium film of post 1 to within $4 \times 10^{-16}$. Whatever the effective medium gets wrong is the error of cutting the orders.

<img src="/assets/img/posts/ocd-rcwa-fourier-modes/en/fig3-modes.png" alt="Eigenvalues of the grating-layer modes, transverse profiles of the modes, and the difference between the fundamental mode and the effective medium against pitch" width="900">
_Fig 3. (a) $q^2$ of the TE modes of a rectangular silicon grating layer (dots), the roots of the closed-form dispersion relation (circles) and the effective-medium value (crosses). Only modes with a positive real part propagate through the layer. (b) Transverse profiles of the propagating modes. The grey bands are the silicon lines. (c) The difference between $q^2$ of the fundamental mode and the effective-medium value at 600 nm, plotted against the pitch._

With enough orders, many modes appear (Fig 3(a)). Most of them have a negative real part of $q^2$ and decay inside the layer. At 600 nm only one mode has a positive real part, that is, propagates through the layer. The eigenvalue of this fundamental mode is $q^2 = 8.04 + 0.13i$, larger than the effective-medium value $6.74 + 0.10i$. Converted to an effective index $$\sqrt{q^2 + \sin^2\theta}$$, it is 2.98, higher than the $$n_\parallel = 2.75$$ of post 1. The next mode has $q^2 = -19.0$ and falls by $1/e$ every 22 nm. After the full 80 nm height of the grating, only 3 % of it is left.

Why is the index of the fundamental mode higher than the average? The profile in Fig 3(b) answers this. The field of the fundamental mode is strongest in the middle of the silicon line and weaker, 0.58, in the middle of the gap. Just as light in an optical fibre gathers in the high-index core, the light in the grating gathers on the silicon side. Since it feels more of the permittivity where the field is strong, it sees an index higher than the plain average. The effective-medium approximation assumes that the field is even across the layer, and for that to hold the pitch must be short. Fig 3(c) shows the difference falling to a quarter each time the pitch is halved. This is the statement "s polarization converges as the square of the pitch", which section 5 of post 1 found in the reflection coefficient, now seen in the mode.

At 400 nm two modes propagate. The second mode is close to zero in the middle of the line and strong near the two walls (dashed line in Fig 3(b)). The real part of its $q^2$ crosses zero near 414 nm, where the mode turns propagating. Starting from the band near the wavelengths at which the first order opens inside silicon (420 nm and 514 nm), the grating layer carries light along two paths. This is the situation that no single average can stand in for.

Whether these modes are real can be checked outside RCWA. In a layer of alternating lines and gaps, the equation the modes must satisfy comes out in closed form. Requiring that $$E_y$$ and $$\partial E_y/\partial x$$ be continuous at each boundary, and tying these conditions together over one period, gives

$$ \cos(k_0 P\sin\theta) = \cos\beta_1 a\,\cos\beta_2 b - \frac{\beta_1^2 + \beta_2^2}{2\beta_1\beta_2}\sin\beta_1 a\,\sin\beta_2 b, \qquad \beta_i = k_0\sqrt{\varepsilon_i - q^2} $$

where $a = fP$ and $b = (1 - f)P$ are the widths of the line and the gap. This is the equation of Bloch waves in a periodic layered medium (Yariv & Yeh, section 6.2), and it has the same form as the Kronig-Penney model of an electron in a crystal. I found its roots by Newton's method and drew them as circles in Fig 3(a). The RCWA eigenvalues sit in the centres of the circles. The difference shrinks as orders are added; with 80 orders on each side it is $4 \times 10^{-7}$ at 600 nm and $3 \times 10^{-6}$ at 400 nm (section 7).

## 5. How Are the Layers Joined Together

The solution for one layer is in hand. Now join the air, the grating layer or layers, and the substrate. At each interface $$E_y$$ and the tangential magnetic field $$H_x$$ must be continuous at every $x$. Since the fields are expanded in orders, this condition holds order by order. A thin film had two conditions per interface; now there are $2(2M + 1)$. The form of the problem is the same; only its size grows.

<img src="/assets/img/posts/ocd-rcwa-fourier-modes/en/fig4-folding.png" alt="Folding the calculation upward from the substrate, and the reflection-coefficient error of the two methods against the number of orders" width="900">
_Fig 4. (a) Starting from the substrate, the admittance matrix is folded upward layer by layer, and the reflection coefficient is read at the top. (b) Error of $$r_s$$ for a rectangular grating (height 80 nm) relative to the value with 200 orders on each side. The transfer matrix, which carries the field straight from top to bottom, breaks down beyond 9 orders._

How to join them was already seen for thin films. The Rouard method in section 3 of Ellipsometry Theory 3 starts at the substrate and folds the reflection coefficient one layer at a time on the way up. It summarizes the whole structure below as one reflection coefficient, places one layer on top, and forms a new reflection coefficient. A grating is handled in exactly the same way, except that what summarizes the structure below is a matrix rather than a number.

The admittance is a convenient quantity for this summary. It is the matrix $\mathbf{Y}$ that maps the order amplitudes of $$E_y$$ ($\mathbf{S}$) on some plane to those of $$H_x$$ (or rather a quantity proportional to it, $\mathbf{U}$): $\mathbf{U} = \mathbf{Y}\mathbf{S}$. Only downgoing plane waves exist in the substrate, so the recursion starts from $$\mathbf{Y} = \mathrm{diag}(q_{\mathrm{sub},m})$$. Placing on top a layer of thickness $d$ with mode matrix $\mathbf{W}$ and eigenvalues $$\mathbf{Q} = \mathrm{diag}(q_j)$$ gives

$$ \mathbf{R} = (\mathbf{W}\mathbf{Q} + \mathbf{Y}\mathbf{W})^{-1}(\mathbf{W}\mathbf{Q} - \mathbf{Y}\mathbf{W}), \qquad \mathbf{X} = \mathrm{diag}\left(e^{i k_0 q_j d}\right) $$

$$ \mathbf{Y}_\text{top} = \mathbf{W}\mathbf{Q}\,(\mathbf{I} - \mathbf{X}\mathbf{R}\mathbf{X})\left[\mathbf{W}(\mathbf{I} + \mathbf{X}\mathbf{R}\mathbf{X})\right]^{-1} $$

Here $\mathbf{R}$ is the fraction of each mode sent back at the bottom face of the layer, and $\mathbf{X}$ is the phase and attenuation a mode picks up crossing the layer once. Folding all the way to the top gives the reflected amplitudes.

$$ \mathbf{r} = (\mathbf{Q}_\mathrm{inc} + \mathbf{Y})^{-1}(\mathbf{Q}_\mathrm{inc} - \mathbf{Y})\,\boldsymbol{\delta} $$

$\boldsymbol{\delta}$ is the incident vector, with 1 in the zeroth order only, and the zeroth component of $\mathbf{r}$ is the $$r_s$$ that OCD measures. Turn every matrix into a number ($\mathbf{W} = 1$) and the first equation becomes the Fresnel reflection coefficient of an interface, the second the Rouard recursion, and the third the reflection at the top interface. The thin-film calculation has been lifted to matrices without changing a single letter.

In code it is about twenty lines. The full file is `_code/ocd-rcwa-fourier-modes/rcwa_te.py`.

```python
# core of rcwa_te.py (physics convention exp(-i w t), layers listed top to bottom)
def solve_te(wl, theta_deg, pitch, layers, eps_sub, M=20, eps_inc=1.0):
    N, I, k0 = 2 * M + 1, np.eye(2 * M + 1), 2 * np.pi / wl
    m, k = orders(wl, theta_deg, pitch, M, np.sqrt(eps_inc))   # k_m = sin(th) - m wl/P
    q_inc = branch(np.sqrt(eps_inc - k ** 2 + 0j))
    q_sub = branch(np.sqrt(eps_sub - k ** 2 + 0j))
    Y = np.diag(q_sub)                                         # substrate: U = q S
    for (d, e1, e2, f) in reversed(layers):                    # fold upward from the bottom layer
        q2, W = np.linalg.eig(conv_matrix(e1, e2, f, M) - np.diag(k ** 2))
        q = branch(np.sqrt(q2 + 0j))                           # Im q >= 0
        X = np.exp(1j * k0 * q * d)                            # |X| <= 1
        WQ = W * q[None, :]
        R = np.linalg.solve(WQ + Y @ W, WQ - Y @ W)
        G = (X[:, None] * R) * X[None, :]                      # X R X
        Y = (WQ @ (I - G)) @ np.linalg.inv(W @ (I + G))
    inc = np.zeros(N, dtype=complex); inc[M] = 1.0
    r = np.linalg.solve(np.diag(q_inc) + Y, (np.diag(q_inc) - Y) @ inc)
    return r[M]
```

What to notice in this arrangement is that every exponential in $\mathbf{X}$ is a decaying one. For an evanescent mode $$\lvert e^{i k_0 q d}\rvert$$ is merely very small; it never exceeds 1. The transfer matrix, which carries the field straight from top to bottom (the TMM of section 4 of Ellipsometry Theory 3 lifted to matrices), is another story. To express the field below a layer in terms of the field above it, the transfer matrix must also use $$e^{-i k_0 q d}$$, the exponential in which evanescent modes grow backwards. At 600 nm the evanescent mode of order 10 grows by a factor of $10^{22}$ across the 80 nm height. A double-precision number holds about 16 digits, so mixing numbers that large and that small in one matrix wipes out the information carried by the small ones. Fig 4(b) shows the result. The difference between the two methods grows by a factor of tens to a hundred with each order added on each side. From $10^{-9}$–$10^{-8}$ at order 6 it passes $10^{-5}$ at order 8, as large as the truncation error itself, and at order 10 it is as large as the reflection coefficient. The folding method converges steadily up to 200 orders.

The code of post 1 and opticore do the same job with a different arrangement. For each layer they build a scattering matrix (S-matrix) that links incoming and outgoing waves, and they combine these with the Redheffer star product (Rumpf 2011). This S-matrix is also built to use only decaying exponentials, so it is stable. The scattering-matrix method in section 5 of Ellipsometry Theory 3 shares only the name; it is a different way of splitting interfaces and layers. A different arrangement gives different intermediate matrices, but the reflection coefficient must come out the same. The next section checks that.

## 6. How Do We Know the Calculation Is Right

To trust a newly written calculator, one first feeds it problems whose answers are known. I set up six checks of different kinds.

| Check | Expected | Result |
|---|---|---|
| Uniform film (fill factor 1) | Airy formula of a single film (Ellipsometry Theory 1 and 3) | difference $4 \times 10^{-16}$ |
| Lossless grating, $R + T$ over all orders | 1 | difference $2 \times 10^{-15}$ |
| Zeroth order only ($M = 0$) | effective-medium film of post 1 | difference $4 \times 10^{-16}$ |
| Modes of a lamellar grating | roots of the closed-form dispersion relation | difference $4 \times 10^{-7}$ (80 orders on each side) |
| $$r_s$$ of the reference target, 300–800 nm | code of post 1 (S-matrix, other time convention) | difference $2 \times 10^{-13}$ |
| $$r_s$$ of the reference target, 300–800 nm | opticore (commit 7a958a0) | difference $6 \times 10^{-11}$ |

A uniform film and energy conservation are basic checks for any calculator. For the energy check I also lengthened the pitch to 400 nm and 700 nm, to include cases in which four reflected orders and six transmitted orders actually carry light. The zeroth-order limit and the dispersion relation of the modes are closed-form results outside RCWA, as seen in section 4. The code of post 1 differs from this one right from the formulation: it combines layers with S-matrices and writes the time dependence as $$e^{+j\omega t}$$. The two codes agree to within $2 \times 10^{-13}$ at 251 wavelengths for the reference target.

The RCWA in opticore is part of a program I have been developing separately, a third implementation built differently from the other two. The complex $$r_s$$ that opticore returned for the same reference target agrees with mine to within $6 \times 10^{-11}$ at 51 wavelengths. The numbers I received carry ten decimal places, so this difference is the size of the rounding. Two conventions had to be aligned before the comparison. opticore writes the complex refractive index as $n - ik$, so its values are the complex conjugates of this post's, and it numbers the diffraction orders with the opposite sign. Once these two are aligned, every other number agrees as well. The rectangular line solved with 2 to 200 orders on each side agrees order by order; the per-order efficiencies of the lossless grating in Fig 5(a) and the threshold of the Rayleigh anomaly (762.523 nm) agree; and the mode eigenvalues of section 4 agree. In other words, the three implementations do not merely share the converged end value. Cut at the same number of orders, they give the same truncated answer.

<img src="/assets/img/posts/ocd-rcwa-fourier-modes/en/fig5-checks.png" alt="Rayleigh anomaly of a lossless grating with 400 nm pitch, and the reflection-coefficient magnitudes of the reference target" width="900">
_Fig 5. (a) Zeroth- and +1st-order reflection efficiencies of a lossless grating with a pitch of 400 nm (line permittivity 4, height 80 nm, substrate index 1.5, angle of incidence 65°). The zeroth order kinks at 762.5 nm, where the +1st order can no longer leave into air. (b) $$\lvert r_s\rvert$$ of the reference target (this post's code) and $$\lvert r_p\rvert$$ (the code of post 1). The dip in Fig 4 of post 1 is present only in $$r_p$$._

I also included one phenomenon whose answer is known: the Rayleigh anomaly, an abrupt kink in reflection at the wavelength where a new diffraction order opens or closes. I took the 400 nm pitch grating of Fig 2 in post 1, replaced its materials with lossless ones and solved it (Fig 5(a)). At 65° incidence, the +1st order can leave into air up to $\lambda = P(1 + \sin\theta) = 762.5$ nm. At shorter wavelengths the +1st order takes a little over 3 % of the light in reflection; within the last 20 nm before the threshold this falls quickly to zero. At the same point the zeroth-order reflection efficiency kinks. Over the 10 nm below the threshold it is almost flat, going from 0.274 to 0.276; past the threshold it climbs to 0.284 within 2.5 nm. The share given up by the +1st order moves to the other orders. The kink sits exactly at the threshold of the grating equation, and on both sides of it the sum over all orders is 1 to within $2 \times 10^{-14}$.

What about s polarization on the reference target? In Fig 5(b), $$\lvert r_s\rvert$$ falls gently from 0.87 to 0.62 over 300–800 nm. The narrow dip near 408 nm seen in section 4 of post 1 is not there. Overlaying $$\lvert r_p\rvert$$ computed with the code of post 1 shows that the dip was $$\lvert r_p\rvert$$ falling to 0.30 at 408 nm. The dip that post 1 left unexplained belongs to p polarization, and post 3 takes it up.

## 7. How Many Orders Are Enough

In RCWA a practitioner really decides only one thing: how many orders to keep. More orders give more accuracy, but the matrices grow as the square of $(2M + 1)$ and the eigenvalue problem grows heavier as its cube.

<img src="/assets/img/posts/ocd-rcwa-fourier-modes/en/fig6-convergence.png" alt="Error of r_s and of the fundamental-mode eigenvalue against the number of orders" width="900">
_Fig 6. (a) Error of $$r_s$$ for the rectangular grating and the reference target (32 slabs) against the number of orders $M$ on each side. The reference values use 200 orders on each side for the rectangle and 150 for the reference target. (b) Deviation of the fundamental-mode eigenvalue of the rectangular grating from the root of the closed-form dispersion relation. The dashed line is $M^{-3}$._

Fig 6(a) gives the answer. Each time $M$ doubles, the error of the s reflection coefficient falls to nearly one eighth. The slope measured between orders 7 and 40 is $-2.89$ to $-2.98$, roughly $M^{-3}$. This holds for the rectangle and equally for the reference target with its tilted walls cut into 32 layers. In numbers, with 10 orders on each side the error is $6 \times 10^{-6}$ at 600 nm and $3 \times 10^{-5}$ at 400 nm; with 30 orders it is $2 \times 10^{-7}$ and $1 \times 10^{-6}$. In section 6 of post 1, 1 nm of CD moved $\Delta$ by up to 5.5°. An error of $10^{-5}$ in the reflection coefficient corresponds to less than 0.002° in $\Psi$ and $\Delta$. For s polarization alone, 10 orders on each side are enough. The mode eigenvalues approach the closed-form values at the same rate (Fig 6(b)).

<img src="/assets/img/posts/ocd-rcwa-fourier-modes/en/fig7-fields.png" alt="Electric-field magnitude in and around the grating synthesized with 1, 3 and 61 orders" width="900">
_Fig 7. $$\lvert E_y\rvert$$ in and around a rectangular silicon grating (white outline), computed with different numbers of orders. The incident amplitude is 1. The top row is 600 nm and the bottom row 400 nm. With the zeroth order alone the field is even across the layer; with more orders it gathers in the silicon lines._

A picture of the field makes the work of the orders visible (Fig 7). With the zeroth order alone, the field changes only with depth and is even across the layer: it is the field of the effective-medium film. Keeping orders up to 1 on each side, only 3 in all, already gives the 600 nm field nearly its full shape, gathered in the silicon line; by eye it is hard to tell apart from the picture with 61. At 400 nm, 3 and 61 orders differ visibly near the walls and toward the substrate. The wavelength inside silicon is short, so the field pattern is fine, and since the first order propagates in silicon, more orders actually do work. That is also why in Fig 6(a) the error at 400 nm is four to five times that at 600 nm.

s polarization converges this fast because the field is smooth. $$E_y$$ is parallel to the walls, so it does not break across them, and its derivative in $x$ (proportional to the $z$ component of the magnetic field) is continuous too. A function with neither breaks nor kinks has a quickly converging Fourier series. The permittivity is a step and ripples as in Fig 2, but multiplying that step by a smooth field is written correctly with the convolution matrix. This is called Laurent's rule, and Li (1996) worked out when it may be used.

In p polarization this premise fails. The transverse component of the electric field jumps across a wall by the ratio of the permittivities of silicon and air. A discontinuous permittivity is then multiplied by a discontinuous field, and with the same convolution matrix the result converges slowly however many orders are added. Post 1 and opticore used 30 orders on each side for the reference target not because of s polarization but because of p polarization.

## Summary

- A thin film has one transverse wavenumber per layer and is solved with a pair of plane waves. In a grating layer the permittivity changes across the layer, and a single plane wave is not a solution. Periodicity, however, restricts the plane waves that can mix to the ladder of diffraction orders.
- The Fourier coefficients of the permittivity are the strengths with which it moves light between rungs of the ladder. With the field written as order amplitudes, multiplying by the permittivity becomes multiplying by the Toeplitz convolution matrix $$[\![\varepsilon]\!]$$.
- For s polarization, Maxwell's equations in a grating layer become a single eigenvalue problem, $$([\![\varepsilon]\!] - \mathbf{K}^2)\,\mathbf{w} = q^2\mathbf{w}$$. An eigenmode is light made of a few plane waves bound together in fixed proportions.
- Cut to the zeroth order alone, RCWA is exactly the effective-medium film of post 1. The fundamental mode at 600 nm gathers in the silicon lines and sees a higher index than the effective medium (2.98 against 2.75), and the difference shrinks as the square of the pitch. At 400 nm two modes propagate.
- Layers are folded upward from the substrate with admittance matrices. This is the Rouard recursion lifted to matrices, and because it uses only decaying exponentials it stays stable even with 200 orders. The transfer matrix, which carries the field straight through, breaks down at 10 orders on each side.
- The code was checked against a uniform film, energy conservation, the effective-medium limit, a closed-form dispersion relation and two other implementations. The Rayleigh anomaly sits exactly at the threshold of the grating equation. The 408 nm dip of post 1 is not in $$r_s$$ but in $$r_p$$.
- The s reflection coefficient converges roughly as $M^{-3}$ with the number of orders and reaches the $10^{-5}$ level with 10 orders on each side, because the field neither breaks nor kinks at the walls.

The next post moves on to p polarization. When the electric field breaks across the walls, the same convolution matrix converges slowly however many orders are added. The remedy is the factorization rules (Li 1996), which decide for each field component whether to multiply by the convolution matrix of the permittivity or to divide by that of its reciprocal. The next post builds the TM version with those rules and uses that code to settle what the 408 nm dip of post 1 was.

## References

- R. C. Rumpf, "Formulation of rigorous coupled-wave analysis (RCWA)," lecture notes, Lecture 7a, *Advanced Computation: Computational Electromagnetics* (2020). Derivation and history of RCWA.
- M. G. Moharam, E. B. Grann, D. A. Pommet, T. K. Gaylord, "Formulation for stable and efficient implementation of the rigorous coupled-wave analysis of binary gratings," *J. Opt. Soc. Am. A* **12**, 1068 (1995), [doi:10.1364/JOSAA.12.001068](https://doi.org/10.1364/JOSAA.12.001068). RCWA formulation for binary gratings.
- R. C. Rumpf, "Improved formulation of scattering matrices for semi-analytical methods that is consistent with convention," *Prog. Electromagn. Res. B* **35**, 241 (2011), [doi:10.2528/PIERB11083107](https://doi.org/10.2528/PIERB11083107). Scattering matrices and the Redheffer star product.
- L. Li, "Use of Fourier series in the analysis of discontinuous periodic structures," *J. Opt. Soc. Am. A* **13**, 1870 (1996), [doi:10.1364/JOSAA.13.001870](https://doi.org/10.1364/JOSAA.13.001870). Laurent's rule and the inverse rule.
- A. Yariv, P. Yeh, *Optical Waves in Crystals*, Wiley (1984), sections 6.1–6.2. Bloch waves in periodic media and the dispersion relation of a periodic layered medium (Eq. 6.2-24).
- D. E. Aspnes, A. A. Studna, "Dielectric functions and optical parameters of Si, Ge, GaP, GaAs, GaSb, InP, InAs, and InSb from 1.5 to 6.0 eV," *Phys. Rev. B* **27**, 985 (1983), [doi:10.1103/PhysRevB.27.985](https://doi.org/10.1103/PhysRevB.27.985). Optical constants of silicon; the table was taken from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si&page=Aspnes) (CC0).
- Code: `_code/ocd-rcwa-fourier-modes/` in the repository (rcwa_te.py, modes.py, study.py, verify.py, generate_figures.py).
