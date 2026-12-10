---
layout: post
title: "Computational Imaging and Ptychography 12 — Why Does the Same Setting Collapse for Some Seeds?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-experimental-cpm/
page_id: ptycho-experimental-cpm
date: 2026-12-29 20:00:00 +0900
categories: [Computation, Computational Imaging]
tags: [ptychography, experimental-data, ablation, probe-retrieval, reproducibility]
description: "Switching settings off one at a time on experimental data to find why the same reconstruction collapses for some seeds, and showing that the starting power of the probe decides the outcome."
math: true
---

Reconstruct an experimental data set with the real-space example settings of a public toolbox, PtyLab, and it solves well. Yet if we change only the seed of the random order in which patterns are processed, roughly one run in four gives a completely different result. Why does the same data with the same settings collapse for some seeds? And how do we find the cause in experimental data, where there is no ground truth? These are the two questions of this post.

[Post 11](/posts/ptycho-experimental-fpm/) dealt with experimental data for Fourier ptychography. The main job there was to pin down the illumination geometry. We asked the data where the LEDs were, how much their brightness differed, and how much aberration the pupil carried.

Real-space ptychography changes the situation. There is no lens, so there is no pupil to worry about. Instead, the light that illuminates the sample, the probe, is entirely unknown. As we have seen since [post 3](/posts/ptycho-overlap-pie-epie/), the probe is an unknown to be recovered together with the sample. This post follows one public experimental data set from start to finish. The reference implementation is the open-source toolbox PtyLab.

At the end of post 11 we anticipated solutions in which the sample and the probe swap roles. Our first own implementation did produce such a solution. Once the position convention, the initial probe and the details of the update were matched to the reference implementation, however, that solution disappeared. The failure that remained looked different, and its cause lay somewhere less expected.

## 1. What Does the Data Tell Us?

Before the reconstruction, we first look at what the data tell us. The data come from the ptychographic optical coherence tomography experiment of Du et al. They are distributed as PtyLab example data. Du et al. illuminated a two-layer sample with 51 wavelengths from 708.8 to 802.8 nm in turn and recorded diffraction patterns with a camera 38.6 mm from the sample. The published data are the 202 patterns at the shortest wavelength, 708.8 nm. The patterns are binned 4×4 to 364×364, and one binned pixel is 18.16 µm wide. The data file gives an illumination diameter of 0.6 mm. According to the supplement of Du et al., the actual illumination was a beam of about 0.7 mm formed by imaging an iris onto the sample, deliberately made speckled by covering the iris with tape.

What do these numbers give first? The pixel size in the sample plane. If propagation from the sample to the camera is treated as far-field (Fraunhofer), a camera position $$x_d$$ corresponds to the spatial frequency $$x_d/(\lambda z)$$. Here $\lambda$ is the wavelength and $z$ is the distance between the sample and the camera. The inverse of the frequency range covered by the full camera width $$N\Delta_d$$ is the width of the computational window in the sample plane. $N$ is the number of pixels along one side, and $$\Delta_d$$ is the camera pixel size. Dividing the window width by $N$ gives

$$
\Delta_o = \frac{\lambda z}{N \Delta_d} = \frac{708.8\ \mathrm{nm} \times 38.6\ \mathrm{mm}}{364 \times 18.16\ \mu\mathrm{m}} = 4.14\ \mu\mathrm{m}.
$$

One window is 1.51 mm wide, and the 0.6 mm probe occupies 145 pixels of it. More than half of the window around the probe is empty, so the sampling has room to spare.

The 202 scan positions fill a circle of about 1.5 mm evenly in a sunflower-like Fermat spiral. The first and last positions coincide. The median distance to the nearest neighbour is 92.7 µm. The scan steps by 15 % of the probe diameter, so neighbouring positions overlap by 85 % in diameter and 80 % in area. The overlap condition from post 3 was 60–70 % in diameter, and a little over 70 % when the probe is also retrieved. These data exceed it comfortably.

