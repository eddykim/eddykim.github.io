---
layout: post
title: "Computational Imaging and Ptychography 13 — How Well Do the Data Fix the Distance to the Sample and the Gap Between Layers?"
date: 2026-12-31 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-experimental-distance-layers/
page_id: ptycho-experimental-distance-layers
categories: [Computation, Computational Imaging]
tags: [ptychography, experimental-data, autofocus, multislice, calibration]
description: "With a strongly diverging beam, a distance error is absorbed into the sample's magnification and focus. We use that trace to find the distance, and test a multislice model on a two-layer sample."
math: true
---

Measure the distance from the sample to the camera with a ruler, and an error of about 1 mm is easy to make. The camera sensor sits somewhere inside its housing, and the thickness of the sample holder is not precisely known either. This distance is the hardest quantity to measure in the experiment. Yet the reconstruction takes it on trust and sets the sample-plane pixel size from it. How well do the data fix this distance?

[Post 12](/posts/ptycho-experimental-cpm/) followed one experimental data set all the way through, down to the seed problem. One number was never questioned along the way: this distance $z$. It enters the sample-plane pixel size $$\Delta_o = \lambda z/(N\Delta_d)$$, and we simply used the 38.6 mm written in the data file.

The gap between layers is the same kind of question. The sample in post 12 had two layers, but we approximated it with a single (reflection) function. To separate the two layers, we need to know how far the light propagates between them. This post asks how well the data themselves fix these two distances.

We use two data sets. The distance is studied with the USAF target data that Loetgering et al. used in their paper on the autofocus algorithm zPIE, released by Loetgering in 2023 as example data for PtyLab. The layers are studied with the two-layer data of post 12. The first was chosen because it contains bars of known size, which looked like a way to check the distance we find. That check did not work as expected. Why it did not is the core of this post.

## 1. What are the data, and why did they not reconstruct at first?

First, we look at what the data are. The sample is a USAF 1951 resolution target. Loetgering et al. illuminated it at 708.8 nm and recorded diffraction patterns on a camera about 35 mm from the sample. The published file holds 201 of them (the paper gives 200 patterns at 708.9 nm). The patterns are 364×364 after 4×4 binning, and a binned pixel is 18.16 µm. The camera width is $$D = N\Delta_d$$ = 6.61 mm. With the recorded distance of 35 mm, the sample-plane pixel is

$$
\Delta_o = \frac{\lambda z}{D} = \frac{708.8\ \mathrm{nm} \times 35\ \mathrm{mm}}{6.61\ \mathrm{mm}} = 3.75\ \mu\mathrm{m}
$$

The scan positions follow a Fermat spiral, like the seeds of a sunflower, and span 1.1 mm. The median distance to the nearest neighbor is 67.6 µm. The beam size given in the paper is 572 µm at full width at half maximum (FWHM). Against this, two neighboring positions overlap by 88 % in diameter. However, the probe reconstructed from these data has an amplitude FWHM of only about 0.29 mm, about half of that, which gives 77 %.

How precisely does the distance need to be known? There is one yardstick for it: the depth of field. The zPIE paper defines it as

$$
\Delta z_{\mathrm{DoF}} = \lambda \left(\frac{2z}{D}\right)^2 = 79.5\ \mu\mathrm{m}
$$

Written with the detection numerical aperture $$\mathrm{NA} = D/(2z)$$, this is $$\lambda/\mathrm{NA}^2$$. It is the same form we used in [post 9](/posts/ptycho-autodiff-multislice/) as the scale for separating two slices. Moving the sample back and forth by this much barely changes the image this setup can form.

Running these data with the settings of post 12 made the probe collapse into a single point. All that remained on the sample side was a dot pattern following the scan positions (Fig 1, middle, shows the same failure after the axis order is corrected). Why did they not reconstruct? Looking at the patterns again showed the cause. As in the top left of Fig 1, a shadow of the bars appears inside the bright disc. The beam converges just before the sample and diverges from there, projecting a magnified image of the sample: a point-projection geometry. Two things differed from the data of post 12.

