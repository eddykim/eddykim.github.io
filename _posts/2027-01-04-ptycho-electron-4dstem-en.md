---
layout: post
title: "Computational Imaging and Ptychography 15 — Can 4D-STEM Data Recorded with Electrons Show Even the Oxygen Columns?"
date: 2027-01-04 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-electron-4dstem/
page_id: ptycho-electron-4dstem
categories: [Computation, Computational Imaging]
tags: [ptychography, electron-microscopy, 4d-stem, experimental-data, multislice]
description: "We solve measured 300 kV 4D-STEM data of SrTiO₃ with SSB and iterative ptychography and test oxygen columns and thickness."
math: true
---

All the data up to post 14 were recorded with light. The probe was about 0.2 mm across, and the samples were biological tissue or test targets. The same methods are used in the electron microscope. In [Electron Microscopy post 7](/posts/electron-microscopy-stem-analytical/) we introduced 4D-STEM, which stores a whole diffraction pattern at every scan position, and stopped at the remark that such data allow ptychography. This post actually solves such data.

With electrons the numbers change scale. The wavelength is 2 pm, and the probe is focused to 0.6 Å on the sample. The scan step is smaller than the spacing between atoms. The skeleton of the algorithm is the one from [post 3](/posts/ptycho-overlap-pie-epie/), but the order in which the data must be read and the range over which the result can be trusted are different.

The data are measured 4D-STEM data of SrTiO₃ (STO) released by Friedrich and co-workers. They were recorded with 300 kV electrons along [001]. Seen along this direction, STO forms a square lattice of strontium (Sr) columns, columns in which titanium and oxygen alternate (TiO), and columns of oxygen only (O). Oxygen is light, with atomic number 8. In an annular dark-field image, whose contrast follows the atomic number, it is nearly invisible. This post asks two questions. Once the phase is recovered, can we see the oxygen columns? And what goes wrong when the sample is thick?

## 1. What changes with electrons?

How short is the electron wavelength? For electrons accelerated through 300 kV it is 1.969 pm with the relativistic correction ([Electron Microscopy post 1](/posts/electron-microscopy-why-electrons/)). That is 300,000 times shorter than visible light. The resolution, however, is set not by the wavelength but by the probe. Magnetic lenses cannot avoid spherical aberration ([Electron Microscopy post 2](/posts/electron-microscopy-electron-optics/)), so even an aberration-corrected microscope cannot open the convergence semi-angle $\alpha$ much beyond 20–30 mrad. For these data $\alpha$ is 20.2 mrad. The focused probe then has a size of $0.61\lambda/\alpha$ = 0.59 Å. This is smaller than the spacing between atomic columns (1.95 Å in STO), so a single probe scans across a single column.

How do electrons interact with the sample? Light senses the refractive index; electrons sense the electrostatic potential of the atoms. After a thin sample the phase of the electron wave is retarded in proportion to the potential summed through the thickness, the projected potential $$V_p$$ ([Electron Microscopy post 6](/posts/electron-microscopy-tem-phase-contrast-ctf/)).

$$
\phi(\mathbf{r}) = \sigma\, V_p(\mathbf{r}), \qquad \sigma = 0.653\ \text{mrad}/(\text{V·Å})\ \ (300\ \text{kV})
$$

$\sigma$ is the interaction constant. It looks small, but the potential near a nucleus is large. Take the projected potential of one STO unit cell (3.905 Å thick), blur it by only 0.15 Å, and read it at a Sr column: it is 649 V·Å, which is a phase of 0.42 rad. At 0.42 rad per unit cell, the phase on a column exceeds π after seven or eight unit cells, that is, at a little over 3 nm. For electrons, a "thin sample" means a few nanometres. Section 5 shows how this upsets the reconstruction.

How does the measurement geometry differ? In optical ptychography ([post 12](/posts/ptycho-experimental-cpm/)) a broad probe illuminated the sample and a distant detector recorded the diffraction pattern. In STEM the probe is focused to a point on the sample, and the converging beam forms a bright disc on the detector. This is the bright-field (BF) disc. Without a sample the disc is uniformly bright. With a sample the intensity inside the disc changes and electrons are scattered outside it. One such pattern per position, stacked together, makes the 4D-STEM data.

The numbers for these data are as follows. A pattern has 64×64 pixels, and one detector pixel is 0.0521 Å⁻¹ (determined in section 2). The pixel of the reconstruction grid is the inverse of the detector window, $1/(N\Delta k)$, or 0.30 Å. The scan has 60×60 positions with a step of 0.359 Å. The step is smaller than the probe, so the probes at neighbouring positions overlap almost completely. A pattern contains on average 281 electrons (standard deviation 21), and the largest count in any pixel is 7. Per area this is about 2,200 e/Å². These are low-dose data, recorded with few electrons so that the beam does not damage the sample.

