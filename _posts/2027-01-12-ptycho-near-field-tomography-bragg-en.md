---
layout: post
title: "Computational Imaging and Ptychography 17 — What More Can We See by Moving the Detector and Rotating the Specimen?"
date: 2027-01-12 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-near-field-tomography-bragg/
page_id: ptycho-near-field-tomography-bragg
categories: [Computation, Computational Imaging]
tags: [ptychography, near-field, tomography, bragg-ptychography, phase-retrieval]
description: "Synthetic experiments in near-field, tomographic and Bragg ptychography measure which part of the forward model changes and what must newly be fixed."
math: true
---

Most experiments in posts 1 to 16 lived inside one frame. The detector was far from the specimen, the specimen was illuminated from one direction, and the recovered phase was the optical path the light had gathered on its way through. The posts on thick specimens ([post 9](/posts/ptycho-autodiff-multislice/)) and on reflection ([post 10](/posts/ptycho-euv-imaging-reflectometry/)) kept these three conditions as well. They are not limits of ptychography. They are a starting point, and changing one of them at a time shows something new. Pull the detector close to the specimen and you have near-field ptychography. Rotate the specimen between scans and you get a three-dimensional image. Collect the light a crystal diffracts instead of the light it transmits, and you see how far the crystal lattice has been displaced.

The engine is the same in all three. Illuminate with overlap, project onto the measured intensities, and update the specimen and the probe in turn. Only one place in the forward model changes. This post measures what that one place newly demands, with three synthetic experiments. We found no usable public raw data. For tomography only reconstructed projections had been released, near-field data only under non-commercial terms, and for Bragg we found none. All three experiments therefore use synthetic data with a known truth.

## 1. Which part of the forward model does each method change?

What did the forward model look like so far? A probe $P$ illuminates the specimen $O$ at a position $\mathbf{R}$, and the exit wave reaches a distant detector. Propagation over a long distance is a Fourier transform.

$$
I_{\mathbf{R}}(\mathbf{k}) = \left\lvert \mathcal{F}\!\left[ P(\mathbf{r})\, O(\mathbf{r} - \mathbf{R}) \right] \right\rvert^2
$$

Three places in this equation can change: the propagation $\mathcal{F}$, the specimen $O$, and what the phase of $O$ means. Each of the three methods changes one of them (Fig 1).

| Method | What changes | What is different in the forward model | What must newly be fixed |
|---|---|---|---|
| Far field (earlier posts) | Nothing | Fourier transform, transmission in one direction | Nothing |
| Near field | Propagation | Free-space propagation over a distance $z$ instead of a Fourier transform | Structure of the illumination, distance |
| Ptycho-tomography | Specimen | Projection of a 3D specimen at each angle $\theta$ | Phase offset and ramp at each angle, alignment between angles |
| Bragg | Meaning of the phase | Phase = reflection vector dotted with the lattice displacement | Two or more reflections, a reference for uniform strain |

<img src="/assets/img/posts/ptycho-near-field-tomography-bragg/en/fig1-setups.png" alt="Side-by-side sketches of the far-field, near-field, ptycho-tomography and Bragg ptychography geometries" width="950">
_Fig 1. The far-field geometry of the earlier posts (a) and the three methods of this post (b–d). Red text marks the place where the forward model changes._

In the engine, what changes is one propagation operator or one processing step after the reconstruction. In the near field, $\mathcal{F}$ and its inverse are swapped for propagation over the distance $z$, $$\mathcal{P}_z$$, and its inverse $$\mathcal{P}_{-z}$$. Ptycho-tomography runs the same 2D ptychography as before at every angle and combines the results by tomography. Bragg ptychography reconstructs exactly as in the far field; what differs is how the recovered phase is read. The question in each section is therefore not about the engine but about the one place that changed.

## 2. What changes when the detector is close to the specimen?

