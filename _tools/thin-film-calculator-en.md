---
layout: page
title: Thin-film reflectance & ellipsometry calculator
lang: en
lang-exclusive: ["en"]
permalink: /tools/thin-film-calculator/
page_id: thin-film-calculator
description: "Reflectance R and the ellipsometric angles Ψ·Δ of a multilayer stack versus wavelength, incidence angle, and thickness. Runs in the browser; exports CSV and shareable links."
math: true
toc: true
---

<link rel="stylesheet" href="/assets/css/tools.css">

To measure a film thickness you first have to know what the signal should look like for a given stack.
An instrument hands back a reflectance spectrum or a pair of $$\Psi, \Delta$$ curves, not a thickness;
the thickness is what you recover by asking which stack explains those curves. The forward calculation
therefore comes first. This page runs that forward calculation in the browser. Everything is computed
locally and no input leaves the page.

<div id="tfc" data-lang="en"></div>
<script type="module" src="/assets/js/tools/thin-film-ui.js"></script>

## How to use it

The stack is ordered from top to bottom: **ambient → film(s) → substrate**. You can add several films,
and thicknesses are given in nanometres. The ambient and the substrate carry no thickness; both are
treated as semi-infinite.

Pick one of three swept axes.

- **Wavelength** — what a spectroscopic reflectometer or spectroscopic ellipsometer records. The
  incidence angle is held fixed.
- **Incidence angle** — for angle-resolved measurements and for looking near the Brewster angle. The
  wavelength is held fixed.
- **First film thickness** — how the signal moves as the film grows. This is the curve process
  monitoring watches.

Optical constants are entered in one of three ways: a dispersion formula (fused silica uses Malitson's
Sellmeier equation), Cauchy coefficients, or a constant $$n, k$$. Tabulated $$n, k$$ data is not
bundled, because redistribution rights differ from source to source. For any other material, enter the
value at the wavelength you care about.

**Copy link** produces a URL that carries the current setup, so a reader opens exactly the screen you
saw. **Download CSV** exports every swept point.

## The equations

### A single interface

Each medium has a complex refractive index $$N = n - ik$$, so absorption enters as a negative
imaginary part. Snell's law $$N_0 \sin\theta_0 = N_j \sin\theta_j$$ gives a complex
$$\cos\theta_j$$ in every layer, and the interface between media $$a$$ and $$b$$ reflects as

$$
r_s = \frac{N_a \cos\theta_a - N_b \cos\theta_b}{N_a \cos\theta_a + N_b \cos\theta_b},
\qquad
r_p = \frac{N_b \cos\theta_a - N_a \cos\theta_b}{N_b \cos\theta_a + N_a \cos\theta_b}
$$

The sign of $$r_p$$ is where conventions split. This calculator uses the form above, the Fresnel
convention. The reflectance $$R = \lvert r \rvert^2$$ is convention-independent, but $$\Delta$$ below
comes out 180 degrees off if conventions are mixed.

### Several layers

Rouard's recursion folds the stack upward. Starting at the interface closest to the substrate,
everything below a given interface is collapsed into one equivalent medium.

$$
\rho_{M+1} = r_{M,M+1}, \qquad
\rho_m = \frac{r_{m-1,m} + \rho_{m+1} e^{-2i\beta_m}}{1 + r_{m-1,m}\,\rho_{m+1} e^{-2i\beta_m}}
$$

where $$\beta_m$$ is the phase accumulated on one pass through layer $$m$$,

$$
\beta_m = \frac{2\pi}{\lambda} N_m d_m \cos\theta_m
$$

What enters the recursion is not the bare reflection coefficient of the interface below, but
$$\rho_{m+1}$$, which already contains everything beneath it. The total reflection coefficient is
$$\rho_1$$ itself.

### Ellipsometric angles

An ellipsometer measures the ratio of the two polarization reflection coefficients,

$$
\rho = \frac{r_p}{r_s} = \tan\Psi \, e^{i\Delta}
$$

so $$\Psi = \arctan \lvert \rho \rvert$$ and $$\Delta = \arg \rho$$. $$\Psi$$ runs from 0 to 90
degrees and $$\Delta$$ from $$-180$$ to $$180$$ degrees.

## How far to trust it

Every value is computed twice, by Rouard's recursion and by the transfer-matrix (Abeles characteristic
matrix) method. The **self-check** line below the charts reports the difference between the two paths
live; it normally sits around $$10^{-16}$$.

Both paths were then checked against an outside reference. Three Python implementations from this
blog's ellipsometry series — Rouard, transfer matrix, and scattering matrix — agree with each other to
$$3.5 \times 10^{-16}$$, and 87 points of that consensus were exported as a reference table and
compared against the two browser paths. The reference points include a bare substrate with no film, an
absorbing film, a three-layer stack, total internal reflection, and two dispersion formulas.

| Compared | Worst error |
|---|---|
| Complex coefficients $$r_s, r_p$$ | $$7.0 \times 10^{-11}$$ |
| $$\Psi, \Delta$$ | $$2.2 \times 10^{-9}$$ deg |

The worst point is the critical angle for total internal reflection, and only that one point. There
$$1 - \sin^2\theta$$ sits on zero and the square root amplifies the cancellation. That is the
conditioning of the equation rather than a defect in the code; every other point falls below
$$7.6 \times 10^{-14}$$. Values immediately above and below a critical angle deserve exactly that much
less confidence.

The verification code and the reference table live in `_code/tools/thin-film-calculator/` in the
repository.

## Limitations

What this calculator does not model — the first place to look when it disagrees with a measurement.

- **Isotropic, homogeneous, plane-parallel layers only.** Anisotropic crystals, wedged layers, and
  graded composition are out of reach.
- **No roughness and no scattering.** Real surface roughness lowers reflectance and depolarizes the
  beam; every interface here is perfectly smooth.
- **Fully polarized light only.** A sample that depolarizes needs a Mueller-matrix treatment.
- **No transmittance.** Defining transmittance through an absorbing substrate takes care, so it is
  left out of v1.
- **No back-surface reflection.** The substrate is semi-infinite, so light returning from the back of
  a thin transparent substrate is not counted.
- Without tabulated $$n, k$$ data, a constant index is correct only at the wavelength it was taken
  from. Semiconductors and metals in particular vary strongly with wavelength.

## Related posts

- [Ellipsometry Foundations 1 — If a Detector Measures Only Intensity, How Do We Learn the Phase of Light?](/en/posts/ellipsometry-electromagnetic-fresnel/)
- [Ellipsometry Foundations 2 — How Many Numbers Does It Take to Describe the Polarization of Light?](/en/posts/ellipsometry-polarization-mueller-matrix/)
- [Ellipsometry Foundations 3 — How Is Light Reflected Many Times Inside a Thin Film Added Up into One Value?](/en/posts/ellipsometry-thin-film-multilayer-reflectance/)

## Citing a result

When a number from here goes into a note or a report, include the setup URL alongside it. With that
URL anyone can reproduce the same figure.

> Thin-film reflectance & ellipsometry calculator, Ed Kim. {{ site.url }}/en{{ page.url }} (accessed: date)
