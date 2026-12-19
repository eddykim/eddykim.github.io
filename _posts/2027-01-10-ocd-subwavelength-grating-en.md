---
layout: post
title: "Optical Critical Dimension Metrology 1 — How Can Light Measure the Width of a Line Thinner Than Its Wavelength?"
date: 2027-01-10 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ocd-subwavelength-grating/
page_id: ocd-subwavelength-grating
categories: [Optics, Scatterometry]
tags: [ocd, scatterometry, effective-medium, form-birefringence, ellipsometry]
description: "How the zeroth order from a 100 nm pitch silicon grating remembers the line width, and how far an effective-medium film can mimic it."
math: true
---

The lines that form the transistors of a semiconductor chip are a few tens of nanometres wide. A production line measures that width on every wafer and after every process step. One widely used way to do it is with light: optical critical dimension (OCD) metrology. Yet the light an OCD tool uses has wavelengths of 300–800 nm, about ten times the width it is meant to measure. A microscope image taken with such light does not resolve the individual lines; they blur into grey ([Wave Optics 4](/en/posts/wave-optics-fourier-imaging/)). How, then, can light measure the width of a line thinner than its wavelength?

The answer first. OCD does not look at the line. It shines light on a grating, in which the same line repeats periodically, and measures how the polarization of the returning light changes with wavelength. It then assumes a shape, computes the same spectrum, and adjusts the shape until the calculation matches the measurement. The shape does not come out of the measurement directly; it comes out through a model. The quality of OCD is therefore the quality of its model.

This post opens a series that builds that model from the ground up. The series sets up the forward model that computes a spectrum from a shape, moves on to the inverse problem of recovering the shape from the spectrum, asks whether the answer obtained that way can be trusted, and ends with diffraction-based overlay, a signal beyond the zeroth-order reflection. Every calculation is done with code I wrote for the post and checked against the results of opticore, an optical design and metrology program I am developing.

This post asks two things. How does a single beam returning from a grating whose pitch is shorter than the wavelength remember the shape of the line? And how far can the simplest model, the effective-medium approximation that treats the grating as a film of averaged index, mimic that memory?

## 1. Why Is Line Width Measured With Light

OCD is not the only way to measure line width. A critical-dimension scanning electron microscope (CD-SEM) images the line from above with an electron beam, a three-dimensional atomic force microscope (AFM) traces even the sidewalls with a probe tip, and a transmission electron microscope (TEM) looks at a cut cross-section at atomic resolution. These methods have the strength of seeing the shape directly. On the other hand, a CD-SEM sees only a small area at a time, and its beam can damage or charge the sample. An AFM is slow, and its tip cannot enter narrow gaps. A TEM needs the wafer to be cut, so it cannot be used on production wafers (Table 1 of Orji et al. 2018 compares five such methods).

OCD sits at the opposite end. A light spot a few tens of micrometres across illuminates hundreds of lines at once, so one measurement gives the average shape over the whole array. It does not scan, so it is fast, and light does not disturb the sample, so it is non-destructive. The price is twofold. It needs a dedicated target in which the same shape repeats over more than a few tens of micrometres, and it cannot measure a single isolated line. And because it reads the shape through a model rather than seeing it, two different shapes that give the same spectrum cannot be told apart. This second price is the subject of the later part of the series (posts 6–8).

<img src="/assets/img/posts/ocd-subwavelength-grating/en/fig1-chain.png" alt="Cross-section of the reference grating and the OCD measurement chain" width="900">
_Fig 1. Left, the cross-section of the reference target used throughout this series. Right, the OCD measurement chain, which compares the measured and computed spectra and adjusts the shape._

The right side of Fig 1 is the OCD measurement chain. The tool measures $\Psi$ and $\Delta$ at each wavelength. They are the magnitude and phase of the ratio of the p and s reflection coefficients,

$$ \rho = \frac{r_p}{r_s} = \tan\Psi \, e^{i\Delta} $$

([Ellipsometry Theory 1](/en/posts/ellipsometry-electromagnetic-fresnel/)). How a rotating polarizing element measures these two values was covered in [Ellipsometer 1](/en/posts/ellipsometer-oblique-rotating-element/). This series deals not with the instrument but with the sample: the model that computes $\Psi$ and $\Delta$ for a given shape, and the way to solve it backwards.

One convention should be stated. This series writes the complex refractive index as $N = n + ik$, the physics convention. The ellipsometry theory series used $N = n - jk$. $\Psi$ is the same in both conventions, and $\Delta$ only changes sign. For example, bare silicon measured at 633 nm and an angle of incidence of 65° gives $\Psi = 17.76°$ and $\Delta = -179.57°$ in this series' convention, and $\Delta = +179.57°$ in that of Ellipsometry Theory 1. The sign of the reflection coefficients is the same as in Ellipsometry Theory 1, so $$r_p = -r_s$$ at normal incidence.