<img src="/assets/img/posts/ptycho-experimental-cpm/en/fig1-data-scan.png" alt="Log intensity of one diffraction pattern, the 202 scan positions with the 0.6 mm probe circle, and the distribution of total intensity per pattern with its median and the fixed value" width="950">
_Fig 1. One diffraction pattern (left, log intensity), the scan positions and probe diameter (middle), and the distribution of total intensity per pattern (right), normalized by the brightest pattern._

Does the far-field assumption hold? We check it with the Fresnel number. With an aperture radius $a$ = 0.3 mm, the Fresnel number is

$$
N_F = \frac{a^2}{\lambda z} = 3.3.
$$

For far-field conditions this should be much smaller than 1. So the experiment is not in the far field.

Why, then, does the far-field model still work? Expanding the Fresnel diffraction integral, it becomes a Fourier transform of the exit wave multiplied by a quadratic phase $$\exp(i\pi r^2/\lambda z)$$. Here $r$ is the distance from the optical axis in the sample plane. The exit wave is the product of the sample and the probe, so if this quadratic phase is attached to the probe, the expression is identical to the far-field one. So the probe the algorithm finds is not the actual beam but the beam multiplied by the quadratic phase. We checked this identity against a direct sum of the Fresnel integral. The relative difference was $$10^{-14}$$. PtyLab's examples likewise start from an initial probe with a curvature phase, because the probe to be recovered carries this quadratic phase together with the beam's own curvature.

The right panel of Fig 1 shows the total intensity measured in each pattern. The darkest pattern is 16 % of the brightest, and the median is 50 %. This is because the sample reflects a different amount of light at each position. This distribution returns in section 4.

## 2. Why Do the Same Settings Give Different Results?

First, we look at what PtyLab's example setting does. This setting is taken from PtyLab's general real-space example script. That script runs seven rounds of 50 iterations, switching on a distance-searching autofocus (TV autofocus) in odd rounds and l2 regularization in even rounds. Here the autofocus is off and only two rounds are run. PtyLab's reflection tutorial that comes with these data uses different settings. Its engine is mPIE. At each position it applies the rPIE update of [post 4](/posts/ptycho-probe-ambiguity-raster-rpie/), with $\alpha$ = 0.1 on the sample side and a step of 0.25. Then, with 5 % probability per position, it adds the momentum step of [post 5](/posts/ptycho-momentum-difference-map/). The momentum has a friction of 0.7 and a feedback of 0.3.

The patterns are taken in order for the first two iterations of the first round and shuffled every iteration afterwards. Several constraints are applied at the end of each iteration. The probe amplitude is smoothed slightly, and the probe's centre of mass is moved to the window centre every 10 iterations. The total probe power $$\sum \lvert P \rvert^2$$ is also fixed to the total intensity of the brightest pattern. Here $P$ is the probe. Here, two rounds of 50 iterations are run, and the second round adds l2 regularization. This regularization multiplies the sample and the probe by 0.99 every iteration.

We ran this setting with only the random seed changed, from 0 to 19. The shuffled order and the moments at which momentum is applied follow the seed. How is the result judged? As in post 11, the first measure to rely on without ground truth is the data error. Here we follow PtyLab's definition. For each pattern, the difference between the measured and modelled intensities is divided by the measured total intensity, and the result is summed over the 202 patterns.

$$
E = \sum_{j=1}^{202} \frac{\sum_{\mathbf{q}} \lvert I_j(\mathbf{q}) - \lvert \Psi_j(\mathbf{q}) \rvert^2 \rvert}{\sum_{\mathbf{q}} I_j(\mathbf{q})}
$$

$$I_j$$ is the $j$-th measured pattern, and $$\Psi_j$$ is the diffracted wave computed from the reconstructed sample and probe. $\mathbf{q}$ is the pixel position on the detector. If each pattern is off by a little over 30 % on average, $E$ comes to about 64. That is the level of noise and model imperfection in this data set.