Does the algorithm change? It does not. The exit wave at scan position $\mathbf{R}$ is the product of the probe $P$ and the transmission function $O = e^{i\phi}$, and the detector measures the intensity of its Fourier transform.

$$
I(\mathbf{k}, \mathbf{R}) = \left\lvert \mathcal{F}\!\left[ P(\mathbf{r}-\mathbf{R})\, O(\mathbf{r}) \right](\mathbf{k}) \right\rvert^2
$$

This is the model of post 3 unchanged. What changes is the order in which the data are read. With light we measured the distances and pixel sizes of the setup and knew them. These data come with almost no such record.

## 2. What must be calibrated first in 4D-STEM data?

What is in the file? The HDF5 file holds a single (60, 60, 64, 64) array. The first two axes are the scan position and the last two the detector pixels. The instrument values appear only in a table in the data record: accelerating voltage 300 kV, convergence semi-angle 20 mrad, detector size 1.6671 Å⁻¹, and step 0.1818. The step has no unit. Whether these values are right must be checked against the data.

### The bright-field disc calibrates the detector

How many Å⁻¹ is one detector pixel? If the convergence semi-angle is known, the radius of the disc is a ruler. A semi-angle of 20 mrad is $\alpha/\lambda$ = 1.02 Å⁻¹ in wavenumber. The disc radius in the mean diffraction pattern is 19.74 pixels (Fig 1, left). One pixel is therefore 0.0521 Å⁻¹, and the edge of the 64-pixel window is at ±1.667 Å⁻¹. The "detector size 1.6671 Å⁻¹" in the table is the half-width of the window. Read as the full width, it would make the disc radius 39 pixels, larger than the window, so that reading cannot hold.

<img src="/assets/img/posts/ptycho-electron-4dstem/en/fig1-data.png" alt="The mean diffraction pattern with the measured region, the virtual bright-field image, the integrated centre-of-mass phase, and the Fourier magnitude of the bright-field image with rings at the lattice reflections" width="950">
_Fig 1. The mean of the 3600 diffraction patterns with the measured region (left), the virtual bright-field image, the integrated centre-of-mass phase (iCoM), and the Fourier magnitude of the bright-field image. In the right panel the cyan dashed circles are the three observed families of reflections, and the red dotted circles mark where the (100) and (110) reflections would have to be if the recorded step of 0.1818 Å were correct._

The mean pattern reveals one more thing. Only rows and columns 4–59 of the 64×64 window, that is, 56×56 pixels, contain values; the rest are zero. The detector measured 56×56 pixels and the rest was padded with zeros. The edge of the measured region lies 27–31 mrad from the centre. If the padded pixels are read as "no electron arrived", the reconstruction tries to remove any scattering there. These pixels are treated as unmeasured and are not fitted. Four pixels inside the measured region are always zero, and they are excluded as well.

### The sample lattice measures the scan step

Is the step of 0.1818 in Å? Knowing that the sample is STO, we can use its lattice constant of 3.905 Å as a ruler. The Fourier magnitude of the virtual bright-field image shows reflections on three rings (Fig 1, right). Their radii are 5.5, 7.8 and 11.0 cycles per 60 steps, in the ratio 1 : √2 : 2, and the second ring is rotated 45° from the first. This is the arrangement of the (100), (110) and (200) reflections of a square lattice. The lattice constant is then 10.87 steps, and the step is 3.905/10.87 = 0.359 Å, twice the recorded value.

Could the recorded value still be right? With a step of 0.1818 Å the lattice constant would be 21.5 steps, and the (100) and (110) reflections would sit at 2.8 and 3.9 cycles per 60 steps (the red dotted circles in Fig 1). Nothing is there. Moreover, the lattice of bright spots in the third panel of Fig 1 has a spacing of 7.7 steps. With a step of 0.359 Å this is 2.76 Å, the Sr–TiO column spacing; with 0.1818 Å it would be 1.4 Å, and STO has no columns arranged like that. This post uses the 0.359 Å measured from the lattice. What the recorded value means is not known. The scanned field is 21.6 Å, or 5.5 unit cells across.

### The centre of mass fixes the rotation between scan and detector axes

Do the scan axes and detector axes point the same way? Usually not, because electron lenses rotate the image. Without the rotation angle we cannot tell which way the pattern moves on the detector when the probe moves to the right.

What measures the rotation? For each pattern we measure how far its centre of mass (CoM) has moved from the centre of the disc. For a thin sample this vector is proportional to the phase gradient $\nabla\phi$ (differential phase contrast in [Electron Microscopy post 7](/posts/electron-microscopy-stem-analytical/)). A gradient field has no curl. In Fourier terms, the vector of the component at spatial frequency $\mathbf{Q}$ must be parallel to $\mathbf{Q}$. We rotated the detector axes by an angle $\theta$ and, at the four strongest lattice reflections, measured the ratio of the power perpendicular to $\mathbf{Q}$ to the power parallel to it. The ratio was smallest, 0.064, at 178.5°. With the two axes swapped (transposed) the minimum was 0.255, so the axes are not swapped.

