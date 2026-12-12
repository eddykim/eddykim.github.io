---
layout: post
title: "Computational Imaging and Ptychography 11 — What Can We Trust in Experimental Data Without Ground Truth?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-experimental-fpm/
page_id: ptycho-experimental-fpm
date: 2026-12-21 20:00:00 +0900
categories: [Computation, Computational Imaging]
tags: [ptychography, fourier-ptychography, calibration, experimental-data, aberration]
description: "Working through public Fourier ptychography data, LED geometry, noise floor, brightness, pupil and LED-position calibration, aberration and resolution, to judge a reconstruction without ground truth."
math: true
---

Run a reconstruction on images taken in a lab, and the algorithm always produces some image. How do we know that image depicts the sample correctly? Experimental images do not come with a true sample attached. There is no ground truth to compare the result with.

Up to post 10, every calculation in this series used synthetic data. We built a true sample first, computed its diffraction patterns, and measured the error of the reconstruction against the true sample. An error of 0.01 meant a good reconstruction, 0.3 a failure. This is the ideal way to study how algorithms behave. With experimental data, however, this approach is not available.

What changes when we move to experimental data? First, we do not know the numbers that go into the model. The instrument does not tell us exactly where each LED sits, how much aberration the lens has, or how much the LEDs differ in brightness. Second, the reconstruction does not stop when those numbers are wrong. The algorithm will produce some image even from a wrong model. Third, there is no ground truth to compare the result with. This post centres on the third problem. To trust a reconstruction without ground truth, what should we measure?

The material is two public data sets. One is the Fourier ptychography (FP) data released by Zheng's group at the University of Connecticut (UConn). FP lights the LEDs one at a time to change the illumination angle, and stitches the resulting low-resolution images together in Fourier space. These data image a USAF resolution target and a blood smear with a 2× objective of NA 0.1 and a 32×32 LED array. The other is the USAF target from the PtyLab public data. The principle of FP was covered in [post 8](/posts/ptycho-fourier-ptychography/). Here we look only at what is new with real measurements.

## 1. What Does the Data File Tell Us, and What Does It Leave Out?

Before starting a reconstruction, we first look at what the data file records. The UConn data file holds 225 images and the wavelength. The wavelength of the USAF data is 630 nm. The file also holds the rotation and offset of the LED array, and a known defocus $z$.

The accompanying description gives the dimensions of the setup. The LED pitch is 4 mm, and the LED-to-sample distance is 90.88 mm. The pixel size at the sample is 1.845 µm. Under the sample is a glass slide 1 mm thick with a refractive index of 1.52. The description also says the LEDs were lit in a spiral from the centre outwards. Judging from the variable name, the images appear to be HDR (high dynamic range) composites of several exposures, though the description does not say so.

Some things are not in the file. The description does not say whether the stored values are intensities or amplitudes. Questions like this are answered by asking the data. We reconstruct under each interpretation and check how well images recomputed from the reconstruction match the measurements. We call this measure of agreement the data residual.

$$
\varepsilon = \sqrt{\frac{\sum_j \sum_{\mathbf{r}} \left( s_j\, m_j(\mathbf{r}) - a_j(\mathbf{r}) \right)^2}{\sum_j \sum_{\mathbf{r}} a_j(\mathbf{r})^2}}
$$

Here $$a_j$$ is the amplitude of the $j$-th measured image, and $$m_j$$ is the amplitude of the model image. $\mathbf{r}$ is the pixel position within an image. $$s_j$$ is one scale factor per image. Its job is to keep small differences in LED brightness from being penalised in the residual. Without ground truth, this is the first measure we can rely on.

So are the stored values intensities or amplitudes? Reading them as amplitudes gives a residual of 0.151, and reading them as intensities gives 0.210. The amplitude reading, with the smaller residual, is the answer. The UConn reconstruction code indeed treats the values as amplitudes.

## 2. Where Are the LEDs?

The reconstruction model needs to know the direction from which each LED's light arrives. How is that direction computed from the LED coordinates? In FP, each LED is a plane wave illuminating the sample at an angle. If $\theta$ is the angle between the illumination and the optical axis, its sine is the illumination NA, $$\mathrm{NA_{ill}} = \sin\theta$$. The sample spectrum passes through the objective pupil shifted by $$\mathrm{NA_{ill}}/\lambda$$. Here $\lambda$ is the wavelength. If $L$ is the side length of the image at the sample, the shift in Fourier pixels is

