---
title: "XPS Fundamentals 5 — How Far Can You Trust an Oxide Thickness Measured by XPS?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/xps-thickness-arxps-pitfalls/
page_id: xps-thickness-arxps-pitfalls
date: 2026-10-30 20:00:00 +0900
categories: [Surface Analysis, Depth Profiling]
tags: [xps, arxps, film-thickness, depth-profiling, beam-damage, metrology]
description: "The loss of substrate signal gives the oxide thickness. How far that value moves with the attenuation length, R₀, angle conventions, sputtering and X-ray damage."
math: true
---

Real samples are nearly always layered: the native oxide on a silicon wafer, the adventitious carbon covering every surface, a deliberately deposited film. Where there is a layer, one wants to know its thickness. If XPS can measure the thickness of an oxide, how far can that number be trusted?

Up to [Part 4](/en/posts/xps-quantification-peak-fitting/), the sample was assumed uniform in depth within the information depth. The attenuation length in the composition equation carried that assumption. The synthetic spectrum of Part 4 was silicon covered with a thin SiO₂ layer.

Layering is not only a nuisance. The exponential attenuation of [Part 2](/en/posts/xps-surface-sensitivity-imfp/) carries depth information. The thicker the oxide, the more the signal from the substrate beneath it is reduced. Read in reverse, how much the signal was reduced tells you the thickness of the oxide. This post covers how thickness is measured on this principle, and where the method goes wrong.

The short version: thickness is the most indirect quantity XPS yields. It comes from a single intensity ratio through a model, and rests entirely on the assumption of a uniform layer and on an estimated $\lambda$. The second half of the post goes a step further. Sputtering a sample or exposing it to X-rays for a long time in order to see depth can change the very thing being measured.

## 1. Can the Loss of Substrate Signal Tell Us the Thickness?

If the substrate signal can still be seen through an oxide, does how much of it remains tell us the thickness? Think of a lamp seen through fog. The thicker the fog, the dimmer the lamp, so how much the light has faded tells you how thick the fog is.

Start with the simplest geometry. A uniform overlayer of thickness $d$, say SiO₂, lies on an infinitely thick substrate (Si). The analyser sits at an angle $\theta$ from the surface normal. As in Part 2, $\theta$ in this post is the emission angle, always measured from the normal.

<img src="/assets/img/posts/xps-thickness-arxps-pitfalls/en/fig1-overlayer-geometry.png" alt="Geometry of the uniform overlayer model and intensity ratio versus thickness" width="720">
_Figure 1. (a) The uniform overlayer model. The substrate signal is attenuated by the oxide. (b) Intensity ratio versus thickness (synthetic calculation, $\lambda$ = 3 nm). The solid line is normal emission ($\theta$ = 0°), the black dashed line $\theta$ = 60°, and the red dotted line marks $3\lambda$, where the substrate signal at normal emission drops to 5 %. At 60° the ratio is larger for the same thickness, but the measurable thickness is halved._

A photoelectron from depth $z$ in the overlayer escapes without loss with probability $\exp(-z/\lambda\cos\theta)$. Integrating from the surface to $d$ gives the overlayer signal:

$$ I_o = I_o^{\infty} \left[ 1 - \exp\!\left( -\frac{d}{\lambda_o \cos\theta} \right) \right] $$

$I_o^{\infty}$ is the intensity from an infinitely thick overlayer. The substrate signal must pass through the whole overlayer of thickness $d$ and is attenuated once more:

$$ I_m = I_m^{\infty} \exp\!\left( -\frac{d}{\lambda_m \cos\theta} \right) $$

In other words, every $\lambda_m\cos\theta$ of oxide cuts the substrate signal to $1/e$, about 37 %. At normal emission with a 3 nm attenuation length, 37 % remains under a 3 nm film and 5 % under a 9 nm film.

Dividing the two gives the intensity ratio $R = I_o/I_m$. When the two peaks have nearly the same kinetic energy, as for the Si 2p of SiO₂/Si, one can set $\lambda_o \approx \lambda_m = \lambda$ and the expression simplifies neatly:

