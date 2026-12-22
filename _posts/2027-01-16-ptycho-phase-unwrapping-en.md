---
layout: post
title: "Computational Imaging and Ptychography 18 — When Should a Wrapped Phase Be Unwrapped, and When Left as It Is?"
date: 2027-01-16 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-phase-unwrapping/
page_id: ptycho-phase-unwrapping
categories: [Computation, Computational Imaging]
tags: [ptychography, phase-unwrapping, residue, tomography, bragg-ptychography]
description: "Where unwrapping methods put the error around residues, tested on a thick tomography specimen and a dislocation vortex."
math: true
---

The three methods of [post 17](/posts/ptycho-near-field-tomography-bragg/) all delivered a phase folded into the range from −π to π. In the tomography specimen with its phase scaled by four, 12 % of the projection pixels exceeded π, and around the dislocation in the crystal the phase wound by 2π on each turn. Undoing the fold is called phase unwrapping, and [image-processing post 6](/posts/imgproc-phase-hilbert-unwrapping/) covered the basics. The true phase difference between neighbouring pixels must stay below π. If going around a 2×2 loop and adding up the wrapped differences gives 2π, the loop holds a **residue**, and the answer then depends on the path taken. That post stopped at the point where a residue makes the fold irreversible.

In ptychography the hard part starts after that point. Some data must be unwrapped even though the measurement conditions can no longer be changed, and sometimes a residue is not a measurement failure but the physics of the specimen. This post asks three questions. Where do unwrapping methods put the error when residues are present? What serves as the reference when unwrapping the projections of a thick specimen? Should the phase of a dislocation be unwrapped at all? Finally, it looks at how to tell a spurious residue made by a failed reconstruction from a real one. This post is the last of the series.

## 1. Where does an unwrapping method put the error around residues?

Without residues every method gives the same answer, because adding the wrapped differences along any path gives the same result. The methods part ways only when residues are present. They cannot then create the missing information. They can only choose where to put the error.

We built a test field of 160×160 pixels with a smooth hill 22 rad high. The phase difference between neighbouring pixels is at most 0.44 rad, well below π. On top of it we added a pair of vortices of opposite winding, 40 pixels apart. As in a real wave field, the amplitude drops to zero at the two cores (Fig 1).

<img src="/assets/img/posts/ptycho-phase-unwrapping/en/fig1-residues-paths.png" alt="True phase of a test field made of a hill and a vortex pair, the wrapped phase with residues and two paths, and the amplitude with the branch cut" width="950">
_Fig 1. The true phase (a), the measured wrapped phase (b) and the amplitude (c) of a test field made of a hill plus a pair of vortices. In (b) the red and blue circles are residues of opposite sign, and adding the wrapped differences along the white and the black path from A to B gives different values. The orange line in (c) is the branch cut drawn by the Goldstein method._

The wrapped phase shows exactly one residue at each of the two cores. Going from A to B around the top and adding the wrapped differences gives 17.38 rad, going around the bottom gives 11.10 rad. The difference is exactly 2π, because the loop formed by the two paths encloses one residue. The true phase (Fig 1a) also jumps by 2π along the segment between the two cores. The phase of a vortex pair has to jump somewhere, and in this test field we put the jump on the shortest segment joining the pair.

### Path methods gather the error on lines; least squares spreads it out

We compared four methods.

**Branch cuts** were formalised by Goldstein and co-workers for unwrapping satellite radar interferograms (1988). Residues of opposite sign, or a residue and the image border, are joined by lines, and the integration path is not allowed to cross those lines. No loop can then enclose a lone residue, so every path gives the same answer. The error is gathered on the cut lines.

**Reliability ordering** is the method of Herráez and co-workers (2002). Pixels that join their neighbours smoothly, that is, pixels where the second difference of the neighbour differences is small, are connected first, and less reliable places are connected later. No cut is drawn explicitly, but wrong joins pile up in the places connected last. The `unwrap_phase` function of scikit-image implements this method.

**Least squares** works on a different idea. It treats the wrapped neighbour differences as a measured gradient and looks for the phase whose gradient fits it with the smallest squared error.

$$
\min_{\phi} \sum_{i,j} \left[ (\phi_{i,j+1} - \phi_{i,j} - \Delta^x_{i,j})^2 + (\phi_{i+1,j} - \phi_{i,j} - \Delta^y_{i,j})^2 \right]
$$