Pulling the detector close changes the character of the pattern. A far-field pattern is the Fourier transform of the small patch the probe lights. It tells you what repeats and at what spacing, but not where it is. A pattern on a nearby detector is the shadow just behind the specimen. It shows what is where, blurred and overlaid with fringes. The quantity that separates the two regimes is the Fresnel number $$N_F = a^2 / (\lambda z)$$ ([wave optics, post 3](/posts/wave-optics-diffraction/)). Here $a$ is the half-width of the region of interest, $\lambda$ the wavelength and $z$ the distance from specimen to detector. When $N_F$ is much larger than 1, we are in the near field.

The setup uses a wavelength of 0.5 µm, 1 µm pixels and a distance of 0.1 mm. Taken over the half-width of the 256×256-pixel detector, the Fresnel number is 328. A structure the size of one pixel leaves a trace on the detector that spreads over $$\lambda z / \Delta x$$, about 50 pixels. The pattern is therefore not an image of the specimen but a hologram (Fig 2, top left).

<img src="/assets/img/posts/ptycho-near-field-tomography-bragg/en/fig2-nearfield.png" alt="Near-field patterns under plane-wave and diffuser illumination, amplitude of the diffuser illumination, specimen error versus number of scan positions, and error per spatial-frequency band" width="950">
_Fig 2. One near-field pattern each under plane-wave and diffuser illumination, and the amplitude of the diffuser illumination (top). The specimen error versus the number of scan positions, and the error per spatial-frequency band at 16 positions (bottom)._

How many patterns does one need? A single near-field pattern covers the whole field of view. In the far field one pattern reports only a probe-sized patch, so covering the field took hundreds of positions. In the near field every pixel of the specimen enters every pattern. Each pixel has two unknowns, amplitude and phase, so in principle a few patterns should be enough.

With uniform illumination this fails. Under a plane wave, moving the specimen simply moves the hologram along with it. The pattern becomes $$I_{\mathbf{R}}(\mathbf{r}) = I_0(\mathbf{r} - \mathbf{R})$$, and each new pattern repeats the same equation at a shifted position. Each pixel is still left with two unknowns and one equation. It is like photographing the same scene again after stepping sideways. Structured illumination is different. Each time the specimen moves, each pixel receives a different pattern of light, so each new pattern is a new equation. Stockmar and co-workers produced this structure by putting a **diffuser** in the illumination ahead of the specimen, and demonstrated near-field ptychography for the first time (2013).

### More positions do not rescue the plane wave; a diffuser needs 16

The specimen is a 256×256-pixel test image. Its amplitude spans 0.6–1.0 and its phase 0–1.5 rad, with different pictures in the amplitude and the phase. The diffuser is a random phase plate with a correlation length of 2 pixels and a phase amplitude of π rad, placed 30 µm ahead of the specimen. The scan positions lie on a square grid with 48-pixel spacing, each jittered by up to ±4 pixels. The patterns carry Poisson noise at 10,000 photons per pixel without the specimen, and rPIE ran for 400 iterations. We used three seeds. The error compares the reconstruction with the truth after fitting a complex constant and a linear phase ramp. The residual is the sum of squared differences between measured and computed amplitudes, divided by the sum of measured intensities, under a square root. The results below are with the probe known.

| Scan positions | Plane-wave error | Plane-wave residual | Diffuser error | Diffuser residual |
|---|---|---|---|---|
| 1 | 0.3570 | 0.0000 | 0.3694 | 0.0000 |
| 4 | 0.3535 | 0.0075 | 0.0998 | 0.0075 |
| 9 | 0.3536 | 0.0083 | 0.0246 | 0.0070 |
| 16 | 0.3538 | 0.0085 | 0.0098 | 0.0067 |
| 25 | 0.3540 | 0.0086 | 0.0058 | 0.0066 |

With the plane wave the error does not move from 0.35, even at 25 positions. Its residual sits at the same noise level as the diffuser's. The data are fitted, yet the answer is wrong. With the diffuser the error falls to 0.10 at 4 positions, 0.025 at 9 and 0.0098 at 16. From a single pattern both illuminations give zero residual and an error of 0.36–0.37. When the unknowns outnumber the equations, many answers fit the data perfectly.

