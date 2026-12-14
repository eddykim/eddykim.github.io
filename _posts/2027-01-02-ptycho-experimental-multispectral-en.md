---
layout: post
title: "Computational Imaging and Ptychography 14 — Can We Recover an Image for Each Wavelength from Patterns in Which Several Wavelengths Are Mixed?"
date: 2027-01-02 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-experimental-multispectral/
page_id: ptycho-experimental-multispectral
categories: [Computation, Computational Imaging]
tags: [ptychography, experimental-data, multispectral, optical-coherence-tomography, mixed-states]
description: "We unmix measured data in which seven wavelengths add up in each pattern, and follow why a Fourier transform along the wavelength axis turns into depth."
math: true
---

In [post 13](/posts/ptycho-experimental-distance-layers/) we tried to separate a two-layer sample with a two-slice model and did not succeed. The two layers were already superposed in the single-slice reconstruction, and data at one wavelength carried no depth information that could pull them apart. The original experiment separated the two layers by recording at 51 different wavelengths. What changes when there are several wavelengths?

There are two ways to use several wavelengths. The first is to record each wavelength separately, one after another. Ptychographic optical coherence tomography (POCT), the original experiment behind post 13, did this. It recorded 51 wavelengths at each of 201 positions, which is more than ten thousand patterns. The second is to illuminate with all wavelengths at once and record the mixed pattern. One pattern per position is then enough, but each pattern holds the summed intensities of several wavelengths.

The data in this post were recorded the second way. They are brain-tissue data that the authors of POCT released as an example for PtyLab, with seven wavelengths mixed in every pattern. This post asks two questions. Can we recover an image for each wavelength from the mixed patterns? And can we see depth in the seven recovered images? While looking for the answers we ran into a bug in PtyLab's multi-wavelength propagator. We also describe how we found it.

## 1. What are the data, and why is one wavelength not enough?

The data file holds 890 patterns. Each pattern is 182×182 pixels, made by binning 4.54 µm pixels 8×8, so one pixel is 36.32 µm. The distance from the sample to the detector is 26.5 mm. The seven wavelengths are 709.0, 732.0, 755.4, 779.0, 802.8, 827.0 and 851.3 nm, 23–24 nm apart. How much intensity each wavelength contributes is not recorded in the file. At 709 nm the sample-plane pixel is $$\lambda z/(N\Delta_d)$$ = 2.84 µm.

What does mixing do to a pattern? In far-field diffraction, a spatial frequency $f$ of the sample lands at $$x = \lambda z f$$ on the detector. For the same sample, a longer wavelength makes the whole pattern larger in proportion. The pattern at 851 nm is 1.20 times larger than the one at 709 nm. The detector records seven patterns of different sizes on top of each other.

The left panel of Fig 1 is the mean of the 890 patterns. In the original setup, an image of an iris is formed on the sample to make the probe. The probe recovered from these data is also a polygon (Fig 3, bottom). The arms of the star come from the edges of that polygon. The mean intensity exceeds one photon out to a radius of about 40 pixels from the centre. A point at a radius of 35 pixels lands at a different place for each wavelength. It is smeared over 7 pixels between 709 nm and 851 nm, and neighbouring wavelengths are 1.2 pixels apart (the seven coloured dots in Fig 1, left). Towards the edge of the signal, the speckles are drawn out radially.

<img src="/assets/img/posts/ptycho-experimental-multispectral/en/fig1-data.png" alt="The star-shaped mean diffraction pattern with the seven places where a point at radius 35 pixels lands for each wavelength, and the object phase recovered with one and with seven wavelengths under the same settings" width="950">
_Fig 1. The mean of the 890 diffraction patterns and the places where one point lands for each wavelength (left). The object phase recovered with 709 nm alone (middle) and the 709 nm object phase recovered with seven wavelengths (right), under the same settings. Both after 100 iterations._

How much mixing can a single-wavelength treatment tolerate? If the smear at the edge stays below one pixel, one wavelength is good enough. At a radius of 40 pixels, that requires a relative bandwidth $$\Delta\lambda/\lambda$$ below 1/40, that is 2.5 %. The relative bandwidth of these data is 18 %, more than seven times wider.