$$\Delta^x, \Delta^y$$ are the horizontal and vertical neighbour differences folded into the range from −π to π. Setting the derivative of this sum to zero gives a Poisson equation, and with the boundary condition of zero gradient at the edges a single discrete cosine transform solves it (Ghiglia and Romero, 1994). With a weight on each pixel, it is solved iteratively by the conjugate-gradient method. With all weights set to one, the conjugate-gradient solution agreed with the cosine-transform solution to within 8×10⁻¹³. The fourth method is weighted least squares with the amplitude as the weight. It trusts the neighbour differences around the zero-amplitude cores less.

<img src="/assets/img/posts/ptycho-phase-unwrapping/en/fig2-methods-test.png" alt="Error maps of the test field unwrapped by four methods, without noise and with 0.7 rad noise" width="950">
_Fig 2. The error of each of four methods in unwrapping the test field of Fig 1, after subtracting the phase the measurement holds (the true phase plus the noise). The top row has no noise, the bottom row 0.7 rad of phase noise. The orange dots are the Goldstein cuts._

| Method | Congruence | No noise, rms | Pixels off by more than π | Noise 0.7 rad, rms | Pixels off by more than π |
|---|---|---|---|---|---|
| Goldstein branch cut | kept | 1×10⁻¹⁵ rad | 0 % | 0.54 rad | 0.74 % |
| Reliability order | kept | 0.12 rad | 0.035 % | 0.55 rad | 0.77 % |
| Least squares | lost | 0.91 rad | 0 % | 0.94 rad | 0.53 % |
| Amplitude-weighted least squares | lost | 0.88 rad | 0 % | 0.91 rad | 0.51 % |

The dividing line is **congruence**: whether the unwrapped result, folded again, matches the measurement. The two path methods only add integer multiples of 2π to the measured wrapped values, so they always match. When they are wrong, they are wrong by 2π. Without noise, Goldstein has an error of 1×10⁻¹⁵ rad. It drew its cut between the two cores, which is exactly where the true phase jumps. Reliability ordering got 9 pixels (0.035 %) between the two cores wrong by 2π.

Least squares gives up congruence. Folded again, its result differs from the measurement by up to 3.14 rad. The winding of a vortex is a component that no smooth phase gradient can fit. Least squares cannot discard it, so it spreads it evenly over the whole image. That is why the error in the two right-hand columns of Fig 2 spreads out like a pair of wings. The range of the unwrapped phase is 22.4 rad, narrower than the true 25.3 rad: the hill has been shaved. Using the amplitude as the weight only lowers 0.91 rad to 0.88 rad. A loop around a vortex holds 2π however far it stays from the core. Lightening only the surroundings of the core does not remove the winding.

Adding 0.7 rad of noise raises the number of residues to 166. The two path methods have similar rms values of 0.54–0.55 rad. Most pixels are exact, and a few wrongly joined islands (0.74–0.77 %) are off by 2π. Least squares has the fewest pixels off by more than π (0.53 %), but nowhere is it exact.

There is also the minimum cost flow method. It attaches an integer multiple of 2π as a correction to every neighbour difference and minimises the number of corrected places, or their weighted sum (Costantini, 1998). Like the path methods it keeps congruence, and in effect it chooses the shortest total length of cuts. We did not compute it in this post.

To sum up, residues leave two choices. Either the error is gathered on lines as 2π steps and the rest is left exact, or the error is spread smoothly so that it is large nowhere but exact nowhere either. Which is better depends on what the unwrapped phase is used for. For a quantity that is summed, like thickness, error gathered on a line stays in a small area. For a quantity that is differentiated, like strain, the 2π step on the line blows up in the derivative. Sections 2 and 3 are these two cases.

## 2. How is a thick tomography specimen unwrapped?

The integrated-circuit phantom of post 17 had a maximum projected phase of 2.24 rad. Scaling the phase by four raises the maximum to 9.0 rad, and 12 % of the projection pixels exceed π. Post 17 only showed these projections folded. This time we actually ran ptychography at each of the 180 angles, obtained the wrapped projections, and unwrapped them to recover the three-dimensional volume. The setup is the same as in post 17: a 64-pixel window, a 6-pixel step, one million photons per pattern, and the same random beam tilts and stage shake.

### Ptychography delivers the wrapped values accurately