What does the plane wave lose? Near-field holography is often said to transfer low-frequency phase only weakly. Yet when the error is split into spatial-frequency bands, the plane wave scores 0.69–0.99 in every band (Fig 2, bottom right). It does not lose only the low frequencies. As shown above, the same equation repeats, and every pixel is short of information. The diffuser rises from 0.018 in the lowest band to 0.22 near Nyquist.

How should the propagation be computed? We compared the angular spectrum method with the Fresnel (paraxial) approximation. For a smooth field the two agreed to within 8.6×10⁻⁶. For the field behind the diffuser they differed by 17 %. The diffuser scatters light to large angles, and there the paraxial approximation breaks down. This setup needs the angular spectrum method.

Why fit the ramp even when the probe is known? Without the fit, the error at 16 diffuser positions is 0.034. In the near field, a gentle phase ramp across the whole specimen only shifts the entire pattern by a tiny amount proportional to $$\lambda z$$. The data therefore pin it down only weakly.

### With an unknown probe the start must lie within 1 rad

In practice the illumination behind a diffuser is not known exactly. At 16 positions we solved for the probe as well. We tried three kinds of starting probe: the true probe mixed with a smooth random phase; the square root of the intensity measured without the specimen, propagated backwards (the empty beam); and a flat disc at the mean measured intensity.

| Starting probe | Specimen error | Data residual |
|---|---|---|
| Truth + 0.25 rad mixed in | 0.0263 | 0.0092 |
| Truth + 0.5 rad mixed in | 0.0264 | 0.0101 |
| Truth + 1.0 rad mixed in | 0.0300 | 0.0155 |
| Truth + 1.5 rad mixed in | 0.0523–0.0828 | 0.0324–0.0454 |
| Truth + 2.0 rad mixed in | 0.2815 | 0.0909 |
| Empty beam | 0.2701 | 0.0981 |
| Flat disc | 0.3069 | 0.1052 |

<img src="/assets/img/posts/ptycho-near-field-tomography-bragg/en/fig3-nearfield-recon.png" alt="True phase of the near-field specimen, phases reconstructed under different illuminations and starting probes, and specimen error and data residual for each starting probe" width="950">
_Fig 3. The true phase of the near-field specimen and the phases reconstructed from 16 positions (left and centre). Bottom right: the specimen error and data residual for each starting probe; the dotted line is the specimen error with the probe known._

Starting within 1 rad of the true probe gives about 0.03, close to the known-probe result. Starting beyond 2 rad, or with no information at all, leaves the error at 0.27–0.31. From the flat disc the residual hardly falls: 0.125 after 50 iterations and 0.102 after 400. We also tried running longer and solving for the probe alone first, but neither escaped from this start. The good news is that the failure does not hide. Successful reconstructions have residuals below 0.017, and failed ones 0.089 or more. The 1.5 rad start falls in between, in residual as well as in error. Even in a measurement with no truth to compare against, the residual flags a failure.

If the diffuser is weaker, can the probe be found from scratch? We varied the phase amplitude of the diffuser and started from the flat disc.

| Diffuser phase amplitude | Probe known | Probe unknown | Residual (probe unknown) |
|---|---|---|---|
| 0.5 rad | 0.0946 | 0.1210 | 0.0146 |
| 1 rad | 0.0517 | 0.0789 | 0.0205 |
| π rad | 0.0098 | 0.3069 | 0.1052 |

The stronger the structure of the illumination, the better the reconstruction with a known probe. But finding that illumination from nothing becomes harder. A weak diffuser is solved from scratch, but its error stays at 0.08–0.12. The route these results point to is to characterize a strong diffuser once, on its own, and then for each specimen to start from that measurement and refine both together.

## 3. How is the third dimension recovered by rotating the specimen?