The same condition can be read in terms of coherence. For light to interfere, the path difference between two routes must be shorter than the coherence length $$\lambda^2/\Delta\lambda$$. For this band the coherence length is 4.3 µm. Two rays leaving opposite ends of the probe, about 0.23 mm across, and arriving at a radius of 40 pixels (an angle of 0.055 rad) differ in path by 13 µm, three times the coherence length. If the whole band is treated as one coherent wave, light from the two ends of the probe cannot form fringes at the edge of the detector. The fringes there can only be explained wavelength by wavelength.

How much worse is a single-wavelength reconstruction in practice? We took PtyLab's official example settings, changed only the number of wavelengths to one, and solved at 709 nm (Fig 1, middle). The data error falls from 106 to 22.7 and stops there. With seven wavelengths it falls from 85 to 8.4 (Fig 1, right). The images differ as well. The single-wavelength reconstruction keeps broad patches of shading and its detail is blurred. The seven-wavelength reconstruction shows sharp boundaries of the lobule-shaped structures and even the granular texture inside them. The seven-wavelength result was obtained with the patched code described in section 3.

## 2. How are mixed patterns separated by wavelength?

What is the model for mixed patterns? The measurement is the sum of the intensities at seven wavelengths. The intensity measured at position $j$ is

$$
I_j = \sum_{k=1}^{7} \left\lvert \mathcal{D}_{k}\!\left[ P_k(\mathbf{r})\, O_k(\mathbf{r}-\mathbf{r}_j) \right] \right\rvert^2
$$

Here $$P_k$$ and $$O_k$$ are the probe and the object at wavelength $$\lambda_k$$, and $$\mathcal{D}_k$$ is the propagation to the detector at that wavelength. It is a sum of the intensities of mutually incoherent components, the same form as the mixed-state model of [post 7](/posts/ptycho-position-correction-mixed-states/). In the mixed-state model the modes share one object and one propagation. Here each wavelength has its own object and its own propagation. We do not need to know how much intensity each wavelength contributes. That share is absorbed into the probe intensity.

### A different propagation for each wavelength

Why must the propagation differ by wavelength? As we saw, the size of the pattern scales with the wavelength. If the far-field propagation is computed with a single FFT, the sample-plane pixel $$\lambda z/(N\Delta_d)$$ differs by wavelength. The seven objects then sit on seven different grids.

PtyLab's twoStepPolychrome propagator solves this by splitting the distance in two. A short distance $$z_1$$ is propagated exactly with the angular spectrum method. The remaining distance $$z_2 = z - z_1$$ is covered by multiplying with the quadratic phase of Fresnel diffraction and taking one FFT.

$$
\mathcal{D}_k[\psi] = \mathcal{F}\left\{ e^{i\pi r^2/(\lambda_0 z)}\; \mathcal{A}_{\lambda_k, z_1}[\psi] \right\}, \qquad z_1 = z\left(1 - \frac{\lambda_0}{\lambda_k}\right)
$$

Here $$\mathcal{A}_{\lambda, z}$$ is angular spectrum propagation and $$\lambda_0$$ is 709 nm. What does the split buy? The scale of the last step, done with one FFT, is set by the product of wavelength and distance $$\lambda_k z_2$$. With the split above, $$\lambda_k z_2 = \lambda_0 z$$ for every wavelength. So all seven wavelengths share one object grid. The part that differs by wavelength is carried by the short first step. At 851 nm that distance is 4.4 mm.

### Coupling that keeps neighbouring wavelengths alike

With seven times as many unknowns, can the data still determine them? Coupling between neighbouring wavelengths reduces that burden. The probes at 732 nm and 755 nm come from the same iris, so they should be nearly identical. At every iteration PtyLab mixes each wavelength's probe with those of its neighbours (a ratio of 0.5 in the official example), pulling them towards each other. Loetgering et al. used this method in extreme ultraviolet multispectral ptychography. The coupling acts only on the probes; the objects are free at each wavelength.

### Separation measured on synthetic data