$$ R = R_0 \left[ \exp\!\left( \frac{d}{\lambda\cos\theta} \right) - 1 \right], \qquad R_0 = \frac{I_o^{\infty}}{I_m^{\infty}} $$

$$R_0$$ is the intensity ratio when the overlayer and the substrate are each infinitely thick. Solving for $d$ gives the thickness from a single intensity ratio:

$$ d = \lambda \cos\theta \, \ln\!\left( 1 + \frac{R}{R_0} \right) $$

So the thickness is set by how many times $R_0$ the ratio is. For a very thin film ($d \ll \lambda$) the logarithm can be expanded to $R \approx R_0\, d/(\lambda\cos\theta)$, and the ratio is proportional to thickness.

A numerical check helps. With $\lambda$ = 3 nm and the measured SiO₂/Si value $R_0$ = 0.88 of Section 2, a 0.5 nm film gives a ratio of 0.160 from the exact expression and 0.147 from this linear approximation. At the other end, equal peak areas ($R$ = 1) at normal emission mean a thickness of about 2.3 nm, a benchmark you can check against a spectrum at a glance.

Figure 1(b) plots this relation for $\lambda$ = 3 nm. This is a rough value. The TPP-2M formula of Part 2 gives an inelastic mean free path (IMFP) of 3.90 nm for Si 2p in SiO₂. That was multiplied by the ratio of effective attenuation length (EAL) to IMFP. Powell's values cited in Part 2 put this ratio at 0.77–0.92 for Al and Si, and the lower end was used. At the kinetic energy of Si 2p, about 1.4 keV, the ratio exceeds 0.9, so the actual attenuation length is about 15 % longer. The conclusions of this post do not change if $\lambda$ is set to 3.5 nm.

Now read Figure 1(b). As thickness grows, the ratio grows exponentially, and at $3\lambda$ = 9 nm the substrate signal falls to 5 % of its original value. Beyond that the substrate peak is lost in the background and thickness can no longer be measured. Tilting the detection angle to 60° (black dashed line) makes the ratio much larger at the same thickness, so thin films are seen more sensitively. The measurable range, however, is halved to 4.5 nm.

The expression rests on five assumptions:

1. The overlayer is uniform and flat.
2. The interface between overlayer and substrate is abrupt.
3. $\lambda$ and $R_0$ are known.
4. Elastic scattering is neglected (or an effective attenuation length is used in place of $\lambda$).
5. There is no surface contamination layer, or any layer affects both signals equally.

Assumption 4 is handled as in the previous paragraph, by using the EAL instead of the IMFP for $\lambda$. The following sections trace where each of the other four breaks.

## 2. Where Does the Working Formula Go Wrong?

What form of the equation is actually used in practice, and how heavy is assumption 3, that $\lambda$ and $R_0$ are known, there? The most widely used for oxide thickness is Strohmeier's (1990):

$$ d = \lambda_o \sin\theta' \, \ln\!\left( \frac{N_m \lambda_m I_o}{N_o \lambda_o I_m} + 1 \right) $$

$N_m$ and $N_o$ are the volume densities of metal atoms in the metal and the oxide, and $\lambda_m$ here, unlike in Section 1, is the attenuation length in the metal substrate. Here $$\theta'$$ is the take-off angle measured from the surface plane. This is exactly where the angle confusion warned about in Section 5 of Part 2 arises.

Compared with the expression in Section 1, $$\sin\theta' = \cos\theta$$, that is $$\theta' = 90° - \theta$$, and the $N_m\lambda_m/(N_o\lambda_o)$ inside the logarithm is a theoretical estimate of $1/R_0$. The two expressions describe the same physics.

But on an instrument whose analyser sits 30° from the normal, entering 30° directly as $$\theta'$$ in this equation gives, for an intensity ratio of 1.00, a thickness of 1.14 nm instead of 1.97 nm. That is why the reference plane of the angle must be checked before borrowing an equation.