The first is the axis order of the position file. We matched the direction in which the shadow moves between 441 pairs of neighboring patterns against the difference of their positions. In the post 12 data the detector rows follow the first column of the position file, whereas in these data they follow the second. The axis convention differs from file to file.

The second is the curvature of the initial probe. Post 12, like PtyLab's example, started from a quadratic phase with curvature radius $2z$. Starting here from that value, 70 mm, still collapses, even with the axes corrected. We compared curvature radii of 7, 13 and 25 mm, the opposite sign and no curvature, 20 iterations each. The target appeared only with 7 mm. The data error was 15.5 at 7 mm, against 60–83 for the others. The probe eventually reconstructed with a curvature radius of about 4.9 mm. The probe reconstructed from the post 12 data had a curvature radius of about 11 mm, so this beam is more than twice as strongly curved.

<img src="/assets/img/posts/ptycho-experimental-distance-layers/en/fig1-data-collapse.png" alt="A diffraction pattern showing the shadow of the bars, the spiral scan positions with the beam size, and the sample and probe amplitudes of reconstructions started with curvature radii of 70 mm and 7 mm" width="950">
_Fig 1. One diffraction pattern (top left) and the scan positions (bottom left). Starting with a curvature radius of 70 mm, the probe collapses to a point (middle); starting with 7 mm, the target appears (right). Both after correcting the axis order, 20 iterations. The sample is shown rotated by 180°._

Both clues were inside the patterns. The direction in which the shadow moves told us the axis convention. The mere presence of a shadow told us the beam is strongly curved. The exact curvature, however, had to be chosen by comparing a few values, because 13 mm, estimated from the size of the disc in the mean pattern, did not work. Look at the patterns before trusting the position file. And this strongly diverging beam decides the conclusions of the rest of the post.

## 2. What goes wrong when the distance is wrong?

When the distance is wrong, which part of the reconstruction goes wrong first? The scan positions. The instrument records the scan positions $$\mathbf{r}_j$$ in meters. The algorithm converts them to sample-plane pixels:

$$
\mathbf{p}_j = \frac{\mathbf{r}_j}{\Delta_o} = \frac{D\,\mathbf{r}_j}{\lambda z}
$$

If the distance is taken as $$z(1+\epsilon)$$, all positions shrink by a factor $$1/(1+\epsilon)$$. Here $\epsilon$ is the relative error of the distance. The grid contracts about its center, so the misplacement is zero at the center and grows toward the edge. This is what Eq. 1 of the zPIE paper expresses. A scan radius of 0.55 mm is 147 pixels, so at $\epsilon$ = 1 % the outermost positions are off by 1.5 pixels. The top left of Fig 2 shows the grid for $\epsilon$ = 3 %, with the misplacements magnified tenfold.

### Fresnel scaling theorem

Does this misplacement, then, simply ruin the reconstruction? It does not. A diverging beam offers a way out that absorbs it: the Fresnel scaling theorem. It states that the intensity behind a thin sample illuminated by a spherical wave from a point source equals, up to a magnification, the intensity of the same sample illuminated by a plane wave and recorded at a shorter distance.

Let us apply it to the exit wave. The far-field intensity does not change no matter how much further we propagate the exit wave, because angular-spectrum propagation only multiplies the diffracted wave by a phase. Propagating an exit wave formed with a probe of curvature radius $R$ by a further distance $L$ and then applying the theorem gives a different model that produces the same patterns. With the magnification $$M = 1 + L/R$$, in that model

1. the scan grid is scaled by $M$,
2. the sample is magnified by $M$ and propagated by $L/M$, that is, it is out of focus,
3. the probe has curvature radius $R + L$.

This rests on the approximation that the probe amplitude varies slowly. To the extent that it holds, however, the two models are nearly indistinguishable in the data.

How does this model absorb a distance error? For this model to match the grid error $$1-\epsilon$$ caused by the wrong distance, we need $$M = 1-\epsilon$$, that is, $$L = -\epsilon R$$. This makes three predictions. ① The size of the reconstructed sample changes in inverse proportion to the assumed distance. ② The sample has to be propagated by $$+\epsilon R$$ to come back into focus. ③ The reconstructed probe has curvature radius $$R(1-\epsilon)$$.

