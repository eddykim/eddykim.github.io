---
layout: page
title: Thin-film thickness fit
lang: en
lang-exclusive: ["en"]
permalink: /tools/thickness-fit/
page_id: thickness-fit
description: "Film thickness and its uncertainty from a measured reflectance spectrum or Ψ·Δ. Grid search plus Levenberg-Marquardt in the browser; the data never leave the page."
math: true
toc: true
---

<!-- 주소에 판 표시를 붙인다: Chirpy 의 캐시 우선 Service Worker 가 들고 있는 옛 tools.css 대신 새 규칙(.tkf-*)을 받게. -->
<link rel="stylesheet" href="/assets/css/tools.css?v=2026-12-14">

An instrument hands back a reflectance spectrum or a pair of $$\Psi, \Delta$$ curves, not a thickness. The
thickness is found by asking backwards which thickness would produce those curves. The
[thin-film calculator](/en/tools/thin-film-calculator/) runs the forward direction, from a stack to its
curves; this tool runs the reverse. Give it measured data and it finds the thickness (and any optical
constants you choose to fit), then shows how far that value can be trusted and whether it is the only
answer. Everything is computed on this page, and the data you enter go nowhere.

<div id="tkf" data-lang="en"></div>
<script type="module" src="/assets/js/tools/thickness-fit-ui.js"></script>

## How to use it

The page opens with an example loaded. It is the synthetic data used throughout the five posts of the
[optimization](/en/posts/optimization-gradient-descent/) series: 300 points of normal-incidence
reflectance from a 1490 nm SiO2 film on Si, with Gaussian noise of standard deviation 0.004 added. It was
generated with the same random numbers as the posts, so the answer should be the same 1490.12 nm. The data
file is [here](/assets/files/tools/thickness-fit/sio2-1490-synthetic.csv).

For your own data:

1. Choose the measured quantity. For reflectance pick the polarization (unpolarized is the mean of
   $$R_s$$ and $$R_p$$); for $$\Psi, \Delta$$ there is nothing to choose. If the horizontal axis is
   wavelength, give the angle of incidence; if it is the angle, give the wavelength.
2. Paste the data or open a file. One point per line, separated by commas, tabs or spaces. Header lines and
   lines starting with `#` are skipped. If the header carries names such as `wavelength`, `psi` or `delta`
   the columns are guessed; correct them below if the guess is wrong. A CSV exported from the thin-film
   calculator goes in as it is.
3. Describe the stack and tick **fit** on what should be fitted. Besides thickness you can fit $$n, k$$ of
   a constant-index film or $$A, B$$ of a Cauchy film. The ambient and the substrate are fixed.
4. Set the thickness search range and press **Fit**. The range can be generous, but the answer is sought
   only inside it.

The result shows the values with their standard uncertainties, the size of the residuals, and three plots:
data and fit, residuals, and the landscape of the sum of squared residuals against thickness. When two
thicknesses explain the data almost equally well, both are reported. The **setup link** carries the stack
and the range only; the data are left out.

## Equations

### Objective

With measured value $$y_i$$ at data point $$i$$ and model value $$f_i(\mathbf{p})$$ for parameters
$$\mathbf{p}$$, the residual is $$r_i = f_i(\mathbf{p}) - y_i$$. The tool minimizes the sum of squared
residuals.

$$
\mathrm{SSR}(\mathbf{p}) = \sum_{i=1}^{N} r_i^2
$$

Model values come from the same kernel as the thin-film calculator (Rouard recursion, $$N = n - ik$$,
Fresnel convention). In $$\Psi, \Delta$$ mode the $$\Psi$$ and $$\Delta$$ residuals, in degrees, are
concatenated, and each $$\Delta$$ residual is wrapped into $$-180$$ to $$180$$ degrees, so data reported
on 0 to 360 degrees give the same result. The $$J$$ of the optimization series is half of this value
($$J = \mathrm{SSR}/2$$).

### Choosing starting points

Thin-film interference makes SSR a function of thickness with many valleys. As post 4 of the optimization
series showed, a local optimizer stays at the bottom of the valley it starts in. So the first fitted
thickness is scanned on a grid first, with everything else held at its initial value. The grid spacing is
1/12 of the fringe period $$\lambda / (2 n \cos\theta)$$ of that layer at the shortest wavelength, which
puts more than twelve points in each valley. The grid is limited to between 201 and 2001 points, so a range
wider than about 170 fringe periods is scanned more coarsely. A local fit is started from each of the six
lowest local minima of the scanned landscape and from the initial value you entered, seven starts in all,
and the solution with the smallest SSR is kept.

### Levenberg-Marquardt

The local optimizer is the Levenberg-Marquardt (LM) method of post 3 of the optimization series. At each
step the Jacobian $$J_{ij} = \partial r_i / \partial p_j$$ is formed by central differences and the
following system is solved.

$$
\left(J^\mathsf{T} J + \mu D\right) \mathbf{h} = -J^\mathsf{T} \mathbf{r},
\qquad D = \mathrm{diag}\left(J^\mathsf{T} J\right)
$$

Post 3 used the identity matrix for $$D$$. Here the diagonal scaling proposed by Marquardt is used instead,
so that damping does not press on one quantity alone when quantities whose sizes differ by orders of
magnitude, such as a thickness in nanometres and a refractive index, are fitted together. $$\mu$$ is
adjusted by the gain ratio, the actual decrease divided by the decrease the linear model predicted.
Thickness is kept from going below zero, and the scanned thickness is kept inside the search range.