The reference target is on the left of Fig 1. Silicon lines stand on a silicon substrate with a pitch of 100 nm. Each line is a trapezoid 80 nm high, its width measured at mid-height (the CD) is 45 nm, and its sidewall angle (SWA) is 86°. The sidewall angle is measured from the substrate plane, so 90° is a vertical wall. Light comes in at 65°, and the plane of incidence is perpendicular to the lines. The optical constants of silicon are taken from the table of Aspnes and Studna (1983). The target is the same as opticore's metrology example, so the numbers of the two programs can be compared in every post.

## 2. Why Does a Short-Pitch Grating Return Only the Zeroth Order

A grating illuminated with light sends diffracted light in several directions. On the reflection side the direction of order $m$ is set by the grating equation

$$ \sin\theta_m = \sin\theta - m\frac{\lambda}{P} $$

([Wave Optics 3](/en/posts/wave-optics-diffraction/)), where $\theta$ is the angle of incidence and $P$ the pitch. Orders with $$\lvert\sin\theta_m\rvert$$ greater than 1 cannot leave into air; they cling to the grating surface and decay. With a pitch of 100 nm and an angle of incidence of 65°, the $m = +1$ order leaves only if $\lambda \le P(1 + \sin\theta) = 190.6$ nm. Light of 300–800 nm therefore all comes back in the zeroth order, the specular direction.

<img src="/assets/img/posts/ocd-subwavelength-grating/en/fig2-orders.png" alt="Directions of the reflected diffraction orders in air and the transverse wavenumbers of the orders inside silicon" width="900">
_Fig 2. (a) At a pitch of 100 nm (solid) only the zeroth order returns to air at wavelengths longer than 190.6 nm; at a pitch of 400 nm (dashed) the +1 order appears up to 760 nm and the +2 order up to 380 nm. (b) Even at a pitch of 100 nm, the first order propagates inside silicon at wavelengths shorter than 514 nm._

Fig 2(a) shows this threshold. With a pitch of 400 nm the first order reaches air up to about 760 nm, but with a pitch of 100 nm a single zeroth-order beam is all that remains over the whole band above 300 nm. Most line gratings handled by OCD lie in this regime.

That does not mean there is only one order inside the grating. In a high-index medium such as silicon the propagation condition widens to $\lvert\sin\theta - m\lambda/P\rvert < n$. Fig 2(b) plots the index $n$ of silicon together with the transverse wavenumbers of the $\pm 1$ orders. The $m = +1$ order propagates in silicon below 514 nm, and the $m = -1$ order below 420 nm. An observer on the air side sees only the specular beam, but inside the lines and the substrate several orders are coupled, and together they set the magnitude and phase of that one beam.

In short, the information the tool receives is one complex number per wavelength, the two numbers $\Psi$ and $\Delta$. The shape of the line has to be carried by how these two numbers move with wavelength. What, then, does the zeroth-order reflection use to remember the shape of the line?

## 3. Why Do Light Along the Lines and Light Across Them See Different Indices

Start from the limit in which the pitch is much shorter than the wavelength. The light then cannot tell the lines from the gaps one by one and feels a uniform medium in which the two are mixed. The way they mix, however, depends on the direction of the electric field.

<img src="/assets/img/posts/ocd-subwavelength-grating/en/fig3-form-birefringence.png" alt="Electric field along and across the lines, and the two effective indices against fill factor" width="900">
_Fig 3. (a) When the electric field runs along the lines, the lines and gaps sit side by side like capacitors in parallel. (b) When the field crosses the lines, the two are connected in series. (c) The effective indices of a silicon–air grating against fill factor; the dashed line marks the reference target's fill factor of 0.45._

A capacitor analogy makes this easy. When the electric field lies along the lines (Fig 3(a)), the silicon strips and the air strips stand side by side like capacitors in parallel sharing the same voltage. The field component parallel to an interface is continuous across it, so the field is the same in both strips while the displacement differs from strip to strip. The average permittivity is the arithmetic mean of the two materials. When the field crosses the lines (Fig 3(b)), silicon and air are connected in series. Now the displacement normal to the interfaces is continuous, so it is the inverse of the permittivity that is averaged. With fill factor (line width over pitch) $f$ and line and gap permittivities $$\varepsilon_1$$ and $$\varepsilon_2$$,

