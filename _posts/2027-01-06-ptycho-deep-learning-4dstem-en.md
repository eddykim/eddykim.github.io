---
layout: post
title: "Computational Imaging and Ptychography 16 — Can a Trained Neural Network Replace Iterative Reconstruction?"
date: 2027-01-06 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ptycho-deep-learning-4dstem/
page_id: ptycho-deep-learning-4dstem
categories: [Computation, Computational Imaging]
tags: [ptychography, deep-learning, 4d-stem, electron-microscopy, phase-retrieval]
description: "We run AIRPI, a network that maps 4D-STEM patterns straight to phase, on measured and synthetic data and compare it with iterative reconstruction."
math: true
---

In [post 15](/posts/ptycho-electron-4dstem/) we solved measured 4D-STEM data of SrTiO₃ (STO) by iterative reconstruction and saw even the oxygen columns. We got there, but it took a lot of work. The detector scale, the scan step and the rotation had to be measured again from the data. The defocus was found with SSB, and the number of iterations before stopping was set with a separate synthetic data set. For someone at the microscope who wants to see the sample while moving it around, that is a long road.

The paper by Friedrich and co-workers that released those data took another road. They trained a neural network in advance on hundreds of thousands of sets of computed diffraction patterns, so that a measured pattern goes in and the phase comes straight out. There are no iterations and no stopping point to choose. The paper calls the method AIRPI and released the trained weights and the code.

This post runs that network on the same data as post 15. It asks three questions. Does the released network show as much on the measured data as iterative reconstruction? On synthetic data with a known truth, where do the two methods part ways? And when the network is wrong, how is it wrong?

## 1. What does a neural network learn in the phase problem?

How does learning differ from iterative reconstruction? The unknowns are different. Iterative reconstruction takes one data set and adjusts the object $O$. It moves $O$ until, at every scan position $\mathbf{R}$, the intensity from the model matches the measured intensity $$I_{\mathbf{R}}$$.

$$
\hat{O} = \arg\min_{O} \sum_{\mathbf{R}} \left\lVert \sqrt{I_{\mathbf{R}}} - \left\lvert \mathcal{F}\!\left[ P_{\mathbf{R}}\, O \right] \right\rvert \right\rVert^2
$$

This is the equation we solved by automatic differentiation in [post 9](/posts/ptycho-autodiff-multislice/). For a new object it is solved again from scratch.

Learning does not solve for one object. It prepares many pairs $$(O_n, I_n)$$ of known objects and their patterns, and adjusts the weights $\theta$ of a function $$f_\theta$$ that takes a pattern and returns an object.

$$
\hat{\theta} = \arg\min_{\theta} \sum_{n} \left\lVert f_\theta(I_n) - O_n \right\rVert^2
$$

Once trained, new data need a single evaluation $$\hat{O} = f_{\hat\theta}(I)$$. The machinery of differentiating a loss with respect to the unknowns and descending is the same as in post 9. What changed is what we treat as unknown and what we sum over.

What follows from this difference? Two things. One is that the cost moves to the front. Training is paid once and is expensive; the evaluations after it are cheap. The other matters more. Where the data alone do not fix the answer, the training samples fill the gap. A function that minimizes the squared error over many samples returns the average of the objects that could have produced the same pattern. When the noise is large, many objects could have produced the same pattern, and the network's answer is pulled towards objects that were common in training. The training data are a **prior**. In iterative reconstruction a person supplied this through a regularization term or the number of iterations.

Think of taking down speech you can barely hear. A listener uses both the sound and the words they know. When the sound is clear they write what they hear; when it is muddy they fill in with familiar words. That is why one can take dictation in a noisy room. The cost is that an unfamiliar name tends to be written down as a familiar word. Sections 4 and 5 of this post measure these two sides in turn.

Where does learning enter computational imaging? In roughly three places (Fig 1, top).

- End to end: measured intensities go in and the image comes out. Sinha and co-workers recovered phase objects this way in a lensless setup (2017). PtychoNN by Cherukara and co-workers produced amplitude and phase patches from single X-ray ptychography patterns (2020).
- Refining a physics result: a physics formula produces a rough image first, and the network removes only the errors left in it. Rivenson and co-workers removed the twin image with a network after back-propagating a hologram to the object plane (2018). Jin and co-workers put a network after filtered back-projection in tomography (2017).
- Unrolled iteration: a few updates of an iterative algorithm are unrolled into the layers of a network, and only the parts that play the role of step size or regularization are learned. Each update still uses the forward model.

