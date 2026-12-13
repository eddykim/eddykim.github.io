---
title: "Optimization 3 — Why Does Most Metrology Software Use the Levenberg-Marquardt Method?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/optimization-levenberg-marquardt/
page_id: optimization-levenberg-marquardt
date: 2026-09-11 20:00:00 +0900
categories: [Computation, Optimization]
tags: [optimization, levenberg-marquardt, gauss-newton, least-squares, thin-film, python]
description: Levenberg-Marquardt moves between Gauss-Newton and steepest descent through a damping parameter, tested on synthetic data fitted with a wrong refractive index.
math: true
---

In [post 2](/en/posts/optimization-newton-gauss-newton/), the Gauss-Newton (GN) method found the thickness in three steps, even from the initial value where Newton's method diverged. Yet the method most metrology software uses as its standard is not GN. It is Levenberg-Marquardt (LM), which is GN with one extra device. What was added to a method that already works, and why?

The reason lies in the weakness of GN noted in section 7 of post 2. It shows up in two situations. One is when the model disagrees badly with the data, so the residuals are large. The other is when the model's reflectance barely responds to the thickness, that is, when the Jacobian is close to zero. In either case the GN step can grow too long and diverge.

LM holds that step in check with a single positive number, the damping parameter $\mu$. This post first looks at how $\mu$ changes the step and how the algorithm adjusts $\mu$ on its own. It then builds an example on which GN genuinely fails to converge, to see how LM rescues it. Some things LM does not fix. The slow convergence of large-residual problems and the drift into a neighbouring local minimum both remain.

## 1. How can the Gauss-Newton step be tamed?

In post 2, GN moved the thickness at every step by

$$ h_{gn} = -\frac{g}{A}, \qquad g = \sum_i r_i' r_i, \qquad A = \sum_i r_i'^2 $$

Here $r_i$ is the residual at the $i$-th wavelength, the difference between the model reflectance and the measurement. $$r_i'$$ is its derivative with respect to thickness: the sensitivity, which says how strongly the reflectance at that wavelength responds to the thickness. $g$ is the gradient of the objective, $$J'(d)$$, and $A$, the sum of squared sensitivities, is the approximate curvature that GN uses in place of the Hessian. The GN step is the gradient divided by the approximate curvature.

The trouble starts when $A$ approaches zero. As the divisor shrinks, the step grows without bound. How can it be held in check? LM's answer is to add a positive $\mu$ to the denominator.

$$ h_{lm} = -\frac{g}{A+\mu} $$

This $\mu$ is the damping parameter. With several parameters, $A$ becomes the matrix $J^TJ$ and $g$ the vector $J^Tr$, and the equation reads $(J^TJ + \mu I)\, h_{lm} = -J^Tr$: GN's normal equation with $\mu$ added to the diagonal. Here $J$ is the Jacobian of the residuals, a different symbol from the objective $J(d)$ that only shares the letter.

What $\mu$ does is clearest at the two extremes. If $\mu$ is much smaller than $A$, the denominator is effectively $A$ and the step is the GN step. If $\mu$ is much larger than $A$, then $h_{lm} \approx -g/\mu$: a move against the gradient, by only $1/\mu$ times the gradient. That is steepest descent, the same as post 1's gradient descent with step size $\alpha=1/\mu$. $\mu$ is a handle that slides smoothly between GN, fast but prone to overshooting, and steepest descent, slow but safe.

The same expression gives an upper bound on the step. Its size, $\lvert h_{lm}\rvert = \lvert g\rvert/(A+\mu)$, can exceed neither the GN step $\lvert g\rvert/A$ nor the steepest-descent step $\lvert g\rvert/\mu$. So even if $A$ collapses to zero, the step stops at $\lvert g\rvert/\mu$. The two behaviours part ways at $\mu\approx A$.

In this post's example, $\mu$ changes only the length of the step. With thickness as the only parameter, GN and steepest descent point the same way: both follow the sign of $-g$. With several parameters, $\mu$ also turns the direction from GN's toward the gradient.