$$
k = \frac{\mathrm{NA_{ill}}\, L}{\lambda}.
$$

The objective pupil radius in the same units is $\mathrm{NA}\,L/\lambda$. Here NA is the numerical aperture of the objective. The USAF images are 141×141 pixels, cropped to an even 140×140, and $L$ is 258 µm. In these images the pupil radius $r$ is 41 pixels, and the spectrum shift is 120 pixels for the LEDs at the ends of the axes and 163 pixels for the corner LEDs.

Two things enter when we compute $$\mathrm{NA_{ill}}$$ from the LED coordinates. One is the rotation and offset of the array, which the file provides. The other is the glass. The sample sits on 1 mm of glass, so light from an LED bends at the bottom of the slide. To reach the sample, the ray travels a lateral distance $a$ in air and $$t\tan\theta_g$$ in glass, so we solve

$$
a + t\tan\theta_g = l, \qquad \sin\theta_a = n_g \sin\theta_g
$$

together and take $$\mathrm{NA_{ill}} = \sin\theta_a$$. Here $l$ is the distance of the LED from the axis. $t$ is the glass thickness, and $$n_g$$ is the refractive index of the glass. $$\theta_a$$ is the angle in air, and $$\theta_g$$ is the angle in the glass. The height of the air path is the 90.88 mm of the description, $H$, so that $$a = H\tan\theta_a$$. Because the ray also moves sideways by $$t\tan\theta_g$$ inside the glass, the lateral travel $a$ in air is shorter than $l$. The angle in air, and so the illumination NA, become slightly smaller.

How large is this effect? In this setup it is small. Even for the farthest LED, 39.6 mm from the axis, $$\mathrm{NA_{ill}}$$ drops only from 0.399 to 0.397, by 0.0023. Ignoring the glass actually lowers the residual slightly, from 0.151 to 0.149. The rotation and offsets in the USAF file are all zero, so the glass effect cannot have been absorbed into them. A small correction matters only when it is large enough for the data to feel it.

Orientation is a bigger problem. Whether the spiral runs clockwise, and whether the array's $x$ axis is the image's horizontal or vertical axis, cannot be told from the description alone. So we reconstructed all eight combinations and compared residuals. The eight are 2 choices of swapping the axes or not, times 4 sign pairs for the two axes. Swapping the axes clearly makes the residual worse, at 0.229–0.231. The signs are a different story. Flipping both signs gives 0.151, and keeping both gives 0.154. The two are almost the same.

Why can the signs not be told apart? If the pupil is real and symmetric about the origin, flipping the sign of every illumination wavevector and conjugating the sample leaves the camera images unchanged. This is the same ambiguity as the twin image of [post 2](/posts/ptycho-phase-problem-iterative-retrieval/). Only the even part of the pupil phase separates the two, and defocus is such an aberration. The known defocus in these data is very small, 5 µm. So the difference was only 0.003.

How do we check that the geometry is right? There is one test that needs no ground truth. If the illumination NA is smaller than the objective NA, the undiffracted part of the illumination passes through the lens and the image forms on a bright background. This is bright field. If the illumination NA exceeds the objective NA, the undiffracted light misses the lens. Only light scattered by the sample enters, and the image is dark field on a dark background. So when we sort image brightness by the computed $$\mathrm{NA_{ill}}$$, the brightness should drop sharply at 0.1, the objective NA.

<img src="/assets/img/posts/ptycho-experimental-fpm/en/fig1-data-geometry.png" alt="Bright-field image of the USAF target with the centre LED, dark-field image with an outer LED, and the illumination NA map of 225 LEDs with the objective NA 0.1 circle" width="950">
_Fig 1. UConn USAF data. Bright-field image with the centre LED (left), dark-field image with an outer LED (middle, separate brightness range), and the computed illumination NA of the 225 LEDs (right). The 21 LEDs inside the dashed circle are bright field._

<img src="/assets/img/posts/ptycho-experimental-fpm/en/fig2-brightfield-boundary.png" alt="Mean image brightness against illumination NA. Brightness drops by more than two orders of magnitude at NA 0.1" width="700">
_Fig 2. Mean image brightness against computed illumination NA (centre LED = 1). Brightness drops by more than two orders of magnitude at the objective NA of 0.1._

Fig 2 shows the result. In the USAF data, the 21 bright-field images have illumination NAs of 0.097 or less, and dark field starts at 0.123. The brightest dark-field image is only 2.5 % of the darkest bright-field image. The boundary falls between 0.097 and 0.123, consistent with the computed 0.1. This means the LED map and the objective NA share the same scale.