The first thing to check is ptychography itself. Comparing the reconstructed projections with the true ones as complex values $$e^{i\phi}$$, the size of the difference has a median over angles of 0.0087 and a maximum of 0.029. The data residual is 0.053, close to that of the probe calibration at 0° (0.049). At the steepest angles, where neighbour differences exceed π, the error is 0.0084–0.012 and no different. Ptychography delivers accurate wrapped values even for a specimen with a large phase. Only the unwrapping can go wrong. Note, however, that this simulation builds the specimen on the pixel grid, and thick here only means a large phase. As in post 17, the spreading of light inside the specimen is ignored. Including it would require the multislice model of [post 9](/posts/ptycho-autodiff-multislice/).

One more remark. Reconstructing with an unknown probe shifted the whole specimen by 1 pixel at 36 of the 180 angles. This is the translation ambiguity of [post 4](/posts/ptycho-probe-ambiguity-raster-rpie/). It does not show in the residual, but it acts exactly like stage shake, so tomographic alignment absorbs it. We corrected the shift only when comparing each projection with the truth.

### The air gives each row a reference

Which angles are hard? The horizontal neighbour difference of a projection ranges from 0.6 rad/pixel to 7.4 rad/pixel depending on the angle (Fig 3, bottom). It exceeds π at six angles: 0, 1, 89, 90, 91 and 179°. At these angles the wires are seen along their length, so the path length through metal changes abruptly at a wire edge. The vertical neighbour difference exceeds π at 27 angles, at the upper and lower boundaries of the layers, and 28 projections contain residues (690 in all).

<img src="/assets/img/posts/ptycho-phase-unwrapping/en/fig3-tomo-projection.png" alt="True and ptychographically reconstructed wrapped 0 degree projection of the thick specimen, multiple-of-2pi error maps per method, the maximum neighbour difference per angle and the wrong angles" width="950">
_Fig 3. The 0° projection of the thick specimen (a), the wrapped phase reconstructed by ptychography (b), and the multiple of 2π by which each method's unwrapped result differs from the truth (c–f). Below are the maximum neighbour difference of the projection at each angle, and the angles at which each method has pixels off by more than π._

The projections carry spare information for unwrapping: the air on either side of the specimen. The phase of air should be zero, so starting each row from the air on the left and unwrapping in one dimension gives every row its own reference. An error in one row does not spread to the next. The vertical residues at layer boundaries do not get in the way of integration along the rows either. The angles at which row-wise 1D unwrapping fails are exactly the six angles where the horizontal neighbour difference exceeds π. That is the condition of post 6, and the data hold no information there.

Two-dimensional methods make things worse. Reliability ordering fails at 18 angles and least squares at 20. All the failing angles are projections with residues at the layer boundaries. The angles around the steep ones also carry vertical residues, and 2D methods cannot avoid them. In the 0° projection of Fig 3, every method went wrong in the second layer, where the vertical wires lie. Row-wise unwrapping alternated up and down by 2π from wire to wire, while the two 2D methods lowered the whole wire area by 2π.

The unwrapped projections were processed in the order of post 17. The offset and ramp are removed using the air (this works on complex values, so it can be done before unwrapping), then the projections are unwrapped, aligned by centre of mass, and reconstructed by filtered back-projection. The volume error is measured after fitting a translation of the whole volume.

| Unwrapping | Wrong angles | Pixels off by more than π | Volume error |
|---|---|---|---|
| Not unwrapped | 180 | 167,382 | 1.488 |
| Row-wise 1D | 6 | 1,234 | 0.285 |
| 2D reliability order | 18 | 1,634 | 0.378 |
| Least squares | 20 | 2,077 | 0.381 |
| Row-wise + reprojection loop | 6 | 418 | 0.219 |
| Row-wise + reprojection + realignment loop | 2 | 40 | 0.152 |
| 2π chosen from the truth | 0 | 0 | 0.132 |
| (Reference) true projections with stage shake only | – | – | 0.131 |

The bottom two rows are the floor to compare against. Choosing the 2π of the wrapped projections from the truth gives 0.132, and running the true projections through the same steps without ptychography gives 0.131. Ptychography adds practically no error. Every difference above that belongs to the unwrapping.