How far off is the focus in these data? The probe in these data has a curvature radius of about 4.9 mm. An error of $\epsilon$ = 1 %, that is 0.35 mm in distance, shows up as only 49 µm of defocus. The distance error is scaled down by $$R/z \approx 0.14$$ and becomes a focus shift smaller than the depth of field of 79.5 µm.

### Checking the predictions with synthetic data

We checked these predictions with synthetic data where the answer is known. The geometry is the same as the zPIE data. The sample is a bar target. The probe is the one obtained by reconstructing the experimental data at 35 mm, with a curvature radius of 4.91 mm. Poisson noise was added at the same total intensity as the measurement. With the true distance at 35 mm, we fixed seven distances from −3 % to +3 % and reconstructed each for 100 iterations. No l2 regularization was used in these reconstructions. The reason is given below.

<img src="/assets/img/posts/ptycho-experimental-distance-layers/en/fig2-synthetic-error.png" alt="The true scan grid and a grid 3 % off, the data error and the correlation with the true sample against the distance error, the sharpest distance and the probe curvature compared with the predictions, and the truth together with reconstructions at three distances" width="950">
_Fig 2. Synthetic data (truth 35 mm). Scan grid 3 % off (top left, misplacement ×10), data error and correlation with the true sample (top middle), sharpest propagation distance and probe curvature radius compared with the predictions of the Fresnel scaling theorem (top right), and the central part of the truth and of the samples reconstructed at −3 %, 0 % and +3 % (bottom)._

As the top right of Fig 2 shows, the three predictions hold. The sample reconstructed at −3 % is sharpest after moving it by 161 µm. The prediction is 147 µm. The probe curvature radius is 5.06 mm, and the prediction is also 5.06 mm. At +3 % the values are 151 µm and 4.77 mm, and the predictions are 147 µm and 4.76 mm.

The sample moves away from the truth. The correlation with the true sample drops from 0.89 to 0.59–0.60. As the bottom row shows, fringes appear at the bar edges and the bars shift.

What about the data error? At 35 mm it is 3.89, close to the noise floor of 3.48. The noise floor is the error computed from the true sample and probe. It rises to 4.4–4.6 at ±0.25 % and to 6.0–6.1 at ±3 %. Starting from the true probe gives the same picture: 3.81, 4.3–4.6 and 6.0–6.1. The approximation is not perfect, so the data error keeps a valley, and the valley sits at the truth. But it is shallow. A reconstruction with the distance 3 % off loses a third of its correlation with the true sample, while its error stays below twice the noise floor.

This shallow valley is easily buried. The post 12 settings switch on l2 regularization in the second round, scaling the sample and the probe by 0.99 every iteration. Solving the same synthetic data with those settings raises the error to 13–14 at every distance alike, and the valley disappears. So this post compares distances using the error before l2 is applied.

What about a gently diverging beam? The situation is different. With a probe of curvature radius 70 mm, absorbing a 1 % distance error requires a focus shift of 0.7 mm. There the reconstruction followed only about 20–80 % of the predicted focus shift. When the way out is long, the reconstruction does not go all the way. With a strongly diverging beam like this one the way out is short. So the distance error hides completely in the magnification and focus of the sample.

## 3. Can sharpness find the distance?

If a distance error turns into defocus, can we turn this around and find the distance from where the focus is sharp? We fixed the distance at values from 33 mm to 37 mm and ran 100 iterations at each. We then propagated each reconstructed sample back and forth by up to ±400 µm with the angular spectrum method and measured its sharpness. ±400 µm is ±5 depths of field. The sharpness is measured by the total variation (TV) of the zPIE paper.

$$
S(\Delta) = \sum_{x,y} \sqrt{\lvert \partial_x O_\Delta \rvert^2 + \lvert \partial_y O_\Delta \rvert^2 + \eta}
$$