Further down the list, more of the physics model remains and less has to be learned. The reviews by Barbastathis and co-workers (2019) and by Wang and co-workers (2024) sort out these branches.

<img src="/assets/img/posts/ptycho-deep-learning-4dstem/en/fig1-airpi.png" alt="Diagram of the three places where learning enters, and the AIRPI pipeline: 3×3 neighbouring patterns, U-Net, phase patch, stitched image" width="950">
_Fig 1. The three places where learning enters computational imaging (top) and the AIRPI pipeline (bottom). In the third panel at the bottom the orange line is where the probe intensity falls to a tenth of its maximum, and the fourth panel is the phase obtained by summing 3600 patches of the measured STO data._

## 2. How does AIRPI split the problem?

Can a single pattern determine the phase? It cannot. A single intensity has lost its phase ([post 2](/posts/ptycho-phase-problem-iterative-retrieval/)), and ptychography recovers it from the overlap between neighbouring positions ([post 3](/posts/ptycho-overlap-pie-epie/)). AIRPI also uses overlap. It does not look at the whole data set, however, only at the nine patterns of a 3×3 block of neighbouring positions. When the scan step is smaller than the probe, these nine are measurements of the same place, each illuminated slightly off from the others.

The pipeline is shown at the bottom of Fig 1. The nine patterns and the amplitude and phase of the probe go into a convolutional network of U-Net form. It has 2.14 million weights. The network returns the exit wave at the central position on 64×64 pixels. Dividing it by the probe gives a patch of the transmission function at that point. This is the approximation of section 1 of post 15, which treats the sample as a thin phase object. Adding the patches in place, each weighted by the probe intensity, makes the image. The probe carries intensity over little more than 1 Å (Fig 1, bottom third), so each patch contributes about that much area to the image.

What does this split buy? Each position is computed on its own, so there is no need to wait for the scan to finish. Patches can be added as the patterns arrive, and the whole data set never has to sit in memory. This live viewing is the use the paper puts forward. Seen from the other side, the network looks at only nine patterns at a time. It cannot use long-range regularities, such as how the lattice runs across the whole field of view. This point returns in section 5.

What was the network trained on? According to the table in the paper, 126,335 structures taken from a crystal structure database (Materials Project) were used to make 742,688 samples. They were computed by multislice with thermal vibrations. The conditions span twelve accelerating voltages from 30 to 300 kV, convergence semi-angles of 5–30 mrad, and doses from 3 to 3×10⁹ electrons per pattern. The samples are thinner than 30 Å. Keep this last condition in mind.

How was the code run? We ran the released TensorFlow code and weights as they are. To run many tests quickly on a GPU, we rewrote the forward pass that reads the same weights in PyTorch. The patches from the two agreed to within a relative error of 2×10⁻⁶. All AIRPI results below come from these weights.

### Three things must be set before the data go in

In post 15 the scale, step and rotation were fixed before the reconstruction. Does a network make that work go away? It does not. It changes form.

The first is the intensity scale. The network does not take electron counts as they are. It raises them to the power 0.1 and then standardizes each block of nine patterns to zero mean and unit standard deviation. The power 0.1 compresses large values: one electron becomes 1, seven become 1.21, and zero stays zero. The two left panels of Fig 2 show the pattern before and after. The input becomes closer to a map of whether an electron arrived than of how many arrived. Because of the standardization, the absolute dose is invisible to the network.

<img src="/assets/img/posts/ptycho-deep-learning-4dstem/en/fig2-input.png" alt="A measured diffraction pattern and its form at the network input, correlation with truth for eight detector orientations, and measured phase stitched with two step values" width="950">
_Fig 2. One measured pattern and the standardized input after the 0.1 power (left two), the correlation with truth on synthetic data for eight detector orientations (centre), and the AIRPI phase of the measured STO data stitched with steps of 0.1818 Å and 0.359 Å (right two)._