The phase from 2D ptychography is a sum along the light path, in other words a projection. Collect projections at many angles while rotating the specimen, and the 3D object can be recovered the same way a hospital CT scanner does it. Dierolf and co-workers first demonstrated this with X-rays (2010). Holler and co-workers used it to map the wiring of a piece of an integrated circuit in 3D (2017).

The premise is the projection approximation: light must not spread sideways inside the specimen. For a resolution $\delta$, the specimen should be no thicker than roughly the order of $$\delta^2 / \lambda$$. A thicker specimen needs the propagation inside it computed, as in the multislice model of [post 9](/posts/ptycho-autodiff-multislice/).

The common two-step approach goes as follows. Reconstruct a complex projection at each angle by ptychography. Remove the ambiguities that remain differently at each angle. Align the angles with each other. Then build slices by filtered back-projection. The second step is the work this method adds. As shown in [post 4](/posts/ptycho-probe-ambiguity-raster-rpie/), ptychography cannot fix a constant phase or a linear phase ramp, because the ramp can be traded for a ramp in the probe. If each angle is reconstructed on its own, these constants and ramps are left arbitrary at each angle, and the projections disagree with one another. Guizar-Sicairos and co-workers removed them using the condition that the phase in the air around the specimen must be zero, and set out a procedure for aligning the angles (2011).

The phantom imitates an integrated-circuit pillar. A cylinder 112 pixels in diameter holds three wiring layers: lines in one direction, lines at right angles to them, and a grid of pads, with vias between the layers (Fig 4, top left). Passing one voxel delays the phase by 0.004 rad in the background and by 0.02 rad in metal. The maximum projected phase is 2.24 rad, below π.

### The number of angles must meet the Crowther criterion

How many angles are needed? To recover a specimen of diameter $D$ at resolution $d$, roughly $$\pi D / d$$ angles are needed between 0 and 180° (Crowther and co-workers, 1970). The finest resolution a pixel grid can hold is two pixels, so for this phantom, 112 pixels across, the number is 176. Using the true projections, we varied only the number of angles and measured the volume error of filtered back-projection.

| Number of angles | 23 | 45 | 90 | 180 | 360 |
|---|---|---|---|---|---|
| Volume error | 0.569 | 0.256 | 0.100 | 0.082 | 0.092 |

The error reaches its floor at 180 and does not fall with more angles. For this phantom, 0.082 is the best filtered back-projection can do. We used iradon from scikit-image for the back-projection. It agreed with a back-projection we wrote from the same formula to within 10⁻¹⁴ inside the cylinder.

### Remove the ramp first, then align

We ran far-field ptychography at each of the 180 angles. The window was 64 pixels, the step 6 pixels, and each pattern held 1 million photons. The probe was calibrated for 400 iterations from a flat disc with the 0° data, and every angle then ran for 150 iterations from that probe. To imitate a real measurement, we tilted the beam at each angle by a phase ramp with a standard deviation of 0.02 rad/pixel, and shook the stage by 1.5 pixels (standard deviation) along each axis.

Ptychography itself worked. The data residual is 0.049, the same as the 0.0487 of the probe calibration. Against the true projections moved to the shaken positions, the projection error has a median of 0.028. The trouble is the ramp left at each angle. The horizontal phase ramp of the specimen, measured in the air region, follows the horizontal component of the beam tilt applied at that angle with a correlation of 0.998 (Fig 4, bottom centre). In root-mean-square size, the beam tilt is 0.028 rad/pixel and the ramp left in the specimen is 0.0084 rad/pixel. Of the ramp the data cannot separate, the share the probe did not absorb ended up in the specimen. The constant went mostly to the probe in this experiment (standard deviation 0.010 rad on the specimen side).