<img src="/assets/img/posts/ptycho-experimental-cpm/en/fig2-seeds.png" alt="Data error for seeds 0–19 with the default setting and with power correction off, and the sample and probe amplitudes of a successful and a failed reconstruction" width="950">
_Fig 2. Data error per seed (left), and the sample and probe amplitudes of a successful and a failed reconstruction with the default setting (four panels on the right)._

The red dots in the left panel of Fig 2 are the default setting. Fifteen of the twenty runs cluster at errors of 63.7–65.8. The other five cluster at 116.6–124.0; these are seeds 0, 2, 6, 13 and 15. Nothing falls in between. The outcomes split into two peaks, so the error alone is enough to judge them. Comparing the sample amplitude with a reference reconstruction gives the same verdict. The reference reconstruction comes from our own implementation in section 6. Successful reconstructions correlate with the reference at 0.97 or above, and failed ones at 0.27 or below.

What does a failed solution look like? In the right panels of Fig 2, the successful sample shows the bars of the test target clearly, and the probe is a mottled disc. In the failed reconstruction the probe has shrunk to a thin arc along the aperture edge or a few points. The sample is filled with a pattern resembling the scan grid. This is not a solution in which the sample and probe swap roles. It is one in which the probe has collapsed and the sample has been forced to take over its share.

Does another implementation behave the same way? Our own mPIE does. With the same default setting, seeds 0–11 give seven successes and five collapses of the same form. The collapsing seeds differ from PtyLab's because the random numbers are drawn in a different order and the details of the implementation differ. The failure is therefore a property of the setting, not a bug in one implementation.

## 3. What Can Be Switched Off to Prevent the Collapse?

How do we find the cause? The simplest way is to switch settings off one at a time. We changed one thing at a time, ran it with seeds 0–2, and compared with the default. Using several seeds matters. The default setting also succeeds with seed 1. So a variant that succeeds on a single seed cannot be said to have fixed the cause.

<img src="/assets/img/posts/ptycho-experimental-cpm/en/fig3-ablation.png" alt="Matrix of the default setting and ten variants with settings switched off or changed, run with seeds 0, 1 and 2 and coloured by correlation with the reference reconstruction" width="600">
_Fig 3. Variants with settings changed (rows; the bottom three also switch off power correction) against seeds (columns). The colour and number in each cell are the correlation with the reference reconstruction. Green is success, red is failure._

Fig 3 shows the result. Switching off probe smoothing, centre-of-mass alignment or l2 regularization leaves the collapse in place, on the same seeds and in the same form as the default. An initial probe without curvature, or a sequential order, makes all three seeds collapse. Only one switch changed the outcome: the one that fixes the total probe power. Turning it off alone makes all three seeds succeed. With 20 seeds, all twenty succeed (blue squares in Fig 2).

Do the variants affect one another? With power correction off, removing the curvature or using a sequential order now succeeds. Curvature and random order were not needed in themselves. They lowered the chance of collapse while power correction was on. Experiments that switch off one thing at a time easily miss interactions like this. Once a suspicious knob is found, the other settings should be switched off again with that knob off.

There is one exception. Switching the engine to ePIE, which has no momentum, leaves the error near 100 regardless of power correction. The target is visible in the sample, but round ring marks overlap it. The probe in this data set is mottled like the diffuser probe that rPIE could not solve in post 4. In post 5 it was the small early steps that solved such a probe. Here the bundle of mPIE settings appears to play that role. We do not pursue this branch further in this post.

## 4. What Does Power Correction Do Twice?

Why does power correction exist? It is the guard against the scale exchange of post 4. Multiplying the sample by $c$ and dividing the probe by $c$ leaves the product unchanged. So the data cannot fix the scale of either. That is why the total probe power is tied to a single value.