$$ \varepsilon_\parallel = f\varepsilon_1 + (1-f)\varepsilon_2, \qquad \frac{1}{\varepsilon_\perp} = \frac{f}{\varepsilon_1} + \frac{1-f}{\varepsilon_2} $$

This birefringence created by structure is called **form birefringence** (Born & Wolf).

Consider the magnitudes. At 600 nm the index of silicon is 3.95. A silicon–air grating with a fill factor of 0.45 has $$n_\parallel = 2.75$$ and $$n_\perp = 1.31$$ (Fig 3(c)). The difference, 1.44, is more than eight times that of calcite (about 0.17), a crystal known for its large birefringence. The only material is isotropic silicon, and this much anisotropy comes from shape alone.

In this limit the grating is a uniaxial film whose optic axis is the period direction ($x$). With the plane of incidence perpendicular to the lines, s polarization has its field along the lines and sees only $$\varepsilon_\parallel$$. p polarization has its field in the plane of incidence: its transverse component sees $$\varepsilon_\perp$$, and its depth component, which lies along the walls, sees $$\varepsilon_\parallel$$. Because the two polarizations see different permittivities, $\Psi$ and $\Delta$ become sensitive to the fill factor. A change in line width changes $f$, and a change in $f$ moves the two effective permittivities differently. This is the simplest route by which the zeroth-order reflection remembers the line width.

When the sidewalls are tilted, the fill factor changes with depth. The grating is then cut into thin slabs, each slab is given its own effective medium, and the stack is computed as a thin-film stack (the Rouard method of [Ellipsometry Theory 3](/en/posts/ellipsometry-thin-film-multilayer-reflectance/)). The sidewall angle enters the signal as the slope with which the fill factor changes over depth. How many slabs are needed is the subject of post 4.

## 4. How Well Does an Effective-Medium Film Mimic the Reference Grating

Now compare the effective-medium film with a rigorous solution. The rigorous solution was obtained with rigorous coupled-wave analysis (RCWA), which expands the field inside the grating in many diffraction orders and solves Maxwell's equations. What RCWA solves is the subject of posts 2 and 3. Here the orders run from $-30$ to $+30$, 61 in all, with 32 slabs, and the $\Psi$ and $\Delta$ of this setting agree with a calculation using twice as many orders and slabs to within 0.06° in $\Psi$ and 0.10° in $\Delta$. The spectra opticore computes with the same two settings agree with mine to the sixth decimal place; because of the different convention, its $\Delta$ has the opposite sign.

<img src="/assets/img/posts/ocd-subwavelength-grating/en/fig4-spectra.png" alt="Psi and Delta spectra of the reference grating, RCWA compared with the effective-medium film" width="900">
_Fig 4. $\Psi$ and $\Delta$ of the reference target computed with RCWA (solid) and with the effective-medium film (dashed). The grey band marks wavelengths below 514 nm, where the first order propagates inside silicon._

