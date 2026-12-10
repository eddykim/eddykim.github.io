---
title: "Optimization 5 — Can a Neural Network Replace Iterative Fitting?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/optimization-nn-regression/
page_id: optimization-nn-regression
date: 2026-09-16 20:00:00 +0900
categories: [Computation, Optimization]
tags: [optimization, neural-network, regression, inverse-problem, thin-film, python]
description: A neural network regressor is built in numpy and pitted against Levenberg-Marquardt on thin-film thickness fitting, to find where it wins, where it loses, and why losing points to its proper role.
math: true
---

[Post 4](/en/posts/optimization-global-heuristics/) ended by describing how real metrology software works. It finds the approximate position with a global search and hands the final precision to a local method such as LM (Levenberg-Marquardt). That sentence leaves a gap. Must the approximate position be found by searching at all?

Every method in posts 1 through 4 was iterative. A measured spectrum arrives, and only then does the work begin: evaluate the objective, look at the gradient, take a step, evaluate again. When the sample changes, the whole process starts over. Yet the problem solved here is the same kind every time. Given the reflectance spectrum of an Air/SiO2/Si single layer, return a thickness. If the same task repeats tens of thousands of times, could the input-output relation be learned once, so that later answers come out directly?

This post takes up that question. A neural network that maps 300 spectral points to a single thickness is implemented from scratch in numpy and measured against LM on the same terms. We look at where it wins and where it loses, and find that the losing side is what reveals the proper use of the method.

The short answer: on its own, the network loses to LM. Used as LM's starting value, however, it matches the success rate of the global searches in post 4 with 1/52 of the reflectance evaluations. Neither approach can fix model error or ambiguity. What has to change then is not the algorithm but the measurement (section 9).

The example is the same as in posts 1 through 4. Normal-incidence reflectance of a single SiO2 layer is measured at 300 points from 450 to 750 nm. The true thickness is 1490 nm, and the measurement carries Gaussian noise with a standard deviation of 0.004. The objective is half the sum of the squared differences between model and measurement, that is, of the squared residuals: $J(d) = \frac{1}{2}\sum_i r_i^2$. Three local minima sit in the 1200-1800 nm range, at 1293, 1490 and 1689 nm. A basin is the range from which a local method descends to the same minimum wherever it starts, and the basin around each minimum is 198 nm wide.

## 1. Why the landscape argument changes

Local minima were the difficulty throughout posts 1 to 4. Yet the neural network literature does not treat local minima as nearly so serious a problem. Why?

Because the number of unknowns differs. Posts 1 to 4 had a single unknown, the thickness $d$. The network built here has tens of thousands of weights. Dauphin and co-workers argued that the real obstacle in high-dimensional non-convex minimization is not local minima but saddle points. One strand of their case is a probability argument over dimension. A critical point is a point where the gradient vanishes. For it to be a local minimum, the surface must curve upward in every direction. As the dimension $N$ grows, the probability of meeting that condition in all directions falls exponentially. Saddle points, which rise in some directions and fall in others, come to dominate instead. Think of a mountain path. On a path that runs along a single line, any dip is a hollow. In a range that spreads in tens of thousands of directions, a hollow that rises on every side is far rarer than a pass that climbs one way and descends another.

Read the same argument backwards and the situation of this series appears. At $N=1$, an exact saddle point is a probability-zero event. In the landscape of posts 1 to 4, with a single unknown, every critical point is an extremum. That is why three basins caused so much trouble. Weight space is a different world. This is why, when the network is trained in this post, there is no need to worry about whether it is stuck in a local minimum.

One misreading must be avoided, though. The ambiguity of the problem does not disappear. That 1293 nm and 1490 nm produce similar spectra stays true whatever algorithm is used. In a neural network that ambiguity simply wears a face other than a local minimum. Section 8 shows that face.

## 2. Building the regressor in numpy

This series has transcribed algorithms directly rather than calling libraries. Post 3 implemented LM exactly as Algorithm 3.16 of Madsen, Nielsen and Tingleff. In the same way, the forward pass, backpropagation and Adam are written in numpy here, following the equations of the original papers. A fully connected network needs less machinery than one might expect.

Start with the training data. This is where the problem shows its peculiarity: the forward model is free. The forward model is the physical model that computes a spectrum from a thickness, and here it is one line of Airy formula. So any thickness can be put in, and spectra can be generated in any quantity. This is the opposite of ordinary machine learning, where collecting data is the most expensive step. Eight thousand thicknesses were drawn uniformly from $[1200, 1800]$ nm and their spectra synthesized.