<img src="/assets/img/posts/ptycho-near-field-tomography-bragg/en/fig4-tomo.png" alt="Vertical section of the phantom, pad-layer slices at each correction stage, volume error versus number of angles, specimen ramp versus beam tilt, and projection error per angle" width="950">
_Fig 4. A vertical section of the phantom (top left; the orange dashed line is the height of the slices) and the pad-layer slice reconstructed at each correction stage, where "+ alignment" is centre-of-mass alignment after removing the offset and ramp (top). The volume error versus the number of angles, the specimen ramp measured in air against the beam tilt, and the projection error per angle after alignment (bottom). Red circles mark angles with an error above 0.1._

The alignment used the centre of mass. The specimen rotates about the vertical axis, so the vertical centre of mass of every projection must be the same at all angles, and the horizontal centre of mass must trace a sine curve with angle. Each projection is shifted to obey this. We added the corrections one at a time and measured the volume error.

| Processing | Volume error |
|---|---|
| True projections (reference) | 0.082 |
| No correction | 0.463 |
| Offset and ramp removed | 0.398 |
| Offset and ramp removed, then aligned | 0.145 |
| Aligned without removal | 0.657 |
| (For comparison) true projections with stage shake only, aligned | 0.131 |

Removing the ramp alone helps only a little, from 0.46 to 0.40. Adding the alignment brings the error to 0.145. Aligning without removing the ramp gives 0.66, worse than no correction at all. The ramp raises the phase on one side of the projection and drags the centre of mass towards that side. The order matters. Remove the ramp first, then align.

These errors were measured after matching the overall translation of the volume. Without that step the aligned result scores 0.245. No data can fix the mean vertical shake or the position of the rotation axis. If they are wrong, the whole volume simply shifts. The layers of this phantom are 6 pixels thick, so even a half-pixel shift weighs heavily in the error.

Where does the remaining 0.145 come from? Aligning true projections that carry the stage shake but no ptychography, by the same method, gives 0.131. Most of the error belongs to the alignment. The misalignment left after alignment is 0.065 pixels vertically and 0.49 pixels horizontally. In the bottom right of Fig 4, the 8 angles with errors above 0.1 cluster at 0–3° and 88–91°. Ptychography did not fail there. At these angles the beam runs along the wires, so the edges in the projection are sharp. The phase difference between neighbouring pixels reaches 1.79 rad, and a misalignment of 0.5 pixels becomes a large error.

## 4. What does the phase of light diffracted by a crystal measure?

As told in [post 3](/posts/ptycho-overlap-pie-epie/), ptychography began with Hoppe's idea of reading the phase where the Bragg reflections of a crystal overlap. Bragg ptychography returns to that origin. A beam illuminates a crystal, and the detector is placed near one Bragg peak rather than in the transmitted direction. Near that peak, the exit wave from the crystal takes the following form (Robinson and Harder, 2009).

$$
O_{\mathbf{G}}(\mathbf{r}) = \rho(\mathbf{r}) \exp\!\left[ i\, \mathbf{G} \cdot \mathbf{u}(\mathbf{r}) \right]
$$

Here $\rho$ is the shape of the crystal, $\mathbf{G}$ the reflection vector and $\mathbf{u}$ the **displacement** of the atoms from their ideal positions. Picture the lattice as the marks on a ruler. The phase reads how far the marks have moved. A shift of one lattice-plane spacing $d$ turns the phase by $2\pi$, because $$\lvert\mathbf{G}\rvert = 2\pi / d$$. This ruler, however, lies in one direction only. The phase measures only the component of the displacement along $\mathbf{G}$. The full 2D displacement needs two reflections in different directions, and 3D needs three. From the phases $$\phi_x, \phi_y$$ of two reflections, with $\mathbf{G}$ along $x$ and along $y$, the strain follows as

$$
\varepsilon_{xx} = \frac{d}{2\pi} \frac{\partial \phi_x}{\partial x}, \quad
\varepsilon_{yy} = \frac{d}{2\pi} \frac{\partial \phi_y}{\partial y}, \quad
\varepsilon_{xy} = \frac{d}{4\pi} \left( \frac{\partial \phi_x}{\partial y} + \frac{\partial \phi_y}{\partial x} \right)
$$