The second is the detector orientation. In post 15 we measured the rotation between scan axes and detector axes as 178.5°. The network has no input for a rotation angle. The patterns must arrive in the same orientation as in training. The measured STO data are the data used in the released example, so we followed the example's settings. For our own synthetic data the orientation had to be found. We tried all eight ways of rotating and flipping the patterns. The correlation with truth was 0.92 for one of them and 0.61–0.78 for the rest (Fig 2, centre). The correlation for a wrong orientation is not zero. The image itself does not tell you that the orientation is wrong.

The third is the step. The step is not an input to the network. It is used only to decide where each patch is placed. The released example sets the step of these data to 0.1818 Å, and the paper gives 0.185 Å. The value measured from the lattice in post 15 is 0.359 Å. The right two panels of Fig 2 are stitched with each value. The 0.1818 Å image is smoother and looks better.

Can the image tell us which is right? We checked on synthetic data with a known truth. The abTEM synthetic data of post 15 (STO 1.2 nm, true step 0.355 Å, 281 electrons per pattern) were stitched with the true step and with half of it. Besides the correlation with truth we measured the slope from regressing the reconstructed phase on the truth. The slope tests whether the size of the phase is also right.

| Step used for stitching | Correlation with truth | Slope | Fraction of high spatial frequencies |
|---|---|---|---|
| True (0.355 Å) | 0.888 | 1.00 | 4.7 % |
| Half (0.178 Å) | 0.803 | 0.58 | 1.8 % |

With half the step the image becomes smoother, but the correlation drops and the size of the phase shrinks to 0.58 of the truth. The fraction of high spatial frequencies is the share of the image's Fourier power above 0.25 cycles per pixel. With a smaller step the patches become twice as large relative to the spacing at which they are placed. Neighbouring patches are added out of register, and the averaging smooths the image. An image that looks good is not necessarily a correct one. This post uses 0.359 Å.

## 3. What does the released network show on the measured STO data?

What settings did we use? Only the step was changed to 0.359 Å; everything else follows the released example. The probe, as in the example, is an aperture probe with almost no aberrations, scaled by measuring the disc radius in the mean diffraction pattern. The aberrations found in post 15 were not included. Fig 3 sets the result beside the iterative reconstruction and SSB of post 15.

<img src="/assets/img/posts/ptycho-deep-learning-4dstem/en/fig3-real.png" alt="Iterative, SSB and AIRPI phases of the measured STO data and the unit-cell average of each" width="950">
_Fig 3. The phase of the measured STO data from iterative reconstruction, SSB and AIRPI (top) and the average of each folded into one unit cell (bottom, tiled 2×2). Circles are cation columns, squares oxygen columns, and crosses sites without atoms._

The AIRPI phase (Fig 3, top right) is the smoothest of the three. The columns are round and the background is even. Are the oxygen columns visible? We used the same measure as in post 15. For each column site we take the mean phase within a radius of 0.4 Å, and compare the difference between oxygen sites and sites without atoms with its standard error.

| Reconstruction | Cation − empty (rad) | Oxygen − empty (rad) | Oxygen − empty / standard error | Sr − TiO / standard error |
|---|---|---|---|---|
| Iterative, 20 iterations (post 15) | 0.794 | 0.454 | 21.1 | 0.70 |
| SSB (post 15) | 0.299 | 0.153 | 10.0 | 1.43 |
| AIRPI, step 0.359 Å | 0.470 | 0.219 | 13.2 | 0.27 |
| AIRPI, step 0.1818 Å | 0.371 | 0.100 | 8.8 | 0.43 |

In AIRPI too the oxygen sites are higher than the empty sites. At 13.2 times the standard error this is clearer than SSB (10.0) and short of iterative reconstruction (21.1). With a step of 0.1818 Å it drops to 8.8. AIRPI could not separate the Sr and TiO columns either (0.27).

Can the size of the phase be trusted? Cation − empty is 0.47 rad for AIRPI, 0.79 rad for iterative reconstruction and 0.30 rad for SSB. All three differ, and the measurement has no truth. The paper attached a caveat to this sample. Being a lamella cut by a focused ion beam, it is likely to be well beyond the 3 nm thickness of the training data, and the paper notes that results for such samples may not be quantitatively accurate. The verdict on the size is left to the synthetic data of section 4.

