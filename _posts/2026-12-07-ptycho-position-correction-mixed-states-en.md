---
title: "Computational Imaging and Ptychography 7 — Can the Image Still Be Recovered When the Scan Positions Are Off and the Light Is Unsteady?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-position-correction-mixed-states/
page_id: ptycho-position-correction-mixed-states
date: 2026-12-07 20:00:00 +0900
categories: [Computation, Computational Imaging]
tags: [ptychography, position-correction, partial-coherence, mixed-states, phase-retrieval]
description: "How a reconstruction breaks when scan positions are slightly wrong or the light is not fully coherent, and how the positions and coherent modes can be recovered from the data, by calculation."
math: true
---

In a ptychography experiment, the stage does not stop exactly at its commanded position. It misses slightly, and it drifts slowly with thermal expansion or vibration. The source is not a point either. It has a finite size, so several mutually incoherent waves arrive together. Can the specimen still be recovered when the positions are off and the light is blurred?

[Post 6](/en/posts/ptycho-noise-maximum-likelihood/) dealt with measurements that carry noise. Real experiments break two more assumptions. One is the scan position. So far the posts assumed we know exactly where the probe illuminated. The other is the coherence of the light, meaning how well its waves keep a fixed phase relation. So far the probe was a single wave.

The two problems are of the same kind. The model that explains the measurement is wrong. So the questions are the same too. How wrong does the model have to be before the reconstruction breaks? And can the wrong part be found from the data and corrected?

The calculations use the pinhole probe used since Post 3 and the 144-position Fermat spiral of Post 4, without noise. The size of a position error is quoted as a root-mean-square (rms) value. Position errors were repeated with three error draws and coherence with three pattern orders.

## 1. Does a Slightly Wrong Position Ruin the Reconstruction?

At what position error does trouble start? With a scan step of 8 pixels, Gaussian errors were added to each position. The reconstruction then trusted those wrong positions as they were.

<img src="/assets/img/posts/ptycho-position-correction-mixed-states/en/fig1-position-error-recon.png" alt="True specimen phase and phases reconstructed with positions wrong by 1.4 px rms, without correction, with annealing, and with the gradient method" width="950">
_Fig 1. Phase reconstructed from the same data with positions wrong by 1.4 px rms. Uncorrected it collapses; correcting the positions recovers it. The specimen errors in the panels are for a single error draw, so they differ from the medians in the table._

It breaks at far smaller errors than one might expect. With exact positions the specimen error is 0.0023. With positions wrong by only 0.35 px rms, it becomes 0.060, 26 times larger. That 0.35 px is one twenty-third of the scan step. At 1.4 px it is 0.23, and the image becomes blotchy, as in the second panel of Fig 1.

Why so sensitive? Recall how overlap provides information. A specimen pixel is illuminated by different parts of the probe from several positions. The answer is fixed when those patterns point to the same specimen.

With wrong positions, the algorithm believes the pixel was illuminated by the wrong part of the probe. At the edge and rings of a pinhole probe, the intensity changes strongly within one pixel. There a shift of only 0.35 px changes the exit wave substantially. The exit wave is the wave that leaves the specimen after the probe passes through it. Each pattern then demands a different specimen, and the algorithm settles on a blotchy compromise between them.

## 2. Can Wrong Positions Be Found and Corrected from the Data?

Can the wrong positions, then, be recovered from the data? The positions can be treated as unknowns and found together with the rest. In their handbook chapter, Rodenburg and Maiden name annealing and cross-correlation as the two most common methods. They describe the gradient-based conjugate-gradient family separately, as a computationally heavier option. This post compares annealing with a gradient method. The gradient method follows directly from the cost function of Post 6 and is a simplification of the conjugate-gradient family.

### Annealing

The first is the annealing method of Maiden and colleagues. It starts from a reconstruction that ignores position errors and then moves the positions slightly, one at a time. For each position, a few random candidates are generated around the current position. The diffraction pattern of each candidate is computed from the current specimen and probe, and the position moves to the candidate that best matches the measurement.

The radius for drawing candidates shrinks as the iterations proceed. At first positions can wander far, and later they settle on a single point. Here the radius started at 1 pixel, comparing four candidates with the current position.

### Gradient Method

The second is a gradient method. Which way should a position move to lower the cost? Differentiating the amplitude cost $E_j$ of Post 6 with respect to the position gives that direction. $$E_j$$ is the amplitude cost at position $j$.

$$ \frac{\partial E_j}{\partial \mathbf{d}} = 2\,\mathrm{Re}\left\langle \chi_j,\ \mathcal{F}\left[ -(\nabla P)(r - \mathbf{d})\, O_j \right] \right\rangle $$