Here $$O_\Delta$$ is the complex transmission function propagated by $\Delta$. $\eta$ is a small constant, equal to 0.01. Why take the smallest TV as the focus? For this sample the TV is smallest in focus. Out of focus, fringes spread from the bar edges and the sum of gradients grows.

<img src="/assets/img/posts/ptycho-experimental-distance-layers/en/fig3-sharpness-error.png" alt="TV curves for each assumed distance, the relation between the sharpest propagation distance and the assumed distance with the prediction, and the data error for each assumed distance" width="950">
_Fig 3. TV curves of the sample reconstructed at each assumed distance (left, ▼ marks the minimum), the sharpest propagation distance (middle), and the data error (right)._

In the left of Fig 3, the TV minimum moves with the assumed distance. Reconstructed at 33 mm, the sample is sharpest after moving it by −329 µm. Reconstructed at 37 mm, it is sharpest at +266 µm. As the middle panel shows, the relation is a straight line. Its slope is 0.151, and it crosses zero at 35.28 mm.

Does this slope match the prediction of section 2? Section 2 predicts a slope of $R/z$. With the probe curvature radius of 4.91 mm reconstructed at 35 mm, that is 0.140. Prediction and measurement agree within 8 %. The probe curvature itself follows the prediction too. The probes reconstructed at 33 mm and 37 mm have curvature radii of 5.20 mm and 4.59 mm. These are close to the 5.19 mm and 4.63 mm given by $R(1-\epsilon)$.

zPIE uses this property inside the iterations. Every iteration it propagates the sample to 11 planes before and behind it (±5 depths of field in the paper, ±1 depth of field here as in the PtyLab implementation), measures the TV, and corrects $z$ by how far the TV-weighted centroid departs from zero. A momentum term also feeds back the drift toward the centroid, with a friction of 0.7. We started from 33, 34, 36 and 37 mm and ran 200 iterations. All six runs gathered near 35.30 mm, within 35.298–35.309 mm (Fig 4). They reach the same place regardless of starting point and step size.

How was the sign of the feedback chosen? We took the one that moves toward the truth on synthetic data where the answer is known. This sign is the same as in PtyLab's implementation and opposite to the formula in the paper. For the step size we used PtyLab's default of 100 and a smaller 30. We also applied the same settings to the synthetic data of section 2. Starting from 34 mm and 36 mm, they find the truth, reaching 35.01 mm and 35.04 mm after 200 iterations (Fig 4, right).

<img src="/assets/img/posts/ptycho-experimental-distance-layers/en/fig4-zpie.png" alt="Trajectories of the distance under zPIE from four starting points and two step sizes converging to 35.30 mm, with the range reported in the paper and the data-error minimum" width="700">
_Fig 4. Distance per iteration under zPIE. On the measured data (left) it converges to 35.30 mm regardless of starting point and step size. The green band is the range reported in the paper, the dotted line the data-error minimum of Fig 3 (right). On synthetic data (right) it goes to the true 35 mm._

The paper, however, obtained 34.92–34.99 mm from the same data. That is a difference of 0.3 mm, close to four depths of field. Which is right? In experimental data without ground truth, the remaining criterion is the data error, as in [post 11](/posts/ptycho-experimental-fpm/) and post 12. The right panel of Fig 3 shows the data error for each fixed distance.

As seen in section 2, l2 regularization raises the error at every distance alike. Here the rise is 2–3. So the comparison is made at the end of the first round, at 50 iterations, before l2 applies. The error is lowest at 35.00 mm, at 15.7, or 15.3 with another seed. It rises to 16.0–16.1 at ±0.05 mm and 16.8–16.9 at ±0.1 mm. At 33 mm and 37 mm it is 19.0 and 19.6. The valley of the data error agrees with the paper's range, not with zPIE's answer.

Why do the two criteria disagree? The slope of 0.15 is the answer. A distance difference of 0.3 mm is only 0.3 × 0.15 ≈ 45 µm in focus. That is about half the depth of field. The diverging beam turns a distance error into a focus shift seven times smaller. So getting the focus right to within the depth of field still leaves the distance uncertain by several depths of field. The data error, by contrast, does not go through the focus. It measures directly whether the grid and the patterns agree.