A deeper trap lies in $R_0$. The Strohmeier equation computes $R_0$ from ratios of atomic densities and attenuation lengths. Seah and Spencer (2002) measured this value directly for SiO₂/Si by two routes and obtained 0.88 ± 0.03, far from the calculated 0.53 ± 0.05. Possible causes include systematic uncertainties in the IMFPs and in the density of SiO₂, and the share of intensity that shake-up satellites (Part 3) carry outside the main peak. The effect on thickness is large. For the same intensity ratio of 1.00, the measured $R_0$ gives 2.28 nm and the calculated one 3.18 nm.

<img src="/assets/img/posts/xps-thickness-arxps-pitfalls/en/fig2-thickness-sensitivity.png" alt="Statistical versus systematic errors in thickness inversion: ratio error and counting noise, and the effects of λ and R0" width="720">
_Figure 2. Precision and accuracy of thickness inversion (synthetic calculation, $\lambda$ = 3 nm, $$R_0$$ = 0.88). (a) Statistical error: standard deviation of thickness for a 5 % error in the ratio (purple) and for counting noise with 10⁴ (blue dashed) and 10⁵ (blue solid) substrate counts. (b) Systematic error: $\lambda$ off by ±10 % (green band) and using the calculated $$R_0$$ = 0.53 instead of the measured value (red line). The statistical error stays below 0.25 nm up to 12 nm, while the calculated $$R_0$$ already costs about 0.5 nm for a 1 nm film._

Figure 2 sets the two kinds of error side by side. The statistical error on the left is small. For a measurement collecting 10⁵ counts from the bare substrate, the standard deviation of thickness from counting noise is 0.004 nm for a 0.5 nm film and still only 0.049 nm for a 10 nm film. With ten times fewer substrate counts, 10⁴ (blue dashed), the noise grows about threefold, to 0.156 nm for a 10 nm film. Even deliberately adding a 5 % error to the intensity ratio gives a thickness error that starts at 0.023 nm and saturates near 0.15 nm. As the thickness grows, the ratio grows exponentially, so the same fractional error becomes an ever smaller share of the thickness.

The systematic error on the right is another story. Taking $\lambda$ 10 % too large makes the thickness exactly 10 % too large, since $d$ is proportional to $\lambda$. Using the calculated $R_0$ turns a 1 nm film into 1.51 nm (+51 %), a 4 nm film into 5.19 nm (+30 %) and an 8 nm film into 9.44 nm (+18 %). The thinner the film, the larger the relative error.