How much time was saved? On the same GPU, solving the 3600 patterns took 1.4 s with AIRPI and 2.4 s with 20 iterations of post 15. The released code on a CPU takes 17 s. For data of this size the difference in computing time is small. The difference lies before that. Iterative reconstruction needed a separate synthetic test to find the aberrations and set the number of iterations. The network needs only the three settings of the previous section, and it can produce patches before the scan has finished.

## 4. On synthetic data with a known truth, where does it part from iterative reconstruction?

On measured data we cannot say which image is closer to the truth. We reuse the abTEM synthetic data of post 15. They match the measurement in 300 kV, a convergence semi-angle of 20.2 mrad, a step of 0.355 Å and the 56×56 measured region, and they are multislice calculations with thermal vibrations. The detector orientation was set as in the measurement. We vary the dose and the thickness one at a time.

### At low dose the network leads

At a thickness of 1.2 nm the number of electrons per pattern was varied from 30 to 100,000. Iterative reconstruction ran for 20 iterations with $\beta$ = 0.3, as in post 15. The noise is averaged over two seeds.

| Electrons per pattern | AIRPI | Iterative, 20 iterations | SSB |
|---|---|---|---|
| 30 | 0.794 | 0.642 | 0.474 |
| 100 | 0.871 | 0.846 | 0.681 |
| 281 | 0.888 | 0.922 | 0.824 |
| 1000 | 0.894 | 0.959 | 0.912 |
| 3000 | 0.884 | 0.973 | 0.938 |
| 10000 | 0.880 | 0.980 | 0.948 |
| 100000 | 0.880 | 0.985 | 0.951 |

<img src="/assets/img/posts/ptycho-deep-learning-4dstem/en/fig4-synth.png" alt="Truth, AIRPI and iterative images of synthetic data, correlation versus dose, fraction of zero pixels, and correlation and slope versus thickness" width="950">
_Fig 4. The truth phase of the 1.2 nm abTEM synthetic data and the AIRPI and iterative results at 30 and 281 electrons (top), correlation with truth versus dose (bottom left), the AIRPI correlation up to higher doses with the fraction of zero pixels (bottom centre), and correlation and slope versus thickness (bottom right)._

At 100 electrons or fewer AIRPI leads. At 30 electrons it is 0.79 against 0.64. Near 281 electrons, the dose of the measurement, the order flips, and above it iterative reconstruction leads. Twenty iterations were chosen for 281 electrons and may not suit 30. So we also looked at the best value within the 20 iterations: 0.648. This is not a gap that a better stopping point would close.

Why does the network hold up at low dose? For the reason of the dictation analogy in section 1. With 30 electrons the patterns do not determine the answer, and the network fills the gaps with the shape of atomic columns it saw in training. The second and third panels at the top of Fig 4 show the difference. At the same dose the iterative result is buried in noise, while AIRPI produces a lattice of round columns. In that AIRPI image, however, the oxygen columns of the truth are almost invisible. We measured the difference between oxygen sites and empty sites with the measure of section 3. It is 0.105 rad (10.6 times the standard error) at 281 electrons and 0.019 rad (2.2 times) at 30. The slope of the whole image also fell to 0.60. Filling in also means losing weak signals. Section 5 measures this separately.

### At higher dose the network stalls at 0.88

From 1000 electrons on, the AIRPI correlation stays at 0.88–0.89. Iterative reconstruction rises to 0.985. The remaining error of the network therefore does not come from noise. That is as accurate as a function obtained by training a network of fixed size on a fixed set of samples can be. Iterative reconstruction improves as the data improve, because it keeps adjusting the answer until every measured pixel is fitted.

What happens at still higher dose? Unexpectedly, it drops. The correlation of 0.880 at 100,000 electrons becomes 0.563 at a million, and 0.592 for noise-free patterns (Fig 4, bottom centre). A million is inside the training dose range. What changed? The fraction of zero pixels. At 100,000 electrons 56 % of the pixels are zero, at a million 36 %, and without noise 23 %. These 23 % lie outside the measured region. Feeding noise-free patterns with values below 1 cut to zero brings the correlation back to 0.831.