In a real setup the detector sits at the diffraction angle $2\theta$, so the beam strikes the specimen obliquely and the reconstruction coordinates are skewed. This is the same problem as in the reflection geometry of [post 10](/posts/ptycho-euv-imaging-reflectometry/). Our experiment assumes the distortion has already been corrected and treats only a 2D projection in the kinematic approximation. Hruszkewycz and co-workers measured lattice distortion in a semiconductor heterostructure with this kind of Bragg projection ptychography (2012).

### A strained island and an edge dislocation

The test crystal is an island of 168×96 pixels. The lattice-plane spacing is 0.03 of a pixel; with 10 nm pixels it would be 0.3 nm. The left half of the island holds a centre of dilatation that pushes the lattice outwards, and the right half a single **edge dislocation**. Its **Burgers vector** $\mathbf{b}$ is one lattice-plane spacing along $x$, and Poisson's ratio is 0.3. Around the dilatation centre the phase climbs to 4.5 rad, beyond π, so it wraps. We compute the strain straight from the complex field without unwrapping. The gradient is taken as the argument of a product of neighbouring complex values, $$\arg[O(x+1)\, O^*(x-1)] / 2$$. As long as the phase difference between neighbouring pixels stays below π, wrapping does not matter. This agrees with direct differentiation of the displacement to within 10⁻¹⁸, except on one line running left from the dislocation core. One loop around a dislocation leaves the displacement off by $\mathbf{b}$, so writing the displacement down as numbers creates a cut somewhere. The complex field knows nothing of that cut.

Each reflection was reconstructed by its own far-field ptychography: window 64 pixels, step 6 pixels, 1 million photons per pattern, three seeds. Excluding the dislocation core and a 6-pixel band at the island edge, the standard deviations of the true strain are 1.6×10⁻⁴ for $$\varepsilon_{xx}$$, 1.3×10⁻⁴ for $$\varepsilon_{yy}$$ and 9.7×10⁻⁵ for $$\varepsilon_{xy}$$.

<img src="/assets/img/posts/ptycho-near-field-tomography-bragg/en/fig5-bragg.png" alt="True and reconstructed phases of two reflections, and the three strain components as truth and as reconstructed with the probe known and unknown" width="950">
_Fig 5. The true phases of the two reflections and the phases reconstructed with the probe known (top; + is the dilatation centre, × the dislocation core). The three strain components as truth, as reconstructed with the probe known, and as reconstructed with the probe unknown with the reference region taken as strain-free (bottom). The green squares are the reference region._

### With a known probe the error is about a tenth of the strain field

With the probe known (200 iterations), the residual is 0.035, at the noise floor. The strain errors are 1.8×10⁻⁵ for $$\varepsilon_{xx}$$, 1.7×10⁻⁵ for $$\varepsilon_{yy}$$ and 1.2×10⁻⁵ for $$\varepsilon_{xy}$$, which is 11–13 % of the size of each component. The phase ramp left relative to the truth, expressed as a uniform strain, is at most 4.4×10⁻⁶. In effect, the reconstruction needs nothing subtracted.

The dislocation leaves a vortex in the phase. Adding up the phase differences along a loop around the core, the winding number is −1 for the reflection whose $\mathbf{G}$ is parallel to $\mathbf{b}$ and 0 for the perpendicular one. The reconstructions gave the same numbers for every seed, with the probe known and unknown. A dislocation is invisible in a reflection with $$\mathbf{G}\cdot\mathbf{b} = 0$$ for the same reason as in the contrast rule of transmission electron microscopy in [electron microscopy, post 5](/posts/electron-microscopy-tem-diffraction-contrast/).

### With an unknown probe the uniform strain is not determined