This method cannot separate $\theta$ from $\theta+180°$, because flipping the sign of the phase leaves the shape of the gradient field unchanged. The sign is fixed by shape. The potential of an atomic column is a narrow, high peak, and the space between columns is a broad, shallow valley. The distribution of values in the phase image should therefore have a tail towards high values (positive skewness). The skewness was +0.31 at 178.5° and −0.31 at the opposite angle. The third panel of Fig 1 is the phase integrated with 178.5°, the integrated centre of mass (iCoM). Measured with the reflections of the annular dark-field image instead of the bright-field image, the rotation comes out as 175°, so it is uncertain by about 3°.

What do the virtual images show? The virtual bright-field image (Fig 1, second) barely shows the lattice. A phase object in focus produces almost no contrast in bright field (phase contrast transfer in [Electron Microscopy post 6](/posts/electron-microscopy-tem-phase-contrast-ctf/)). The virtual dark-field image, summed outside the disc, is also faint. The measurement ends near 30 mrad, so it misses the high-angle scattering that gives atomic-number contrast. In the integrated centre-of-mass phase the lattice of columns is clear. The information in these data lies in the intensity changes inside the disc.

## 3. Where does the phase come from with a small focused probe?

If the bright-field image has no contrast, where is the phase? Consider a single spatial frequency $\mathbf{Q}$ of the sample. If the sample contains a phase grating of period $1/\lvert\mathbf{Q}\rvert$, the cone of converging beams is diffracted and forms copies of the disc shifted by $\pm\mathbf{Q}$. Where a copy overlaps the central disc, the two beams interfere. Moving the probe shifts the phase of this interference, so the intensity in the overlap rises and falls with scan position at period $1/\lvert\mathbf{Q}\rvert$. A Fourier transform along the scan axes picks out just this oscillation, and its phase carries the phase of the sample grating.

What does this look like as an equation? Let $$G(\mathbf{k}, \mathbf{Q}) = \sum_{\mathbf{R}} I(\mathbf{k},\mathbf{R})\, e^{-2\pi i \mathbf{Q}\cdot\mathbf{R}}$$ be the Fourier transform of the intensity over scan position $\mathbf{R}$. Expanding the equation above for a weak phase object $O \approx 1 + i\phi$ gives the following. The aperture function is $A(\mathbf{k}) = a(\mathbf{k})\,e^{-i\chi(\mathbf{k})}$, where $a$ is 1 inside the disc and $\chi$ is the aberration phase.

$$
G(\mathbf{k}, \mathbf{Q}) = i\,\tilde\phi(\mathbf{Q}) \left[ A(\mathbf{k}-\mathbf{Q})\, A^*(\mathbf{k}) - A(\mathbf{k})\, A^*(\mathbf{k}+\mathbf{Q}) \right], \qquad \mathbf{Q} \neq 0
$$

The first term is non-zero only where $\mathbf{k}$ and $\mathbf{k}-\mathbf{Q}$ both lie inside the disc, that is, where the central disc overlaps the $+\mathbf{Q}$ copy. The second term belongs to the overlap with the $-\mathbf{Q}$ copy. In the middle, where all three discs overlap, the two terms cancel in the absence of aberrations (Fig 2, left). This cancellation is why the bright-field image has no contrast in focus. The information remains in the two crescent-shaped regions where only two discs overlap.

<img src="/assets/img/posts/ptycho-electron-4dstem/en/fig2-ssb.png" alt="The overlap of the central disc with two copies shifted by Q, the coherent-sum score as a function of defocus, the aberration-corrected SSB phase and the same phase after filtering" width="950">
_Fig 2. The overlap of the central disc with the ±Q copies at the (200) reflection (left), the coherent-sum score measured on the data while varying the defocus (second), the SSB phase with 22 Å corrected (third), and the same phase filtered with a Gaussian one scan pixel (0.36 Å) wide (fourth)._

How is the phase read from one overlap? In the overlap on the $+\mathbf{Q}$ side, $G = i\tilde\phi(\mathbf{Q})\, e^{-i[\chi(\mathbf{k}-\mathbf{Q})-\chi(\mathbf{k})]}$. Multiplying by the conjugate aberration phase and summing over all overlapping pixels leaves $\tilde\phi(\mathbf{Q})$. The opposite overlap is summed in the same way. The inverse transform of $\tilde\phi$ obtained like this for every $\mathbf{Q}$ is a phase image on the scan grid. Because only one sideband is used, this is called the single-sideband (SSB) method. Rodenburg, McCallum and Nellist proposed it in 1993, and Pennycook and co-workers demonstrated atomic resolution with a pixelated detector in 2015.

