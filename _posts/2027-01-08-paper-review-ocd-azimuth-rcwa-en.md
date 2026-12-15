---
layout: post
date: 2027-01-08 20:00:00 +0900
title: "Paper Review 1 — Can Rotating the Wafer Alone Raise OCD Sensitivity by 30 %?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/paper-review-ocd-azimuth-rcwa/
page_id: paper-review-ocd-azimuth-rcwa
categories: [Paper Review, Optical Metrology]
tags: [paper-review, ocd, scatterometry, mueller-matrix, rcwa]
description: "We read a Solid-State Electronics paper that raises OCD sensitivity by choosing the azimuth, and test its claims with our own RCWA."
math: true
---

Optical critical dimension (OCD) metrology in production usually measures every process step under the same condition: an angle of incidence of 65° and an azimuth of 45°. The angle of incidence is tied to the optics of the tool and is hard to change. The azimuth is different. It only takes a rotation of the wafer on the stage. How much sensitivity, then, can be gained just by choosing the azimuth for each step?

A short paper answers this with numbers. It is a four-page article by Choi et al. in *Solid-State Electronics* (2023). The authors chose the best azimuth for each step with rigorous coupled-wave analysis (RCWA). They then reported that the sensitivity rises by about 30 % at two FinFET steps. The paper reviews on this blog take one paper per post and ask what it set out to answer, how it answered, and how far that answer can be trusted. This paper comes first because it deals with the same axis as the back-focal-plane metrology of [Ellipsometer Post 6](/en/posts/ellipsometer-back-focal-plane-micro/) and [Post 7](/en/posts/ellipsometer-snapshot-acse-system/): the azimuth.

The conclusion first. The claim that the azimuth changes the sensitivity, and the symmetry argument behind it, are correct. The paper's numbers also check out when recomputed. The "best azimuth", however, depends on how sensitivity is defined. In this post we solve a small line grating with an RCWA code written for the purpose and show that the best azimuth moves when the definition changes, even for the same structure. No figure or table of the paper is reproduced, and every quoted number carries its source. All figures are our own calculations.

## 1. What did the paper ask, and what did it answer with?

The paper asks whether each process step has its own azimuth with higher sensitivity than the 45° fixed in production. The evidence is two sets of calculations and one measurement.

| Target | Method | What was varied | Best azimuth | Sensitivity vs 45° |
|---|---|---|---|---|
| FinFET Fin step | RCWA | Fin width | 80° | +33.8 % |
| FinFET Gate step | RCWA | Gate length | 20° | +28.57 % |
| MBCFET source/drain step | Measurement and RCWA | Two wafers with different etch times | 25° | measured +9.82 %, computed +14.73 % |

_The numbers are taken from Tables 2 and 3 and Section 3 of the paper._