Since zPIE found the truth on synthetic data, the algorithm itself is not biased. In the measured sample, the plane of smallest TV is about 45 µm away from the plane the data error prefers. We have not found out why. What is clear is that a mismatch of this size is enough to produce a 0.3 mm difference in distance. With a strongly diverging beam, the focus criterion is blunt.

## 4. Why can bar widths not serve as a check?

Can the bars of known size check the distance? The bars of a USAF target have fixed sizes. Group $g$, element $e$ has $$2^{g+(e-1)/6}$$ line pairs per millimeter. The line width of group 4, element 1 is 31.25 µm. Measuring the bar period in pixels in the reconstruction gives the pixel size. The pixel size in turn gives $$z = \Delta_o D/\lambda$$.

We measured the period in 12 sets of horizontal and vertical bars from the six elements of group 4. The method fits three rectangles with blurred edges to the profile across each set. In the sample reconstructed at 35.00 mm, the distance obtained this way is 35.01 ± 0.05 mm. The ± is the standard error of the mean. The line widths of group 4, element 1 are 31.5 µm horizontally and 31.2 µm vertically, within 1 % of the nominal value. It is the same answer as the valley of the data error, so the check looks complete.

What happens when we apply the same measurement to samples reconstructed at other distances? The picture changes (Fig 5, left). The bars of the sample reconstructed at 33 mm point to 33.33 mm. Those of the sample reconstructed at 37 mm point to 36.95 mm. The reconstruction at 35.30 mm chosen by zPIE points to 35.25 mm. The bars always return the distance that was put into the reconstruction.

The period of group 4, element 1 is 17.6 pixels at 33 mm and 15.7 pixels at 37 mm. It changes in inverse proportion to the assumed distance (Fig 5, middle). This is prediction ① of section 2 appearing as is. The reconstruction stretches and shrinks the sample to match the scan grid.

<img src="/assets/img/posts/ptycho-experimental-distance-layers/en/fig5-bars-circular.png" alt="Plot showing the distance inferred from the bar period lying on y=x against the assumed distance, group 4 element 1 reconstructed at 33 mm and 37 mm, and the USAF target reconstructed at 35 mm" width="950">
_Fig 5. The distance inferred from the bar period (left, error bars are standard errors) follows the assumed distance exactly. Group 4, element 1 seen through the same window (middle two) changes size with the assumed distance. On the right is the target reconstructed at 35.0 mm. All samples are shown rotated by 180°._

So the bar widths measured in a single reconstruction cannot pick out the distance. What do the bars confirm, then? That the sample agrees with the scan grid, that is, the calibration of the scanning stage. The distance error is shared among the magnification, the focus and the probe curvature, and leaves nothing in the bars.

The zPIE paper also reported that the line width of group 4, element 1 was 31.1 µm, within 1 % of the nominal 31.3 µm. In these data, such agreement cannot be the basis for choosing the distance. What distinguishes the distance is only the data error and the focus signal blunted by the diverging beam.

## 5. Can the two layers be separated?

Back to the data of post 12. Can the two layers be separated? First, we look at what the sample is like. According to the original paper by Du et al., these data were taken in a reflection geometry that records the light returning from the sample. The sample consists of two layers of semi-transparent metal patterns about 50 nm thick, separated by a transparent polymer layer. The top layer carries a target of bars and a cross, the bottom layer a different pattern of long bands.

Post 12 solved this sample as a single function. Looking at that reconstruction again, the long bands and slanted pieces of the bottom layer are clearly superimposed under the bar target (the front slice at the top right of Fig 6 starts from this reconstruction and looks the same). It looks the same as the paper's microscope image, which shows both layers together. The light returning from the two layers came in superimposed in one plane.

### Two-slice model

Can the two layers be pulled apart? We tested the two-slice model of [post 9](/posts/ptycho-autodiff-multislice/). The light passes the front slice $$O_1$$, propagates over the gap $$\Delta z$$, then passes the back slice $$O_2$$:

$$
\psi_j = O_2(\mathbf{r}-\mathbf{r}_j)\cdot \mathcal{P}_{\Delta z}\!\left[ O_1(\mathbf{r}-\mathbf{r}_j)\, P(\mathbf{r}) \right]
$$

Here $$\mathcal{P}_{\Delta z}$$ is propagation over the gap $$\Delta z$$. This is a transmission model in which light passes the two slices in turn. For a reflecting sample the light returning from the two layers should add instead. So the model does not fit this sample exactly. Still, if the two layers were far enough apart for this illumination to separate them, some difference from the single-slice model should show up in the data.

What needs adjusting in the two-slice model? Post 12 absorbed the quadratic phase $$\exp(i\pi r^2/\lambda z)$$ of Fresnel diffraction into the probe and solved a far-field model. With two slices that is not possible. The phase has to multiply the exit wave after the back slice, but placed in the probe it multiplies before the propagation between the slices. By the theorem of section 2, that amounts to a model with the back slice magnified by $$1 + \Delta z/z$$, 4 % for a gap of 1.6 mm. So in the two-slice model this phase is applied separately on the detector side.

How close can two slices be and still be separated by this illumination? In post 9 the two slices separated at about a third of $$\lambda/\mathrm{NA}^2$$, with the NA set by the probe. The probe obtained from a single-slice reconstruction done the same way as in post 12 has a half-width at half maximum of 389 µm. After removing the detector-side quadratic phase, its curvature radius is about 15.7 mm. The illumination half-angle is about 0.025, so $$\lambda/\mathrm{NA}^2$$ is 1.2 mm, and a third of it is about 0.4 mm. Slices closer than that are hard to separate with this illumination.

### Reconstruction across gaps

We reconstructed with nine gaps from 0 to 3.2 mm. The starting point put the single-slice reconstruction, obtained the same way as in post 12, in the front slice and an empty slice in the back. We ran 100 iterations at each gap. A gap of 0 makes the product of the two slices equal to a single slice, so it is the control.

<img src="/assets/img/posts/ptycho-experimental-distance-layers/en/fig6-two-slices.png" alt="Data error against the gap between the two slices, and the amplitudes of the front and back slices reconstructed with gaps of 25 µm and 3.2 mm" width="950">
_Fig 6. Data error of the two-slice model against the gap (left; a gap of 0 equals a single slice), and the amplitudes of the front and back slices reconstructed at 25 µm and 3.2 mm (right). The front slice contains the bars of the top layer superimposed on the bands of the bottom layer._

In the left of Fig 6, the error barely moves from the 57.9 at zero gap. Even at its lowest, at 25–50 µm, it is only about 0.3 % lower. From 200 µm on it rises instead. It is 10 % higher at 800 µm and 35 % higher at 3.2 mm. Changing the seed changes it by less than 0.02.

The images say the same. At every gap the front slice holds the bars of the top layer, the bands of the bottom layer and the thin cracks, all in focus together. There was no gap at which the bands of the bottom layer moved to the back slice. The back slice keeps a noisy copy of the bars at 25 µm and a smeared blot at 3.2 mm.

Taken together, widening the gap beyond 0.4 mm clearly contradicts the data, and closer gaps cannot be told apart from a single slice. That holds at least within 100 iterations continued from the single-slice result. This means the two layers are much closer together than the depth this illumination can resolve. Propagating the single-slice reconstruction back and forth by up to 6 mm and measuring the TV gives the same answer. There is only one sharpest plane, and the other small dips have a TV 6–11 % higher. No plane deserves to be called a second focus.

### Wavelength scan in the original experiment

How, then, did the original experiment separate the two layers? The original paper points out exactly this limit. The depth resolution of multislice ptychography is bound to the order of the depth of field. That is why the experiment scanned 51 wavelengths from 708.8 nm to 802.8 nm. After a single-slice reconstruction at each wavelength, a Fourier transform along the wavelength axis separated the depths as in optical coherence tomography. The depth resolution was 2 µm, set by the source bandwidth. In this way separate tomograms of the top and bottom layers were obtained.