Does each wavelength then recover its own object? We checked with synthetic data whose answer we know. The geometry and scan positions are the same as in the measurement. The true probes are the seven probes recovered from the measured data. The object carries a phase texture shared by all seven wavelengths. Its standard deviation is 0.5 rad at 709 nm, and it shrinks in inverse proportion to the wavelength, as for a thin sample without dispersion. On top of it we placed one disc marker per wavelength, with a radius of 15 pixels (43 µm) and a height of 0.6 rad. The 709 nm object has only the 709 nm marker, the 851 nm object only the 851 nm marker (Fig 2, top left). The noise is Poisson noise matched to the photon count of the measured patterns (1.7×10⁶ per pattern).

How is separation measured? For each recovered wavelength we regressed the phase on the seven markers, the shared texture, a constant and a tilt. Dividing the marker coefficients by 0.6 rad gives a leakage matrix. Perfect separation would give 1 on the diagonal and 0 elsewhere.

| Condition | Data error | Correlation with true object | Own marker | Neighbouring markers | Error of 851–709 nm phase difference |
|---|---|---|---|---|---|
| Default (100 iterations) | 244 → 18.0 | 0.97–0.99 | 0.26 | 0.19 | 0.36 rad |
| 300 iterations | 244 → 15.4 | 0.99 | 0.36 | 0.21 | 0.15 rad |
| Coupling off | 244 → 23.2 | 0.89–0.99 | 0.08 | 0.09 | 0.55 rad |
| True probe fixed | 194 → 14.9 | 1.00 | 0.34 | 0.23 | 0.08 rad |

<img src="/assets/img/posts/ptycho-experimental-multispectral/en/fig2-synthetic.png" alt="The synthetic object with one disc marker per wavelength, the 709 nm and 851 nm phases recovered with the true probe after removing the shared texture, and the leakage matrices for three conditions" width="950">
_Fig 2. The synthetic test. Top: the true object phase with the seven marker positions, and the 709 nm and 851 nm phases recovered with the true probe after removing the shared texture. Bottom: the leakage matrices for three conditions; rows are recovered wavelengths and columns are markers._

The shared texture is recovered almost perfectly, with correlations of 0.97 or more. The markers are another matter. With the default settings only a quarter stays at its own wavelength, and the rest spreads to neighbouring wavelengths. Even with the true probe given, a third stays. In the top middle of Fig 2, the 732 nm marker appears as strongly as the 709 nm marker in the phase recovered at 709 nm. The matrix becomes a band along the diagonal. Each marker is shared among several neighbouring wavelengths instead of staying at its own.

Why does knowing the true probe not separate them? The only clue that tells wavelengths apart is the difference in pattern size. The diffraction from a disc of radius 15 pixels is concentrated within about 7 pixels of the detector centre. There, the 3 % size difference between neighbouring wavelengths is 0.24 pixels, and across all seven wavelengths only 1.5 pixels. The measurement can hardly tell which wavelength the disc belongs to. Structure that differs by wavelength at low spatial frequencies is hard to separate from mixed patterns. This is a limit of the measurement, not of the algorithm.

Turning the coupling off makes things worse. The objects at the four shortest wavelengths collapse, the correlation drops to 0.89, and the own-marker share is 0.08. Without the constraint that neighbours stay alike, probes and objects drift freely between wavelengths. The coupling is necessary.

We will use the last column of the table again in section 5. The phase difference between 851 nm and 709 nm is the raw material for reading depth, and recovering it carries an error of 0.08–0.55 rad. It only gets down to 0.08 rad when the true probe is known.

## 3. Why did the official settings diverge?

Did the measured data reconstruct from the start? They did not. We first started as in [post 12](/posts/ptycho-experimental-cpm/) with a quadratic phase of curvature radius $2z$, and, following PtyLab's defaults, an initial probe diameter of 1 mm, intensity normalisation on and a coupling ratio of 1. Within 30 iterations the data error rose from 577 to 608 and the reconstruction diverged, leaving only noise in the probe and the object. Assuming the settings were at fault, we switched to PtyLab's official example settings: subtract a background of 10, an initial probe diameter of 0.2 mm, intensity normalisation off, a coupling ratio of 0.5. The output shown in the example has the error falling from 85 to 8.2. Yet the same settings sent the error from 788 up to 2.0×10⁶ (red line in Fig 3, left). CPU and GPU gave the same values.