The simulated structures were built with TCAD (technology computer-aided design) tools developed in-house at Samsung Electronics. The azimuth was stepped from 0° to 90° in 5° steps with the angle of incidence held at 65°. The measurement used an Atlas 3 tool from Onto Innovation over the same range of angles. The three wafers came from one lot and differed only in their plasma and wet etch times, and the two with the largest difference (#1 and #3) were compared. The authors belong to the Computational Science and Engineering Team and the Foundry Metrology & Inspection Technology Team of Samsung Electronics.

One point should be settled first. The paper measures the azimuth from the normal of the FinFET front face, the $y$ axis along the Fin width. This post measures it from the period direction of the line grating. So $\phi = 0°$ here means the plane of incidence is normal to the lines, and $\phi = 90°$ means it runs along them. The paper's Fins run along $x$, so its 80° is a plane of incidence 10° away from the Fin lines. The Gates run along $y$, so its 20° is a plane 20° away from the Gate lines. The two optima look opposite as numbers, but measured from the line direction both are "nearly parallel to the lines, slightly oblique".

## 2. Why does polarization not mix when the plane of incidence is a mirror plane?

The paper uses 45° as the default because of symmetry. At 0° and 90° the off-diagonal elements of the Mueller matrix vanish. Why?

<img src="/assets/img/posts/paper-review-ocd-azimuth-rcwa/en/fig1-geometry.png" alt="Cross-section of a silicon line grating on a silicon substrate, and a top view of the lines, the plane of incidence and the azimuth" width="900">
_Fig 1. The line grating computed in this post. Left, the cross-section; right, the top view. The azimuth $\phi$ is the angle between the plane of incidence and the period direction of the grating._

Think of a mirror. Take the plane of incidence as a mirror and reflect the structure in it. When the plane is normal to the lines, as at 0° in Fig 2, the grating looks exactly like its mirror image. The same holds when the plane runs along the lines at 90°. At 45° the image differs from the original, because the lines appear tilted the other way.

Now the polarization. The electric field of p-polarized light lies in the plane of incidence, so the mirror leaves it unchanged. The field of s-polarized light is normal to the plane, so the mirror flips it. If the structure is mirror-symmetric, the reflection must respect that symmetry. An unchanged p wave cannot send out a flipped s wave. The cross-reflection coefficients $$r_{ps}$$ and $$r_{sp}$$, which turn p into s and s into p, are therefore zero. When the Jones matrix is diagonal, the 2×2 off-diagonal blocks of the Mueller matrix, namely $$m_{13}, m_{14}, m_{23}, m_{24}$$ and their transposes, all vanish (the Jones–Mueller correspondence of [Ellipsometry Theory 2](/en/posts/ellipsometry-polarization-mueller-matrix/)).

<img src="/assets/img/posts/paper-review-ocd-azimuth-rcwa/en/fig2-mirror.png" alt="The plane of incidence relative to the line grating at azimuths of 0, 45 and 90 degrees, and the largest off-diagonal-block element as a function of azimuth" width="950">
_Fig 2. At 0° and 90° the plane of incidence is a mirror plane of the grating; at 45° it is not. On the right is the largest absolute value of the four off-diagonal-block elements over 250–850 nm in our calculation. It is exactly zero at 0° and of order $$10^{-11}$$ at 90°._

The symmetry argument is solid. Chen et al. also showed, with a Mueller scatterometer that rotates the azimuth, that the off-diagonal elements of a line grating approach zero at 0° and 90° in measurement. The argument holds only when the structure is symmetric about that mirror plane, though. If the sidewalls lean to one side or stacked layers are shifted (overlay), the off-diagonal elements come back even at 0°. In that case the off-diagonal elements themselves become the signal of the asymmetry. The paper deals with dimensions of symmetric structures, so this limit does not shake its conclusion. The rule "avoid 0° and 90°" should not, however, be carried over to asymmetry metrology as is.

## 3. What does the sensitivity of Eq. (1) count?

If the azimuth changes the sensitivity, what is sensitivity measured by? The paper defines it as follows (Eq. (1) of the paper), rewritten here in this post's symbols.

$$
S = \frac{1}{9}\sum_{(i,j)} \frac{1}{2}\,\frac{1}{\lambda_2-\lambda_1}\int_{\lambda_1}^{\lambda_2}
\left\lvert m_{ij}^{\max}(\lambda) - m_{ij}^{\min}(\lambda) \right\rvert \, d\lambda
$$

Here $$m_{ij}^{\max}$$ and $$m_{ij}^{\min}$$ are the normalized Mueller elements with the dimension of interest at its largest and smallest possible values. The sum runs over the nine upper-triangle elements other than the element in row 1, column 1. The division by 2 reflects the range of a Mueller element, −1 to 1. In words: how far the spectrum moves when the dimension goes from one end to the other, averaged over wavelength for each element and then over the nine elements.

The definition is intuitive and cheap to compute. Three things are missing, though.

- There is no noise. A large movement is useless where the noise is large. Rotating the wafer may leave the noise of the optics unchanged, but the fact that noise differs between elements and wavelengths does not enter the formula.
- There is no similarity between parameters. Real OCD fits several dimensions together. Even if the signal of the dimension of interest is large, it is hard to separate from another dimension whose signal has a similar shape.
- The way of averaging can change the conclusion. An average of absolute values (L1) spreads a large change concentrated in a few elements and wavelengths evenly. At 0° and 90°, four of the nine elements are zero, and the average loses that much.

The first two are what the usual sensitivity and correlation analyses in OCD deal with. The third is less visible, but it shows up most strongly in the calculation of Section 5.

## 4. Do the paper's numbers hold when recomputed?

We recomputed the improvements from the raw values in Tables 2 and 3 of the paper.

| Case | Raw value at 45° | Raw value at optimum | Recomputed improvement | Paper |
|---|---|---|---|---|
| Fin, 80° | 0.071 | 0.095 | 33.80 % | 33.80 % |
| Gate, 20° | 0.175 | 0.225 | 28.57 % | 28.57 % |
| SD measured, 25° | 0.0112 | 0.0123 | 9.82 % | 9.82 % |
| SD computed, 25° | 0.0224 | 0.0257 | 14.73 % | 14.73 % |

_The raw values are taken from Tables 2 and 3 of the paper; the improvement is recomputed as (value at optimum / value at 45° − 1)._

All four match. The normalized values given in the text (0.911 measured and 0.872 computed at 45°) give 9.77 % and 14.68 %, which is a rounding difference. The numbers themselves are fine. Three points catch the eye when reading them, though.

First, the raw values of measurement and calculation differ by a factor of two. At 45° the calculation gives 0.0224 and the measurement 0.0112, exactly 2.000 times, and at 25° the ratio is 2.089. The paper overlaid the two curves after normalizing each to its own maximum, so the shapes and the optimum agree while the magnitudes remain a factor of two apart. The etch difference in the TCAD model may have been larger than the real one, or the two paths may have been normalized differently. The paper does not say. To choose a recipe by calculation, where this factor comes from matters.

Second, the measured "sensitivity" is not that of a single dimension. Wafers #1 and #3 differ in both the plasma and the wet etch time. Depth and bowl shape therefore change together. What this comparison shows is "the difference a change of process condition leaves in the spectrum", which is a different kind of quantity from the calculated "difference when one dimension changes". It is encouraging that measurement and calculation share the optimum of 25°, but it is a single comparison of one pair of wafers without repeated measurements.

Third, the decision threshold is given without a basis. The paper states that a sensitivity difference of about 0.01 is an observable change in OCD (Section 3.1). It does not say which tool and which repeatability this threshold came from. When a threshold is supplied separately for a definition that contains no noise, the threshold becomes a hidden noise model.

## 5. What does a small line grating show when recomputed?

The structures and data of the paper are not public. Instead we follow the same question with an example anyone can repeat. We take the silicon line grating of Fig 1: a pitch of 100 nm, a line width (CD) of 30 nm and a height of 60 nm, at an angle of incidence of 65° over 250–850 nm. The pitch is short enough that only the zeroth order propagates in reflection over this range. The optical constants of silicon are from the table of Green (2008).

RCWA expands the field inside a periodic structure in a Fourier series, finds the eigenmodes of each layer, and joins them at the layer boundaries. When the plane of incidence is oblique to the lines, p and s mix, and a formulation for conical diffraction is needed. We ported the scattering-matrix formulation of Rumpf to numpy and applied Li's inverse rule to the field component normal to the line walls. Before trusting the results, we compared them with paths outside RCWA.

- Filling the lines and the gaps with the same material gives a single thin film. The result matched the Airy formula to $$10^{-15}$$.
- With lossless materials, reflection and transmission summed over all orders equal 1. The sum was 1 to $$10^{-13}$$.
- When the pitch is much shorter than the wavelength, a line grating behaves like a uniaxial thin film. Against this effective-medium limit, even the order at which the difference falls with the pitch was as expected.
- At 0° and 90° the cross-polarization was zero. The reciprocity $$\lvert r_{ps}\rvert = \lvert r_{sp}\rvert$$ of a symmetric line grating held to $$10^{-12}$$.

<img src="/assets/img/posts/paper-review-ocd-azimuth-rcwa/en/fig3-mueller.png" alt="Spectra of the nine normalized Mueller elements drawn in colours from azimuth 0 to 90 degrees" width="900">
_Fig 3. The nine normalized Mueller elements of the line grating. Colour is the azimuth, and the four panels with a blue background are the off-diagonal block. At 0° (purple) and 90° (yellow) the off-diagonal block sits at zero. The kink near 380 nm comes from the absorption structure of silicon._

In Fig 3, rotating the azimuth does not change only the off-diagonal elements. Diagonal-block elements such as $$m_{33}$$ and $$m_{44}$$ also move a great deal. If we now change the line width and the height by ±1 nm each and compute the sensitivity with Eq. (1) of the paper, we obtain Fig 4.

<img src="/assets/img/posts/paper-review-ocd-azimuth-rcwa/en/fig4-sensitivity.png" alt="Eq. (1) sensitivity of line width and height versus azimuth, and the line-width sensitivity split into the diagonal and off-diagonal blocks" width="950">
_Fig 4. (a) The sensitivity of Eq. (1), each scaled to its own maximum. The line width peaks at 65° and the height at 50°. (b) The line-width sensitivity split into the shares of the five diagonal-block elements and the four off-diagonal-block elements._

The shape matches the paper. The sensitivity drops at 0° and 90°, there is a maximum in between, and the optimum differs between parameters. The line width gains +15.9 % at 65° relative to 45°, the height +0.8 % at 50°. For the height, 45° is already nearly the best. The line-width optimum of 65° is a plane of incidence 25° away from the lines, on the same "nearly parallel but oblique" side as the paper's Fin (10°) and Gate (20°). The structures differ, so the numbers should not be compared directly, but the trend is the same.

Fig 4(b) shows why the sensitivity falls at 0° and 90°. The share of the off-diagonal block (red dash-dot) goes to zero at both ends because of symmetry. The share of the diagonal block (green dashed), in contrast, grows towards 90°. Eq. (1) is small at 90° not because the line-width information disappears. A large part of the drop is the average losing four of its nine elements to zero.

## 6. Does higher sensitivity mean better precision?

What one finally wants to know in a measurement is not sensitivity but precision: how small an uncertainty the dimension can be fitted with. Suppose every element and wavelength carries white noise of the same size. Then the uncertainty of fitting one dimension $p$ alone is inversely proportional to the length (root of the sum of squares) of the spectral derivative $$\partial \mathbf{m}/\partial p$$. When the line width and the height are fitted together, how similar the two derivative vectors are also enters. The more alike the two arrows, the more one can stand in for the other, and the more information it takes to tell them apart. We measure the similarity by the cosine $\rho$ of the angle between the two vectors.

<img src="/assets/img/posts/paper-review-ocd-azimuth-rcwa/en/fig5-joint-fit.png" alt="Similarity of the line-width and height signals versus azimuth, and for line width and height the Eq. (1) sensitivity and two precisions as ratios to 45 degrees" width="1000">
_Fig 5. (a) The similarity $\rho$ of the line-width and height signals. (b) Line width and (c) height as ratios to the value at 45°. The dashed line is the precision (inverse of the uncertainty) when only that parameter is fitted, and the thick line when both are fitted together._

Fig 5 shows three things.

First, the way of averaging reverses the verdict at 90°. For the line width, Eq. (1) rates 90° at 0.71 times 45°. The single-parameter precision computed from the same data is 1.19 times, better than at 45°. At 90° the change is concentrated in a few elements and wavelengths. A sum of squares counts such a concentrated change heavily, and an average of absolute values spreads it out. If the noise is white, it is the sum of squares that sets the precision.

Second, similarity moves the optimum. $\rho$ falls from 0.72 at 0° to 0.33 at 90°. The larger the azimuth, the more the signals of line width and height differ in shape. When both are fitted together, the optimum for the line width is therefore 70° (1.39 times 45°) and for the height 60° (1.08 times). By Eq. (1) alone, 45° or 50° was enough for the height. Seen as a joint fit, 60° is 8 % better.

Third, the optimum also depends on the wavelength range. In the same calculation, the Eq. (1) optimum for the line width is 65° over the full 250–850 nm, 60° using only 400–850 nm, and 75° using only 250–370 nm. The measured spectra of the paper span 200–1000 nm, but the range over which the sensitivity was averaged, and the wavelength range of the calculation, are not stated.

These results should not be read as "the paper's optima are wrong". The structures differ, and equal noise in every element is a simplification. The noise of a real tool differs between elements and wavelengths. One thing can be said: choosing the azimuth is an optimization problem whose answer depends on the definition of sensitivity, the noise model, the parameters fitted together and the wavelength range. When carrying the paper's method over to other steps, it is safer to compare uncertainties than Eq. (1). Since the paper already has TCAD and RCWA in place, building one more matrix of derivatives costs little.

## 7. Where does this meet back-focal-plane metrology?

The paper rotates the wafer to choose one azimuth. Back-focal-plane metrology is different. As seen in [Post 6](/en/posts/ellipsometer-back-focal-plane-micro/), in the back focal plane of a high-NA objective the radius is the angle of incidence and the azimuth is the orientation of the plane of incidence. For a sample without orientation, such as a thin film, the azimuth in the back focal plane only acted like a rotating polarizer. For an oriented sample such as a line grating, that azimuth becomes the azimuth of this paper, the orientation of the plane of incidence relative to the structure. A single back-focal-plane image holds the whole horizontal axis of Fig 4 and Fig 5.

The instrument of [Post 7](/en/posts/ellipsometer-snapshot-acse-system/) sent only one diameter of the back focal plane into a spectrograph to gain wavelength. The rays on one diameter share the same orientation of the plane of incidence, so that instrument measures angle of incidence and wavelength together at a single azimuth. Post 7 dealt with thin films, so the orientation of that line did not matter. Extended to patterned samples, where to put that line becomes exactly the question of this paper. The paper's results are production-side evidence that this choice can change the sensitivity by 10–30 %, and the calculation here shows that the range may be wider when the definition changes.

## Summary

- The paper reports that changing the production default azimuth of 45° for each process step raises OCD sensitivity by 10–30 %. It shows this by calculation for the Fin and Gate steps of a FinFET, and by measurement and calculation for the source/drain step of an MBCFET.
- The symmetry argument that the off-diagonal elements vanish at 0° and 90° is correct. When the plane of incidence is a mirror plane of the structure, p and s cannot mix. The argument holds only for symmetric structures.
- All four improvements in the tables check out when recomputed. Open points remain: the factor of two between the raw measured and computed values, a measured comparison that is one pair of wafers with two etch conditions changed together, and the missing basis for the observability threshold of 0.01.
- For a silicon line grating solved with our own RCWA, the drop at 0° and 90° and parameter-dependent optima were reproduced. Judged by precision under white noise instead of Eq. (1), however, the verdict at 90° reversed from 0.71 to 1.19 times. Fitting line width and height together moved the optima from 65° and 50° to 70° and 60°.
- Choosing the azimuth is an optimization problem that depends on the definition of sensitivity, the noise, the parameters fitted together and the wavelength range. Back-focal-plane metrology holds that whole horizontal axis in one image.

The next review is a paper that tackles the azimuth in the back focal plane head-on. Multi-spectral holographic ellipsometry (SIPE, *Optics Express* 2022) puts angles of incidence of 0–70° and azimuths of 0–360° into a single off-axis hologram formed with a Nomarski prism. With that paper we follow how the azimuth curves of this post look in a single back-focal-plane image.

## References

- H. Choi, K. Lee, J. Doh, J. Jeong, T. Kwag, M. Kim, Y. Kim, J. Kim, H. K. Yoo, D. S. Kim, "Sensitivity enhancement in OCD metrology by optimizing azimuth angle based on the RCWA simulation," *Solid-State Electron.* **200**, 108574 (2023), [doi:10.1016/j.sse.2022.108574](https://doi.org/10.1016/j.sse.2022.108574). The reviewed paper: Eq. (1), Tables 2 and 3, experimental conditions.
- C. Chen, X. Chen, Y. Shi, H. Gu, H. Jiang, S. Liu, "Metrology of nanostructures by tomographic Mueller-matrix scatterometry," *Appl. Sci.* **8**, 2583 (2018), [doi:10.3390/app8122583](https://doi.org/10.3390/app8122583). Off-diagonal Mueller elements of a line grating measured while rotating the azimuth.
- T. Novikova, A. De Martino, P. Bulkin, Q. Nguyen, B. Drévillon, V. Popov, A. Chumakov, "Metrology of replicated diffractive optics with Mueller polarimetry in conical diffraction," *Opt. Express* **15**, 2033 (2007), [doi:10.1364/OE.15.002033](https://doi.org/10.1364/OE.15.002033). Mueller metrology in the conical-diffraction mount.
- R. C. Rumpf, "Improved formulation of scattering matrices for semi-analytical methods that is consistent with convention," *Prog. Electromagn. Res. B* **35**, 241 (2011), [doi:10.2528/PIERB11083107](https://doi.org/10.2528/PIERB11083107). The scattering-matrix formulation followed by our RCWA.
- L. Li, "Use of Fourier series in the analysis of discontinuous periodic structures," *J. Opt. Soc. Am. A* **13**, 1870 (1996), [doi:10.1364/JOSAA.13.001870](https://doi.org/10.1364/JOSAA.13.001870). The inverse rule.
- M. G. Moharam, E. B. Grann, D. A. Pommet, T. K. Gaylord, "Formulation for stable and efficient implementation of the rigorous coupled-wave analysis of binary gratings," *J. Opt. Soc. Am. A* **12**, 1068 (1995), [doi:10.1364/JOSAA.12.001068](https://doi.org/10.1364/JOSAA.12.001068). RCWA for binary gratings.
- M. A. Green, "Self-consistent optical parameters of intrinsic silicon at 300 K including temperature coefficients," *Sol. Energy Mater. Sol. Cells* **92**, 1305 (2008), [doi:10.1016/j.solmat.2008.06.009](https://doi.org/10.1016/j.solmat.2008.06.009). Optical constants of silicon; the table was taken from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si&page=Green-2008) (CC0).
- Code: `_code/paper-review-ocd-azimuth-rcwa/` in the repository (rcwa_conical.py, verify_rcwa.py, study.py, generate_figures.py, check_paper_numbers.py).