The public TwoLayer data contain only one wavelength, 708.8 nm, the shortest of this experiment. Data at one wavelength and one illumination angle carry no depth information to separate these two layers.

## Summary

The zPIE data reconstructed only after two things were fixed: the axis order of the position file and the curvature of the initial probe. Both clues were in the shadow seen in the patterns.

With a strongly diverging beam like this one, a distance error does not stay as it is. Following the Fresnel scaling theorem, it is shared among the magnification and focus of the sample and the curvature of the probe. All three predictions held on synthetic data, and the data error kept only a shallow valley at the truth.

There were two criteria for finding the distance. The first is the focus criterion of zPIE. It looks at a signal in which the distance error is scaled down by $$R/z \approx 0.14$$, and on the measured data it converged to 35.30 mm. The second is the data error. It had its valley at 35.00 mm, in agreement with the paper's 34.92–34.99 mm. On synthetic data both found the truth. The bar widths could not serve as a criterion. They returned whatever distance was put into the reconstruction, and what they confirmed was the calibration of the scanning stage.

The two layers did not separate with single-wavelength data. The single-slice reconstruction already had both layers superimposed. The two-slice model contradicted the data for gaps beyond 0.4 mm, and for closer gaps it was no different from a single slice. The original experiment separated the two layers with a depth resolution of 2 µm by scanning the wavelength.

When fixing a distance without ground truth, first ask what actually determines that distance. On the same data, focus, data error and bar widths gave different answers, or no answer at all.

Post 14 covers data at several wavelengths. We look at how to recover the probe and the sample for each wavelength from data in which the intensities of several wavelengths add up in one pattern. We then follow the principle of ptychographic optical coherence tomography, which separated the two layers in this post: why a Fourier transform along the wavelength axis becomes depth.

## References

- L. Loetgering, M. Du, K. S. E. Eikema, S. Witte, "[zPIE: an autofocusing algorithm for ptychography](https://doi.org/10.1364/OL.389492)," *Optics Letters* 45(7), 2030–2033 (2020). The distance autofocus algorithm, the depth of field and TV sharpness, and the experiment that recorded the USAF data used here.
- D. M. Paganin, D. Pelliccia, "[X-ray phase-contrast imaging: a broad overview of some fundamentals](https://arxiv.org/abs/2011.05146)," arXiv:2011.05146 (2021), Sec. 2.10. The Fresnel scaling theorem.
- A. M. Maiden, M. J. Humphry, J. M. Rodenburg, "[Ptychographic transmission microscopy in three dimensions using a multi-slice approach](https://doi.org/10.1364/JOSAA.29.001606)," *Journal of the Optical Society of America A* 29(8), 1606 (2012). Multislice ptychography (3PIE).
- M. Du, L. Loetgering, K. S. E. Eikema, S. Witte, "[Ptychographic optical coherence tomography](https://doi.org/10.1364/OL.416144)," *Optics Letters* 46(6), 1337–1340 (2021). The reflection-geometry experiment that recorded the two-layer data, the sample structure, the 2 µm depth resolution obtained by scanning the wavelength, and the remark that the depth resolution of multislice ptychography is bound to the depth of field.
- L. Loetgering et al., "[PtyLab.m/py/jl: a cross-platform, open-source inverse modeling toolbox for conventional and Fourier ptychography](https://doi.org/10.1364/OE.485370)," *Optics Express* 31(9), 13763 (2023). zPIE implementation and example data.
- Data: L. Loetgering, [PtyLab zPIE test data](https://doi.org/10.6084/m9.figshare.21804093.v1) (figshare, CC BY 4.0), ptyLab_zPIE.h5. M. Du, [ptyLab example data](https://doi.org/10.6084/m9.figshare.14915628.v1) (figshare, CC BY 4.0), TwoLayer_bin4.hdf5.
- Code: `_code/ptycho-experimental-distance-layers/` in the repository (get_data.py, dz_core.py, synth.py, studies13.py, usaf.py, generate_figures.py).