Starting from a flat disc with the probe unknown (600 iterations), the residual is 0.052–0.055, a less complete convergence. The bigger problem is the ramp. The phase ramp left relative to the truth, expressed as a uniform strain, is (1.4–1.5)×10⁻⁴. That is the same size as the strain we set out to measure. The ramp ambiguity of post 4 becomes a physical quantity here: uniform strain. If the whole specimen stretches evenly, the Bragg peak moves slightly. With the probe unknown, that shift can just as well be explained by a ramp in the probe.

The obvious remedy is to declare one spot of the island strain-free. We took the top-left corner of the island as the reference region and subtracted its ramp. The errors then become (3.7–5.7)×10⁻⁵ for $$\varepsilon_{xx}$$, (3.1–3.5)×10⁻⁵ for $$\varepsilon_{yy}$$ and (8.0–8.2)×10⁻⁵ for $$\varepsilon_{xy}$$. The error in $$\varepsilon_{xy}$$ rivals the signal (9.7×10⁻⁵). The reference region in fact held strain of up to 1.0×10⁻⁴, and all of it entered as a bias (Fig 5, bottom row, right). Applying the same remedy with a known probe makes the $$\varepsilon_{xy}$$ error worse, at 7.7×10⁻⁵. The uniform strain has to come from a separate measurement of the Bragg peak position, that is, of the diffraction angle. From the reconstructed phase alone, only relative strain can be trusted.

How is 3D obtained? Instead of switching reflections, one rocks the crystal slightly around the Bragg angle while recording, which scans the peak in three dimensions. Godard and co-workers showed the 3D strain of an extended crystal this way (2011). Hruszkewycz and co-workers presented a method that obtains 3D at a single angle without rocking (2017). This post does not compute it.

### All three methods deliver a wrapped phase

Scaling the phase of the tomography phantom by four raises the maximum projected phase to 9.0 rad, and 12 % of the projection pixels exceed π. A measurement returns the phase folded into the range from −π to π. Back-projecting it as it is gives a volume error of 1.67 (Fig 6, left and centre). In the Bragg case, the phase wraps by 2π on each turn around a dislocation (Fig 6, right). The value of such a phase depends on the path along which it is unwrapped. The near field meets the same problem once the specimen is thick.

<img src="/assets/img/posts/ptycho-near-field-tomography-bragg/en/fig6-wrapping.png" alt="Unwrapped and wrapped projections of a thick specimen, true slice and slice back-projected from the wrapped projections, and phases of two reflections around a dislocation" width="950">
_Fig 6. The projection of the phantom with its phase scaled by four (top left) and the wrapped phase a measurement returns (bottom left); the true slice and the slice back-projected from the wrapped phase as it is (centre); and the phases of the two reflections around the dislocation core (right). The black squares are the loops used to count the winding number._

## Summary

The three methods keep the ptychography engine and change one place in the forward model. Each change brings one new thing to fix.

In the near field one pattern covers the whole field of view, so few scan positions are needed. With diffuser illumination, 16 positions gave a specimen error of 0.0098. The illumination must have structure. With a plane wave the error stayed at 0.35 even at 25 positions, because moving the specimen repeats the same equation. With an unknown diffuser the start had to lie within 1 rad of the true probe, and failures showed up in the residual.

In ptycho-tomography the phase ramp left at each angle tracked the beam tilt with a correlation of 0.998. That ramp had to be removed before alignment. In the reverse order the volume error rose to 0.66, worse than no correction. Most of the remaining error came from the alignment, not from ptychography.

The phase in Bragg ptychography is one component of the lattice displacement. With a known probe the error was 11–13 % of the strain field, and the dislocation appeared as a phase vortex only in the reflection with nonzero $$\mathbf{G}\cdot\mathbf{b}$$. With an unknown probe the uniform strain was not determined. Declaring a reference region strain-free turned the actual strain of that region into a bias.

So the answer to the title question is this. Moving the detector gives a wide field from few measurements, rotating the specimen gives the third dimension, and collecting the diffracted light gives the strain of the lattice. The price is a separate fix for each: the structure of the illumination, consistency between angles, and a reference for uniform strain.