Where should $\mu$ start, then? It is set as $\mu_0 = \tau \cdot A$. Scaling by $A$ gives $\mu$ the same units and magnitude as $A$, so $\tau$ says how many times the GN curvature the damping is. $\tau\ll1$ starts close to GN, $\tau\gg1$ close to steepest descent. The user chooses $\tau$. Madsen and co-authors recommend a small value ($10^{-6}$) if the initial value is believed to be close to the solution, and a larger one ($10^{-3}$ or 1) if not.

Below is the core of the implementation. `rho`, which decides whether a step is accepted and how $\mu$ changes, is explained in section 3.

```python
# core of levenberg_marquardt.py (full code: _code/optimization-levenberg-marquardt/)
mu = tau * A   # A = sum(Jr**2), g = sum(Jr*r)
nu = 2.0
for _ in range(n_iter):
    h_lm = -g / (A + mu)
    d_new = d + h_lm
    F_old, F_new = objective(d, ...), objective(d_new, ...)
    L0_minus_Lh = 0.5 * h_lm * (mu * h_lm - g)
    rho = (F_old - F_new) / L0_minus_Lh if L0_minus_Lh > 0 else -1.0

    if rho > 0:                    # accept the step
        d = d_new
        Jr, r = numerical_jacobian(d, ...), residual(d, ...)
        A, g = np.sum(Jr ** 2), np.sum(Jr * r)
        mu = mu * max(1/3, 1 - (2 * rho - 1) ** 3)
        nu = 2.0
    else:                           # reject the step, become more conservative
        mu = mu * nu
        nu = 2.0 * nu
```

## 2. A large initial damping against a small one

How different are a small $\tau$ and a large one in practice? Trying the two extremes shows directly what $\mu$ does. The conditions are those of posts 1 and 2: true thickness 1490 nm, initial value $d_0=1540$ nm. Two cases were run, $\tau=10^{-6}$ and $\tau=10^{6}$. The first is close to GN, the second close to steepest descent. $\tau=10^{6}$ lies deliberately far outside Madsen's recommended range ($10^{-6}$ to 1). At the starting point $A \approx 0.002644$, so $\mu_0$ is about $2.644\times10^{-9}$ and 2644 respectively.

<img src="/assets/img/posts/optimization-levenberg-marquardt/en/fig1-mu0-comparison.png" alt="LM convergence trajectories by size of mu0" width="600">
_Fig 1. LM thickness estimates for different initial damping μ0 (d0=1540 nm, true thickness 1490 nm). τ=10⁻⁶ (blue) reaches the noise floor in 3 steps, τ=10⁶ (red) in about 17._

The blue line ($\tau=10^{-6}$) follows effectively the same path as GN and reaches the noise floor in three steps. The noise floor is the value below which measurement noise keeps the objective from dropping, whatever the thickness (post 2, section 2). The blue line ends at iteration 11 because the gradient $g$ fell below the stopping threshold ($10^{-12}$).

The red line ($\tau=10^{6}$) barely moves from 1540 nm for nearly ten steps. $\mu$ is so large that the step is held down to $-g/\mu$. Then, from around the eleventh step, it suddenly speeds up and reaches the same thickness within twenty steps.

The moment it speeds up can be calculated. Each accepted step multiplies $\mu$ by 1/3 (section 3). Bringing $\mu$ down from $10^6A$ to the level of $A$ therefore takes $\log_3 10^6 \approx 12.6$ steps. In the run, $\mu/A$ is 1.87 at step 13 and 0.62 at step 14. The three largest steps (−10.2, −16.1, −12.9 nm) cluster right there. The moment $\mu$ crosses the boundary $\mu\approx A$ from section 1, the method passes from steepest descent to GN. A slow start that does not overshoot and a fast finish both appear in one plot.

## 3. When should the damping shrink, and when should it grow?

Nobody steered the red line in Fig 1 from its slow start to its fast convergence. At every step the algorithm decides by itself whether $\mu$ goes down or up. The criterion is whether the step just computed lowers the objective as much as expected. The number that expresses this is the gain ratio $\rho$.

$$ \rho = \frac{F(d) - F(d+h_{lm})}{L(0) - L(h_{lm})}, \qquad L(0)-L(h_{lm}) = \frac{1}{2}h_{lm}(\mu h_{lm} - g) $$