In Fig 4 the two calculations look alike only at long wavelengths. Above 520 nm, $\Delta$ agrees to within 0.8°. $\Psi$, however, comes out 3.7–5.0° too large: at 600 nm RCWA gives 37.3° and the effective medium 42.1°. Below 514 nm even the shapes differ. The RCWA $\Psi$ drops into a narrow dip down to 20.5° near 408 nm, and $\Delta$ bends by nearly 40° at the same place. The effective-medium film instead rises to nearly 45° there. The dip lies just below 420 nm, where the $m = -1$ order of Section 2 opens inside silicon. A rapid change of reflection near a wavelength at which a new diffraction order opens is called a grating anomaly (Wood's anomaly). This post does not settle exactly which resonance the dip is. What matters here is that the effective-medium film has no such structure at all.

The reason lies in what the pitch is compared with. The effective-medium approximation assumes the pitch is short enough that light cannot tell lines from gaps. The length to compare with is not the wavelength in air but the wavelength inside the line material, $\lambda/n$. Inside silicon the wavelength is 217 nm at 800 nm, a little more than twice the pitch; 152 nm at 600 nm; and 72 nm at 400 nm, shorter than the pitch. The assumption that "the pitch is much shorter than the wavelength" holds at no wavelength for this target. As seen in Section 2, below 514 nm the first order actually propagates inside the lines, something an averaged medium cannot mimic. That only the zeroth order returns on the air side is no guarantee that the effective medium is right.

## 5. How Fast Does the Approximation Improve as the Pitch Shrinks

Does the approximation then improve if the pitch is made short enough? And if it does, how fast? The question is practical. If the error falls as the square of the pitch, halving the pitch cuts the error to a quarter; if it falls linearly, halving the pitch only halves it.

To keep the sidewall slope out of the picture, I took rectangular lines (fill factor 0.45, height 80 nm), halved the pitch from 100 nm down to 3.125 nm, and computed the reflection coefficients with RCWA and with the effective medium.

<img src="/assets/img/posts/ocd-subwavelength-grating/en/fig5-scaling.png" alt="Reflection-coefficient error of the effective-medium approximation against pitch, slope 2 for s and slope 1 for p" width="640">
_Fig 5. Difference in reflection coefficient between the effective-medium film and RCWA for rectangular silicon lines, plotted against pitch. For s polarization (blue) it falls as the square of the pitch, for p polarization (red) only linearly._

The two polarizations in Fig 5 have different slopes. Measured over the three shortest pitches, the slope is 2.00 for s and 0.99 for p. The values barely change when the number of orders is raised from 41 to 81, so the difference is physics, not truncation error. At 600 nm the difference in $\Psi$ is 3.80° at a pitch of 100 nm and 0.10° at 6.25 nm.

Why is p alone slow? The electric field of s polarization lies along the lines and never crosses a wall. The field is smooth everywhere inside the grating, and its difference from the effective medium is only the correction due to the finite pitch, a term of order $(P/\lambda)^2$. p polarization is different. The transverse component of its field jumps by the permittivity ratio of silicon to air every time it crosses a wall. Deep inside the grating this jagged field settles into a steady pattern, but near the top and bottom faces of the grating it must rearrange itself to join the uniform media above and below. That rearrangement takes place over the depth in which the higher diffraction orders decay, a thickness of about one pitch. The picture resembles the fringe field at the edge of a parallel-plate capacitor. Since the thickness of this boundary layer is proportional to the pitch, the error it adds to the reflection coefficient is also proportional to the first power of the pitch.

opticore reached the same conclusion. The validation report written while building its metrology module first stated the criterion "the difference from the effective medium falls as $(P/\lambda)^2$", then, after measuring, recorded that it does not hold for p. The orders measured in that report are 1.997 for s and 1.001 for p. My code and opticore are separate implementations, and they reached the same conclusion. So do the numbers opticore recomputed for this post on the same rectangular grating, with 60 orders on each side and a check at 120 that barely changed the values. The orders measured between pitches of 12.5 nm and 6.25 nm are 2.002 for s and 0.99 for p at 600 nm, and the reflection coefficient at each pitch agrees with mine to within 0.00002.

What this means in practice is simple. The p-polarization error of the effective-medium approximation persists until the pitch is quite short, and adding higher-order corrections to the effective permittivities does not remove the boundary-layer share. The reference target, at a pitch of 100 nm, is far from the regime in which the approximation converges.

## 6. How Much Does 1 nm of Line Width Move the Signal

How much does it matter in practice that the effective medium is wrong? The yardstick is how far the signal moves when the shape changes. For the reference target I computed with RCWA how much $\Psi$ and $\Delta$ change when the CD is widened by 1 nm, the sidewall is raised by 0.5°, and the height is increased by 1 nm.

<img src="/assets/img/posts/ocd-subwavelength-grating/en/fig6-sensitivity.png" alt="Change in Psi and Delta for small changes in CD, sidewall angle and height" width="900">
_Fig 6. Change in $\Psi$ and $\Delta$ of the reference target, computed with RCWA, when the CD is widened by 1 nm, the sidewall angle raised by 0.5°, or the height increased by 1 nm. The red dashed line is the change the effective-medium film gives for the 1 nm CD increase._

Widening the CD by 1 nm moves $\Psi$ by up to 2.2° near 418 nm and $\Delta$ by up to 5.5° near 406 nm. A sidewall change of 0.5° moves them by 0.6° and 2.8°, and 1 nm of height by 0.3° and 1.4°. The signal is largest in the dip seen in Section 4, the band in which the first order opens inside silicon. Above 520 nm, 1 nm of CD moves $\Psi$ by 0.3–0.4° and $\Delta$ by 0.6–1.1°. The same four changes computed with opticore on a 10 nm grid agree with mine to the sixth decimal place.

The red dashed line is the same CD change computed with the effective-medium film. At long wavelengths it moves by about as much as RCWA, but the dip at 400–450 nm is missing entirely. The model is blind to the band in which the signal is largest.

Put these numbers beside the error of Section 4 and the problem becomes clear. Even at long wavelengths the effective-medium film gets $\Psi$ wrong by 3.7–5.0°, more than ten times the signal of 1 nm of CD in the same band (0.3–0.4°). Fitting a measurement with such a model turns model error into shape error. Indeed, taking the RCWA spectrum as the measurement and fitting the CD of the effective-medium film over 520–800 nm with the CD alone gives 49.6 nm. That is 4.6 nm above the true value, and the residual of 2.6° at least shows that the model is wrong. Letting the CD, sidewall angle and height float together shrinks the residual to 0.6° and makes the fit look plausible. But the answer, a CD of 54.9 nm and a height of 73.5 nm, moves further away, and the sidewall angle sticks to 90°, the edge of the allowed range. Adding parameters to shrink the residual does not bring the answer closer to the truth. Reading sub-nanometre shape from a single zeroth-order beam takes a solver that computes the field inside the grating properly.

There is one more thing to see in Fig 6. In some bands the changes caused by CD, sidewall angle and height have similar shapes. Two parameters with similar signatures can stand in for each other in a measurement and are hard to determine separately. This correlation is the subject of post 6.

## Summary

- OCD does not look at the line. It reads the shape by matching the $\Psi$ and $\Delta$ spectra of the zeroth-order reflection from a periodic line grating to calculations from a shape model. It is fast and non-destructive but needs dedicated targets, and the quality of its answer is tied to the quality of the model.
- A grating with a pitch of 100 nm at 65° incidence returns only the zeroth order to air at wavelengths longer than 190.6 nm. Inside silicon, however, the first order propagates below 514 nm.
- A grating whose pitch is much shorter than the wavelength looks like a uniaxial film with form birefringence. A field along the lines sees the arithmetic mean, a field across them the harmonic mean. For a silicon–air grating the difference between the two indices is more than eight times that of calcite.
- For the reference target, however, the effective-medium film gets even the shape of the spectrum wrong below 514 nm and misses $\Psi$ by about 4° at long wavelengths too. The length to compare with is not the wavelength in air but the wavelength inside the line.
- Shrinking the pitch makes the approximation converge, but s converges as the square of the pitch and p only linearly. The slow convergence of p comes from a boundary layer at the top and bottom faces of the grating, a conclusion my code and opticore reached independently.
- 1 nm of CD moves $\Delta$ by up to 5.5°, and the signal is concentrated at 400–450 nm, where the first order opens inside silicon. The effective-medium film is blind to this band, and its remaining error at long wavelengths is also larger than the signal of 1 nm of CD. Fitted with this model, the CD comes out nearly 10 nm wrong even when the residual shrinks to a plausible 0.6°.

The next post builds that rigorous calculation, RCWA, from scratch. Expanding the permittivity of one grating layer in a Fourier series and splitting the field into the plane waves of the diffraction orders leaves one eigenvalue problem per layer. It starts with s polarization, whose field runs along the lines, and checks this post's numbers again with that code.

## References

- N. G. Orji et al., "Metrology for the next generation of semiconductor devices," *Nat. Electron.* **1**, 532 (2018), [doi:10.1038/s41928-018-0150-9](https://doi.org/10.1038/s41928-018-0150-9). Comparison of five line-width metrology methods (Table 1) and the limits of scatterometry.
- M. Born, E. Wolf, *Principles of Optics*, Pergamon. Form birefringence.
- D. E. Aspnes, A. A. Studna, "Dielectric functions and optical parameters of Si, Ge, GaP, GaAs, GaSb, InP, InAs, and InSb from 1.5 to 6.0 eV," *Phys. Rev. B* **27**, 985 (1983), [doi:10.1103/PhysRevB.27.985](https://doi.org/10.1103/PhysRevB.27.985). Optical constants of silicon; the table was taken from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si&page=Aspnes) (CC0).
- M. G. Moharam, E. B. Grann, D. A. Pommet, T. K. Gaylord, "Formulation for stable and efficient implementation of the rigorous coupled-wave analysis of binary gratings," *J. Opt. Soc. Am. A* **12**, 1068 (1995), [doi:10.1364/JOSAA.12.001068](https://doi.org/10.1364/JOSAA.12.001068). RCWA.
- R. C. Rumpf, "Improved formulation of scattering matrices for semi-analytical methods that is consistent with convention," *Prog. Electromagn. Res. B* **35**, 241 (2011), [doi:10.2528/PIERB11083107](https://doi.org/10.2528/PIERB11083107). The scattering-matrix formulation followed by the RCWA in this post.
- L. Li, "Use of Fourier series in the analysis of discontinuous periodic structures," *J. Opt. Soc. Am. A* **13**, 1870 (1996), [doi:10.1364/JOSAA.13.001870](https://doi.org/10.1364/JOSAA.13.001870). The inverse rule that fixes the convergence of p polarization.
- Code: `_code/ocd-subwavelength-grating/` in the repository (rcwa.py, ema.py, study.py, ema_fit.py, verify.py, generate_figures.py).