How are the aberrations found? With the right aberrations the contributions of the overlapping pixels add in phase and the sum grows; with wrong ones they cancel and the sum shrinks. We therefore used as a score the magnitude of the sum normalised by the number of overlapping pixels, $$\sum_{\mathbf{Q}} \lvert \sum G\, e^{i\Delta\chi} \rvert^2 / n$$. With noise alone this score does not depend on the aberrations. Varying the defocus $$C_1$$ produces a sharp peak at 22 Å (Fig 2, second). The twofold astigmatism was 3 Å. The probe was nearly in focus.

Can the same score also fit the step and rotation? It cannot. Changing the step or rotation changes the shape and area of the overlaps as well, so the normalisation is not fair. Even on noise-free synthetic data made with the same forward model, the score chose a step smaller than the true one. The step comes from the lattice and the rotation from the centre of mass, and only then is the score used, for the aberrations alone. This is why section 2 comes in that order.

How was the implementation checked? We scanned a known phase with the model above, made noise-free data and solved them with SSB. The correlation with the truth was 0.978 and the ratio of magnitudes 1.002. With the sign of the aberrations flipped the correlation became −0.76, which confirms the sign convention as well.

The measured SSB phase (Fig 2, third) is rough from pixel to pixel, and the lattice is hard to see. Filtering over one scan pixel brings out the lattice of columns (Fig 2, fourth). SSB uses only the pixels where two discs overlap and discards the electrons outside the disc. The information reaches $2\alpha$, a period of 0.49 Å, but with 281 electrons shared out, the high frequencies are buried in noise. The method that uses every measured electron is iterative reconstruction.

## 4. Does iterative reconstruction show the oxygen columns?

How does iterative reconstruction differ from SSB? In its model. SSB assumes a weak phase object and only two overlapping discs, and solves in one step under those assumptions. Iterative reconstruction assumes only the equation of section 1 and updates the object and probe until every measured pixel is fitted. The phase may be large, and the probe aberrations are recovered along the way. The implementation used here performs the update of [post 3](/posts/ptycho-overlap-pie-epie/) on batches of 64 positions at a time and damps the step with the rPIE-type denominator of [post 4](/posts/ptycho-probe-ambiguity-raster-rpie/). Scan positions fall between pixels, so they are shifted with a Fourier phase ramp. Pixels outside the measured region of section 2 are not fitted. The starting probe is the aperture carrying the aberrations found by SSB, and the probe is updated from the sixth iteration on.

### At low dose, more iterations make things worse

How many iterations? With optical data it was enough to iterate while the error kept falling. Not here. Each pixel receives 0, 1 or 2 electrons, so the measured intensity is itself noise. The amplitude projection replaces the computed amplitude entirely with the measured one, so with each iteration the object fits not only the signal but also the noise. The distance to the truth first shrinks and then, after some iteration, grows again. This is called **semi-convergence**. It is the same problem that led us to change the noise model in [post 6](/posts/ptycho-noise-maximum-likelihood/).

What decides when to stop? The measurement has no ground truth, so synthetic data decide. We made 4D-STEM data under the same conditions with abTEM: 300 kV, a semi-angle of 20.2 mrad, a step of 0.355 Å and a 56×56 measured region. A multislice calculation with thermal vibrations included through 6 frozen-phonon configurations propagated the probe through three unit cells of STO (1.2 nm). Poisson noise was added so that each pattern held 281 electrons. The truth is the projected potential of one unit cell multiplied by $\sigma$ and by the number of cells.

We also shortened the update step. Writing the amplitude projection as $\Pi$, the exit wave $\psi$ is moved only part of the way.

$$
\psi \leftarrow \psi + \beta \left[ \Pi(\psi) - \psi \right]
$$

$\beta$ = 1 is the original projection. A small $\beta$ lets in less noise per step.

<img src="/assets/img/posts/ptycho-electron-4dstem/en/fig3-semi.png" alt="The true phase of the synthetic data, iterative reconstruction after 20 iterations, SSB and iCoM, and the correlation with the truth as a function of iteration" width="950">
_Fig 3. The true phase of 1.2 nm of STO made with abTEM, the iterative reconstruction after 20 iterations at the measured dose, SSB and iCoM (top), and the correlation with the truth as a function of iteration (bottom)._

The bottom of Fig 3 shows the result. With $\beta$ = 1 the correlation peaks at 0.918 after 7 iterations and falls to 0.899 by 60. With $\beta$ = 0.3 the peak comes later, after 17 iterations (0.920), and the curve is almost flat afterwards: 0.920 after 20 iterations and still 0.912 after 60. Under the same conditions without noise the correlation rises to 0.985 and hardly falls. The decline, then, is caused by the noise. For the measured data we chose $\beta$ = 0.3 and 20 iterations, the middle of the flat stretch around the peak in the synthetic test.