### Uncertainty

The covariance comes from the Jacobian at the solution.

$$
\mathrm{Cov}(\mathbf{p}) = s^2 \left(J^\mathsf{T} J\right)^{-1},
\qquad s^2 = \frac{\mathrm{SSR}}{N - P}
$$

$$P$$ is the number of fitted quantities. The $$\sigma$$ in the table is the square root of the diagonal of
this matrix; when more than one quantity is fitted, the correlation matrix is shown too. The formula
assumes the residuals are independent noise of equal size and nothing else. Residuals left by a wrong
model (an index error, roughness, back-side reflection) do raise $$s$$, but they move systematically with
the fringes, so $$\sigma$$ then understates the real uncertainty. If the residual plot shows stripes,
suspect the model before trusting $$\sigma$$.

### Is the answer unique

Among the solutions whose thickness differs from the best one by more than the larger of $$3\sigma$$ and
1 nm, the best is called the next best solution. If its SSR is within 1.5 times that of the best, or if
both explain the data perfectly with a residual RMS below $$10^{-6}$$, the result is flagged as ambiguous.
The commonest case is a measurement at one wavelength and one angle. There $$\Psi, \Delta$$ repeat in
thickness with period $$\lambda / (2 \sqrt{n^2 - \sin^2\theta_0})$$, so the thickness is determined only up
to whole multiples of that period.

## What can be trusted

The same problems were solved again along a path that shares no code with this tool. The forward model is
a transfer-matrix method written afresh in numpy instead of the Rouard recursion, the optimizer is scipy's
`least_squares` (MINPACK) instead of the hand-written LM, and the uncertainty is computed separately. There
are three cases.

| Case | Fitted | Difference in solution | Difference in $$\sigma$$ |
|---|---|---|---|
| Example (R, normal incidence, one film) | thickness | $$2 \times 10^{-7}$$ of $$\sigma$$ | under 0.001 % |
| Spectroscopic $$\Psi, \Delta$$ (70°), Cauchy film | thickness, $$A$$, $$B$$ | at most $$1 \times 10^{-5}$$ of $$\sigma$$ | under 0.001 % |
| Unpolarized R (45°), two films | both thicknesses | at most $$4 \times 10^{-8}$$ of $$\sigma$$ | under 0.001 % |

The example was also checked against the numbers in the posts. The thickness is $$1490.122 \pm 0.079$$ nm,
the same 1490.12 nm. The neighbouring valleys of the landscape bottom out at 1293.12 nm and 1688.55 nm,
and half their SSR values, 1.734 and 2.117, are the $$J$$ values 0.867 and 1.059 of post 4. The best SSR,
0.00477, matches the value expected when only noise is left, $$300 \times 0.004^2 = 0.0048$$.

Beyond that, the tests check that single-wavelength, single-angle $$\Psi, \Delta$$ yields two solutions
283.25 nm apart and is flagged as ambiguous, that measuring the same sample at 31 angles removes the
ambiguity, and that a calculator CSV fed straight in returns the original thickness. The test code is in
`_code/tools/thickness-fit/` of the repository.

## Limitations

- It inherits the calculator's limits: isotropic, homogeneous plane-parallel layers only, with no
  roughness, scattering, depolarization or back-side reflection.
- The landscape is scanned along the first fitted thickness only. When several thicknesses or optical
  constants are fitted together, the others start from the initial values you entered, and a badly wrong
  initial value can leave the fit in another valley.
- Data points are not weighted. If the measurement uncertainty varies from point to point, or the noise in
  $$\Psi$$ and $$\Delta$$ differs greatly, the noisier part pulls the result.
- The substrate is fixed. An error in its optical constants moves into the film thickness (the index of
  1.02 in post 3 of the optimization series is the extreme case).
- There are no tabulated $$n, k$$ data, so a constant index does not hold over a wide wavelength range.
  Semiconductor and metal substrates in particular change strongly with wavelength. For spectroscopic data,
  use a dispersion formula (Cauchy) or narrow the range.

## Related posts

- [Optimization 1 — When Thickness Cannot Be Solved Backwards from Reflectance, How Do We Search for It?](/en/posts/optimization-gradient-descent/)
- [Optimization 2 — Why Does Newton's Method Converge Fast Yet Sometimes Leap Somewhere Absurd?](/en/posts/optimization-newton-gauss-newton/)
- [Optimization 3 — Why Does Most Metrology Software Use the Levenberg-Marquardt Method?](/en/posts/optimization-levenberg-marquardt/)
- [Optimization 4 — How Does a Fit Escape When It Is Trapped in the Wrong Answer?](/en/posts/optimization-global-heuristics/)
- [Optimization 5 — Can a Neural Network Replace Iterative Fitting?](/en/posts/optimization-nn-regression/)
- [Thin-film reflectance & ellipsometry calculator](/en/tools/thin-film-calculator/)

## Citing a result

When a number from here goes into a note or a report, include the setup link alongside it. The link does
not carry the data, so keep the data file with it if the result is to be reproduced.

> Thin-film thickness fit, Ed Kim. {{ site.url }}/en{{ page.url }} (accessed: date)