The order of alignment and unwrapping is settled as well. The centre of mass is computed from the sum of the phase, and a wrapped phase has places where 2π has been dropped, so its mass collects in the wrong place. Aligning on the wrapped projections and applying those shifts to the unwrapped ones gives a volume error of 0.313, worse than the 0.285 of aligning on the unwrapped projections. The order is ramp removal, unwrapping, alignment.

### Other angles correct the wrong ones

The six angles at which row-wise unwrapping fails cannot be fixed from one projection. Tomography, however, holds one more piece of information: consistency between angles. Reconstructing a volume from the unwrapped projections and projecting it again gives, at each angle, a prediction $R$ close to the truth. Of all the values obtained by adding integer multiples of 2π to the measured wrapped phase $w$, we pick the one closest to $R$. With $W$ the operation that folds into the range from −π to π, this reads

$$
U = R + W(w - R)
$$

Repeating this with the alignment kept as it was at the start lowers the volume error from 0.285 to 0.219, and the number of wrong pixels from 1,234 to 418. The six angles, however, remain. The reprojection itself is accurate enough. Reprojecting the volume whose 2π was chosen from the truth differs from the truth by at most 1.8 rad even at the six angles, within π. The trouble is that the starting volume already carries the errors of the six wrong angles.

We changed two things. First, the alignment is also redone in each iteration. Alignment uses the centre of mass of the unwrapped projections, so once the unwrapping improves, so does the alignment. This alone brings the wrong pixels down to 94. Second, angles that disagree with the reprojection by more than π are left out of the reconstruction from which the 2π is chosen. The truth is used nowhere. The volume error then becomes 0.152, and only two wrong angles, 0° and 90°, remain with 40 wrong pixels (Fig 4).

<img src="/assets/img/posts/ptycho-phase-unwrapping/en/fig4-tomo-slices.png" alt="Slices at the height of the first wiring layer reconstructed with each unwrapping method, and bars of the volume error" width="950">
_Fig 4. Slices at the height of the first layer, where the horizontal wires lie, reconstructed with each unwrapping method. The number below each title is the error of the whole volume, and the bars at bottom right compare these errors._

Why do 0° and 90° remain to the end? Reconstructing from the projections with 2π chosen from the truth, leaving out only the six angles, and reprojecting, gives 74 pixels off by more than π at the missing angles (at most 3.95 rad). The steepest boundaries are seen sharply only at those angles. The neighbouring angles cannot fully stand in for them.

Using the derivative of the phase instead of unwrapping might seem to avoid the problem. But as long as the neighbour differences are folded, the same condition applies. Accumulating the complex gradient of the wrapped projection, $$\arg[e^{i w(x+1)} e^{-i w(x)}]$$, along each row agreed with row-wise 1D unwrapping to within 8.9×10⁻¹⁵. Guizar-Sicairos and co-workers showed a way to skip the unwrapping step and reconstruct the tomogram directly from projections known only modulo 2π (2011). We did not test it here. If the measurement can be designed, the conclusion of [image-processing post 6](/posts/imgproc-phase-hilbert-unwrapping/) holds here too. Making the pixels smaller to keep the neighbour difference below π beats any unwrapping method.

## 3. Should a dislocation vortex be unwrapped?

In the Bragg experiment of post 17, the strain was obtained without unwrapping the phase. The phase of the product of neighbouring complex values, $$\arg[O(x+1)\, O^*(x-1)] / 2$$, served as the gradient. That post only said this method does not care about winding. This time we compare it with differentiating an unwrapped phase, to see why it was the right answer.

Here the residue is not a measurement failure but the physics of the specimen. Going once around an edge dislocation, the displacement is off by the Burgers vector $\mathbf{b}$. If the reflection vector $\mathbf{G}$ is parallel to $\mathbf{b}$, the phase winds by 2π; if it is perpendicular, it does not wind. We reran the reconstructions with the setup of post 17 (three seeds, 200 iterations with a known probe and 600 with an unknown one). The offset and ramp ambiguities were removed using the truth, so only the unwrapping is compared.

### Mask the outside of the crystal first

The reconstructed phase has 1,942–2,634 residues per reflection in the noisy pixels outside the crystal. Where the amplitude is nearly zero, the phase is random. In this state no method can be used. We first masked the crystal region using the amplitude. The criterion is 0.5–2 times the 75th percentile of the amplitude, and only the largest connected region is kept. The maximum must not be used as the reference. With an unknown probe the amplitude in unlit corners swells, and a threshold at half the maximum removes the whole crystal. The masked region has 16,136 pixels, matching the crystal (16,128 pixels). Inside it there is one residue in the reflection with $\mathbf{G}$ parallel to $\mathbf{b}$ and none in the perpendicular one. This held for every seed.