How should we read this? The power 0.1 is the clue. At 281 electrons the expected count in a dark-field pixel outside the disc is about 0.0005, so almost every dark-field pixel records zero. At a million electrons this becomes 1.7, and the dark field fills up. The power 0.1 compresses large values. The 826 counts inside the disc become 1.96, and the 1.7 counts in the dark field become 1.05. Two regions about 500 times apart in intensity enter the network only a factor of two apart. The dark field that looked empty at low dose now looks half as bright as the disc. For this sample and this geometry AIRPI relies on the dark field being empty. Whether it does so under other conditions we did not check.

### When the thickness exceeds the training range the phase is squeezed

The thickness was varied at the dose of the measurement. The iterative values are the single-slice reconstructions of post 15.

| Thickness (nm) | Truth max − min (rad) | AIRPI correlation | AIRPI slope | Iterative correlation | Iterative slope |
|---|---|---|---|---|---|
| 1.2 | 1.8 | 0.888 | 1.00 | 0.912 | 0.66 |
| 3.5 | 5.3 | 0.648 | 0.30 | 0.936 | 0.70 |
| 5.9 | 8.8 | 0.633 | 0.15 | 0.804 | 0.47 |
| 9.4 | 14.1 | 0.505 | 0.04 | 0.628 | 0.22 |
| 15.2 | 22.8 | 0.567 | 0.05 | 0.587 | 0.16 |

At 1.2 nm, inside the training range, the AIRPI slope is 1.00. It gets the size of the phase right, better than iterative reconstruction (0.66). At 3.5 nm, just past the training range, it falls to 0.30. The peaks of the truth rise to 5.3 rad, but the output of the network stays within the sizes seen in training. The single-slice model of iterative reconstruction held up to 3.5 nm. The network breaks earlier (Fig 4, bottom right).

This result changes how section 3 reads. Post 15 estimated the thickness of the measured sample at about 13 nm. At that thickness the AIRPI slope is around 0.05. The 0.47 rad of section 3 shows where the columns are, but it is not a value to be read as the size of the phase. This is the same conclusion as the caveat in the paper.

## 5. Are structures outside the training distribution erased or invented?

If the network fills gaps from its prior, what happens to structures it never saw in training? They could come out as they are, be turned into a familiar form and erased, or something that is not there could be drawn. In crystals the typical example of such structures is a defect: a vacancy where an atom is missing, a site where one element is replaced by another, or an atom wedged where none should be.

The released AIRPI alone makes this question hard to settle. We could not tell whether a result is due to the training data or to something else. So we trained networks of the same architecture ourselves on two kinds of data. The data are made with the phase object approximation. The projected potential is drawn from atomic scattering factors, multiplied by the probe and diffracted, and Poisson noise is added. 300 kV, 20.2 mrad and the 56×56 measured region match the measurement. The dose is drawn from 50–3000 electrons, the step from 0.25–0.5 Å and the defocus from ±50 Å.

- Narrow distribution: only defect-free STO. Thickness 2–8 unit cells, with random rotation and origin.
- Broad distribution: 40 % of the samples are STO in which 15 % of the columns are emptied and 15 % are replaced by other elements. The other 60 % are samples with columns of 19 elements scattered at random positions.

Each network was trained on 384,000 sets in about 17 minutes on one GPU. This is small and simple compared with the training of the released AIRPI.

The test sample is three unit cells of STO (1.2 nm) with 11 defects: four O vacancies, two Sr vacancies, three O columns wedged into sites without atoms, and two sites where Sr is replaced by La. It was scanned at 60×60 positions with a step of 0.355 Å and a defocus of 20 Å, at three doses (30, 281 and 3000 electrons) and three noise seeds each. The data were made with the same simulator as the training data. For the narrow network, the defects are the only thing it has not seen.

How do we measure how well a defect is recovered? We take the mean phase at the defect site and subtract the mean of intact sites of the same kind. This difference divided by the same difference in the truth is called the **recovered fraction**. The image is first divided by its overall slope, so that an error in the size of the whole phase is not counted. A value of 1 means the defect is fully visible; 0 means the defect site was drawn like the perfect lattice.

<img src="/assets/img/posts/ptycho-deep-learning-4dstem/en/fig5-defect.png" alt="Truth of STO with defects, reconstructions by four methods, and recovered fraction by defect type at three doses" width="950">
_Fig 5. The truth phase of STO with defects and the phases from four methods at 281 electrons (top), and the recovered fraction by defect type at three doses (bottom). Each bar is the mean over three seeds and over defects of the same type, and the error bars are standard deviations._