Here $\mathbf{d}$ is the sub-pixel shift of position $j$. $\chi_j = \left(1 - \sqrt{n_j}/\lvert\Psi_j\rvert\right)\Psi_j$ is the amplitude-cost gradient from Post 6. The term in brackets on the right is the direction in which the exit wave changes when the probe moves. The whole expression measures how much the change of the exit wave overlaps with the correction the data demand.

The larger the probe gradient $\nabla P$, the larger this quantity. The same property that made the reconstruction sensitive to position in Section 1 becomes the clue for finding it. Positions were moved by a Gauss–Newton step. The step was this gradient divided by its squared size, multiplied by 0.5 and limited to 0.5 pixel per step.

There is, however, one shift the data cannot fix. It is the shift that moves all positions together in the same direction. This is the shift ambiguity from [Post 4](/en/posts/ptycho-probe-ambiguity-raster-rpie/). If the specimen moves along with them, the measurement is unchanged, so the data cannot fix the mean of the positions. The mean of the corrections was therefore reset to zero at every iteration.

### Comparing the Two Methods

<img src="/assets/img/posts/ptycho-position-correction-mixed-states/en/fig2-position-correction.png" alt="Final specimen error versus position error, and the position error reduced by annealing and the gradient method at 1.4 px rms" width="950">
_Fig 2. Left, final specimen error versus position error (3 error draws; the shading spans minimum to maximum); right, convergence of the remaining position error at 1.4 px rms. Both methods cut the error sharply._

| Position error (rms) | No correction | Annealing | Gradient |
|---|---|---|---|
| 0.35 px | 0.060 | 0.0024 | 0.0032 |
| 0.71 px | 0.14 | 0.0026 | 0.0038 |
| 1.4 px | 0.23 | 0.011 | 0.0065 |
| 2.8 px | 0.38 | 0.010 | 0.036 |

The values are median specimen errors after 300 iterations. Both methods reduced the position errors sharply. An error of 0.71 px fell to 0.005 px with annealing and 0.003 px with the gradient method. The specimen error came close to the 0.0023 of exact positions. For the 0.71 px error, the positions were recovered from the data to a few thousandths of a pixel.

<img src="/assets/img/posts/ptycho-position-correction-mixed-states/en/fig3-position-arrows.png" alt="Errors of the nominal positions and the errors left after annealing, drawn as arrows" width="900">
_Fig 3. Errors of the 144 positions drawn as arrows (magnified 5×). After annealing they shrink almost to dots._

The two methods part ways when the errors are large. Annealing searched only a 1-pixel radius at a time yet corrected an error of 2.8 px, leaving 0.03 px. Because new candidates are drawn around the position it has just moved to, a position can walk a long way over many iterations. The gradient method left positions about 0.5 px off in the same case. A gradient uses only information near the current position, so it slows down when started outside the range where the cost decreases smoothly.

At small errors the order reversed. For errors of 0.7 px or less, the gradient method left smaller position errors. They were 0.002–0.003 px for the gradient method and 0.005–0.007 px for annealing. The specimen errors in the table, however, are lower for annealing at 0.35 px and 0.71 px. At small errors both methods were sufficient.

The handbook notes that annealing and the cross-correlation method increase the total computation by about a factor of three. From this comparison alone, when the positions are badly wrong, it is safer to start with annealing.

## 3. How Does the Measurement Change When the Light Is Not Fully Coherent?

Now the second assumption. How does the measurement change when the light is not fully coherent? If the source is a point, all the light from it is coherent. If the source has a size, light from different points of the source is mutually incoherent. Light from each point illuminates the pinhole at a slightly different angle. The diffraction patterns from these points add at the detector as intensities, without interfering. That the degree of coherence is set by the source size and distance was covered in the spatial-coherence section of [Wave Optics Background 2](/en/posts/wave-optics-coherence/).

How is the measurement written then? Incoherent waves add as intensities. With a probe $P_s$ and an intensity share $w_s$ for each source point,

$$ I_j = \sum_s w_s \left\lvert \mathcal{F}\{ P_s(r)\, O(r + R_j) \} \right\rvert^2 . $$

Here $$I_j$$ is the diffraction intensity measured at position $j$, $O$ is the specimen, and $$R_j$$ is the scan position $j$.

There can be tens or hundreds of source points. Must all those probes be handled? Fortunately this can be rewritten with far fewer orthogonal modes. This is the coherent-mode decomposition proposed by Wolf. The source-point probes are lined up and put through a singular value decomposition (SVD). It gives mutually orthogonal modes $P_k$ and the occupancy of each, the intensity share it carries. The formula keeps the same form with $s$ replaced by $k$, and most of the intensity is concentrated in the first few modes.