In the blood-smear data, a few images near the boundary are half dark. These are probably images where the LED, being not a point but a source of finite size, sends only part of its light into the pupil.

## 3. How Low Should the Residual Go?

Is a residual of 0.151 good or bad? With synthetic data we judged by the error against the true sample, but here we need a different reference. The natural reference is noise. Even a perfect model leaves a residual as large as the measurement noise. How do we measure the noise, then? With two images taken under the same LED we could use their difference, but this data set has none.

Fortunately, FP images reveal their own noise. A camera image is the intensity $\lvert u \rvert^2$ of the field $u$ that passed through the pupil. The spectrum of $u$ lies inside a circle of radius $\mathrm{NA}/\lambda$. The spectrum of $\lvert u \rvert^2$ is therefore the autocorrelation of that circle, and it lies only inside a circle of radius $2\mathrm{NA}/\lambda$. This is the same relation between coherent and incoherent cutoff frequencies we saw in [Wave Optics Background 4](/posts/wave-optics-fourier-imaging/).

So energy left outside radius $2r$ in the intensity spectrum is something light cannot produce. That energy is noise. Assuming the noise is spread evenly over frequency, the mean level outside gives an estimate of the total noise energy. Intensity noise $$\sigma_I$$ maps to amplitude noise as $$\sigma_a \approx \sigma_I / (2\sqrt{I})$$. Here $I$ is the image intensity.

<img src="/assets/img/posts/ptycho-experimental-fpm/en/fig3-noise-floor.png" alt="Intensity spectrum of the centre image with the radius-2r circle, radially averaged spectrum, and noise floor against illumination NA" width="950">
_Fig 3. Intensity spectrum of the centre image (left) and its radial average (middle). The spectrum flattens outside radius 2r. Right: amplitude noise of each image measured from that flat floor._

In the middle of Fig 3, the intensity spectrum falls until about radius 2r, which is 82 pixels, and flattens beyond it. The amplitude noise measured from that floor is 1.3 % in bright field, and its median in dark field is 11 %. Dark field has little light, so its relative noise is large. For the outer LEDs it reaches 20–40 %.

Can this measurement be trusted? We checked by adding known noise to synthetic images. On five bright-field images, it recovered the added noise level to within 2 %.

So this residual, dominated by bright field, can go no lower than about 0.013. That is its noise floor. The value 0.151 is more than ten times higher. The rest is not noise; it is the part of the data the model fails to explain.

## 4. Which Calibration Reduces the Residual, and by How Much?

Where is the model wrong? We add each suspect to the model one at a time and watch how much the residual drops. The results are in the table below. Each value comes from 20 iterations on the USAF data. Only the two LED-position rows repeat a 10-iteration reconstruction five times.

| Model | Residual |
|---|---|
| Baseline (LED geometry, ideal pupil + known defocus) | 0.151 |
| Without glass refraction | 0.149 |
| Without defocus | 0.152 |
| LED brightness correction | 0.129 |
| LED brightness + pupil recovery | 0.116 |
| LED brightness + pupil + LED position correction | 0.109 |
| (Same model, 35-pixel border excluded) | 0.096 |

LEDs at equal distance have no fixed update order, so the residuals shift by about 0.01 between environments. Differences smaller than 0.01 should be read with that in mind.

### LED Brightness Correction

Which calibration does the most? LED brightness. LEDs differ in brightness at the same current. Less light also reaches the sample from oblique LEDs. The correction is simple. During reconstruction, each image gets a factor $$c_j$$ that multiplies the measured amplitude to match the size of the model.

$$
c_j = \frac{\sum_{\mathbf{r}} \lvert u_j(\mathbf{r}) \rvert\, a_j(\mathbf{r})}{\sum_{\mathbf{r}} a_j(\mathbf{r})^2}
$$

Here $$u_j$$ is the model field that passed through the pupil for the $j$-th image. Done this way alone, the correction fails. The median of the factors shrinks every iteration and reaches 0.038 after 20 iterations (Fig 4, middle).

What is happening? It is the scale ambiguity of [post 4](/posts/ptycho-probe-ambiguity-raster-rpie/) in a different form. Scale ambiguity means that enlarging one quantity and shrinking the other leaves the measurements the same, so the data cannot fix the size of either. Here, multiplying all factors by $\gamma$ and the spectrum by $\gamma$ leaves the relation to the measurements unchanged. The factors and the spectrum trade scale back and forth and drift along this flat direction of the cost.