The results at 281 electrons are these.

| Method | Correlation with truth | O vacancy | Sr vacancy | Extra O | La substitution |
|---|---|---|---|---|---|
| Narrow-distribution net | 0.970 | 0.57 ± 0.06 | 0.90 ± 0.01 | 0.44 ± 0.21 | 0.95 ± 0.12 |
| Broad-distribution net | 0.962 | 0.34 ± 0.06 | 0.96 ± 0.01 | 0.28 ± 0.12 | 0.84 ± 0.15 |
| Released AIRPI | 0.904 | 0.67 ± 0.13 | 1.04 ± 0.02 | 0.46 ± 0.28 | 0.28 ± 0.50 |
| Iterative, 20 iterations | 0.944 | 0.98 ± 0.10 | 0.96 ± 0.03 | 0.95 ± 0.20 | 1.03 ± 0.13 |

The heavy defects are recovered by all. An Sr vacancy is a large signal that removes 0.77 rad of phase, and all four methods gave 0.90–1.04. The light defects separate them. The signal of an O vacancy is 0.22 rad. Iterative reconstruction recovered 0.98, while the two networks we trained stopped at 0.57 and 0.34. The extra O is at 0.44 and 0.28 too. The vacancies were half filled in, and the extra atoms half erased. Both were pulled towards the perfect lattice.

Yet the correlation of the whole image is higher for the two networks than for iterative reconstruction (0.97 and 0.96 against 0.94). The network images have less noise and are closer to the truth overall, and it is within that very smoothness that the light defects shrink. A good score on a whole-image measure does not mean the defects are seen well.

Did the networks draw anything that is not there? We looked at 55 sites without atoms, far from the defects. We divide the deviation of the reconstructed value from the truth by the contrast of a single O column. For the two networks the standard deviation was 0.04 and 0.06, and the largest value 0.10 and 0.17. For iterative reconstruction, because of the noise, they are 0.18 and 0.60. No atoms appeared at wrong sites. If the networks invented anything in this test, it was the atoms that filled the vacancies, that is, atoms at sites where the lattice says there should be one.

### Putting defects into training did not bring the light defects back

What did the training distribution change? Not what we expected. The narrow network never saw a vacancy, yet it recovered 0.57 of the O vacancies. The broad network, trained with vacancies, is lower at 0.34.

The reason the narrow network kept even half of the defect seems to lie in the architecture noted in section 2. The network sees only nine patterns and produces a patch of little more than 1 Å. With no way to memorize and draw in the whole lattice, it learns the relation from patterns to phase even from perfect crystals alone. Why the broad network is lower we could not establish. With a network of the same size and the same amount of training it had to learn a much broader distribution, which may have thinned its precision. One thing is clear. The expectation that putting defects into the training data would solve the problem did not hold in this test.

What does the dose change? The recovered fraction of O vacancies rises with dose. For the narrow network it is 0.26 at 30 electrons, 0.57 at 281 and 0.86 at 3000. For the broad network it is 0.17, 0.34, 0.72. This agrees with the explanation in section 1: the weaker a signal is against the noise, the more the answer is pulled towards the average. At 30 electrons iterative reconstruction gives 1.01 ± 0.52. The mean is right, but the value for any single defect cannot be trusted. The narrow network gives 0.26 ± 0.22. It scatters less but is biased to one side. At low dose the two methods are wrong in different ways.

Two more points concern the released AIRPI in this test. At 281 electrons it recovered only 0.28 of the La substitutions. At 3000 electrons its correlation fell to 0.71 and it erased the La sites altogether (−0.10). On the abTEM synthetic data of section 4 it held up to 100,000 electrons, so the patterns of this simulator are less familiar to it, but we did not find out why. At 3000 electrons the 20 iterations of iterative reconstruction also leave the O vacancies at 0.86. Twenty iterations, set for 281 electrons, seem too few at this dose, but we did not check this separately.

### The data residual did not reveal the erased defects