Here $F(d)=\frac{1}{2}\sum_i r_i^2$ is the same objective $J(d)$ used since post 1. $L(h)=F(d)+gh+\frac{1}{2}Ah^2$ is the local quadratic model obtained by linearizing the residuals: the parabola GN uses in place of the objective at that point. The numerator is how much the objective actually fell when the step was taken; the denominator is the reduction the local model predicted. $\rho$ scores the forecast against the outcome. Close to 1 means the local model fitted well; close to 0, or negative, means it missed badly. Where the weather forecast has been reliable, you trust it and travel far; when it misses, you stay close.

The rule is as follows. If $\rho>0$, that is, if the objective actually decreased, the step is accepted and $$\mu \leftarrow \mu \cdot \max\{1/3,\ 1-(2\rho-1)^3\}$$. If $\rho \le 0$, the step is rejected and $\mu \leftarrow \nu\mu$. $\nu$ starts at 2 and doubles with each rejection, so consecutive rejections grow $\mu$ by 2, 4, 8 times.

Reading the factor makes the rule plain. For $\rho$ above about 0.94 the factor sits at its floor of 1/3. At $\rho=0.5$ it is 1 and $\mu$ is unchanged. As $\rho$ approaches 0 it approaches 2. A good forecast cuts $\mu$ to a third and lengthens the stride; a poor one raises $\mu$ even when the step is accepted. The rule used here is Nielsen's. Marquardt's original rule simply multiplied or divided $\mu$ by fixed factors, which made $\mu$ flutter up and down; Nielsen's rule reduces that flutter.

<img src="/assets/img/posts/optimization-levenberg-marquardt/en/fig2-mu-adaptation.png" alt="Adaptation of mu driven by the gain ratio" width="600">
_Fig 2. The damping parameter μ as set by the gain ratio (log scale, d0=1540 nm). While steps are accepted μ falls by a factor of 3 each time, a straight line; the blue run grows again after reaching the noise floor, as rejections pile up._

Fig 2 shows how $\mu$ changed in the two runs of section 2. In both, $\mu$ shrinks by exactly a factor of 1/3 at every accepted step; these are the straight descending stretches on the log scale. The local quadratic model fits well enough that $\rho$ stays above about 0.94, where the factor hits its floor of 1/3. Values of $\rho$ above 1 fall in this range too.

The blue line ($\tau=10^{-6}$) behaves differently once it reaches the noise floor. From around the fifth step the objective no longer decreases, so steps give $\rho \le 0$ and are rejected, and $\mu$ grows again by 2, 4, 8 times. With nothing left to reduce, the algorithm turns conservative on its own. What happens after the noise floor, whether rejections follow and at which iteration the run stops, is governed by rounding error and differs between environments; in some the same code stops at iteration 6 with no rejection.

## 4. Does damping cost anything on a problem that already converges?

Adding damping might be expected to slow down a problem that was already going well. On this problem it does not. Under the same conditions ($d_0=1540$ nm, ten steps), LM ($\tau=10^{-6}$) was run alongside the three methods from posts 1 and 2.

<img src="/assets/img/posts/optimization-levenberg-marquardt/en/fig3-four-methods-comparison.png" alt="The four methods compared" width="600">
_Fig 3. Thickness estimates of the four methods (d0=1540 nm, 10 steps). GN (green) and LM (purple dashed) overlap and converge in 3 steps, gradient descent (blue) reaches the same value in 5, and Newton (red) diverges._

In Fig 3 the green line (GN) and the purple dashed line (LM) overlap from the start, and the blue line (gradient descent) reaches the same floor about two steps later. The red line (Newton) wanders more than 100 nm from the true thickness.

| Method | Result at $d_0=1540$ nm (10 steps) |
|---|---|
| Gradient Descent ($\alpha=300$) | 1490.12 nm, converged in 5 steps |
| Newton | no convergence, over 100 nm from the minimum |
| Gauss-Newton | 1490.12 nm, converged in 3 steps |
| Levenberg-Marquardt ($\tau=10^{-6}$) | 1490.12 nm, converged in 3 steps (effectively identical to GN) |