The numbers in this section and the uncertainty band of Section 4 are printed by `overlayer.py` in [`_code/xps-thickness-arxps-pitfalls/`](https://github.com/eddykim/eddykim.github.io/tree/main/_code/xps-thickness-arxps-pitfalls); `generate_figures.py` prints how many angles leave the band, and `arxps_svd.py` prints the singular values.

Seah (2005) set out this contrast with measurements on SiO₂/Si. The precision of XPS thickness can be as good as 0.025 nm at one standard deviation. In the past, however, a systematic error of about 20 % of the thickness, from uncertainty in the attenuation length, masked that precision. With a newly calibrated attenuation length this can be reduced to about 2 % at 95 % confidence. In ordinary laboratories, however, variability in procedures often degrades it to 0.4 nm in practice. Seah and Spencer (2002) also reported that, because the crystal structure of the substrate makes intensities vary with direction, data taken at normal emission give thicknesses 18 % too small. These numbers show how heavy assumptions 1 and 3 really are.

Assumption 5, about the contamination layer, conversely matters very little for this method. An adventitious carbon layer attenuates both signals, but the oxide and substrate components of Si 2p differ in kinetic energy by only 4 eV. Their attenuation lengths in the hydrocarbon layer, 4.449 nm and 4.460 nm, are practically identical, so a 1 nm contamination layer changes an inferred thickness of 2 nm by less than 1 pm. That is the strength of comparing two chemical states of the same element, and this property becomes important again in Section 7.

## 3. What If Film and Substrate Are Different Elements, or the Sample Is a Particle?

What if the overlayer and substrate are different elements altogether, such as a metal film on silicon or a polymer coating on a metal? Then the two peaks differ in kinetic energy, $\lambda_o \ne \lambda_m$, and the neat inversion of Section 1 no longer applies. Finding the thickness requires solving the equations numerically. The verdict first: the calculation itself is easily handled, but if the shape is not planar, the same intensity ratio means an entirely different thickness.

Cumpson's (2000) Thickogram turns this calculation into a single chart. The intensity ratio of the two peaks, the ratio of their sensitivity factors and the ratio of their kinetic energies are placed on the chart and the thickness read off. Because it uses intensity ratios, instrument factors cancel, and when the two peaks are close in kinetic energy the effect of contamination is reduced. Its accuracy, however, is ultimately set by the accuracy of the attenuation lengths entered, since thickness is proportional to them, as Section 2 showed.

Non-planar shapes make things harder still. This is the typical case in which assumption 1, a uniform and flat layer, fails. In core–shell nanoparticles, where a spherical shell wraps a core (Figure 3), the path length of photoelectrons varies from point to point. Shard (2012) proposed a straightforward method for extracting shell thickness from XPS data of such core–shell particles. The shell in Figure 3 is much thicker than the XPS information depth of about 10 nm. The image is therefore only a conceptual illustration of the structure, not a case to which Shard's method applies.

<img src="/assets/img/posts/xps-thickness-arxps-pitfalls/ext-core-shell-nanoparticle-tem.jpg" alt="Transmission electron micrograph of a core–shell particle with a silica shell around a cluster of iron oxide nanoparticles" width="600">
_Figure 3. Transmission electron microscope (TEM) image of a core–shell particle: a silica shell around a cluster of maghemite (γ-Fe₂O₃) nanoparticles. The dark granular cluster in the middle is the core, and the grey ring around it is the shell. In a spherical shell, a photoelectron leaving the centre of the core towards the analyser crosses only the shell thickness, whereas one leaving the edge of the core crosses the shell obliquely along a longer path. (Source: Marko Petek, [Maghemite silica nanoparticle cluster](https://commons.wikimedia.org/wiki/File:Maghemite_silica_nanoparticle_cluster.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0))_

## 4. Can ARXPS (Angle-Resolved X-ray Photoelectron Spectroscopy) Recover a Depth Profile?

Can measuring at many angles recover the layer structure in full? The expression of Section 1 rested on assumption 2: a single layer with an abrupt interface. When the layer structure is unknown, the principle of Section 5 of Part 2 is extended by measuring repeatedly at different detection angles. This is angle-resolved XPS (ARXPS). With $c(z)$ the oxide fraction at depth $z$, the intensity measured at angle $\theta$ is

$$ I(\theta) \propto \int_0^{\infty} c(z) \exp\!\left( -\frac{z}{\lambda\cos\theta} \right) dz $$

This is a Laplace transform of $c(z)$. Changing the angle changes the transform variable $1/(\lambda\cos\theta)$. Recovering $c(z)$ from $I(\theta)$ at several angles is therefore a problem of inverting a Laplace transform.

Integral equations with exponential kernels like this are classic ill-posed inverse problems. The exponential integrates over and smears out the fine structure of $c(z)$, so quite different distributions give nearly the same $I(\theta)$. Solving in reverse amplifies small noise in the data into large changes in the solution. Cumpson has long studied the depth-resolution limits of ARXPS. In a recent preprint (2026) he calls free-form depth-profile reconstruction "a severely ill-posed inverse Laplace-transform problem". The same preprint summarizes his earlier analysis: the meaningful depth resolution is governed mainly by the signal-to-noise ratio and is a substantial fraction of the depth itself.

One number shows how badly conditioned the problem is. Write the integral above as a matrix for the 29 angles of Figure 4 (0–70° in 2.5° steps), scale the rows so that every measurement carries the same relative noise, and take the singular value decomposition. Relative to the first, the singular values are 1, 0.15, 0.021, 0.0029 and 0.0004, falling by about a factor of seven at each step. If each measurement has 1 % relative noise, only three components rise above it. Twenty-nine angles carry little more than three independent pieces of information. It is like viewing the same photograph through a stack of blur filters of slightly different strengths: the filters resemble one another so closely that adding more of them reveals almost nothing new. The calculation is in `arxps_svd.py`.

<img src="/assets/img/posts/xps-thickness-arxps-pitfalls/en/fig3-arxps.png" alt="Depth profiles of an abrupt interface and graded interfaces of different widths, with the difference in intensity ratio by angle and an uncertainty band" width="720">
_Figure 4. Can ARXPS distinguish interface structure? (synthetic calculation). (a) An abrupt interface at 2 nm and graded interfaces of different widths; the width is the standard deviation $\sigma$ of the Gaussian underlying the error function. (b) Difference in intensity ratio by angle. The grey band combines a ±0.5° error in detection angle and counting noise (10⁵ substrate counts). Graded interfaces with $\sigma$ = 0.5 nm or less stay within the band at every angle._

Figure 4 puts numbers on this ill-posedness. It compares an abrupt interface at 2 nm with graded interfaces spread out in an error-function shape. The interface width is given as the Gaussian standard deviation $\sigma$ of the error function; the 10–90 % transition region is about 2.6 times that.

The comparison was set up in favour of the graded interfaces. For each graded interface the centre position was adjusted. The measured uncertainty of $R_0$ is ±0.03/0.88, about ±3.4 %. Within that range a constant multiplying the whole intensity ratio was also adjusted, to match the abrupt interface as closely as possible. The uncertainty band combines the 0.5° angle-setting error that Seah (2005) identified as a limiting factor with counting noise. The band is ±0.65 % at 0°, ±1.29 % at 40° and ±5.80 % at 70°.

The result: graded interfaces with $\sigma$ of 0.3 nm or 0.5 nm stay within the band at every angle from 0° to 70°. They cannot be distinguished from the abrupt interface. Only at $\sigma$ = 0.8 nm does the difference leave the band, at 21 of 29 angles, and at 1.2 nm at 25. For an interface 2 nm deep, structure of 0.5 nm or less leaves practically no trace in the angle data. This conclusion uses the full $R_0$ uncertainty. Knowing $R_0$ exactly would lower the limit somewhat, but as Section 2 showed, that value itself varied widely between sources.

So in practice one does not try to recover an arbitrary $c(z)$ freely. Instead a layer model with an assumed number and order of layers is fitted, or regularization is imposed to keep the solution smooth. It is the same idea as the way the Levenberg-Marquardt method of [Optimization 3](/en/posts/optimization-levenberg-marquardt/) adds diagonal terms to $J^T J$ to tame a poor condition number. Fitting a layer model is also prone to converging to different local minima depending on the starting values, as seen in [Optimization 4](/en/posts/optimization-global-heuristics/). When you see a result claiming to have freely recovered a complex depth profile from angle data alone, check first what assumptions and regularization went into it.

There is one more nondestructive way to see depth: the Tougaard background analysis anticipated in Section 7 of [Part 3](/en/posts/xps-spectrum-structure-satellites/) and Section 4 of Part 4. The probability of a photoelectron losing energy depends on the distance it travels in the solid, so the shape of the background under a peak encodes how the element is distributed in depth. An element only at the surface loses little energy and has a low background behind its peak; an element buried deeper has a large loss tail.

Tougaard developed methods that compute the background shapes of different depth distributions from inelastic-scattering cross-sections and compare them with the measured spectrum. Nanoscale depth structure can then be estimated from a single measurement without changing the angle. This method, too, rests on models, the background and the cross-section, and like the angle method it solves an inverse problem for the depth distribution.

The common advantage of ARXPS and background analysis is that they do not remove material. Their limit is depth. ARXPS sees only within the information depth of photoelectrons that lost no energy, about $3\lambda$. For Si 2p that is roughly 10 nm. Background analysis also uses electrons that did lose energy, so it reaches somewhat deeper. According to Tougaard (1998), the main information comes from within about $5\lambda$, and information at the level of structural parameters from up to $5\lambda$–$10\lambda$. Structures deeper than that are out of reach of either.

## 5. Can We See Deeper by Sputtering Our Way Down?

To see deeper, why not just remove material? The most direct approach is to erode the surface step by step with an argon ion beam and repeat the XPS measurement. Converting sputter time to depth gives a composition-versus-depth curve. It can reach hundreds of nanometres beyond the information-depth limit, and it can remove the adventitious carbon layer that Part 2 wished away.

The trouble is that the ion beam changes the composition. When constituent elements are not removed in the same proportion, this is called preferential sputtering. In oxides, oxygen tends to leave first. Counsell et al. (2014) reported that eroding amorphous TiO₂ with 5 kV monatomic Ar⁺ ions preferentially removes oxygen and reduces Ti from the +4 state to +3 and +2. Ti³⁺ and Ti²⁺ that were not in the original sample appear in the spectrum. Reading this as "there is a reduced oxide at the interface" ends up reporting an artefact of the measurement as a property of the sample.

There are other artefacts too. In atomic mixing, incoming ions drive atoms deeper and blend the layers. The surface roughens as erosion proceeds. Sputter rates differ from layer to layer, so the conversion from sputter time to depth also differs between layers. On top of this comes the information depth of XPS itself. Each step measures not just the newly exposed surface but an exponentially weighted average over a few nanometres beneath it.

<img src="/assets/img/posts/xps-thickness-arxps-pitfalls/en/fig4-sputter-artifact.png" alt="True oxygen profile and the observed profile after atomic mixing, information-depth weighting and preferential oxygen removal" width="640">
_Figure 5. How a sputter depth profile smears an interface (schematic). A 5 nm MO₂ oxide over metal M. The atomic mixing width of 1 nm, decay length of 2 nm for the information-depth weighting (an information depth of about 6 nm by the definition of Part 2) and 30 % preferential oxygen removal are arbitrary values chosen for illustration. The red line is the final observed profile after all three effects._

Figure 5 is a schematic that adds these effects one at a time. The true profile ends abruptly at 5 nm. Atomic mixing spreads this interface, and the exponential weighting of the information depth smears it again. Preferential oxygen removal lowers the oxygen fraction of the whole oxide. From the final observed profile (red line) alone, the oxide looks thinner than it is, its interface wider, and its composition oxygen-deficient.

There are mitigations. Lower the ion energy, and rotate the sample during erosion to reduce roughening. For organics and polymers, and when the chemical state of an oxide must be preserved, use gas cluster ions (Ar$_n^+$) of hundreds to thousands of argon atoms. Each atom carries little energy, so the damage does not penetrate deeply. Counsell et al. likewise reported that cluster ions greatly reduce damage to TiO₂ and ion incorporation. Still, the key message stands. A sputter depth profile is useful for composition trends, but chemical states read after sputtering must not be reported as the chemical states of the original sample.

## 6. Do X-rays Really Leave the Sample Untouched?

Aren't X-rays nondestructive? Introductions to XPS often call it a nondestructive technique. Morgan (2023) challenges this belief: the X-ray photons and the electron cascade that follows can change the analysed area significantly. The PVC damage data Morgan shows were recorded on monochromated instruments.

Easily reduced species are especially vulnerable. The Cardiff University XPS reference pages note that Au(III) compounds are photoreduced during photoemission, with both Au(III) and Au(0) present after 10 minutes of irradiation. Biesinger et al. (2010) reported that V₂O₅ slowly turns into V(IV) under X-rays, with more than 15 % converted over 24 hours with a 210 W source. Cu(II), identified in Part 3 by its satellites, is another species for which X-ray reduction must be considered. Bond scission is common in polymers.

The practical procedure is simple. Record sensitive regions twice, at the start and at the end of the measurement. The Cardiff pages recommend the same for the Au 4f region: acquire it first on its own, then again after all other regions, to assess the degree of reduction. If the two spectra differ, do not draw conclusions about chemical state from those data. Shortening the exposure or moving to fresh spots are further options.

Parts 1 through 4 looked at where the models break down. Here, before any model, the object being measured changes during the measurement. It is the most fundamental form of model failure. No model will recover the original sample from one that changed while it was being measured.

## 7. What Do Ellipsometry and XPS Supply Each Other?

The same SiO₂/Si thickness can be measured by ellipsometry or by XPS; what is the difference? Section 7 of [Part 2](/en/posts/xps-surface-sensitivity-imfp/) compared the depth and chemical information each technique sees. Here the question is what each needs in order to give a thickness, and why their values for the same oxide disagree.

| Item | Ellipsometry | XPS |
|---|---|---|
| What is measured | Change in polarization of reflected light ($\Psi, \Delta$) | Kinetic-energy distribution of photoelectrons |
| Measurement environment | Air | Ultra-high vacuum |
| Speed | Seconds, possible in-line during processing | Minutes or more |
| Prior knowledge needed for thickness | Layer structure and optical constants of each layer | Layer structure, attenuation length, $R_0$ |

The last row is the key. Ellipsometry needs optical constants to give a thickness; XPS needs $\lambda$ and the layer structure. Both are model inversions; they differ only in the kind of prior knowledge they require.

This difference has also shown up in measurements. In a pilot study under the Consultative Committee for Amount of Substance (CCQM) of the International Committee for Weights and Measures, Seah et al. (2004) compared 45 results from 10 methods measuring thermal oxides 1.5–8 nm thick. All methods showed excellent linearity against the reference values, but each had an inherent zero-thickness offset between 0 and 1 nm.

The offsets came from what each method counts as oxide on top of the oxide. Ellipsometry saw surface water and carbon contamination as about 1 nm of oxide. Ion-beam methods such as medium-energy ion scattering (MEIS), nuclear reaction analysis (NRA) and Rutherford backscattering spectrometry (RBS) saw adsorbed oxygen as about 0.5 nm. Only XPS using the Si 2p peaks had zero offset, because, as Section 2 showed, the contamination layer attenuates both Si 2p components equally.

XPS, on the other hand, had a large uncertainty in its scaling constant, the attenuation length. The study therefore combined the XPS zero point with the scales of the other methods and recommended multiplying the reference attenuation lengths by 0.986 ± 0.009. The two kinds of metrology filled in each other's weaknesses.

## Summary

This post followed the use of attenuation in reverse to measure thickness. The uniform overlayer model gives thickness from a single intensity ratio. Its statistical precision is good, 0.004–0.05 nm with 10⁵ substrate counts. Its accuracy, however, is set by the model constants $\lambda$ and $R_0$, and using the calculated $R_0$ puts thin-film thicknesses off by more than 50 %. Confusing angle conventions gives entirely different thicknesses from the same data.

ARXPS is an inverse problem with an exponential kernel. The synthetic conditions of this post were an attenuation length of 3 nm, an error-function interface and 10⁵ counts. Under these conditions, for an interface 2 nm deep, structure with a width $\sigma$ of 0.5 nm or less, that is a 10–90 % transition of about 1.3 nm or less, leaves practically no trace in the angle data.

Sputter depth profiles see deeper but create chemical states that were never there through preferential sputtering, and X-rays themselves change easily reduced species.

## Looking Back over the Series

Looking back over the five parts, the same question kept returning in different forms. In [Part 1](/en/posts/xps-photoemission-binding-energy/), converting kinetic energy to binding energy required the energy-conservation equation and the assumption of Fermi-level alignment, and the measured binding energy differed from the orbital energy because of relaxation. In [Part 2](/en/posts/xps-surface-sensitivity-imfp/), "the top 10 nm" was the product of a 95 % convention and a $\lambda$ computed from a predictive formula. In [Part 3](/en/posts/xps-spectrum-structure-satellites/), deciding which structures in a spectrum count as components was already interpretation, and miscounting satellites and multiplets created species that were not there. In [Part 4](/en/posts/xps-quantification-peak-fitting/), a single composition number passed through four models, charge referencing, background, line shape and sensitivity factors, and with the wrong background model the error bars said nothing about the actual error. And in this post, thickness was the most indirect quantity of all, adding the layer structure and $\lambda$ on top of all those models.

From beginning to end, what XPS actually measures is a single distribution of photoelectron kinetic energies. Element, chemical state, composition and thickness are all values computed backward by fitting models to that distribution. This structure is not unique to XPS. [Ellipsometry Foundations 1](/en/posts/ellipsometry-electromagnetic-fresnel/) started from the fact that detectors measure only intensity, so the phase of the electric field is lost; ellipsometry recovered that information by comparing polarization states. The measurement principles differ, but in both a model sits between what is measured and what we want to know, and the assumptions of that model decide the result.

With each model's assumptions written down alongside the result, you can judge how far to trust an XPS number. Forget the gap that the models fill, and only plausible numbers remain.

## References

- M. P. Seah and S. J. Spencer, "Ultrathin SiO₂ on Si II. Issues in quantification of the oxide thickness," *Surf. Interface Anal.* 33, 640–652 (2002). <https://doi.org/10.1002/sia.1433>
- M. P. Seah et al., "Critical review of the current status of thickness measurements for ultrathin SiO₂ on Si Part V: Results of a CCQM pilot study," *Surf. Interface Anal.* 36, 1269–1303 (2004). <https://doi.org/10.1002/sia.1909>
- M. P. Seah, "Ultrathin SiO₂ on Si. VI. Evaluation of uncertainties in thickness measurement using XPS," *Surf. Interface Anal.* 37, 300–309 (2005). <https://doi.org/10.1002/sia.2020>
- B. R. Strohmeier, "An ESCA method for determining the oxide thickness on aluminum alloys," *Surf. Interface Anal.* 15, 51–56 (1990). <https://doi.org/10.1002/sia.740150109>
- HarwellXPS, "Technical Note #1: Oxide Thickness Determination Using the Strohmeier Equation." <https://subsite.harwellxps.uk/wp-content/uploads/2018/02/HarwellXPS_TechNote_01.pdf>
- P. J. Cumpson, "The Thickogram: a method for easy film thickness measurement in XPS," *Surf. Interface Anal.* 29, 403–406 (2000). <https://doi.org/10.1002/1096-9918(200006)29:6%3C403::AID-SIA884%3E3.0.CO;2-8>
- A. G. Shard, "A straightforward method for interpreting XPS data from core–shell nanoparticles," *J. Phys. Chem. C* 116, 16806–16813 (2012). <https://doi.org/10.1021/jp305267d>
- P. J. Cumpson, "Angle-resolved XPS and AES: Depth-resolution limits and a general comparison of properties of depth-profile reconstruction methods," *J. Electron Spectrosc. Relat. Phenom.* 73, 25–52 (1995). <https://doi.org/10.1016/0368-2048(94)02270-4>
- P. J. Cumpson, "Resolution Limits in Constrained Angle-Resolved XPS Depth-Profile Reconstruction," ChemRxiv (2026). <https://doi.org/10.26434/chemrxiv.15007123/v1>
- S. Tougaard, "Accuracy of the non-destructive surface nanostructure quantification technique based on analysis of the XPS or AES peak shape," *Surf. Interface Anal.* 26, 249–269 (1998). <https://doi.org/10.1002/(SICI)1096-9918(199804)26:4%3C249::AID-SIA368%3E3.0.CO;2-A>
- J. D. P. Counsell, A. J. Roberts, W. Boxford, C. Moffitt, and K. Takahashi, "Reduced Preferential Sputtering of TiO₂ using Massive Argon Clusters," *J. Surf. Anal.* 20, 211–215 (2014). <https://www.jstage.jst.go.jp/article/jsa/20/3/20_211/_article>
- D. J. Morgan, "XPS insights: Sample degradation in X-ray photoelectron spectroscopy," *Surf. Interface Anal.* 55, 331–335 (2023). <https://doi.org/10.1002/sia.7205>
- Cardiff University XPS Access, "Gold." <https://sites.cardiff.ac.uk/xpsaccess/reference/gold/>
- M. C. Biesinger, L. W. M. Lau, A. R. Gerson, and R. St. C. Smart, "Resolving surface chemical states in XPS analysis of first row transition metals, oxides and hydroxides: Sc, Ti, V, Cu and Zn," *Appl. Surf. Sci.* 257, 887–898 (2010). <https://doi.org/10.1016/j.apsusc.2010.07.086>
- C. J. Powell, "Practical guide for inelastic mean free paths, effective attenuation lengths, mean escape depths, and information depths in x-ray photoelectron spectroscopy," *J. Vac. Sci. Technol. A* 38, 023209 (2020). <https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=929257>