Which value? PtyLab uses the total intensity of the brightest pattern. Far-field propagation conserves energy, so the total intensity of a pattern equals the total intensity of the exit wave, $$\sum \lvert O P \rvert^2$$. Here $O$ is the sample. If the sample does not add light ($$\lvert O \rvert \le 1$$), this cannot exceed $$\sum \lvert P \rvert^2$$. So, taking the largest $$\lvert O \rvert$$ as 1, the brightest pattern is where the sample returned the most light, and it is a natural estimate of the probe power. For this data set the value is $$1.77\times 10^7$$.

This switch, however, acts in two places. It sets the probe power to that value at the start of a round, and it sets it again at the end of every iteration. The initial probe is a circle of amplitude 1, so its total power is $$1.64\times 10^4$$. That is 0.00093 times the fixed value. Turning the switch on fixes the power every iteration, and it also starts the reconstruction a thousand times brighter. Which of the two is the problem?

We separated them on the same seeds. Correcting only at the start, without fixing every iteration, makes seeds 0 and 6 collapse exactly as in the default setting. The error curves over iterations almost coincide with the default as well. Conversely, starting from the dim circle and fixing the power every iteration makes both seeds succeed. With the same seed, the shuffled order and the momentum timing are also the same. The only difference is the starting power.

<img src="/assets/img/posts/ptycho-experimental-cpm/en/fig4-start-power.png" alt="Success rate as the starting power varies from 0.00093 to 3 times the fixed value, and the data error over iterations for four combinations with seed 0" width="950">
_Fig 4. Success rate against starting power (left, seeds 0–5, no per-iteration fixing) and the data error over iterations for seed 0 (right). Correction at the start only (dashed) nearly coincides with the default setting._

What if we vary the starting power more finely? The left panel of Fig 4 shows the trend. Starting at 0.00093, 0.01, 0.1 or 0.3 times the fixed value, all 24 runs on seeds 0–5 succeed. At 1 times, four of six succeed, and at 3 times, three of six. Seeds 0 and 2, which collapse at 1 times, also collapse at 3 times. The brighter the start, the more likely the collapse.

Our own mPIE shows the same trend. Starting dim with per-iteration fixing, all twelve runs succeed. Starting dim without fixing, all six succeed. Starting at 3 times, only one of six succeeds.

What about fixing the power every iteration? It did no harm. With fixing switched off entirely, the total probe power drifts to around 30 times (27–35 times) the fixed value during the two rounds. The sample darkens accordingly. Even so, the data error stays around 64 (63.5–65.5). The scale exchange that post 4 called harmless actually happens here. The problem was not tying down the scale but where the reconstruction started.

## 5. Why Does a Bright Start Collapse?

If the data cannot fix the scale, why does the starting scale change the result? The update rule holds a clue. At one position, rPIE first replaces the intensity of the computed diffracted wave with the measured one and keeps the phase. The exit wave obtained this way is $$\psi'$$. It then distributes the difference from the current exit wave $\psi = O P$ to the sample.

$$
O' = O + \beta \frac{P^*\,(\psi' - \psi)}{\alpha \max\lvert P \rvert^2 + (1-\alpha)\lvert P \rvert^2}
$$

Here $\beta$ is the step, and $\alpha$ is the rPIE parameter from section 2. What happens if the probe is multiplied by $s$? $\psi$ is multiplied by $s$, but $$\psi'$$ is not, because the measured amplitude is substituted in. The denominator scales by $s^2$ and the $$P^*$$ in the numerator by $s$, so

$$
O' = O + \beta \frac{P^*\,(\psi'/s - \psi)}{\alpha \max\lvert P \rvert^2 + (1-\alpha)\lvert P \rvert^2}.
$$

The probe scale survives only in the measured term, as $1/s$. Changing the scale changes the form of the update. The solution does not know the scale, but the path to the solution does.