On the same data the references, SSB and iCoM, reached correlations of 0.824 and 0.837. Iterative reconstruction is 0.08–0.10 higher. It owes this to using the electrons outside the disc, which SSB discards, and the pixels where three discs overlap.

Can the stopping point be found without a ground truth? A common approach is to split the data in two, reconstruct each half separately, and look at the Fourier ring correlation (FRC) between the two results. Here we split the electrons of each pattern binomially into two halves. This test could not be used for the decision. The two halves share the same scan positions, so systematic patterns tied to the positions are fitted identically in both and inflate the correlation. Using the iteration count set by the synthetic test is the more honest choice.

### Finding the oxygen columns in the measured phase

What does the measurement show? The first panel of Fig 4 is the phase after 20 iterations. Bright columns form a square lattice, with fainter spots between them. Because of the noise, a single image does not settle whether the faint spots are oxygen columns.

<img src="/assets/img/posts/ptycho-electron-4dstem/en/fig4-real.png" alt="The measured phase from iterative reconstruction, the unit-cell average, the recovered probe amplitude, and the phase from PtyLab ePIE" width="950">
_Fig 4. The phase recovered from the measured data with a single slice after 20 iterations, the average folded into one unit cell (tiled 2×2), the amplitude of the recovered probe, and the phase recovered with ePIE in PtyLab. In the second panel circles mark cation columns, squares oxygen columns, and crosses sites without atoms._

How are the faint spots judged? The sample is periodic, so stacking the unit cells reduces the noise. We refitted the lattice vectors on the reconstructed phase (3.79 Å and 3.92 Å, close to 3.905 Å), folded every pixel into coordinates within one unit cell, and averaged. In the second panel of Fig 4 bright spots appear at the middle of the edges between cation columns, which are the oxygen column sites.

An averaged image is still something judged by eye, so we checked it with numbers as well. At every column site we took the mean phase within a radius of 0.4 Å, and computed the mean and standard error over sites of the same kind. The reference is the point a quarter of the way along the unit-cell diagonal, a site with no atom. This empty site lies 1.38 Å from the nearest cation column, while the oxygen site lies 1.95 Å from it. If the brightness came from the spread of the cation peaks, the empty site would be brighter than the oxygen site. So if the oxygen site is brighter than the empty site, the signal belongs to the oxygen itself and not to the tails of the cations.

| Reconstruction | Cation − empty (rad) | Oxygen − empty (rad) | Oxygen − empty / standard error |
|---|---|---|---|
| Iterative, 20 iterations | 0.794 | 0.454 | 21.1 |
| SSB | 0.299 | 0.153 | 10.0 |
| iCoM | 2.61 | 0.700 | 3.4 |

All three methods put the oxygen site above the empty site, but with different confidence. Iterative reconstruction is clearest, at 21 times the standard error. SSB has a small phase (its cation contrast is 0.38 times that of iterative reconstruction) and reaches 10 times. iCoM has a large phase but strong low-frequency blotches that scatter the values from site to site, and reaches only 3.4 times. Integrating the centre of mass integrates a gradient, so slow errors accumulate easily.

Can the Sr and TiO columns be told apart? They could not. The difference between the two cation sites was 0.70 times the standard error in iterative reconstruction and at most 1.4 times in the others. In an annular dark-field image the heavier Sr would be much brighter. The phase does not follow the atomic number. Read on a very fine grid, the projected potential of one unit cell computed by abTEM is 2619 V·Å for the Sr column, 1675 V·Å for the TiO column and 568 V·Å for the O column. These peaks are very sharp, however, and a blur of only 0.15 Å turns them into Sr 649, TiO 634 and O 205 V·Å. Thermal vibration and a 0.6 Å probe blur them even more. At this resolution the two cation columns have the same phase, and the oxygen column about a third of it. In the unit-cell average, the ratio of oxygen to cation measured from the empty site is 0.57, larger than this expectation. A likely cause is that the finite resolution of the reconstruction flattens the narrow cation peaks further, but we did not check this separately.

### The recovered probe and an independent implementation

What shape did the probe take? The third panel of Fig 4 is the amplitude of the recovered probe. Around the central peak there is a three-armed tail. Fitting an aberration function to the phase of the recovered probe gives a defocus of 25.3 Å and a twofold astigmatism of 5.3 Å, together with a threefold astigmatism $$A_2$$ of 895 Å and an axial coma $$B_2$$ of 216 Å. $$A_2$$ produces a phase of 0.79 rad at the edge of the aperture, which explains the three-armed shape. SSB fitted only defocus and twofold astigmatism, so it knew nothing of this aberration. That is one reason iterative reconstruction does better than SSB.