### Path methods make the strain blow up at the cut

We unwrapped the reflection with $\mathbf{G}$ parallel to $\mathbf{b}$ by each method and derived the displacement and the strain $$\varepsilon_{xx}$$ from the unwrapped phase (Fig 5). In the evaluation region the standard deviation of the true strain is 1.6×10⁻⁴.

<img src="/assets/img/posts/ptycho-phase-unwrapping/en/fig5-bragg-unwrap.png" alt="Wrapped phase of a crystal with a dislocation, displacement errors per method, and strain errors of the complex gradient and of each method" width="950">
_Fig 5. Unwrapping the G ∥ b reflection of a crystal with an edge dislocation (probe known, seed 0). Top: the wrapped phase and the displacement error of each method (in units of b). Bottom: the error in the strain εxx. The × is the residue, the black dashed line the glide plane, and the orange line the Goldstein cut._

| Method | $$\varepsilon_{xx}$$ error (probe known) | Area with displacement off by more than b/2 |
|---|---|---|
| Complex gradient (no unwrapping) | (1.7–1.8)×10⁻⁵ | – |
| Integration with the cut on the glide plane | (1.7–1.8)×10⁻⁵ | 0 % |
| Least squares | 1.19×10⁻⁴ | 4 % |
| Amplitude-weighted least squares | 1.25×10⁻⁴ | 9–10 % |
| Goldstein branch cut | 1.1×10⁻³ | 34 % |
| Reliability order | (1.3–1.7)×10⁻³ | 16–48 % |

Goldstein drew its cut to the nearest edge of the island from the residue, that is, downwards. The unwrapped displacement jumps by $\mathbf{b}$ across that line. The true displacement, however, jumps on the glide plane to the left of the core. The region between the two lines, 34 % of the island, is off by $\mathbf{b}$ as a whole. The strain is worse. Where the horizontal derivative crosses the vertical cut, the 2π step blows up, and the error is 1.1×10⁻³, 7 times the signal. In reliability ordering the order of joining changes with the noise, and the offset region varied from 16 % to 48 % between seeds.

Least squares makes no step, but it smears the vortex over the whole island. The displacement tilts by up to 0.53 $\mathbf{b}$ above and below the core, and the strain error spreads around the core as a pair of wings. At 1.19×10⁻⁴ it rivals the signal. This is the same picture as the test field of section 1.

The complex gradient gives (1.7–1.8)×10⁻⁵, the error floor of the reconstruction itself. Integration with the cut deliberately placed on the glide plane gives exactly the same value. A horizontal cut is never crossed by the horizontal derivative, so the horizontal difference of that integral is just the wrapped neighbour difference. That is why the complex gradient is right as long as the neighbour difference stays below π. Strain is a local quantity. Integrating and then differentiating again gains nothing and only adds the risk of crossing a cut.

With an unknown probe the conclusion is the same. In two of the three seeds the residue was found 2 pixels to the left. The glide-plane cut still gave 0 % offset; the cut only has to pass through the core and extend to the left. The strain error of the complex gradient is (3.1–5.2)×10⁻⁵. The reflection with $\mathbf{G}$ perpendicular to $\mathbf{b}$ has no residue, so every method that keeps congruence gave the same value as the complex gradient.

### Physics decides where the displacement map is cut

What if a displacement map is needed? Going once around a dislocation shifts the displacement by $\mathbf{b}$, so the moment the displacement is written down as numbers, a line of discontinuity appears somewhere. Where that line lies is decided by physics, namely which part of the crystal has slipped, and the diffraction data carry no such information. The place an unwrapping algorithm picks is merely computational convenience. If the glide plane is known from crystallography, the cut should be placed there on purpose. In this experiment the offset region was then 0 %.

## 4. How can spurious vortices made by the reconstruction be told apart?

A residue is not always physics. A failed reconstruction also makes vortices. We reran the near-field experiment of post 17 with the strong diffuser (phase amplitude π rad), 16 scan positions and an unknown probe, five seeds per start. Starting from a flat disc the reconstruction fails (specimen error 0.30–0.31), and starting from the true probe mixed with 0.5 rad it succeeds (0.026–0.027). The true specimen has no residues. Its amplitude is 0.6–1.0 and its phase spans 1.48 rad.