The fix follows the same idea as the intensity pinning of [post 5](/posts/ptycho-momentum-difference-map/). We tie the median of the factors to 1 at every iteration. Once tied, the factors spread over 0.40–1.56. Since they multiply amplitudes, the spread in intensity is more than tenfold. The factors for dim dark-field images, though, probably absorb model mismatch as well as LED brightness.

### Pupil Recovery and LED Position Correction

Pupil recovery uses EPRY (embedded pupil function recovery) from [post 8](/posts/ptycho-fourier-ptychography/) as is. EPRY recovers the pupil together with the sample. This correction lowers the residual by another 0.013.

LED position correction carries the position correction of [post 7](/posts/ptycho-position-correction-mixed-states/) over to Fourier space, scanning a fixed grid instead of random candidates. For each LED, the candidates are the 5×5 integer pixels around its current illumination wavevector, and the LED moves to the candidate with the smallest residual for its image. Any shift shared by all LEDs is undone. This correction moves the LEDs by 1.3 pixels rms and lowers the residual by 0.007.

<img src="/assets/img/posts/ptycho-experimental-fpm/en/fig4-calibration-ladder.png" alt="Residual bars for each calibration step with the noise floor, drift of the unbound brightness-factor median, and the model-minus-measurement difference image" width="950">
_Fig 4. Residual at each calibration step with the noise floor (left), the median of the brightness factors drifting to zero when left unbound (middle), and the difference between model and measurement for the centre image after all calibrations (right)._

### The Remaining Residual

Still, 0.109 remains, eight times the noise floor. What is the remaining part? The difference image on the right of Fig 4 shows it. Fringes follow the edges of the target bars, and there is a large gradient across the whole image.

The edge fringes may be a sign that the model pupil has not captured the real lens fully. The gradient may come from the illumination angle varying across the field. The LEDs are 9 cm from the sample, so the illumination angle differs by 0.003 rad between the two ends of the 258 µm field. Partial coherence, covered in post 7, is another candidate. It arises because the LEDs are not point sources.

This post stops here. But the fact that the residual does not reach the floor is itself information. Without ground truth, we know the model is still missing something.

### NA Test and the PtyLab Data

Varying the objective NA in the model is the same kind of test. At NAs of 0.08, 0.09, 0.10, 0.11 and 0.12, the residuals are 0.315, 0.317, 0.116, 0.149 and 0.212 in turn. There is a clear minimum at the nominal 0.1.

We also applied this ladder, adding one calibration at a time, to the PtyLab USAF data. With the offset subtracted, calibrating LED brightness and the pupil lowers the residual from 0.239 to 0.183. The offset is the level of the dark pixels, 16 counts. The noise floor of these data is 0.7 %, lower than UConn's, so the unexplained mismatch is larger.

## 5. When Aberrations Are Large, Does Pupil Recovery Find Them?

In section 4, pupil recovery lowered the residual by 0.013. Does EPRY also find the aberration when it is large? There are data to test this. Among the blood data sets, blood_aberration comes with a pupil the authors calibrated beforehand. How it was obtained is not documented. It is not ground truth, but it is a reference from outside our reconstruction. Its phase is a bowl, deep at the centre, changing by several radians towards the edge.

| Starting pupil | Residual (30 iter.) | Phase difference from calibrated pupil (rms) |
|---|---|---|
| Ideal pupil (disc) | 0.336 | 1.04 rad |
| Ideal pupil + EPRY | 0.320 | 1.14 rad |
| Calibrated pupil | 0.192 | — |
| Calibrated pupil + EPRY | 0.175 | 0.17 rad (distance moved from calibrated pupil) |
| Defocus −60 µm + EPRY (60 iter.) | 0.189 | 0.33 rad |

EPRY started from a flat pupil hardly moves. The residual falls only from 0.336 to 0.320, and the pupil phase moves further away from the calibrated pupil.

Compared with the calculations of post 8, this is not surprising. In these data, neighbouring pupil circles overlap by 73 %. In post 8, EPRY found the aberration only when the overlap approached 80 %. With 69 % overlap and 1.3 rad rms of aberration, the sample error stayed at 0.48. Here the overlap is too small and the aberration large. When the starting point is too far from the answer, the algorithm cannot leave the shallow valley near the ideal pupil.