<img src="/assets/img/posts/ptycho-position-correction-mixed-states/en/fig4-coherent-modes.png" alt="Coherent-mode amplitudes and occupancies of the probe for a coherent source and two extended sources" width="850">
_Fig 4. Coherent modes (amplitude) and occupancies of the probe made by an extended source. The wider the source, the smaller the first mode's share._

Fig 4 uses two widths for the source illuminating the pinhole. The first mode's occupancy is 72 % for the narrower one and 47 % for the wider one. The second and third modes are two-lobed and have equal occupancies.

How strongly do the modes mix in real experiments? Thibault and Menzel reported that even in an X-ray experiment thought to be highly coherent, the first mode carried about 80 %. In their experiment with reduced coherence, the first mode carried less than 40 %.

## 4. How Is Light That Is Not Fully Coherent Reconstructed?

What happens when data from mixed modes are reconstructed with a single coherent wave? The one-mode point on the left of Fig 5 shows the result. With 72 % occupancy the specimen error is 0.86–0.98: effectively nothing is recovered. The same holds at 47 %. In Thibault and Menzel's experiment, the reconstruction assuming coherence also failed.

How should such data be reconstructed, then? The cure is to fix the model. Thibault and Menzel represented the probe with several modes and reconstructed them together. This is called mixed-state ptychography.

Only the Fourier projection changes. Since the measurement is the sum of the mode intensities, every mode is multiplied by the same factor so that the sum matches the measurement. Here $n$ is the measured photon count and $\Psi_k$ is the detector-plane wave of mode $k$ (the Fourier transform of its exit wave).

$$ \Psi'_k = \Psi_k \, \frac{\sqrt{n}}{\sqrt{\sum_{l} \lvert \Psi_l \rvert^2}} $$

With a single mode this is the Fourier projection of Post 3. Why is this projection right? Following the handbook's account makes it intuitive. When two incoherent waves arrive at one pixel, what is lost is two phases and two amplitudes, four unknowns. But the condition that the two intensities sum to the measured value remains, so there are really three. The formula above is exactly that condition.

The specimen is corrected by summing the corrections of all modes, and each mode is corrected separately. Mixing the modes among themselves does not change the summed intensity. The modes were therefore orthogonalized by SVD at every iteration to fix their order.

<img src="/assets/img/posts/ptycho-position-correction-mixed-states/en/fig5-modes-vs-k.png" alt="Specimen error and data residual of mixed-state rPIE and ML refinement versus number of modes, with the residual of the truncated true state" width="950">
_Fig 5. Specimen error and data residual versus number of modes (3 orders). The dashed line is the residual of the true state truncated to K modes; at 72 % occupancy the reconstruction's residual is of the same size as this line._

| Modes | 72 % occupancy | 47 % occupancy |
|---|---|---|
| 1 | 0.97 (fails) | 0.99 (fails) |
| 2 | 0.12 | 0.89 (fails) |
| 3 | 0.028 | 0.92 (fails) |
| 5 | 0.040 | 0.076 (fails in one of three) |
| 8 | 0.025 | 0.034 |

How many modes are needed, then? At 72 % occupancy the reconstruction works from three modes. At 47 % it needs at least five, and eight are stable. The stronger the mixing, the more modes are needed.

The recovered occupancies match the true ones well. With eight modes, the 72 % case gives 71/12/12/1.5 %, against true values of 72/12/12/1.5 %. The 47 % case gives 47/18/18/5.9 %, against true values of 47/18/18/5.1 %.

<img src="/assets/img/posts/ptycho-position-correction-mixed-states/en/fig6-mode-reconstruction.png" alt="Phase reconstructed with one and three modes from data with 72 % occupancy, and amplitudes of the true and recovered modes" width="950">
_Fig 6. Phase reconstructed with one and three modes from data with a 72 % dominant mode, and the true and recovered modes. This is a single three-mode reconstruction from one pattern order, so its specimen error and occupancies differ slightly from the table and text (medians, eight modes). The first mode agrees; the second and third are mixtures of the true two-lobed shapes._

The top middle of Fig 6 is the phase reconstructed with one mode. Comparing the modes at the bottom, the first mode is nearly identical. The recovered second and third modes, however, are mixtures of the true two-lobed shapes. Why do they mix? Their occupancies are equal, so any linear combination mixing the two gives the same data. Modes with equal occupancy have no fixed way of mixing. This is not a failure of the reconstruction but a freedom the measurement cannot distinguish. It is of the same kind as the ambiguities of Post 4.