How large is this difference in these data? Starting from the plain circle probe, the amplitude scale is $$s \approx \sqrt{0.00093} = 0.03$$. The first sweep of sample updates then writes the measured amplitude into the sample magnified more than thirty times. The first sweep is the first pass over all scan positions. Measured on synthetic data, the sample update at the first position is 37 times larger than with $s$ = 1. With a dim start, the first sweep effectively redraws the sample from the measurements.

With a bright start, by contrast, $$\psi'$$ and $\psi$ are of similar size, so the sample is corrected only a little. The probe absorbs the difference between the circle and the real probe. The experimental data show the same. The coefficient of variation is the standard deviation divided by the mean. After the first iteration, the coefficient of variation of the sample amplitude is 1.2–1.3 for a dim start, a large fluctuation that settles to 0.3 by iteration 4. For a bright start it is about 0.2 from the beginning, nearly flat.

<img src="/assets/img/posts/ptycho-experimental-cpm/en/fig5-early-probe.png" alt="Probe amplitude over iterations for a dim and a bright start with seed 4, and the data error over iterations for seeds 0, 1 and 4" width="950">
_Fig 5. Probe amplitude of our own implementation with seed 4, starting dim (top) and bright (middle). Both fix the power every iteration, so the only difference is the starting power of the first sweep. Bottom: data error over iterations for seeds 0, 1 and 4._

Fig 5 shows the process. In both cases the probe after the first iteration is a bright ring along the aperture edge. With a dim start this ring stays as one ring in the centre and fills into a mottled disc between iterations 13 and 20. With a bright start the ring appears doubled and offset from the first iteration. Its left side begins to fade around iteration 4, and from iteration 8 only the right arc remains. The probe has collapsed.

The error curves tell the same story. With a dim start the error jumps to around 300 in the first two iterations and comes down to about 65 by iteration 30. The bright-start runs that collapse are seeds 0 and 4. Their error stays around 130 from the start and stops at 125. Seed 1, despite a bright start, comes down late, after iteration 15, and succeeds.

From here on is interpretation. If the sample stays nearly flat after a bright start, the probe update is close to the sum of the corrections at every position. Corrections that are slightly offset at each position can accumulate into overlapping rings. Then, depending on when momentum is applied, the overlapping rings may merge back into one or tip to one side and collapse. Momentum is applied with 5 % probability per position. This is where the seed decides the outcome.

Confirming this interpretation would require matching, over many more seeds, the moment the rings double with the moment momentum is applied. What is certain is the observation itself. On the same seed, with only the starting power of the first sweep differing, the outcomes diverged.

In post 5, too, it was the first few small steps that solved the diffuser probe. Here again, the first sweep decided the result. In a reconstruction with an unknown probe, the first few iterations largely decide which valley the solution enters.

## 6. What Had to Be Matched in Our Own Implementation?

What must match for our own implementation to give the same results as PtyLab? Our own mPIE matches the details of PtyLab one by one. We matched the Fresnel pixel size, the convention for rounding positions to pixels, and the circle probe with curvature. We also made the denominator and step of rPIE, momentum with 5 % probability per position, and the order of the end-of-iteration constraints the same.

The setting this post recommends is to start dim from the plain circle probe and fix the power every iteration. This setting succeeded in all twelve runs on seeds 0–11, with errors of 63.9–65.1. That is the same range as PtyLab's successful reconstructions.

<img src="/assets/img/posts/ptycho-experimental-cpm/en/fig6-own-final.png" alt="Sample amplitude, sample phase, probe amplitude and probe phase reconstructed by our own implementation from a dim start" width="950">
_Fig 6. Reconstruction from our own implementation (dim start, power fixed every iteration, seed 0): sample amplitude and phase, probe amplitude and phase._

Besides the bars and the cross of the test target, the sample amplitude in Fig 6 shows oblique striped pieces and a long rectangular frame overlaid on them. In the layer-resolved reconstruction of Du et al., these belong to the other layer. The two-layer sample was approximated by a single (reflection) function, so the two layers appear together in one image. The thin crack-like lines in the background also appear in their reconstruction of the top layer.