If a network erased a defect, its answer should disagree with the measurement. Can that catch it? We recomputed the patterns from the reconstructed phase and compared them with the measurement. At each scan position we compute the Poisson deviance $$2\sum \left[ I \ln (I/\tilde{I}) - (I - \tilde{I}) \right]$$, where $\tilde{I}$ is the computed intensity. Subtracting the deviance computed from the true phase gives what we call the excess deviance. It requires the truth, so it cannot be used on measured data; it is a test under the most favourable conditions.

At 281 electrons the deviance of the true phase is 938 per pattern on average, with a standard deviation of 43. For the narrow network the excess deviance was 1.04 far from the defects and 0.20 at positions within 1 Å of an O vacancy. For the broad network it is 1.57 and 0.28. Near the defects it is, if anything, smaller. A difference of about 1 cannot be seen in values that fluctuate by 43. This is also to be expected. Saying that a defect's signal is weak means that the defect changes the patterns only a little. Erasing it hardly raises the residual.

Large errors do show. Near the sites where the released AIRPI erased the La, the excess deviance is 24.0, seven times the 3.5 far away. A residual test can point to places that are badly wrong. It cannot point to light defects half erased at low dose.

## 6. What do we gain by starting the iterations from the network output?

The networks are fast and strong at low dose. Iterative reconstruction is faithful to the data. The simplest way to join them is to use the network output as the starting point of iterative reconstruction. We tested this on the defect sample of section 5. Starting from an empty object, from the narrow and broad networks, and from the released AIRPI, we ran 40 iterations each ($\beta$ = 0.3, known probe).

<img src="/assets/img/posts/ptycho-deep-learning-4dstem/en/fig6-hybrid.png" alt="Correlation with truth versus iteration for different starting points at three doses, and the O-vacancy recovered fraction" width="950">
_Fig 6. Correlation with truth versus iteration when iterative reconstruction of the defect sample starts from different points (left three, 30, 100 and 281 electrons), and the recovered fraction of O vacancies at 281 electrons (right). The point at iteration 0 is the network output itself._

Does the starting point survive? It does not. At 281 electrons the correlation after 40 iterations is 0.944–0.946 whatever the start, and the recovered fraction of O vacancies is 0.99–1.01 (Fig 6). The iterations move to the answer set by the data. The defects that the networks erased come back.

Does only the good come back? The noise comes back too. At 30 electrons the narrow network's output had a correlation of 0.881. Iterations started from it fall to 0.706 after 40. That is the same as the 0.703 reached from an empty start. The iterations give back exactly what the network gained by suppressing noise.

What if we stop part way? We get something in between. Starting from the narrow network's output at 281 electrons, the correlation peaks at 0.974 after 3 iterations. That is higher than both the network alone (0.969) and the iterations alone (0.946). At that point the recovered fraction of O vacancies is still low; it rises to 0.77 at 5 iterations, 0.89 at 10 and 0.97 at 20. The number of iterations acts as a dial between the prior and the data. Few iterations stay close to the network's answer, many close to the data's.

Does it save iterations? For the purpose of seeing defects it costs more. From an empty start the recovered fraction of O vacancies is already 0.97 after 5 iterations. The image is still rough, but the defect sites are not biased. From a network start it takes 20 iterations to reach the same value. The iterations are spent undoing the bias the network put in. To keep the network's prior to the end, it has to enter the equation being solved as a term, not as a starting point. Only then does it act as a regularization throughout the iterations. This post does not go that far.

## Summary

A trained network uses the same differentiation machinery as iterative reconstruction, but with different unknowns. It adjusts weights rather than the object, and as a result the training data enter as a prior. AIRPI produces a phase patch of little more than 1 Å from nine neighbouring patterns and adds the patches into an image.

Using a network did not remove the calibration. With the wrong detector orientation the correlation falls from 0.92 to 0.61–0.78. With half the step the image becomes smoother but the size of the phase becomes 0.58 of the truth. Neither is easy to tell from the image alone.

On the measured STO data AIRPI showed the oxygen columns at 13.2 times the standard error. That is above the 10.0 of SSB and below the 21.1 of iterative reconstruction. On synthetic data the dose decided. At 100 electrons per pattern or fewer the network leads, near 281 the order flips, and above that the network stalls at 0.88. At 3.5 nm, beyond the training thickness, the size of the phase was squeezed to 0.30 of the truth. The size of the phase of the measured sample cannot be read.