<img src="/assets/img/posts/ptycho-phase-unwrapping/en/fig6-fake-vortex.png" alt="Residue positions of the failed seeds over the true specimen, phases of failed and successful reconstructions, and close-ups of the phase and amplitude of a spurious vortex pair and of the dislocation core" width="950">
_Fig 6. Spurious vortices from near-field reconstructions and a real vortex from a Bragg reconstruction. (a) overlays the residue positions of the five failed seeds on the true specimen, and (b) and (c) are the failed and the successful reconstruction of seed 1. Below are 24×24-pixel close-ups of the phase and amplitude of the spurious pair at the top left of (b) and of the dislocation core. The circles are residues._

The successful reconstructions have zero residues for all five seeds. The failed ones have 3–6 per seed, 24 in all. They look different from real ones.

Their positions change from seed to seed (Fig 6a). All lie within 12 pixels of the edge of the field of view, but none appears twice in the same place. The dislocation residue was found within 2 pixels of the core in all six Bragg reconstructions, three seeds each with the probe known and unknown.

They come in tight pairs. Of the 24, 23 have a partner of opposite sign within one pixel. The remaining one sits alone right next to the border, so its partner is probably outside the field of view. The residue of a dislocation sits alone inside the crystal. A loop enclosing both members of a tight pair has zero winding. The phase the measurement left undetermined has merely twisted over a couple of pixels.

The data residual is high. Failed reconstructions have residuals of 0.10–0.11, successful ones 0.010–0.011. As seen in post 17, failure shows up in the residual. The Bragg reconstruction with the dislocation had a residual of 0.034–0.035 with a known probe, at the noise floor.

They disagree with physics. A real dislocation vanishes in reflections with $$\mathbf{G}\cdot\mathbf{b} = 0$$ and appears in the same place, regardless of seed, in parallel reflections. A residue that does not follow this rule deserves suspicion.

The amplitude is a weak clue. At the spurious vortices the amplitude, divided by the median, is 0.14–0.56, below the minimum of the true specimen measured the same way (0.81). The reconstruction has made a dip in the amplitude that is not in the data. But a failed reconstruction also has many low-amplitude pixels elsewhere (Fig 6e). And the amplitude at a real vortex varies too. The crystal in this simulation is defined on pixels, so the winding happens between pixels, and the reconstructed amplitude at the dislocation core did not drop below 0.98 of the median. A real wave field is continuous, so a loop with winding must contain a point of zero amplitude, because there has to be a point where the phase is undefined. In a measurement with finite resolution, the core of a real dislocation may therefore look dark as well. The amplitude alone cannot settle the question.

## Summary

With residues present, an unwrapping method cannot create information; it only chooses where to put the error. Path methods gather the error on cut lines as 2π steps and leave the rest exact. Least squares gives up congruence and spreads the error widely. In the test field with a vortex pair, Goldstein gave 1×10⁻¹⁵ rad because its cut matched the true jump, and least squares gave 0.91 rad.

For the thick tomography specimen, ptychography delivered accurate wrapped values (median projection error 0.0087). All the difficulty lay in the unwrapping. The air gives every row a reference, so row-wise 1D unwrapping did best (volume error 0.285), while 2D methods spread the wrong angles because of the residues at layer boundaries. Choosing the 2π from the reprojection and redoing the alignment in each iteration brought the error down to 0.152, close to the 0.132 obtained with 2π chosen from the truth. The steepest angles, 0° and 90°, remained to the end.

In the phase of a dislocation the residue is physics. For strain, the complex gradient without unwrapping reached the error floor of the reconstruction ((1.7–1.8)×10⁻⁵), while unwrapping with Goldstein and then differentiating blew up to 1.1×10⁻³ at the cut. The method used in post 17 was the right answer. The spurious vortices made by failed reconstructions appeared at seed-dependent places, in tight pairs, in reconstructions with high residuals.

So the answer to the title question is this. If you need a quantity that sums the phase, like thickness or displacement, unwrap it. Use the references the measurement provides separately, such as the air and the other angles, and let physics decide where the discontinuity goes. If you need a quantity that differentiates the phase, like strain, leave it wrapped. And before unwrapping, first decide whether a residue belongs to the specimen or to the reconstruction.