How, then, do we capture a large aberration? First, capture the bulk of the aberration with a single parameter. Most of the bowl is defocus. We put the defocus phase

$$
P(\mathbf{q}) = \mathrm{circ}\!\left(\frac{\lvert\mathbf{q}\rvert}{\mathrm{NA}/\lambda}\right) \exp\!\left( i 2\pi z \sqrt{1/\lambda^2 - \lvert\mathbf{q}\rvert^2} \right)
$$

into the pupil. Here $\mathbf{q}$ is the spatial frequency on the pupil, and circ is the circle function, 1 inside the radius and 0 outside. We vary this $z$ from −100 µm to 100 µm in 10 µm steps, run a short reconstruction of 15 iterations at each, and check the residual. The residual is smallest at −60 µm, 0.202, against 0.247 at $z = 0$.

<img src="/assets/img/posts/ptycho-experimental-fpm/en/fig5-aberration-defocus.png" alt="Residual against defocus with the value fitted to the calibrated pupil, phase of the provided calibrated pupil, phase of EPRY started from a flat pupil, and phase of EPRY after the defocus scan" width="950">
_Fig 5. Residual against defocus z (left) and the z closest to the calibrated pupil (red dashed line). The three panels on the right show pupil phases: the provided calibrated pupil, EPRY from a flat pupil, and EPRY after fitting z._

Is −60 µm right? There is a way to check. Fitting the defocus phase to the phase of the calibrated pupil gives the closest match at −66 µm, with 0.41 rad left over. The value −60 µm came from the residual of the measured images, and −66 µm from the provided calibrated pupil. The two agree within the 10 µm step of the scan.

Running EPRY from this starting point brings the residual to 0.189, the same as the 0.192 obtained with the calibrated pupil. The pupil phase comes to within 0.33 rad of the calibrated pupil. The rightmost pupil in Fig 5 has the same bowl shape as the provided one. A few parameters capture the bulk, and the pixel-level details come afterwards. The more freedom a calibration has, the better the starting point it needs.

## 6. How Do We Read Resolution Without Ground Truth?

With synthetic data we never had to ask about resolution separately. The error against the true sample said everything. How do we read resolution from experimental data? There are two routes.

One is to image a target of known structure. The USAF target is made of elements, each a pair of perpendicular three-bar patterns. The elements are arranged by group and element number, and each element has a set bar period. Group 9 element 1 has a period of 1.95 µm, element 2 1.74 µm, element 3 1.55 µm, element 4 1.38 µm.

The other route is to reconstruct the same sample twice independently and compare. Fourier ring correlation (FRC) splits the spectra of two images into rings by radius and measures their correlation. If the two reconstructions differ only by noise, the correlation is close to 1 at low frequencies where the signal is strong, and drops to 0 at high frequencies where noise dominates. The point where it drops is read as the resolution. Here we split the dark-field LEDs into two halves like a checkerboard. The bright-field LEDs were shared by both halves, giving two reconstructions.

<img src="/assets/img/posts/ptycho-experimental-fpm/en/fig6-resolution.png" alt="Raw image and FP reconstruction of USAF groups 8 and 9, and the FRC curve of two reconstructions from split LEDs with the edges of LED coverage" width="950">
_Fig 6. Raw image (left) and FP reconstruction (middle) of groups 8 and 9. Right: FRC of the two reconstructions from split LEDs. The red dotted line marks the edge of axial LED coverage, the green dotted line the edge of diagonal coverage, and the grey area frequencies with no data._

The raw image is limited by the coherent cutoff period $\lambda/\mathrm{NA}$ = 6.3 µm. On the left of Fig 6, groups 8 and 9 blur into blobs. In the reconstruction, the group 9 bars separate. How well they separate is measured by the cross-section contrast of the vertical bars. The contrast is the difference between bright and dark divided by their sum. It is 0.29 for element 1, 0.21 for element 2, 0.09 for element 3 and 0.03 for element 4. Element 2 is clear, element 3 barely visible, element 4 not resolved.

What is the theoretical limit? The synthetic NA of FP is the sum of the objective NA and the largest illumination NA. The outermost LED has an illumination NA of 0.397, so it is tempting to say $\lambda/(0.1 + 0.397)$ = 1.27 µm. But the LED array is square. The value 0.397 belongs to a corner LED; the end LEDs along the horizontal or vertical direction reach 0.293. Resolution of vertical bars is set by coverage along the horizontal direction. So the limiting period is $\lambda/(0.1 + 0.293)$ = 1.60 µm. This matches the contrast collapsing between group 9 element 2, with a period of 1.74 µm, and element 3, with 1.55 µm.