Is this result a quirk of this implementation? We solved the same data with the open-source program PtyLab (0.3.7) and compared. Both default settings failed. mPIE turned into NaN after 7 iterations, and with ePIE the probe ran away (maximum 5164) and the object amplitude died to 0.018. Lowering the update strengths (0.25 for the object, 0.02 for the probe) made it stable. PtyLab rounds positions to whole pixels, an error of up to 0.15 Å. Even so, the 20-iteration reconstruction (Fig 4, fourth) correlated with our implementation at 0.839, and oxygen − empty was 13.6 times the standard error. The oxygen columns survive a change of implementation.

## 5. What goes wrong when the sample is thick?

Section 1 found that one unit cell produces a phase of 0.42 rad. As the thickness grows, what breaks first? Two things. One is phase wrapping. Once the phase on a column exceeds π, $e^{i\phi}$ cannot be distinguished from $e^{i(\phi - 2\pi)}$. The other is the projection approximation. The equation of section 1 treats the sample as a single thin sheet. Real electrons keep spreading as they travel through the sample, and they are repeatedly drawn into and released from the atomic columns. Once the thickness exceeds this distance, the exit wave is no longer the product of the probe and a transmission function.

### The single-slice model fails on a synthetic thickness series

Where does it start to fail? With abTEM we made data for seven thicknesses from 1.2 nm to 30.5 nm at the measured dose, and reconstructed them with the single-slice model for 60 iterations. Besides the correlation with the truth we measured the slope of a regression of the reconstructed phase on the truth. The correlation tells whether the shapes agree; the slope tells whether the size of the phase agrees as well.

| Thickness (nm) | Truth max − min (rad) | Iterative correlation | Slope | SSB correlation | iCoM correlation |
|---|---|---|---|---|---|
| 1.2 | 1.8 | 0.912 | 0.66 | 0.824 | 0.837 |
| 3.5 | 5.3 | 0.936 | 0.70 | 0.836 | 0.858 |
| 5.9 | 8.8 | 0.804 | 0.47 | 0.715 | 0.747 |
| 9.4 | 14.1 | 0.628 | 0.22 | 0.477 | 0.549 |
| 15.2 | 22.8 | 0.587 | 0.16 | 0.704 | 0.805 |
| 23.4 | 35.2 | −0.019 | 0.00 | 0.240 | 0.328 |
| 30.5 | 45.7 | 0.836 | 0.06 | 0.422 | 0.428 |

<img src="/assets/img/posts/ptycho-electron-4dstem/en/fig5-thick.png" alt="Correlation with the truth and phase slope versus thickness, and the true phase, single-slice and eight-slice reconstructions at 15 nm" width="950">
_Fig 5. Correlation with the truth (top left) and phase slope (top right) along the synthetic thickness series, and the true phase, the single-slice reconstruction and the 8-slice reconstruction at 15 nm (bottom). Red diamonds are 8-slice reconstructions._

How should the table and the top of Fig 5 be read? The correlation jumps around with thickness. It drops to zero at 23.4 nm and recovers to 0.84 at 30.5 nm. Taken alone, this would suggest that a 30 nm sample is solved better than a 9 nm one. The slope says otherwise. It stays near 0.7 up to 3.5 nm, then falls steadily: 0.47 at 5.9 nm, 0.22 at 9.4 nm and 0.06 at 30 nm. The 30 nm reconstruction places the columns correctly but carries only 6 % of the true phase. The correlation recovers because at some thicknesses the wrapped phase happens to form a pattern resembling the truth. Judging a thick-sample reconstruction by its correlation alone is misleading.

What does wrapping look like in the image? The bottom middle of Fig 5 is the 15 nm data reconstructed with one slice. The true phase rises to 16 rad on the columns, but the reconstruction is confined within about 2.5 rad, and the centres of some columns are punched out as dark dots. These are the places where the peak passed π and wrapped round to the other side. Up to 3.5 nm both correlation and slope hold, and they break at 5.9 nm. The estimate of section 1, π at a little over 3 nm, was made for a peak blurred by only 0.15 Å. The peaks seen through a 0.6 Å probe are lower, which probably pushes the break to a somewhat larger thickness.

### A multislice model recovers the size of the phase

Does dropping the projection approximation help? The multislice model of [post 9](/posts/ptycho-autodiff-multislice/) divides the sample into several thin slices joined by Fresnel propagation. The update follows 3PIE of Maiden and co-workers, propagating the exit-wave correction backwards and sharing it among the slices. We reconstructed 9.4 nm and 15 nm with increasing numbers of slices, for 60 iterations each.

| Thickness | 1 slice, correlation / slope | 4 slices | 8 slices |
|---|---|---|---|
| 9.4 nm | 0.628 / 0.22 | 0.869 / 0.64 | 0.901 / 0.69 |
| 15 nm | 0.587 / 0.16 | 0.905 / 0.53 | 0.915 / 0.57 |