The networks were wrong by pulling rather than by inventing. At 281 electrons the two networks we trained had a higher whole-image correlation than iterative reconstruction, yet recovered only 0.57 and 0.34 of the O-vacancy signal. The network trained with defects did no better, and the data residual did not reveal the loss. Starting the iterations from a network output brings the defects back, but the noise comes back as well.

The answer to the title question is this. For seeing quickly, at low dose, where the columns are, a network can take the place of iterative reconstruction. For measuring the size of the phase or judging a single weak defect, it cannot. Those tasks still need iterative reconstruction, which fits the data to the end.

From post 17 on we turn to ptychography with a different measurement geometry. These include near-field ptychography, with the detector close to the sample, and ptycho-tomography, which recovers three dimensions by rotating the sample. Bragg ptychography, performed at a diffraction peak of a crystal, is also on the list.

## References

- T. Friedrich, C.-P. Yu, J. Verbeeck, S. Van Aert, "[Phase Object Reconstruction for 4D-STEM using Deep Learning](https://doi.org/10.1093/micmic/ozac002)," *Microscopy and Microanalysis* 29(1), 395–407 (2023). The paper that proposed AIRPI and released the measured STO data.
- G. Barbastathis, A. Ozcan, G. Situ, "[On the use of deep learning for computational imaging](https://doi.org/10.1364/OPTICA.6.000921)," *Optica* 6(8), 921 (2019). Review of the ways learning is used in computational imaging.
- K. Wang et al., "[On the use of deep learning for phase recovery](https://doi.org/10.1038/s41377-023-01340-x)," *Light: Science & Applications* 13, 4 (2024). Review that sorts the places where learning enters phase recovery.
- A. Sinha, J. Lee, S. Li, G. Barbastathis, "[Lensless computational imaging through deep learning](https://doi.org/10.1364/OPTICA.4.001117)," *Optica* 4(9), 1117 (2017). End-to-end learning of phase objects from intensities.
- M. J. Cherukara et al., "[AI-enabled high-resolution scanning coherent diffraction imaging](https://doi.org/10.1063/5.0013065)," *Applied Physics Letters* 117, 044103 (2020). PtychoNN for X-ray ptychography.
- Y. Rivenson, Y. Zhang, H. Günaydın, D. Teng, A. Ozcan, "[Phase recovery and holographic image reconstruction using deep learning in neural networks](https://doi.org/10.1038/lsa.2017.141)," *Light: Science & Applications* 7, 17141 (2018). Refining a back-propagated hologram with a network.
- K. H. Jin, M. T. McCann, E. Froustey, M. Unser, "[Deep Convolutional Neural Network for Inverse Problems in Imaging](https://doi.org/10.1109/TIP.2017.2713099)," *IEEE Transactions on Image Processing* 26(9), 4509–4522 (2017). A network placed after a physical inversion.
- V. Monga, Y. Li, Y. C. Eldar, "[Algorithm Unrolling: Interpretable, Efficient Deep Learning for Signal and Image Processing](https://doi.org/10.1109/MSP.2020.3016905)," *IEEE Signal Processing Magazine* 38(2), 18–44 (2021). Review of unrolling iterative algorithms into networks.
- J. Madsen, T. Susi, "[The abTEM code: transmission electron microscopy from first principles](https://doi.org/10.12688/openreseurope.13015.2)," *Open Research Europe* 1, 24 (2021). Multislice calculation of the synthetic data and the atomic scattering factors.
- Data: T. Friedrich et al., [STO_small.h5](https://zenodo.org/records/7034879) (Zenodo, doi 10.5281/zenodo.7034879, CC BY 4.0). The data are not included.
- AIRPI code and weights: [github.com/ThFriedrich/airpi](https://github.com/ThFriedrich/airpi) (GPL-3.0). Not included in this blog's repository. Only a rewritten forward pass that reads the downloaded weights is included.
- Code: `_code/ptycho-deep-learning-4dstem/` in the repository (common16.py, airpi_official16.py, export_airpi16.py, airpi_port16.py, stitch16.py, synth16.py, eval16.py, extra16.py, atoms16.py, sim16.py, train16.py, defect16.py, hybrid16.py, results16.py, verify_post16.py, generate_figures.py). It imports the code of post 15.