The FRC curve tells the same story. The curve stays above 0.9 up to about 0.55 cycles/µm. It then drops to 0.44 at 0.62, the edge of axial coverage. The period at which it first crosses the 0.5 threshold is 1.61 µm, almost the same as the axial limit of 1.60 µm.

But the curve then rises again. It exceeds 0.9 at the grey frequencies, where there are no data at all. Why does it rise again? At these frequencies the spectra of both reconstructions are essentially zero. The FRC, however, was computed on cropped amplitude images. A sharp crop spreads the large low-frequency content over all frequencies. This spread, common to both reconstructions, fills rings that hold almost no energy, and the correlation looks close to 1. Computed on the uncropped complex fields, the FRC in this band is 0. Correlation in rings without energy says nothing about resolution. This is why the whole curve must be examined before reading a number off a single threshold.

## Summary

Here is the order in which we handled experimental FP data without ground truth. What the documentation did not say, such as the storage format and the LED orientation, we decided by the residual. We validated the LED geometry by checking that the bright/dark-field boundary falls at the objective NA of 0.1. How low the residual should go was given by the noise floor measured outside the 2NA circle of the intensity spectrum. In bright field that floor was 1.3 %. Calibrating LED brightness, pupil and LED positions lowered the residual from 0.151 to 0.109. But eight times the floor remained, telling us the model still misses something.

Brightness correction drifted to zero unless the scale was tied. This was the ambiguity of post 4 reappearing in experimental data. EPRY alone could not find a large aberration. Once a single defocus was first fitted to the residual, the pupil came close to the calibrated pupil. The −60 µm found from the residual matched the −66 µm from the provided calibrated pupil.

For resolution, the USAF bar contrast and the FRC both pointed to about 1.6 µm. This was explained by the axial coverage of the square LED array. The FRC rising again at frequencies with no data was an apparent correlation created by the cropped image edges.

Experimental data without ground truth offers, in the end, three grounds for trust. The first is the data residual and its floor. The second is the physical boundaries set by the instrument, namely the bright/dark-field boundary and the LED coverage. The third is a second reference from outside the reconstruction, namely a calibrated pupil and the known structure of a target.

Post 12 moves to experimental data for real-space ptychography. Without a lens the geometry looks simpler. In practice, however, the reconstruction easily falls into wrong solutions where the probe collapses. We will see where the initial probe, the background and the far-field assumption break down.

## References

- G. Zheng, R. Horstmeyer, C. Yang, "[Wide-field, high-resolution Fourier ptychographic microscopy](https://doi.org/10.1038/nphoton.2013.187)," *Nature Photonics* 7(9), 739–745 (2013). The original FP paper: an LED-array microscope and stitching spectra by illumination angle.
- X. Ou, G. Zheng, C. Yang, "[Embedded pupil function recovery for Fourier ptychographic microscopy](https://doi.org/10.1364/OE.22.004960)," *Optics Express* 22(5), 4960 (2014). EPRY, recovering the pupil together with the sample.
- R. Eckert, Z. F. Phillips, L. Waller, "[Efficient illumination angle self-calibration in Fourier ptychography](https://doi.org/10.1364/AO.57.005434)," *Applied Optics* 57(19), 5434 (2018). Self-calibrating illumination angles from the circles in bright-field image spectra.
- J. Sun, Q. Chen, Y. Zhang, C. Zuo, "[Sampling criteria for Fourier ptychographic microscopy in object space and frequency space](https://doi.org/10.1364/OE.24.015765)," *Optics Express* 24(14), 15765 (2016). Sampling in FP and the overlap condition for pupil circles.
- L. Loetgering et al., "[PtyLab.m/py/jl: a cross-platform, open-source inverse modeling toolbox for conventional and Fourier ptychography](https://doi.org/10.1364/OE.485370)," *Optics Express* 31(9), 13763 (2023). A common toolbox for real-space and Fourier ptychography with public data and LED-position and pupil calibration algorithms.
- Data: [Smart Imaging Lab (UConn) Fourier-Ptychography](https://github.com/SmartImagingLabUConn/Fourier-Ptychography) (P. Song, G. Zheng), [PtyLab FPM data](https://doi.org/10.6084/m9.figshare.19111472) (T. Aidukas, CC BY 4.0).