With 8 slices the correlation exceeds 0.9 and the slope returns to about 0.6. The 8-slice reconstruction at the bottom right of Fig 5 has no wrapped dots, and the phase summed over the slices rises to a little over 7 rad. Is the dose the limit? Without noise the 8-slice correlation is 0.912 at 9.4 nm and 0.958 at 15 nm, and with ten times the dose it is 0.925 and 0.949. These differ little from 0.901 and 0.915 at the measured dose. Thickness is a problem for the model, not for the dose. Adding detector blur (a Gaussian of width 1.8 pixels) hardly changed the size of the phase.

### Can the thickness of the measured sample be determined?

A multislice model needs the thickness, and these data carry no record of it. How can it be measured? A common way is to match the position-averaged CBED (PACBED) against calculations for different thicknesses, because the pattern inside the disc changes with thickness. For these data the fitting error was flat between 6 and 30 nm, and no thickness could be chosen. Excluding the region outside the measured detector made no difference. With 281 electrons in the disc, the details of the pattern are buried in noise.

Another way is to ask the reconstruction itself. Assume a thickness, run a multislice reconstruction, and choose the thickness with the smallest data error. The data error is the sum over measured pixels of the squared difference between computed and measured amplitudes, divided by the sum of the squared measured amplitudes. Because each pixel holds only a few electrons, it stays around 0.8 even for the right answer. We first checked this on synthetic data with a true thickness of 94 Å. After a single-slice solution with 30 iterations, we split it into four slices and ran 30 more iterations for each assumed thickness. The error is 0.8122 at 0 Å, smallest at 94 Å with 0.7802, and rises again to 0.8038 at 250 Å. A clear valley 3.9 % deep sits at the true thickness (Fig 6, left).

<img src="/assets/img/posts/ptycho-electron-4dstem/en/fig6-thick-real.png" alt="Change in data error versus assumed thickness, the measured phase reconstructed from an empty start with eight slices, the four-slice reconstruction started from the single-slice solution, and its unit-cell average" width="950">
_Fig 6. Change in the data error of multislice reconstructions with assumed thickness (left; the dotted line is the true thickness of the synthetic data), the measured phase reconstructed from an empty start with 8 slices and 250 Å, the phase reconstructed from the single-slice solution with 4 slices and 130 Å, and its unit-cell average._

For the measured data the error falls by 0.9 %, from 0.86399 at 0 Å to 0.85621 at 130 Å. At 94 Å and at 180 Å it is 0.85644, only 0.03 % above the minimum. The valley is shallow and its floor is wide. The measurement points to a thickness of about 13 nm but cannot distinguish values between 9 and 18 nm.

Is a lower error always a better answer? It was not. Starting from an empty object instead of the single-slice solution and running 60 iterations with 8 slices and 250 Å gives an error of 0.8551, lower than any value above. The image, however, collapses (Fig 6, second). A lattice fit returns nonsensical lattice constants of 3.31 Å and 5.07 Å, and the oxygen site is actually lower than the empty site (−1.6 times the standard error). With many thick slices the object gains more freedom to absorb the noise in the data and errors outside the model. The data error also measures how flexible the model is. Starting from the single-slice solution avoids falling into such a solution.

The 4-slice reconstruction at 130 Å started from the single-slice solution (Fig 6, third and fourth) shows the oxygen columns more clearly. Cation − empty is 1.32 rad and oxygen − empty 0.63 rad (15.0 times the standard error), larger than the result for zero thickness from the same start (1.05 and 0.38). Even so, this thickness is hard to trust. In synthetic multislice reconstructions of the same thickness, cation − empty is 5–7 rad. The measured phase does not reach a quarter of that. And the data error of the measurement, even at its lowest, is 0.856, well above the 0.780 reached by synthetic data at the same dose. Some part of the data is not explained by noise alone. Candidates are effects that a coherent single-mode model cannot hold, such as the partial coherence caused by the finite source size or vibration of the sample. The mixed-state model of [post 7](/posts/ptycho-position-correction-mixed-states/) deals with these. This post leaves the measured thickness as "pointing to about 13 nm, but not determined because it does not agree with the size of the phase".

## Summary

Electron 4D-STEM data can be solved with the model of this series, but much had to be calibrated first. The bright-field disc set the detector scale to 0.0521 Å⁻¹. The scan step was not the recorded 0.1818 but 0.359 Å measured from the lattice, and the rotation was 178.5°, where the centre-of-mass field loses its curl. Only 56×56 of the 64×64 detector window were measured, and the zero-padded pixels were left out of the reconstruction.