The Newton row gives no thickness, for the reason established in section 3 of post 2. The diverging trajectory passes through regions where $$J''$$ is near zero and amplifies rounding error, so the individual iterates are not reproducible.

With $\tau$ small enough, LM traces a path indistinguishable from GN's. That is as it must be. When $\mu_0$ is several orders of magnitude below $A$, the denominator $A+\mu$ is effectively $A$. The damping is not entirely free, though. Every rejected step needs one more evaluation of the objective, and with several parameters the matrix solve costs extra. The damping does its real work in section 5.

## 5. What happens when the refractive index is wrong?

Now let us build a situation in which GN genuinely breaks down: an example with both failure conditions from section 7 of post 2, large residuals and a near-singular Jacobian. It is a demonstration constructed on synthetic data, not a measurement.

The data are those of posts 1 and 2: true thickness 1490 nm, SiO2 refractive index 1.46. Only the fitting model is given the wrong SiO2 index, 1.02. That value is so close to air (1.0) that, in the model, the reflection at the air/SiO2 interface all but disappears; the reflectance of that interface drops from 0.035 to about $10^{-4}$. The thin-film interference fringes come from this reflection overlapping with the one at the lower interface, so the fringe contrast disappears with it. The model's reflectance then barely changes when the thickness changes. Evaluating the sum of squared sensitivities $A$ at $d=1490$ nm gives $4.34\times10^{-6}$, against $2.58\times10^{-3}$ for the correct model: about 595 times smaller. The Jacobian has nearly vanished.

Running GN with this model from $d_0=1540$ nm, the estimate simply repeats three values, 1665.5 nm → 1543.4 nm → 1416.8 nm, and does not converge in twenty steps. The denominator $A$ is too small and the residuals are large. As section 5 of post 2 showed, the true curvature is $$J'' = A + \sum_i r_i r_i''$$, and GN drops the second term and keeps only $A$. With small residuals that term can be dropped. At this model's minimum, however, the dropped term is about three times $A$. With the discarded part larger than the part kept, the approximate curvature cannot stand in for the true one, and every step overshoots the minimum badly. Near the minimum GN multiplies the error by about −3 at every step. Each miss throws the estimate three times as far to the other side.

Under the same conditions, LM ($\tau=10^{-3}$) converges steadily to 1486.6 nm. That is the local minimum nearest the start: the lowest point of the wrong model's objective between 1400 and 1700 nm.

<img src="/assets/img/posts/optimization-levenberg-marquardt/en/fig4-gn-failure-lm-rescue.png" alt="GN cycles, LM converges" width="600">
_Fig 4. Thickness estimates with the SiO2 index wrongly set to 1.02 (synthetic data, d0=1540 nm). GN (red) cycles among three values; LM (purple, τ=10⁻³) rejects its first four steps and then converges to this model's local minimum at 1486.6 nm (dashed)._

Following the purple line in Fig 4 shows $\mu$ at work. The first four steps are all rejected ($\rho$ from −0.73 to −0.51). Meanwhile the estimate stays at 1540 nm and only $\mu$ grows, from 0.001 to 0.064 times $A$. At the fifth step $\mu$ is about equal to $A$, and a step is accepted for the first time: −61 nm, half the GN step of −124 nm.

The sixth step is rejected again and $\mu$ grows to about $2A$. From then on $\rho$ stays between 0.35 and 0.42. As section 3 showed, with $\rho$ near 0.5 the factor is close to 1, so $\mu$ settles at about $2A$. The step is then $A/(A+2A)=1/3$ of the GN step. The actual steps, +11.3 → −4.4 → +1.4 → −0.46 → +0.15 nm, alternate in sign and shrink by about a third each time.

Where GN multiplied the error by −3, LM raises $\mu$ on its own until the error is multiplied by −1/3. With $\mu$ added, the denominator is no longer close to zero, and the step is held back accordingly. The failure condition Madsen and co-authors warned about in theory is confirmed on an example built to satisfy exactly that condition.