Same data, same settings, different result: what differs is the code. The installed PtyLab was 0.3.7. The upstream repository showed a fix to the twoStepPolychrome propagator merged on 11 December 2026 (pull request #172). The example output was regenerated the same day. Among the releases on PyPI, versions up to 0.4.5 lack the fix, and 0.5.0, released on 14 December, contains it.

### The adjoint test

What was wrong? The reconstruction builds its update by sending the corrected field at the detector back to the sample plane. This backward operation must be the adjoint of the forward propagation. Write the forward propagation as $A$ and the backward one as $B$. For any $u$ and $v$ the following must hold.

$$
\langle A u,\, v \rangle = \langle u,\, B v \rangle
$$

Why does it matter? $$B = A^\dagger$$ is what tells us in which direction a small change of the object reduces the data error. If $B$ is not the adjoint, the update points in the wrong direction. Here $A$ consists only of FFTs and phase multiplications, so it conserves energy. $B$ must therefore also be the inverse that undoes $A$: sending a field forward and back must return it to where it started.

This identity is easy to test. Make random complex arrays $u$ and $v$, compute both sides and compare. This is known as the dot-product test.

$$
\epsilon = \frac{\lvert \langle A u, v\rangle - \langle u, B v\rangle \rvert}{\lvert \langle A u, v\rangle \rvert}
$$

We measured it on the grid of the Brain data (182², seven wavelengths) with five random pairs. For the installed version $\epsilon$ was 0.7–2.3. Far from being equal, the two sides do not even have the same magnitude. The cause was in the first step of the backward operation. The forward operation is angular spectrum propagation, then the quadratic phase, then an FFT. The backward operation must apply these in reverse, starting with an inverse FFT, and that inverse FFT was missing.

```python
# forward: ASP(z1) -> quadratic phase Q -> FFT
out = fft2c(ifft2c(fft2c(esw) * H) * Q)
# backward in the installed version (0.4.5 and earlier): no inverse FFT on the detector field first
back = ifft2c(fft2c(fields * Q.conj()) * H.conj())
# adjoint of the forward operation
back = ifft2c(fft2c(ifft2c(fields) * Q.conj()) * H.conj())
```

There was one more error. The update is computed as "corrected exit wave minus current exit wave". The backward function, however, returned a different value (the back-propagated detector field) in place of the current exit wave. After swapping in a function that fixes both, $\epsilon$ dropped to the order of 10⁻¹⁵, that is, to round-off.

<img src="/assets/img/posts/ptycho-experimental-multispectral/en/fig3-bug.png" alt="Data error curves for the official and the first settings with the installed and the patched code, the collapsed probe from the installed code and the object phase from the patched code, and the probe amplitudes at seven wavelengths recovered with the patched code" width="950">
_Fig 3. Data error in five cases (top left), the 709 nm probe after 100 iterations with the installed code (top middle), and the 709 nm object phase after 100 iterations with the patched code (top right). Bottom: the probe amplitudes at seven wavelengths recovered with the patched code._

With the patched code the same settings brought the error from 85 to 8.4 (blue line in Fig 3, left), matching the example's 85 → 8.2. What happened with the installed code? Even after 100 iterations the object had barely moved from its initial value: amplitude 1.000–1.001 and phase 0. Only the probe changed. It shrank into a small spot with fringes (Fig 3, top middle), and its peak amplitude was six times that of the patched result. With the first settings, too, the object stayed where it started.

So was the first divergence not caused by the settings? We ran the first settings for 100 iterations with only the bug fixed. The error fell from 66 to 31 and the structure of the object appeared (green dashed line in Fig 3, left). There is no divergence. Vertical stripes remain in the probes at short wavelengths, though, and the object is blurred. Since the background was not subtracted, these error values cannot be compared directly with those of the official settings. In short, the divergence came from the bug, and the difference in quality comes from the settings.

The seven probes recovered with the patched code have nearly the same shape (Fig 3, bottom), as they should for images of an iris. Their intensity grows by almost 4 % from 709 nm to 851 nm. That difference includes both the spectrum of the source and the sensitivity of the detector.

Before using a new propagator, run the adjoint test first. Two random arrays and two dot products are all it takes. When a reconstruction diverges as it did here, it is tempting to change settings one at a time, but the operator is the thing to check first.

## 4. Why does a Fourier transform along the wavelength axis give depth?

Now the second question: with an image for each wavelength, how do we read depth? We start from the principle of POCT. In reflection, light returning from a surface at depth $z$ below the top travels down and back through a medium of refractive index $n$. Its path is $2nz$ longer than that of light reflected at the top. Writing the wavenumber as $$k = 1/\lambda$$, its phase is $$2\pi k \cdot 2nz$$. With several surfaces, the field recovered at one pixel is

$$
s(k) = \sum_m a_m \exp\left( i 2\pi k \cdot 2 n z_m \right)
$$

where $$a_m$$ is the reflection amplitude of the surface at depth $$z_m$$. As a function of $k$, each surface is one sinusoid whose frequency is the optical path $$2nz_m$$. A Fourier transform along $k$ therefore puts a peak at each optical path. Two surfaces produce a beat in the signal along the wavenumber (Fig 4, left), and the Fourier transform separates them into two peaks (Fig 4, middle).

### Resolution and unambiguous depth

What sets the closest separation at which two peaks can be told apart? The width of the Fourier transform is the inverse of the scanned wavenumber range $$K = 1/\lambda_1 - 1/\lambda_N$$. In optical path that is $1/K$; dividing by the round trip and the refractive index gives the depth resolution.

$$
\Delta z = \frac{\lambda_1 \lambda_N}{\lvert \lambda_N - \lambda_1 \rvert} \cdot \frac{1}{2n}
$$

For the 51 wavelengths of the two-layer sample (708.8–802.8 nm, $n$ = 1.5) this gives 2.02 µm. For the 49 wavelengths of the brain sample (708.8–851.3 nm, $n$ = 1.38) it gives 1.53 µm. These agree with the 2 µm and 1.6 µm of the original paper. The computed peaks have a full width at half maximum of 2.39 µm and 1.81 µm, about 1.2 times the formula (Fig 4, right). With equal weight at every wavelength the peak takes the shape of a sinc function.

What does the wavenumber step $$\delta k$$ set? Sampling $k$ at intervals makes the depth profile repeat every $$1/\delta k$$ in optical path. The depth that can be read without ambiguity is therefore $$1/(2n\,\delta k)$$: 101 µm for 51 wavelengths and 74 µm for 49. That is ample for the 20 µm thickness of the brain sample.

<img src="/assets/img/posts/ptycho-experimental-multispectral/en/fig4-poct.png" alt="The beat in the signal along the wavenumber from two surfaces, the two peaks separated by the Fourier transform, and the depth profile of a single surface with 51, 49 and 7 wavelengths" width="950">
_Fig 4. The signal along the wavenumber that two surfaces at depths 0 µm and 10 µm produce at 51 wavelengths (left), its depth profile (middle), and the depth profile of a single surface for three sets of wavelengths (right)._

### Three steps to align the images at each wavelength

Can we simply stack the images recovered separately at each wavelength and Fourier transform them? We cannot. The original paper first aligns three things. First, separate Fraunhofer reconstructions have a sample-plane pixel proportional to the wavelength, so they are resampled onto a common grid. Second, ptychography does not fix the absolute position of the object, so the images at each wavelength are registered to sub-pixel precision. Third, the arbitrary constant phase attached to each reconstruction is aligned. A reference pixel whose reflection comes from a single depth is chosen, and the phase at that pixel is made the same at every wavelength.

Why is the third step needed? If the constant phase is arbitrary at each wavelength, the sinusoids in $s(k)$ are scrambled and no peak forms. The reference pixel plays the role of the reference arm in optical coherence tomography. The original paper stresses that this removes the need for a separate reference beam.

## 5. Can seven wavelengths show depth?

How much depth can the seven wavelengths of these data show? The wavelength range, 709–851 nm, is the same as that of the 49 wavelengths in the brain experiment. The resolution is therefore the same: 1.54 µm from the formula and 1.60 µm in full width at half maximum. What changes is the wavenumber step. With neighbouring wavelengths 23 nm apart, the unambiguous depth shrinks to 9.2 µm, that is, ±4.6 µm. That is one eighth of what 49 wavelengths give.

We checked this with synthetic signals (Fig 5, top). With surfaces at depths 0 µm and 5 µm, 49 wavelengths put peaks at both places. In the seven-wavelength profile, the 5 µm surface appears at −4.3 µm, inside the ±4.6 µm range: it has folded by 9.2 µm. A side lobe of height 0.35 also appears at −2.2 µm, comparable to the peak of a real surface (0.69). With only seven points the side lobes do not get smaller. With surfaces at 0 µm and 20 µm, the 20 µm surface folds twice and arrives at 1.6 µm. That is within the resolution, so it merges with the first surface into one peak. The thickness of the brain sample measured in the original paper was 20 µm. Seven wavelengths cannot read that thickness.

<img src="/assets/img/posts/ptycho-experimental-multispectral/en/fig5-seven.png" alt="Depth profiles of two surfaces with 49 and 7 wavelengths showing folding with 7 wavelengths, the lateral shift of the measured objects at each wavelength, and the map of the phase difference between 851 nm and 709 nm after registration" width="950">
_Fig 5. Top: depth profiles of two surfaces at 0 µm and 5 µm (left) and at 0 µm and 20 µm (right), seen with 49 and with 7 wavelengths. Red dotted lines mark the true depths; the pale band is the unambiguous range of 7 wavelengths. Bottom left: the shift of the objects recovered from measured and synthetic data relative to 709 nm. Bottom right: the phase difference between 851 nm and 709 nm in the measured data after registration._

### Registration is needed even for mixed recording

What can we see in the seven measured images? First we checked whether the second step of section 4 is needed for mixed data too. The seven objects were solved together in one model and share one grid, so we expected them to sit in the same place. Measured by cross-correlating edge images, however, they were shifted relative to the 709 nm object by −1.0, −2.1, −3.6, −4.6, −3.4 and −4.1 pixels along the columns (Fig 5, bottom left). The largest is 4.6 pixels, or 13 µm. The same measurement on the synthetic reconstruction gives 0.4 pixels or less.

How can such shifts arise? Through the ambiguity seen in [post 4](/posts/ptycho-probe-ambiguity-raster-rpie/). Moving the probe and the object together in the same direction leaves the measurement unchanged. In mixed patterns this ambiguity exists separately at each wavelength. Shifting the probe and the object at wavelength $k$ together leaves that wavelength's intensity unchanged, and so the sum as well. Coupling the probes of neighbouring wavelengths ties this down to some extent, but not completely.

What is the cause? We tested four explanations, and none held. With centring by the centre of mass turned off, the shifts stayed (purple in Fig 5). The centre of the diffraction pattern is at column 89.8, slightly off the array centre (91). Yet shifting the patterns by 1–2 pixels to centre them left shifts of −4.4 and −4.8 pixels at 851 nm. Measuring the object in four separate quadrants gave −3.7 to −4.3 pixels in all of them, so this is a translation rather than a difference in magnification. Putting probes offset by 0–6 pixels per wavelength into synthetic data, most of the offset stayed in the probes (1.8 pixels or less in the objects). These data alone do not reveal the cause. What is clear is that registration by wavelength cannot be skipped even for mixed recording.

### The phase difference after registration

Does the phase difference between wavelengths carry depth information after registration? We mapped the phase difference between 851 nm and 709 nm (Fig 5, bottom right). With the constant and the tilt removed, its rms is 0.068 rad. If the sample were thin and free of dispersion, its phase would be inversely proportional to the wavelength, and the phase difference predicted from the 709 nm phase is 0.016 rad. The measured difference is four times larger. But its correlation with the prediction is only 0.20. Pairs of red and blue lines also run along the edges, the pattern that a sub-pixel misregistration left over from registration produces.

Can these 0.068 rad be read as depth or dispersion? In the synthetic test of section 2, recovering the same phase difference carried an error of 0.08–0.55 rad. The measured value is smaller than the reconstruction error, so reading structure in this map would be a stretch. Moreover, the file does not record the measurement geometry (reflection or transmission). The setup in the original paper is in reflection, but a different geometry would change what the phase means. We make no claim about depth from the seven measured images.

What do mixed and separate recording trade off? Mixed recording needs one pattern per position. These data have 890 patterns; the brain experiment of the original paper had 49 wavelengths × 201 positions, or 9,849. In exchange, the number of wavelengths is fixed at seven, the unambiguous depth shrinks to 9.2 µm, and the measurement cannot separate low-spatial-frequency structure that differs by wavelength. Mixed recording gives images by wavelength quickly, but seeing depth requires recording the wavelengths separately.

## Summary

The patterns with seven mixed wavelengths could not be solved with one wavelength. At a radius of 35 pixels a point is smeared over 7 pixels, and the relative bandwidth of 18 % far exceeds the 2.5 % limit for a single-wavelength treatment. Solving with a seven-wavelength model brought the data error down from 22.7 to 8.4.

The model that separates mixed patterns is the same sum of intensities as the mixed-state model. What differs is a propagation that depends on the wavelength and coupling between neighbouring wavelengths. In the synthetic test the shared texture was recovered with correlations of 0.97 or more. Low-spatial-frequency structure that differs by wavelength, however, stayed at its own wavelength only by a third, even with the true probe, because the difference in pattern size at those frequencies is less than a pixel. Turning the coupling off made the short wavelengths collapse.

The official example settings diverged not because of the settings but because of the twoStepPolychrome backward operation in PtyLab 0.4.5 and earlier. In the dot-product test the installed version gave errors of 0.7–2.3 and the patched version about 10⁻¹⁵. The patched version reproduced the example's result.

A Fourier transform along the wavelength axis gives depth because of the round-trip phase in reflection. The wavelength range sets the resolution, and the wavelength step sets the unambiguous depth. Seven wavelengths give a resolution of 1.5 µm but an unambiguous depth of only 9.2 µm, so 20 µm of tissue folds over. In the measurement, the objects at different wavelengths were shifted by up to 13 µm and needed registration, and after registration the phase difference was smaller than the reconstruction error.

Post 15 turns to electron ptychography. With 4D-STEM data, which use electrons instead of light, we look at what the algorithms of this series can keep and what they must change.

## References

- M. Du, L. Loetgering, K. S. E. Eikema, S. Witte, "[Ptychographic optical coherence tomography](https://doi.org/10.1364/OL.416144)," *Optics Letters* 46(6), 1337–1340 (2021). The POCT setup and the three processing steps, the depth resolution formula, and the results for the two-layer and brain samples.
- L. Loetgering et al., "[PtyLab.m/py/jl: a cross-platform, open-source inverse modeling toolbox for conventional and Fourier ptychography](https://doi.org/10.1364/OE.485370)," *Optics Express* 31(9), 13763 (2023). The multi-wavelength model and the twoStepPolychrome propagator.
- L. Loetgering et al., "[Tailoring spatial entropy in extreme ultraviolet focused beams for multispectral ptychography](https://doi.org/10.1364/OPTICA.410007)," *Optica* 8(2), 130 (2021). Coupling the probes of neighbouring wavelengths.
- R. Batey, D. Claus, J. M. Rodenburg, "[Information multiplexing in ptychography](https://doi.org/10.1016/j.ultramic.2013.12.003)," *Ultramicroscopy* 138, 13–21 (2014). Solving patterns that mix several wavelengths for each wavelength.
- P. Thibault, A. Menzel, "[Reconstructing state mixtures from diffraction measurements](https://doi.org/10.1038/nature11806)," *Nature* 494, 68–71 (2013). The mixed-state model.
- PtyLab pull request #172, "[Fixing twostep polychrome propagator](https://github.com/PtyLab/PtyLab.py/pull/172)" (merged 11 December 2026). The upstream fix of the backward-propagation bug.
- Data: M. Du, L. Loetgering, [Brain_smoothBeam_poly_bin8.hdf5](https://doi.org/10.6084/m9.figshare.19107068.v1) (figshare). The record states no licence, so the data are not redistributed here; get_data.py in the code downloads and checks them.
- Code: `_code/ptycho-experimental-multispectral/` in the repository (get_data.py, common14.py, run_ptylab14.py, twostep_fix.py, synth_poly.py, eval_synth.py, poct.py, verify_post14.py, generate_figures.py).