```python
rng = np.random.default_rng(0)
d = rng.uniform(1200.0, 1800.0, size=8000)                # labels
X = np.stack([reflectance(x, wavelength_nm) for x in d])  # inputs, (8000, 300)
```

The network is plain: 300 inputs, 256 hidden units with tanh, one output. Weights follow the normalized initialization of Glorot and Bengio. For a layer with input and output counts $n_\text{in}, n_\text{out}$, the weights are drawn from

$$W \sim U\left[-\sqrt{\frac{6}{n_\text{in}+n_\text{out}}},\ +\sqrt{\frac{6}{n_\text{in}+n_\text{out}}}\right]$$

In other words, the width of the weights is chosen so that the variance of signals and gradients neither grows nor shrinks from layer to layer.

The optimizer is Adam. Algorithm 1 of the paper is pseudocode and transcribes directly. It accumulates the first and second moments of the gradient, $m, v$, as exponential moving averages, corrects their bias, and divides. That is all.

```python
self._t += 1
m = b1 * m + (1 - b1) * grad
v = b2 * v + (1 - b2) * grad ** 2
W -= lr * (m / (1 - b1 ** self._t)) / (np.sqrt(v / (1 - b2 ** self._t)) + eps)
```

One thing needs care. Input reflectances lie between 0.09 and 0.35, while output thicknesses lie between 1200 and 1800. Without normalizing inputs and outputs of such different sizes, the network does not train at all. Inputs were standardized per wavelength point, and outputs were mapped linearly to $[-1,1]$ for training and mapped back afterwards. The full implementation is in [`_code/optimization-nn-regression/`](https://github.com/eddykim/eddykim.github.io/tree/main/_code/optimization-nn-regression).

### A bigger network is not a better one

Three architectures were trained on the same data for 600 epochs each. The table gives the values after restoring the weights from the epoch with the lowest validation root-mean-square error (RMSE).

| Architecture | Validation RMSE (restored to best epoch) |
| --- | ---: |
| 300 - 128 - 1 | 0.750 nm |
| 300 - 256 - 1 | 0.554 nm |
| 300 - 256 - 128 - 1 | 0.755 nm |

Two things stand out.

First, one hidden layer did better than two (0.554 against 0.755 nm). Lee and Jin reached a conclusion in the same direction when they validated neural thickness measurement against certified reference materials. Configurations with more nodes and more hidden layers drifted further from the certified values. The authors attributed this to overfitting to idealized synthetic spectra.

Second, training longer makes it worse. The 300-256-1 network had its lowest validation error at epoch 217 and got worse after that. Run to the full 600 epochs, its validation RMSE slips back to twice the best value (0.554 to 1.10 nm). Both differences are far below the ±99 nm needed to pick a basin (section 4). Where the last nanometre is at stake, however, they cannot be ignored.

The remedy for this was written down thirty years ago. In 1994, Fried and Masa described the same behaviour while pre-evaluating spectroscopic ellipsometry data with a neural network. Training error keeps falling while test error starts to rise past some point, so the network must be tested periodically on unfamiliar data during training to find the optimum. Every experiment below restores the weights from the epoch of lowest validation error.

## 3. Is the network more accurate than LM (Levenberg-Marquardt)?

The short answer is no. The trained network was given the measured spectrum of the 1490 nm sample, and LM was run on the same data.

| Method | Estimated thickness (nm) | Error (nm) | Final $J$ | Iterations |
| --- | ---: | ---: | ---: | ---: |
| Network | 1490.403 | +0.403 | 2.488e-03 | – |
| LM ($d_0=1480$) | 1490.122 | +0.122 | 2.386e-03 | 4 |
| LM ($d_0=1300$) | 1293.125 | −196.875 | 8.670e-01 | 30 |

LM is more than three times as accurate. The last row is the failure already seen in post 3. When the starting value lies in a neighbouring basin, LM cannot get out.

Accuracy and precision have to be separated here. Suppose the same 1490 nm sample is measured 50 times, with only the noise drawn afresh at the same size each time, and the values each method returns are collected. How far their mean lies from the true value is the accuracy (error). How widely they spread is the precision (scatter). A network's result also depends on its training seed and architecture. So six networks were trained, two architectures (300-256-1 and 300-256-128-1) with three seeds each, and the results are given as a range.

| Method | Error (nm) | Scatter, standard deviation (nm) |
| --- | ---: | ---: |
| Network (2 architectures × 3 seeds) | −0.98 to +0.33 | 0.10 to 2.68 |
| LM | +0.001 | 0.081 |

LM has no training seed, so it takes a single row. The network is worse than LM in both error and scatter. What really stands out, though, is that the scatter swings by a factor of 26 across networks. Changing only the seed within one architecture gives a difference of up to 17 times. Worse, the validation RMSE does not reveal this scatter. A network with a validation RMSE of 0.34 nm scattered by 1.72 nm, while one at 0.53 nm scattered by 0.10 nm.

A good aggregate metric does not guarantee the reliability of each individual sample. Validation RMSE is an average over thousands of cases, while what we want to know is the thickness of this one wafer. The two can disagree. So when choosing a network, do not look at validation RMSE alone. Separately measure the scatter of one representative sample measured repeatedly with only the noise changed.

Stopping here, the conclusion would be that neural networks are useless. But only half the picture has been seen.

## 4. Except that LM is wrong two times out of three

The comparison in section 3 carried a hidden assumption. LM was handed a good starting value, $d_0=1480$, for free. Without knowing that the answer is 1490, how would anyone choose 1480?

Starting values were drawn at random from $[1200, 1800]$, and this was repeated 100 times. The conditions in the table follow the structure of the table Fried and Masa used.

| Condition | Success rate | Median \|error\| (nm) | Mean iterations |
| --- | ---: | ---: | ---: |
| (a) Network alone | 100 % | 0.930 | – |
| (b) Network → LM | 100 % | 0.060 | 6.6 |
| (c) Random start → LM | 37 % | 196.873 | 22.8 |
| (d) $d_0=1300$ → LM | 0 % | 196.945 | 29.8 |

"Success" is defined as in post 4: reaching within 5 nm of the global minimum.

The picture inverts. LM from a random start returns the wrong answer about two times in three. The figure of 37 % is almost the same as the 36 % seen in post 4. It is roughly the fraction of the search range (600 nm) taken up by the basin width (198 nm). The error on failure is consistently about 197 nm. An entire basin was chosen wrongly.

LM seeded with the network's output, on the other hand, succeeds every time. Its median error of 0.060 nm is 15 times smaller than that of the network alone (0.930 nm). The network cannot give an accurate answer, but it picks the right basin reliably. And the precision needed to pick a basin is ±99 nm, half the basin width of 198 nm.

The weaknesses found in section 3 were an untrustworthy last nanometre and a scatter that swings by a factor of 26 from network to network. They do not matter here, because the precision required is tens of nanometres. An unreliable tool has been given a job where unreliability is acceptable.

This is exactly the conclusion Fried and Masa drew. Neural pre-evaluation is neither more accurate nor more precise than ordinary multiparameter fitting. But it gives a very good estimate of the initial parameters for the subsequent regression, which makes the time-consuming grid search unnecessary. In their problem, an initial thickness off by only 50 nm from the true value was enough to fall into a false minimum.

## 5. Compared with global search, what does it cost?

But post 4 already solved the basin problem. Simulated annealing and Basin-Hopping never failed in post 4's 50 trials. Basin-Hopping is a global search that repeats local optimization many times and jumps between basins. In the 100 trials here, under changed conditions, their success rates are 93 % and 99 %. If the network also reaches 100 %, nothing new seems to have been gained.

By success rate alone, that is so. The difference lies in cost.

A fair measurement needs a better yardstick than wall-clock time. So the number of forward-model evaluations was counted, which does not depend on implementation or hardware. How many times the Airy formula was called is a property of the algorithm, not of the implementation.

<img src="/assets/img/posts/optimization-nn-regression/en/fig1-success-vs-cost.png" alt="Success rate and per-sample cost" width="600">
_Fig 1. Success rate by method (bars, left axis) and forward-model calls per sample (dashed line, right log axis) over 100 random starts. Network → LM has the highest success rate and the fewest calls._

| Method | Success rate | Forward-model calls / sample | Time / sample |
| --- | ---: | ---: | ---: |
| Single LM (random start) | 37 % | 119 | 1.03 ms |
| Simulated annealing | 93 % | 301 | 2.96 ms |
| Basin-Hopping | 99 % | 1,806 | 15.85 ms |
| Network → LM | 100 % | 35 | 0.34 ms |

In Fig 1 the bars give the success rate and the dashed line the forward-model calls per sample. The bars for simulated annealing, Basin-Hopping and network → LM are similar in height. The dashed line, however, is lowest for network → LM.

The network does not beat Basin-Hopping on success rate. It only does the same job with 1/52 of the forward-model calls and 1/47 of the time. That is the real place of the method that "lost" in section 3.

It is not free, of course. Generating 8,000 training spectra costs 8,000 forward-model calls, and Adam training takes 31 seconds. How many samples it takes to recover this one-time cost depends on the yardstick.

| Yardstick | vs Simulated annealing | vs Basin-Hopping |
| --- | ---: | ---: |
| Forward-model calls | 30.1 samples | 4.5 samples |
| Wall clock (including 31 s of training) | 11,790 samples | 2,008 samples |

The two numbers differ so much because the forward model in this example, one line of Airy formula, is very cheap. Recovering 31 seconds of training through saved reflectance evaluations takes 2,000 samples. Put differently, this example is the case least favourable to a neural network. Some problems, such as rigorous coupled-wave analysis (RCWA), take seconds per forward evaluation. Others, such as transfer-matrix calculations for multilayers of 200 or more layers, take tens of milliseconds. In such problems the call-count yardstick governs, and the cost is recovered much sooner. Kwak and Kim make the same point in their review of semiconductor multilayer metrology, noting that the computation time of machine learning does not grow in proportion to the number of layers.

To check this against your own problem, one yardstick is enough. Dividing the 31 seconds of training by the 8,000 training spectra gives about 4 ms. If one forward evaluation costs more than that, the training time is buried in the cost of generating the data. Keeping the call counts of this example (35 against 1,806) and changing only the cost of a forward evaluation, the number of samples needed to recover the cost against Basin-Hopping is 22 at 1 ms per evaluation, 9 at 4 ms, 6 at 10 ms and 4.5 at 1 s.

## 6. When training and measurement disagree, does the residual tell?

So far the training data and the measurement have come from the same distribution. What happens when they differ? They were made to differ in three ways.

Whether a self-check works was examined at the same time. Unlike LM, the network has no internal signal such as a residual. But the forward model is free, so the predicted thickness can be put back into the Airy formula and the residual recomputed. Let us see whether that residual reports the problem.

<img src="/assets/img/posts/optimization-nn-regression/en/fig2-residual-alarm.png" alt="What recomputing the residual does and does not reveal" width="600">
_Fig 2. Residual $J$ recomputed by feeding the predicted thickness back through the Airy formula (multiple of the normal measurement, log axis), with the thickness error, for four cases. Extrapolation raises the residual 1,130-fold, model error only 4.4-fold._

| Case | Network error | Recomputed residual $J$ | Network → LM error |
| --- | ---: | ---: | ---: |
| (a) Outside training range (2000 nm) | −382.3 nm | 1,130× baseline | −469.5 nm |
| (b) 5× noise (std 0.02) | +1.5 nm | 23× | +0.6 nm |
| (c) Model error ($n_1$=1.50) | +40.9 nm | 4.4× | +40.9 nm |

The three cases are entirely different in character.

(a) Extrapolation fails badly, but the residual reports it loudly. Given a 2000 nm sample from outside the training range $[1200,1800]$, the network returns 1617.7 nm. The value is not pinned to the range boundary at 1800 either. It is an arbitrary value inside the range. This is exactly what Fried and Masa stated firmly: a network extrapolates poorly, so the training data must cover the entire expected input space. Fortunately the residual jumps to 1,130 times the baseline, so the problem is visible at once.

(b) The noise mismatch was tolerated, contrary to expectation. Even with five times the noise of the reference measurement (0.004 to 0.02), the error was only 1.5 nm. The author had listed this as a failure mode while preparing this post, but in practice it did almost no harm. The likely reason is that the noise scatters randomly over the whole spectrum and does not systematically damage the positions of the interference fringes that set the thickness.

(c) Model error deceives both methods equally. This is the most important result. The spectrum of a film whose SiO2 index is actually 1.50 was given to both methods, which assume an index of 1.46. The network is off by +40.87 nm and LM by +40.91 nm. The two answers agree to within 0.04 nm, and both are wrong by 41 nm. The residual, moreover, rises only to 4.4 times the baseline. Next to the 1,130 times of extrapolation, it hardly deserves to be called an alarm.

How small 4.4 times is becomes clear from how the residual is tied to the noise. If the residual is noise alone, $J = \frac{1}{2}\sum_i r_i^2 \approx \frac{1}{2}N\sigma^2 = \frac{1}{2} \times 300 \times 0.004^2 = 0.0024$. This uses 300 wavelength points and a noise standard deviation of 0.004, and the baseline of the normal measurement (0.0025) is this value. The residual multiple therefore reads as a multiple of the noise variance. Raising the noise fivefold multiplies the variance by 25, so 25 times is expected, and 23 times was observed. A model error at 4.4 times is then indistinguishable from noise grown by $\sqrt{4.4} \approx 2.1$ times. On the log axis of Fig 2, too, only the extrapolation bar rises three orders of magnitude above the baseline. Fivefold noise and model error stay within one or two. The residual multiple alone cannot tell model error from "today's measurement is a bit noisy."

Post 3 showed Gauss-Newton collapsing and LM rescuing it when the refractive index was wrongly assumed to be 1.02. There the difference between algorithms decided the outcome. Here it does not. When the forward model itself is wrong, every method that uses it is wrong in the same direction by the same amount. The network inherits the same wrong physics through its training data, and LM through its fitting model.

So the contrast "the network has no self-check and LM does" is only half true. Recomputing the residual catches a shift in distribution but largely misses model error. That is a blind spot the two methods share.

## 7. What augmentation matched to real measurements repairs

Cases (a) and (c) differ in kind. Case (a) is solved by widening the training distribution, while case (c) requires fixing the physical model. Then how much is fixed by widening the training distribution toward real measurements?

Widening the training distribution is called data augmentation. Perturbations are deliberately mixed into the training spectra to enlarge the sample. The augmentation axes follow the setup Kwak and co-workers used in 3D multilayer semiconductor metrology. They could not obtain many normal samples from a production line, so they expanded 125 into 5,000. The perturbations they added were not arbitrary noise but the actual error modes of a spectrometer: a vertical offset and a lateral (wavelength-axis) offset. These were carried over to this problem as they are.

- Noise: a standard deviation drawn per sample from $[0, 0.02]$ and injected
- Vertical: $R \to (1+s)R + c$, with scale $s$ at ±5 % and baseline $c$ at ±0.04
- Lateral: the wavelength axis shifted by ±6 nm

<img src="/assets/img/posts/optimization-nn-regression/en/fig3-augmentation-rmse.png" alt="Errors augmentation fixes, and errors it does not" width="700">
_Fig 3. Prediction RMSE (log axis) without augmentation (grey) and with it (orange), for 8,000 (left) and 250 (right) training thicknesses. Of the five test conditions, augmentation fails to reduce the error only for model error._

The test conditions must include the error modes that the augmentation targets. RMSE was computed from 200 random thicknesses per condition.

| Training | Normal | 5× noise | Model error | Wavelength +4 nm | Photometric ×1.03+0.02 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8,000 thicknesses, no augmentation | 2.72 | 8.50 | 40.50 | 14.65 | 16.13 |
| 8,000 thicknesses, augmented | 2.53 | 6.28 | 41.30 | 2.68 | 2.56 |
| 250 thicknesses, no augmentation | 9.69 | 13.48 | 39.48 | 21.22 | 22.24 |
| 250 thicknesses, augmented | 2.15 | 7.08 | 41.25 | 2.39 | 2.66 |

In Fig 3, model error is the only place where augmentation fails to reduce the error and even raises it. There are three conclusions.

First, augmentation works only on the perturbations it targets, but there its effect is very large. On a spectrometer whose wavelength axis is off by 4 nm, the RMSE improves from 14.65 nm to 2.68 nm, a factor of 5.5. On a photometric offset, it improves from 16.13 nm to 2.56 nm, a factor of 6.3.

Second, the price paid on clean data is almost nothing. With plenty of thicknesses, 2.72 nm becomes 2.53 nm, slightly better. In the sparse case of only 250 training thicknesses, 9.69 nm improves greatly to 2.15 nm. Here augmentation also acts as regularization, which means it keeps the network from fitting only the training samples when data are few. This is exactly why Kwak and co-workers expanded 125 samples into 5,000.

Third, it does nothing for model error. 40.50 nm becomes 41.30 nm, marginally worse. However varied the noise and offsets that are mixed in, a forward model that is itself wrong cannot be fixed. The conclusion is the same as for case (c) in section 6.

In short, augmentation is a tool for covering the imperfections of the measurement system, not the errors of the physical model. Robustness extends only as far as the error modes the user knows about.

## 8. Given ambiguity, the network returns an average

Now back to the story section 1 put off. What face does ambiguity wear in a neural network?

What a regressor trained by least squares converges to was worked out by Bishop in 1994. In the limit of infinite data, minimizing the squared error drives the network function to the mean of the target given the input.

$$f(\mathbf{x}; \mathbf{w}^*) = \langle t \mid \mathbf{x} \rangle = \int t\, p(t \mid \mathbf{x})\, dt$$

Here $t$ is the target (thickness), $\mathbf{x}$ the input spectrum, $\mathbf{w}^*$ the trained weights, and $p(t \mid \mathbf{x})$ the distribution of thicknesses that could produce that spectrum.

For classification this quantity is the posterior probability and is therefore optimal. Inverse problems are another matter. When one input corresponds to several correct answers, there is no guarantee that their average is itself correct. At a fork where both the left and the right road are correct, taking the middle, their average, puts you in a ditch. Bishop wrote that in such cases the conventional least-squares approach can give completely wrong results.

Let us check this on our problem. The ambiguity has to be amplified on purpose. Normal-incidence reflectance repeats in almost the same shape each time the thickness changes by $\lambda / 2n_1 \approx 205$ nm. Here $n_1$ is the refractive index of the SiO2 film, and 205 nm is the value at a wavelength of 600 nm. If the wavelength band is so narrow that not even one interference fringe fits in it, thicknesses that differ by multiples of that period cannot be told apart. About three periods fit in the 600 nm training range.

<img src="/assets/img/posts/optimization-nn-regression/en/fig4-conditional-mean.png" alt="What the network returns on ambiguous input" width="600">
_Fig 4. Network prediction against true thickness. Blue circles: wide band (450-750 nm, 3.9 fringes). Red squares: narrow band (595-605 nm) with fivefold noise. In the narrow band, predictions are pulled toward the centre of the training range (1500 nm)._

The band was narrowed to 595-605 nm (0.12 fringes), the noise was raised fivefold, and samples of several thicknesses were fed in.

| True thickness (nm) | Network prediction (nm) | Error (nm) |
| ---: | ---: | ---: |
| 1250 | 1415.9 | +165.9 |
| 1350 | 1426.5 | +76.5 |
| 1450 | 1443.7 | −6.3 |
| 1500 | 1497.3 | −2.7 |
| 1550 | 1489.4 | −60.6 |
| 1650 | 1456.2 | −193.8 |
| 1750 | 1574.7 | −175.3 |

As Bishop predicts, the values are pulled toward the centre. At 1500 nm, the centre of the training range, the prediction nearly matches the true value (−2.7 nm). The candidates are symmetric about the centre, so their average coincides with the true value. Toward the edges, however, predictions are pulled toward the centre by as much as 194 nm. A 1750 nm sample reads as 1574.7 nm, and a 1250 nm sample as 1415.9 nm. The red curve in Fig 4 is not even monotonic. As the true thickness rises from 1550 nm to 1650 nm, the prediction falls from 1489.4 nm to 1456.2 nm.

The value it is pulled to is not the answer of any basin. In this band, the candidates that cannot be told apart from the 1750 nm sample are about 1341, 1545 and 1750 nm. 1574.7 nm is none of them but an awkward value in between. No solution with that thickness exists physically; a weighted average of the candidates simply lies there. LM would have converged to one of the three. It might be wrong, but it would be a physically meaningful value.

On the wide band (450-750 nm, 3.9 fringes), the same test gives errors of 2.5 nm or less everywhere. So this effect appears only when the ambiguity is real. It is not that the network is faulty. By the definition of the loss function, it has no choice but to average over what the data do not distinguish.

## 9. Does collecting more of the same data resolve the ambiguity?

Turning the conclusion of section 8 around gives the direction of the remedy. Ambiguity is a property of the data, not of the algorithm. Then the data are where it must be fixed. Is collecting more data enough?

The simplest approach was tried first. The number of points was kept at 300, and only the wavelength range was widened from 450-750 nm to 450-1000 nm.

| Range | Local minima | LM success, random start | Network validation RMSE |
| --- | ---: | ---: | ---: |
| 450-750 nm | 3 | 28 % | 0.55 nm |
| 450-1000 nm | 3 | 37 % | 0.45 nm |

The LM success rate of 28 % in the table is for the same 450-750 nm condition as the 37 % in section 4, yet the values differ. Here the noise was drawn once afresh, and the 100 starting points were drawn afresh too. With 100 trials the standard error is about 5 percentage points. Neither the gap between 28 % and 37 % nor the change from widening the range is large enough to be told apart statistically.

The number of local minima did not fall. The repeat period $\lambda/2n_1$ grows in proportion to the centre wavelength (205 nm at 600 nm, 248 nm at 725 nm). So widening the range leaves the number of basins unchanged.

Add an unknown to see this more clearly. What happens if the refractive index $n_1$ is fitted along with the thickness? Then the cross-correlation coefficient of the two parameters can be examined. It is defined from the covariance $C = (J^\top J)^{-1}$ as $\rho = C_{01}/\sqrt{C_{00}C_{11}}$. Here $J$ is not the objective $J(d)$ but the Jacobian matrix of the residuals with respect to the two parameters. The closer the coefficient is to ±1, the more nearly a change in one parameter can be mimicked by the other. The cond column of the table is the condition number of $J^\top J$, and the larger it is, the harder the two parameters are to separate.

| Range | $\rho(d, n_1)$ | cond($J^\top J$) | $d$ scatter (nm, 30 noise trials) |
| --- | ---: | ---: | ---: |
| 450-750 nm | −0.997866 | 2.47e+08 | 0.962 |
| 450-1000 nm | −0.996694 | 1.59e+08 | 0.967 |

Widening the range barely changes the correlation, from −0.9979 to −0.9967. The thickness scatter in the table above also stays the same, 0.962 against 0.967. In the 300-point simulation in the table below, the scatter shrinks by only about 10 % (9.8 %). The reason lies in the physics. At normal incidence the phase is $\beta = 2\pi n_1 d / \lambda$, so the reflectance depends mainly on the product of $n_1$ and $d$. However much data of the same kind is collected, it adds no information that can pick out the direction in which the two trade places while the product $n_1 d$ stays fixed. That direction is the degenerate direction.

### Adding a different kind of measurement

A different kind of measurement must be mixed in, then. Consider oblique incidence. At an incidence angle $\theta_0$, the refraction angle $\theta_1$ follows from Snell's law, and $\cos\theta_1$ enters the phase.

$$\beta = \frac{2\pi n_1 d \cos\theta_1}{\lambda}, \qquad n_0 \sin\theta_0 = n_1 \sin\theta_1$$

Because $\cos\theta_1$ depends on $n_1$, the refractive index enters the phase differently from the thickness. The Fresnel coefficients also split into s and p polarizations, adding amplitude information. Changing the angle, in other words, creates new information that can separate $n_1$ from $d$.

The number of data points was fixed at 300, and only the kind of measurement was changed.

<img src="/assets/img/posts/optimization-nn-regression/en/fig5-correlation-ellipse.png" alt="(d, n1) estimate scatter by kind of measurement" width="600">
_Fig 5. Scatter of (d, n1) estimates when the number of data points is fixed at 300 and only the kind of measurement changes (120 simulated measurements). Grey circles and blue triangles: normal incidence only. Orange squares: 0° and 60° combined. The points line up along the direction of constant n1·d, and mixing angles shortens their spread. The fourth configuration in the table (0°+45°+70°) is not plotted._

| Configuration (300 points total) | $\rho(d, n_1)$ | cond($J^\top J$) | $d$ scatter (nm) | $n_1$ scatter |
| --- | ---: | ---: | ---: | ---: |
| Normal incidence only, 450-750 nm | −0.997866 | 2.47e+08 | 1.303 | 0.00125 |
| Normal incidence only, 450-1000 nm | −0.996694 | 1.59e+08 | 1.176 | 0.00118 |
| 0°+60°, 150 points each | −0.976132 | 3.45e+07 | 0.458 | 0.00034 |
| 0°+45°+70°, 100 points each | −0.975515 | 3.84e+07 | 0.340 | 0.00024 |

The same 300 points give different results. Widening only the wavelength range improves the thickness scatter by just 9.8 %. Mixing angles improves it about threefold (3.1 from the linearized covariance; in the 40-trial simulation 2.8 for 0°+60° and 3.8 for 0°+45°+70°), and the condition number by a factor of 6.4–7.1.

The normal-incidence points in Fig 5 lie on a line with a slope of about −0.001 per nm. This line is the direction that keeps $n_1 d$ constant. Keeping $n_1 d$ constant requires $\Delta n_1 = -(n_1/d)\,\Delta d \approx -(1.46/1490)\,\Delta d = -0.00098\,\Delta d$, and lines fitted to the normal-incidence points also have slopes of −0.00097 to −0.00098 per nm. The line the points follow is therefore the degenerate direction. Mixing angles (orange) shortens the spread considerably.

This is the conclusion of section 9. What is needed is not enough data but data that sees the degenerate direction. Kwak and Kim reach the same conclusion for semiconductor multilayer metrology. They write that single-wavelength ellipsometry does not give a unique multilayer thickness solution, so multiangle or multisample measurements are used together with it, and that this additional information improves the uniqueness of the characterization.

And this is not a story about neural networks alone. Johnson, discussing parameter cross-correlation in curve fitting in general, wrote that when the correlation becomes nearly complete, the estimation procedure cannot identify unique values of the parameters or their standard errors. The correlation coefficient in his two-exponential decay example was −0.999933. This is the same kind of degeneracy as the −0.9979 seen in this post. More important is the qualification he added. That two parameters are correlated does not mean that anything in the underlying mechanism is correlated. It may be the result of estimating from a limited set of observations.

## Summary

From gradient descent in post 1 to here, five posts have solved the same problem with seven methods: gradient descent, Newton's method, Gauss-Newton, LM, simulated annealing, Basin-Hopping and the network regressor. Posts 1 through 4 were about how far a given set of data can be mined. They covered, in turn, how to use the gradient ([post 1](/en/posts/optimization-gradient-descent/)), how to approximate the curvature ([post 2](/en/posts/optimization-newton-gauss-newton/)), how to adjust the damping ([post 3](/en/posts/optimization-levenberg-marquardt/)), and how to cross between basins ([post 4](/en/posts/optimization-global-heuristics/)).

Post 5 added one layer on top. In this example, the learned function did not replace iterative optimization. It loses on accuracy, its precision swings with the training seed, and it collapses outside its training range. In picking a basin, however, it matches the success rate of Basin-Hopping with 1/52 of the forward-model calls. Its place as a supplier of starting values rather than a replacement was already written down thirty years ago, and these experiments confirmed it again.

There is one thing none of the methods in these five posts can do: create information that is not there. In a measurement where refractive index and thickness enter only as a product, neither LM nor the network can separate them. LM converges wherever the starting value sends it, and the network quietly returns an average. What is needed then is not a better algorithm but one more angle of incidence.

This post closes the optimization series. Designing what to measure in a metrology problem is a subject of its own. Why p and s waves part ways at oblique incidence, and the instrument that measures it, are covered in [Ellipsometer Instrumentation 1](/en/posts/ellipsometer-oblique-rotating-element/).

## References

- M. Fried, P. Masa, "Backpropagation (neural) networks for fast pre-evaluation of spectroscopic ellipsometric measurements," _J. Appl. Phys._, 75(4), 2194-2201, 1994. DOI: 10.1063/1.356281
- J. Lee, J. Jin, "[A novel method to design and evaluate artificial neural network for thin film thickness measurement traceable to the length standard](https://doi.org/10.1038/s41598-022-06247-y)," _Scientific Reports_, 12, 2212, 2022.
- H. Kwak, J. Kim, "[Semiconductor Multilayer Nanometrology with Machine Learning](https://doi.org/10.1007/s41871-023-00193-7)," _Nanomanufacturing and Metrology_, 6, 15, 2023.
- H. Kwak et al., "[Non-destructive thickness characterisation of 3D multilayer semiconductor devices using optical spectral measurements and machine learning](https://doi.org/10.37188/lam.2021.001)," _Light: Advanced Manufacturing_, 2(1), 9-19, 2021.
- C. M. Bishop, "[Mixture Density Networks](https://publications.aston.ac.uk/id/eprint/373/1/NCRG_94_004.pdf)," Neural Computing Research Group Report NCRG/94/004, Aston University, 1994.
- M. L. Johnson, "[Parameter correlations while curve fitting](https://doi.org/10.1016/S0076-6879(00)21207-X)," _Methods in Enzymology_, 321, 424-446, 2000.
- Y. N. Dauphin et al., "[Identifying and attacking the saddle point problem in high-dimensional non-convex optimization](https://arxiv.org/abs/1406.2572)," _NIPS_, 2014.
- X. Glorot, Y. Bengio, "[Understanding the difficulty of training deep feedforward neural networks](https://proceedings.mlr.press/v9/glorot10a.html)," _AISTATS_, PMLR 9, 249-256, 2010.
- D. P. Kingma, J. Ba, "[Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980)," _ICLR_, 2015.