What LM prevents, however, is divergence, not slow convergence. An error that shrinks to a third per step is first-order (linear) convergence. With the correct model three steps brought the estimate within 0.01 nm; here it takes 13, including the five rejected steps. Near the solution LM uses the same approximate Hessian as GN, so the slow convergence of large-residual problems remains.

Nor does convergence make the answer right. The 1486.6 nm that LM finds is a local minimum of a model with the wrong refractive index. The residuals reveal this. There the RMS residual is 0.142, about 35 times the noise put into the data (standard deviation 0.004). At the correct model's solution (1490.12 nm) the RMS is 0.0040, equal to the noise. In terms of the objective that is 3.03 against 0.0024. The latter matches the value expected from noise alone over 300 wavelength points, $\frac{1}{2}\times300\times0.004^2=0.0024$.

After convergence, then, the RMS residual should be compared with the noise level. If it is, as a rule of thumb, tens of times larger, suspect the model (refractive index, dispersion, layer structure) rather than the algorithm. LM fixed the convergence, not the model.

## 6. Can stronger damping keep the fit out of a neighbouring basin?

Every local minimum of the objective has a region that drains toward it, called its basin. Stepping cautiously with a large $\mu$ might seem a way to avoid sliding into a neighbouring basin. It is not. $\mu$ changes the conditioning of the normal equation, not the shape of the objective, so the basin problem seen in post 2 survives in LM untouched. Back on the correct model, moving $d_0$ to around 1300 nm and 1690 nm and varying $\tau$ across five orders of magnitude ($10^{-3}$ to $10^{2}$), LM converges to exactly the same neighbouring local minima as GN.

| Initial value $d_0$ | Gauss-Newton | LM ($\tau=10^{-3}$) | LM ($\tau=1$) | LM ($\tau=100$) |
|---|---|---|---|---|
| 1300 nm | 1293.12 nm | 1293.12 nm | 1293.12 nm | 1293.12 nm |
| 1690 nm | 1688.55 nm | 1688.55 nm | 1688.55 nm | 1688.55 nm |

By rejecting large steps, damping only helps the fit descend safely to the minimum of the basin it is in. Which basin it ends up in is still decided by the initial value.

## Summary

Back to the opening question. Why damping was added to GN comes down to one sentence in this experiment: LM keeps almost all of GN's speed, while the damping acts as a safeguard at exactly the point where the GN step grows too long. Side by side, the four methods applied to the same thickness-fitting problem from post 1 through this one compare as follows.

| Method | Step | Strength | Weakness |
|---|---|---|---|
| Gradient Descent | $$-\alpha J'(d)$$ | simplest to implement | the step size must be chosen by hand |
| Newton | $$-J'(d)/J''(d)$$ | quadratic convergence near the solution | diverges where the curvature sign flips in a non-convex region |
| Gauss-Newton | $-g/A$ (the $J^TJ$ approximation) | $J^TJ$ is always semidefinite, so the curvature problem disappears | slow or failing convergence with large residuals; overly long steps with a near-singular Jacobian |
| Levenberg-Marquardt | $-g/(A+\mu)$ | $\mu$ interpolates GN and steepest descent, preventing divergence from overly long steps, whether caused by large residuals or a near-zero Jacobian | convergence stays slow with large residuals; the basin problem remains; $\tau$ must be chosen |

None of the four methods, however, decides which local minimum the fit ends up in. That problem is left to all of them.

In practice: start with $\tau=10^{-3}$, and lower it to $10^{-6}$ if the initial value is trustworthy. After convergence, compare the RMS residual with the noise level, and as a rule of thumb suspect the model if it is tens of times larger. If the answer changes whenever the initial value changes, the problem is the basin, not the local method.

[Post 4](/en/posts/optimization-global-heuristics/) takes on that basin problem directly with simulated annealing and with Basin-Hopping, which repeats local optimization while hopping between basins.

## References

- K. Madsen, H.B. Nielsen, O. Tingleff, "Methods for Non-Linear Least Squares Problems," 2nd ed., IMM, Technical University of Denmark, 2004. [imm.dtu.dk](https://www2.imm.dtu.dk/pubdb/edoc/imm3215.pdf)