All three methods deliver a phase folded between −π and π. This post kept to conditions without wrapping and only showed what wrapping looks like. Post 18 is the last of the series. It covers methods for unwrapping a folded phase, and actually unwraps the thick tomography specimen and the dislocation vortex of this post.

## References

- M. Stockmar, P. Cloetens, I. Zanette, B. Enders et al., "[Near-field ptychography: phase retrieval for inline holography using a structured illumination](https://doi.org/10.1038/srep01927)," *Scientific Reports* 3, 1927 (2013). First demonstration of near-field ptychography with diffuser illumination.
- R. M. Clare, M. Stockmar, M. Dierolf, I. Zanette et al., "[Characterization of near-field ptychography](https://doi.org/10.1364/OE.23.019728)," *Optics Express* 23(15), 19728 (2015). Tests of the conditions for near-field ptychography.
- M. Dierolf, A. Menzel, P. Thibault, P. Schneider et al., "[Ptychographic X-ray computed tomography at the nanoscale](https://doi.org/10.1038/nature09419)," *Nature* 467, 436–439 (2010). First demonstration of X-ray ptycho-tomography.
- M. Guizar-Sicairos, A. Diaz, M. Holler, M. S. Lucas et al., "[Phase tomography from x-ray coherent diffractive imaging projections](https://doi.org/10.1364/OE.19.021345)," *Optics Express* 19(22), 21345 (2011). Removal of the per-angle phase offset and ramp, and the alignment procedure.
- M. Holler, M. Guizar-Sicairos, E. H. R. Tsai, R. Dinapoli et al., "[High-resolution non-destructive three-dimensional imaging of integrated circuits](https://doi.org/10.1038/nature21698)," *Nature* 543, 402–406 (2017). Integrated circuits imaged by ptycho-tomography.
- R. A. Crowther, D. J. DeRosier, A. Klug, "[The reconstruction of a three-dimensional structure from projections and its application to electron microscopy](https://doi.org/10.1098/rspa.1970.0119)," *Proceedings of the Royal Society A* 317, 319–340 (1970). The criterion for the number of projections needed.
- I. Robinson, R. Harder, "[Coherent X-ray diffraction imaging of strain at the nanoscale](https://doi.org/10.1038/nmat2400)," *Nature Materials* 8, 291–298 (2009). Review relating the phase of Bragg coherent diffraction to displacement.
- S. O. Hruszkewycz, M. V. Holt, C. E. Murray, J. Bruley et al., "[Quantitative nanoscale imaging of lattice distortions in epitaxial semiconductor heterostructures using nanofocused X-ray Bragg projection ptychography](https://doi.org/10.1021/nl303201w)," *Nano Letters* 12(10), 5148–5154 (2012). Lattice distortion measured by Bragg projection ptychography.
- P. Godard, G. Carbone, M. Allain, F. Mastropietro et al., "[Three-dimensional high-resolution quantitative microscopy of extended crystals](https://doi.org/10.1038/ncomms1569)," *Nature Communications* 2, 568 (2011). 3D Bragg ptychography by rocking the crystal.
- S. O. Hruszkewycz, M. Allain, M. V. Holt, C. E. Murray et al., "[High-resolution three-dimensional structural microscopy by single-angle Bragg ptychography](https://doi.org/10.1038/nmat4798)," *Nature Materials* 16, 244–251 (2017). 3D Bragg ptychography from a single angle.
- J. Rodenburg, A. Maiden, "[Ptychography](https://doi.org/10.1007/978-3-030-00069-1_17)," in *Springer Handbook of Microscopy*, 819–904 (2019). A chapter covering near-field, Bragg and 3D ptychography together.
- Test images: `data.camera` (CC0) and `data.astronaut` (NASA, public domain) from scikit-image served as the amplitude and phase of the near-field specimen.
- Code: `_code/ptycho-near-field-tomography-bragg/` in the repository (core17.py, nearfield17.py, tomo17.py, bragg17.py, results17.py, verify_post17.py, generate_figures.py).