With a small focused probe the phase resides where only two discs overlap. SSB collects those overlaps and obtains the phase in one step, and the coherent sum over the overlaps found a defocus of 22 Å. Iterative reconstruction uses every pixel and raised the correlation on synthetic data at the same dose from 0.82 to 0.92. At low dose the iterations start to fit the noise, so the update was applied at 0.3 strength and stopped at 20 iterations, as set by the synthetic test.

In the unit-cell average of the measured phase the oxygen columns were 0.45 rad above the sites without atoms, 21 times the standard error, and 13.6 times when solved with PtyLab. The Sr and TiO columns could not be told apart, because the blurred projected potentials of the two columns are equal. The recovered probe carried a threefold astigmatism of 895 Å that SSB did not know about.

Thickness sets the limit of the single-slice model. Along the synthetic series the phase slope breaks between 3.5 nm and 5.9 nm and then collapses, while the correlation jumps around with thickness because of wrapping and cannot serve as a measure of quality. An 8-slice multislice model recovered a correlation of 0.92 and a slope of 0.57 even at 15 nm. For the measured sample the multislice error points to about 13 nm, but the size of the phase and the remaining error suggest something outside the model, and the thickness was not determined.

Post 16 turns to solving the phase with a neural network. The paper by Friedrich and co-workers that released the data used here did exactly that: it trained a network that produces the phase directly from 4D-STEM patterns and tested it on these measured STO data. We look at what a one-shot method without iterations gains and loses at low dose.

## References

- T. Friedrich, C.-P. Yu, J. Verbeeck, S. Van Aert, "[Phase Object Reconstruction for 4D-STEM using Deep Learning](https://doi.org/10.1093/micmic/ozac002)," *Microscopy and Microanalysis* 29(1), 395–407 (2023). The paper that released the measured STO data used here.
- J. M. Rodenburg, B. C. McCallum, P. D. Nellist, "[Experimental tests on double-resolution coherent imaging via STEM](https://doi.org/10.1016/0304-3991(93)90105-7)," *Ultramicroscopy* 48(3), 304–314 (1993). Reading the phase from disc overlaps.
- T. J. Pennycook, A. R. Lupini, H. Yang, M. F. Murfitt, L. Jones, P. D. Nellist, "[Efficient phase contrast imaging in STEM using a pixelated detector. Part 1: Experimental demonstration at atomic resolution](https://doi.org/10.1016/j.ultramic.2014.09.013)," *Ultramicroscopy* 151, 160–167 (2015). Atomic-resolution SSB with a pixelated detector.
- H. Yang et al., "[Simultaneous atomic-resolution electron ptychography and Z-contrast imaging of light and heavy elements in complex nanostructures](https://doi.org/10.1038/ncomms12532)," *Nature Communications* 7, 12532 (2016). Electron ptychography that sees light elements.
- Y. Jiang et al., "[Electron ptychography of 2D materials to deep sub-ångström resolution](https://doi.org/10.1038/s41586-018-0298-5)," *Nature* 559, 343–349 (2018). Resolution extended with a pixelated detector and iterative reconstruction.
- Z. Chen et al., "[Electron ptychography achieves atomic-resolution limits set by lattice vibrations](https://doi.org/10.1126/science.abg2533)," *Science* 372, 826–831 (2021). Multislice electron ptychography of thick samples.
- I. Lazić, E. G. T. Bosch, S. Lazar, "[Phase contrast STEM for thin samples: Integrated differential phase contrast](https://doi.org/10.1016/j.ultramic.2015.10.011)," *Ultramicroscopy* 160, 265–280 (2016). The integrated centre-of-mass phase.
- A. M. Maiden, M. J. Humphry, J. M. Rodenburg, "[Ptychographic transmission microscopy in three dimensions using a multi-slice approach](https://doi.org/10.1364/JOSAA.29.001606)," *JOSA A* 29(8), 1606–1614 (2012). The multislice update (3PIE).
- J. Madsen, T. Susi, "[The abTEM code: transmission electron microscopy from first principles](https://doi.org/10.12688/openreseurope.13015.2)," *Open Research Europe* 1, 24 (2021). The multislice calculation behind the synthetic data.
- L. Loetgering et al., "[PtyLab.m/py/jl: a cross-platform, open-source inverse modeling toolbox for conventional and Fourier ptychography](https://doi.org/10.1364/OE.485370)," *Optics Express* 31(9), 13763 (2023). The program used for the cross-check.
- Data: T. Friedrich et al., [STO_small.h5](https://zenodo.org/records/7034879) (Zenodo, doi 10.5281/zenodo.7034879, CC BY 4.0). The data are not redistributed here; get_data.py in the code downloads and checks them.
- Code: `_code/ptycho-electron-4dstem/` in the repository (get_data.py, stem_core.py, forward.py, ptycho15.py, run_ssb15.py, run_ptycho15.py, run_ptylab15.py, synth15.py, synth_recon15.py, thickness15.py, cells15.py, results15.py, verify_post15.py, generate_figures.py).