## Closing Part Two

With [post 11](/posts/ptycho-experimental-fpm/), Part Two moved on to public measured data. The first question was what to trust a reconstruction on when there is no ground truth to compare with. Post 11 answered with the data residual and its floor, the limits set by the apparatus, and a second reference from outside the reconstruction. [Post 12](/posts/ptycho-experimental-cpm/) traced why the same settings collapse for some seeds to the scale of the starting point. [Post 13](/posts/ptycho-experimental-distance-layers/) asked how well the data fix the distance and the layer spacing, and [post 14](/posts/ptycho-experimental-multispectral/) separated patterns that mix several wavelengths, one wavelength at a time. [Post 15](/posts/ptycho-electron-4dstem/) used electrons to see columns of oxygen atoms, and [post 16](/posts/ptycho-deep-learning-4dstem/) measured how far a neural network can stand in for iterative reconstruction. [Post 17](/posts/ptycho-near-field-tomography-bragg/) changed the measurement geometry to see a wide field, the third dimension and the strain of a lattice, and this post dealt with the wrapped phase all of them deliver.

One question ran through all of Part Two: what do the data determine, and what do they not? The constant and ramp of the phase, the translation of the specimen, the scale shared between probe and specimen, and uniform strain were not determined by the data. This post added two more to the list: the 2π where residues are present, and the line of discontinuity around a dislocation. Knowing what is not determined lets us choose what to fill it with. The air, consistency between angles, a separately measured diffraction angle and crystallography were the materials. Knowing what is determined makes failure visible. The residual, agreement between seeds and agreement with physical law exposed failures.

In [post 1](/posts/ptycho-computational-imaging-inverse-problem/), this series started from the inverse problem of undoing a blurred photograph. Eighteen posts later the shape of the question is the same. What did the measurement keep, and what did it erase? What filled in what was erased? Ptychography was a way of answering that question with the redundancy of overlap. The series ends here.

## References

- K. Itoh, "[Analysis of the phase unwrapping algorithm](https://doi.org/10.1364/AO.21.002470)," *Applied Optics* 21(14), 2470 (1982). The condition for 1D unwrapping (neighbour differences must stay below π).
- R. M. Goldstein, H. A. Zebker, C. L. Werner, "[Satellite radar interferometry: Two-dimensional phase unwrapping](https://doi.org/10.1029/RS023i004p00713)," *Radio Science* 23(4), 713–720 (1988). Residues and branch cuts.
- D. C. Ghiglia, L. A. Romero, "[Robust two-dimensional weighted and unweighted phase unwrapping that uses fast transforms and iterative methods](https://doi.org/10.1364/JOSAA.11.000107)," *Journal of the Optical Society of America A* 11(1), 107 (1994). Least-squares unwrapping solved by cosine transforms and iteration.
- M. A. Herráez, D. R. Burton, M. J. Lalor, M. A. Gdeisat, "[Fast two-dimensional phase-unwrapping algorithm based on sorting by reliability following a noncontinuous path](https://doi.org/10.1364/AO.41.007437)," *Applied Optics* 41(35), 7437 (2002). Reliability-ordered unwrapping, the method behind `unwrap_phase` in scikit-image.
- M. Costantini, "[A novel phase unwrapping method based on network programming](https://doi.org/10.1109/36.673674)," *IEEE Transactions on Geoscience and Remote Sensing* 36(3), 813–821 (1998). Minimum cost flow unwrapping.
- M. Guizar-Sicairos, A. Diaz, M. Holler, M. S. Lucas et al., "[Phase tomography from x-ray coherent diffractive imaging projections](https://doi.org/10.1364/OE.19.021345)," *Optics Express* 19(22), 21345 (2011). The alignment procedure of phase tomography, and reconstruction from projections known only modulo 2π.
- I. Robinson, R. Harder, "[Coherent X-ray diffraction imaging of strain at the nanoscale](https://doi.org/10.1038/nmat2400)," *Nature Materials* 8, 291–298 (2009). The relation between the phase of Bragg coherent diffraction and displacement.
- Code: `_code/ptycho-phase-unwrapping/` in the repository (unwrap18.py, test18.py, tomo18.py, bragg18.py, vortex18.py, results18.py, verify_post18.py, generate_figures.py). It imports `_code/ptycho-near-field-tomography-bragg/` from post 17.