The sample phase carries a large tilt. This comes from the phase-ramp ambiguity of post 4. The measurements cannot decide whether this tilt belongs to the sample or the probe. The probe is a mottled disc, and its phase shows concentric fringes. This is the quadratic phase of section 1 together with the beam's own curvature, taken on by the probe.

There was one trap along the way. Centre-of-mass alignment is the constraint that moves the probe to the window centre. At first we moved only the probe and its momentum. But moving only the probe changes its position relative to the sample. That is the same as deliberately adding a position error to every pattern. For the product to stay unchanged, the sample, its momentum, and the previous values that the momentum refers to must all be moved by the same amount. On synthetic data, moving them together leaves the error unchanged, while moving only the probe raises the error by 29 over 169 patterns.

This mistake did not show while the power was fixed every iteration. When fixing was switched off, the total probe power grew to 20,000 times the fixed value, and the second-round error rose to 96. Three of the six runs started at 3 times diverged. After the fix, even without fixing the power, the total power stops at a little over 30 times and the error stays at 64–65. This matches PtyLab.

Fixing the power can thus hide other defects. Running once with the binding constraint switched off is therefore a good way to check an implementation.

## Summary

With the same data and the same settings, changing only the seed made the reconstruction collapse about one time in four. The collapsed solutions had data errors near 120, clearly separated from the 64 of the successful ones. Even without ground truth, judging them was easy.

Switching settings off one at a time showed that a single switch, the one that fixes the probe power, decided the outcome. Splitting that switch in two showed that the cause was not the per-iteration fixing but the starting power. Starting at 0.3 times the fixed value or below, every run on seeds 0–5 succeeded. At 1 times one run in three collapsed, and at 3 times half did.

The reason lies in the update rule. The product of sample and probe does not know the scale. But the rPIE update uses the measured amplitude directly, so changing the probe scale $s$ changes its form. With a dim start, the first sweep redraws the sample from the measurements. With a bright start, the sample is left almost as it is and the probe absorbs the mismatch. On the same seed, this one difference made the probe either a disc or a collapsed arc along the edge.

The scale ambiguity is harmless to the solution but not to the path toward it. When an experimental reconstruction wavers with the seed, the starting point is worth suspecting before the update rule.

Post 13 asks how well the distance to the sample and the spacing of the two layers in these data are determined by the data. It tests the multislice model of post 9 on experimental data.

## References

- M. Du, L. Loetgering, K. S. E. Eikema, S. Witte, "[Ptychographic optical coherence tomography](https://doi.org/10.1364/OL.416144)," *Optics Letters* 46(6), 1337 (2021). The experiment that recorded the data used here.
- L. Loetgering et al., "[PtyLab.m/py/jl: a cross-platform, open-source inverse modeling toolbox for conventional and Fourier ptychography](https://doi.org/10.1364/OE.485370)," *Optics Express* 31(9), 13763 (2023). The toolbox used as the reference implementation, and absorbing the Fresnel quadratic phase into the probe (Sec. 3.1). The example settings are in example_scripts/exampleReconstructionCPM.py of PtyLab.py 0.3.7.
- A. M. Maiden, J. M. Rodenburg, "[An improved ptychographical phase retrieval algorithm for diffractive imaging](https://doi.org/10.1016/j.ultramic.2009.05.012)," *Ultramicroscopy* 109(10), 1256–1262 (2009). ePIE.
- A. Maiden, D. Johnson, P. Li, "[Further improvements to the ptychographical iterative engine](https://doi.org/10.1364/OPTICA.4.000736)," *Optica* 4(7), 736–745 (2017). rPIE and mPIE.
- Data: M. Du, [ptyLab example data](https://doi.org/10.6084/m9.figshare.14915628) (figshare, CC BY 4.0), TwoLayer_bin4.hdf5.