## 5. Why Does Error Remain Even with the Right Number of Modes?

Even with the right number of modes, the specimen error is 0.025–0.04, far above the 0.0006 for coherent data (integer-pixel positions; the 0.0023 of Section 1 has sub-pixel positions). Where does this error come from? As in Posts 4 and 5, the data residual separates the possibilities.

The dashed lines on the right of Fig 5 are the residuals of the true state truncated to its first $K$ modes. At 72 % occupancy, truncating to three modes gives a residual of $3.7\times10^{-2}$, and to five modes $1.1\times10^{-2}$. The reconstruction's residual is lower at three modes, $2.3\times10^{-2}$, and slightly higher at five, $1.6\times10^{-2}$. Both are of the same size.

So with three or five modes, the remaining residual is a limit of the model. The intensity carried by the discarded modes cannot be explained by the remaining ones, so the specimen absorbs part of the difference.

What about eight modes? The true state could bring the residual down to $1.1\times10^{-3}$. The reconstruction's residual, however, stopped at about $1\times10^{-2}$. This time it is not the model but the solution that stagnated.

Continuing with the maximum-likelihood (ML) refinement of Post 6, adapted to modes, helps a little. The error fell from 0.028 to 0.020 for 72 % with three modes, and from 0.034 to 0.028 for 47 % with eight. It did not remove the stagnation. Thibault and Menzel noted that the data must grow as the number of modes grows. Whether 144 positions are too few to resolve eight modes, or something else is at work, was not settled here.

## Summary

| Situation | Without correction | With correction |
|---|---|---|
| Position error 0.35 px rms | 0.060 | 0.0024 (annealing) |
| Position error 2.8 px rms | 0.38 | 0.010 (annealing) |
| First mode 72 % | 0.97 (one mode) | 0.025–0.040 (three or more modes) |
| First mode 47 % | 0.99 (one mode) | 0.034 (eight modes) |

Positions wrong by only one twenty-third of the scan step badly damage the reconstruction. The same data, however, can recover the positions: to a few thousandths of a pixel for the 0.71 px error. Annealing is robust to large errors, and at small errors both methods were sufficient. The data cannot set the mean of the positions, so it is held fixed.

Treating incoherent light as a single wave makes the reconstruction fail outright. With the probe represented by several coherent modes, the data reveal the modes and their occupancies. The stronger the mixing, the more modes are needed. Too few modes leave the model wrong by the discarded modes; too many make the problem harder to solve. In these calculations, the smaller the first mode's share, the larger the remaining error.

Both problems teach the same lesson. When the data do not fit the model, add the variables that explain the mismatch and solve for them with the data. The generous information from ptychographic overlap is what makes room for that.

So far the probe has been moved over the specimen. Post 8 turns this around. With the specimen under a lens, several low-resolution images are taken while the illumination angle changes, giving a resolution beyond the numerical aperture of the lens. This is Fourier ptychography. It overlaps angles instead of positions and Fourier space instead of real space, but the mathematics has the same form as before.

## References

- J. M. Rodenburg, A. M. Maiden, "[Ptychography](https://eprints.whiterose.ac.uk/id/eprint/127795/)," in *Springer Handbook of Microscopy*, P. W. Hawkes, J. C. H. Spence (eds.), Springer, 2019, pp. 819-904, [doi:10.1007/978-3-030-00069-1_17](https://doi.org/10.1007/978-3-030-00069-1_17). Position correction (annealing, cross-correlation, conjugate gradients) and its cost, mixed states and coherent-mode decomposition (Sec. 8).
- P. Thibault, A. Menzel, "[Reconstructing state mixtures from diffraction measurements](https://doi.org/10.1038/nature11806)," *Nature* 494, 68-71 (2013). Mixed-state ptychography, the data requirement that grows with the number of modes, and the dominant-mode occupancy in X-ray experiments.
- A. M. Maiden, M. J. Humphry, M. C. Sarahan, B. Kraus, J. M. Rodenburg, "[An annealing algorithm to correct positioning errors in ptychography](https://doi.org/10.1016/j.ultramic.2012.06.001)," *Ultramicroscopy* 120, 64-72 (2012). The original annealing position correction. The original was not consulted for this post; the handbook's description was followed.
- M. Guizar-Sicairos, J. R. Fienup, "[Phase retrieval with transverse translation diversity: a nonlinear optimization approach](https://doi.org/10.1364/OE.16.007264)," *Optics Express* 16(10), 7264 (2008). An early study finding positions by gradients. The original was not consulted; cited via the handbook.
