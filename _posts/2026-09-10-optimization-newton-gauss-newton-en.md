---
title: "Optimization 2 — Why Does Newton's Method Converge Fast Yet Sometimes Leap Somewhere Absurd?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/optimization-newton-gauss-newton/
page_id: optimization-newton-gauss-newton
date: 2026-09-10 20:00:00 +0900
categories: [Computation, Optimization]
tags: [optimization, newton-method, gauss-newton, least-squares, thin-film, python]
description: Solving the same thin-film thickness fit with Newton's method and with Gauss-Newton, and seeing why Gauss-Newton is the standard in metrology practice.
math: true
---

[Post 1](/en/posts/optimization-gradient-descent/) recovered the thickness of a single SiO2/Si film from its reflectance spectrum using gradient descent. That method had one value that a person had to set: the step size, which decides how far to move at once. At 300 it converged without trouble. At five times that, 1500, it bounced across the valley and oscillated.

Newton's method sets this value itself, because it looks not only at the slope of the curve but also at how the curve bends. In theory it converges much faster than gradient descent. Yet on the same thickness fit, Newton's method reaches the answer in two steps from one initial value, and from an initial value only 40 nm away it leaps somewhere absurd and never converges. This post traces why. It then shows why Gauss-Newton, which is used far more widely in metrology, does not fail at the same spot. That difference is also why most metrology software standardizes on Gauss-Newton or its variant, the Levenberg-Marquardt (LM) method, rather than on Newton's method.

## 1. How does Newton's method choose its own step size?

Gradient descent in section 4 of post 1 started from the first-order Taylor expansion $$J(d+\Delta d) \approx J(d) + J'(d)\Delta d$$. Here $J$ is the objective, the sum of squared differences between the model and measured reflectance, and $d$ is the thickness. This approximation gives only the slope. It can point $\Delta d$ opposite to the gradient, but it cannot say how far to move. That is why the step size $\alpha$ had to be chosen by hand. If we look not only at the slope of the curve but also at how it bends, could the method pick that value itself? That is the idea behind Newton's method.

Newton's method goes one order further and uses the second-order Taylor expansion. It approximates the curve by a parabola at the current point and lets that parabola set the step.

$$ J(d+\Delta d) \approx J(d) + J'(d)\Delta d + \frac{1}{2}J''(d)\Delta d^2 $$

Here $$J'$$ and $$J''$$ are the first and second derivatives of $J$ with respect to thickness, and $\Delta d$ is the distance to move on this step. Treat the right-hand side as a function of $\Delta d$ and look for the $\Delta d$ that makes it smallest. Differentiating with respect to $\Delta d$ and setting the result to zero gives $\Delta d$ directly.

$$ J'(d) + J''(d)\Delta d = 0 \quad\Longrightarrow\quad \Delta d = -\frac{J'(d)}{J''(d)} $$

$$ d_{k+1} = d_k - \frac{J'(d_k)}{J''(d_k)} $$

In other words, a Newton step jumps straight to the vertex of the parabola fitted at the current point. Compared with the gradient-descent formula, $$1/J''(d_k)$$ has taken the place of $\alpha$. $$J''$$ measures how sharply the curve bends at that point: its curvature. Where the valley is narrow and steep, the curvature is large and the step is small. Where the valley is gentle, the curvature is small and the step is large. The shape of the curve now chooses the step size that a person used to pick. Fig 1 shows the parabola fitted to the actual $J(d)$ at a thickness of $d_k=1500$ nm.

<img src="/assets/img/posts/optimization-newton-gauss-newton/en/fig1-quadratic-approximation.png" alt="Local quadratic approximation of the objective and the Newton step" width="600">
_Fig 1. Quadratic approximation of the objective fitted at d=1500 nm (red dashed) and the Newton step. The parabola nearly overlaps the actual J(d) (blue), and a single step lands at 1489.8 nm, next to the minimum._

At this point the parabola nearly overlaps the true curve. So a single step ($d=1500 \to d\approx1489.8$) reaches the neighbourhood of the minimum. Both $$J'(d)$$ and $$J''(d)$$ were obtained numerically by central difference, as in post 1.

```python
# core of newton.py (full code: _code/optimization-newton-gauss-newton/)
def numerical_grad_hess(thickness_nm, wavelength_nm, measured_R, h=1e-3):
    J0 = objective(thickness_nm, wavelength_nm, measured_R)
    J_plus = objective(thickness_nm + h, wavelength_nm, measured_R)
    J_minus = objective(thickness_nm - h, wavelength_nm, measured_R)
    grad = (J_plus - J_minus) / (2 * h)
    hess = (J_plus - 2 * J0 + J_minus) / (h ** 2)
    return grad, hess


def newton(d0, wavelength_nm, measured_R, n_iter=100, h=1e-3):
    d = d0
    d_hist, J_hist = [d], [objective(d, wavelength_nm, measured_R)]
    for _ in range(n_iter):
        grad, hess = numerical_grad_hess(d, wavelength_nm, measured_R, h)
        d = d - grad / hess
        d_hist.append(d)
        J_hist.append(objective(d, wavelength_nm, measured_R))
    return np.array(d_hist), np.array(J_hist)
```

Newton's method is called fast because of quadratic convergence: near the solution, each error is proportional to the square of the previous one. The closer the iterate gets, the larger the factor by which each step cuts the error. Gradient descent, by contrast, manages only linear convergence.

This problem shows it too. Starting from $d_0=1500$ nm, the distance to the minimum (1490.12 nm) shrinks 9.88 → 0.288 → 0.0001 nm. After that it hits the precision limit of the numerical derivatives. From the initial value of post 1, $d_0=1540$ nm, Newton's method should therefore converge far faster than gradient descent did.

## 2. Running Newton's method from the same initial value

The conditions are exactly those of post 1. The measurement is a true thickness of 1490 nm plus noise (seed=0), and the initial value is $d_0=1540$ nm. Gradient descent ($\alpha=300$), Newton's method and the Gauss-Newton method of section 5 were run side by side.

<img src="/assets/img/posts/optimization-newton-gauss-newton/en/fig2-thickness-vs-iteration.png" alt="Thickness estimate versus iteration" width="600">
_Fig 2. Thickness estimate versus iteration for the three methods from an initial value of 1540 nm. Only Newton (red) fails to converge, circling 100 to 400 nm away from the minimum._

<img src="/assets/img/posts/optimization-newton-gauss-newton/en/fig3-objective-vs-iteration.png" alt="Objective function J versus iteration" width="600">
_Fig 3. The objective J for the same runs (log scale). Gradient descent reaches the noise floor in five steps and Gauss-Newton in three, while Newton stays near its starting value._

The outcome is not the expected one. Gradient descent (blue) converges smoothly, as in post 1. Newton's method (red), however, jumps to 1876 nm on the very first step. For steps 1 to 9 it wanders between 1824 and 1921 nm, and on the tenth it leaves that range and drops to 1637 nm. Either way it is more than 100 nm from the minimum (1490 nm). These individual values, though, are sensitive to rounding error and are not worth quoting. The end of section 3 gives the reason.

The objective in Fig 3 makes the difference sharper. Gradient descent reaches the noise floor ($J\approx0.0024$) in five steps. The noise floor is the value that no thickness can get below, because of the measurement noise. Newton's $J$, on the other hand, stays between 2.4 and 3.1 for all ten steps and never gets away from its starting value (2.57). The green curve (Gauss-Newton) is taken up in section 6. Quadratic convergence is supposed to be faster, yet from this initial value Newton's method does not work at all.

## 3. Why did Newton's method fail?

The reason lies in the graph of the objective $J(d)$ drawn in section 2 of post 1 (Fig 2 there). The reflectance of a thin film rises and falls along the interference fringes as the thickness changes. So $J(d)$ was a non-convex function too: one global minimum with a row of local minima around it. Such a curve bends in different directions at different places.

A quadratic approximation can be built at any point. But for the parabola to have a bottom, the curvature at that point, $$J''(d)$$, must be positive. Only a parabola that opens upward has its vertex at a bottom, so that the step points toward a minimum. Evaluating $$J''(d)$$ at two points gives:

| Point | $$J''(d)$$ | Meaning |
|---|---|---|
| $d=1500$ | $+0.002487$ | convex, a well-behaved Newton step |
| $d=1540$ | $-0.000233$ | concave, the step is thrown the other way |

At $d=1540$ the sign of the curvature itself is inverted. The curvature changes sign at about 1537 nm, and the top of the local "hill" raised by the interference fringes is at 1589 nm. 1540 nm lies partway up the slope of that hill, just past the point where the curvature turns concave. The Newton step formula $$-J'/J''$$ moves in the direction that increases the objective whenever $$J''$$ is negative. Fig 4 shows the same Newton's method reaching entirely different outcomes from starting points only 40 nm apart.

<img src="/assets/img/posts/optimization-newton-gauss-newton/en/fig4-newton-success-vs-failure.png" alt="Two faces of Newton's method" width="600">
_Fig 4. Two faces of Newton's method. From 1500 nm (green) it is near the noise floor (0.0025) after one step and at it (0.0024) after two; from 1540 nm (red) it is still near its starting objective after ten._

From $$d_0=1500$$ (green) the curvature is positive, and the method drops to near the noise floor (0.0025) in one step and to the floor (0.0024) in two. In this plot $J$ is pinned at the noise floor, so the quadratic shape of the convergence does not show. It shows in the errors 9.88 → 0.288 → 0.0001 nm of section 1. From $$d_0=1540$$ (red) the method is further from the minimum after ten steps than it was at the start.

Drawing the failed first step the way Fig 1 was drawn shows what happened (Fig 5). The parabola fitted at $d=1540$ opens downward. With no bottom to find, the Newton step, which looks for the point of zero slope, goes to the top of the parabola. That top lies 336 nm away, at 1876 nm, and the first step lands there. The parabola predicts a $J$ of 15.7 at that point, but the actual $J$ is 2.83. That is higher than at the start (2.57).

<img src="/assets/img/posts/optimization-newton-gauss-newton/en/fig5-concave-quadratic-approximation.png" alt="Quadratic approximation at a point of negative curvature" width="600">
_Fig 5. Quadratic approximation fitted where the curvature is negative (d=1540 nm). The parabola (red dashed) opens downward, so the Newton step goes to its top at 1876 nm, where the parabola no longer resembles the actual J(d) (blue)._

In other words, Newton's method does not care whether the vertex of its parabola is a bottom or a top. This is not an implementation bug but a structural weakness of Newton's method itself. With several parameters, $$J''$$ is replaced by the matrix of second derivatives, the Hessian. A Newton step is guaranteed to reduce the objective (a descent direction) only where the Hessian at that point is positive definite. With a single parameter, this condition is the same as $$J''>0$$. When the objective is non-convex with many folds, as here, the fate of Newton's method depends on which "valley" the initial value sits in.

One question was left open in section 2: why the individual iterates on the diverging trajectory in Figs 2 and 3 cannot be quoted. After the first step the trajectory passes through regions where $$J''$$ is close to zero. There, the rounding error of the central-difference $$J''$$ (about $10^{-9}$) is strongly amplified in the step, because the step divides by a number close to zero. Perturbing the initial value by as little as $10^{-12}$ nm changes that rounding pattern and moves the tenth-step thickness by more than 200 nm.

```text
sensitivity of the diverging trajectory to the initial value (10th-step thickness):
  d0=1540.000000000000 -> 1636.55 nm
  d0=1540.000000000001 -> 1855.29 nm
  d0=1540.000000000100 -> 1854.98 nm
```

What reproduces is the fact that the method never converges and wanders 100 to 400 nm from the minimum, not any particular iterate.

## 4. The limits of Newton's method

What becomes harder for Newton's method when there are several parameters? In this post the thickness was the only parameter, so $$J''(d)$$ was a scalar. Real metrology, however, often fits several parameters at once, such as thickness, refractive index and extinction coefficient.

With $n$ parameters, $$J''$$ becomes an $n \times n$ Hessian matrix. It must be computed and inverted at every step. Even though it is symmetric, it holds $n(n+1)/2$ distinct second derivatives. With two thicknesses and three dispersion coefficients, five parameters in all, that means 15 numerical second derivatives per step. The Gauss-Newton method of section 5 needs only the first derivatives of the residuals.

Cost is not the only problem. The negative-curvature risk seen in section 3 remains. That is why Newton's method is not used bare in practice but always paired with a safeguard. A line search keeps the Newton direction and shrinks the step until $J$ actually decreases. A trust region sets a radius within which the quadratic model is believed and moves only inside it. The LM method of the next post belongs to the trust-region family.

## 5. How does Gauss-Newton approximate the Hessian?

Is there a way to avoid computing the full Hessian and also avoid negative curvature? There is, if we use the fact that the objective is a sum of squares. Such a problem is called a nonlinear least-squares problem. What makes it special is that the objective has a fixed form: the sum of squares of the residuals $r_i(d) = R_{model}(d,\lambda_i) - R_{meas}(\lambda_i)$. The residual is the difference between the model and measured reflectance at the $i$-th wavelength.

$$ J(d) = \frac{1}{2}\sum_i r_i(d)^2 $$

Differentiating this form directly gives the first and second derivatives.

$$ J'(d) = \sum_i r_i(d)\, r_i'(d), \qquad J''(d) = \sum_i \Big[ r_i'(d)^2 + r_i(d)\, r_i''(d) \Big] $$

Here $$r_i'(d)$$ is the sensitivity: how strongly the reflectance at wavelength $\lambda_i$ responds to thickness. $$r_i''(d)$$ is how that sensitivity changes with thickness. Newton's method uses all of $$J''(d)$$. Gauss-Newton discards the second term $$\sum_i r_i(d) r_i''(d)$$ entirely and keeps only the first as an approximate Hessian.

$$ J''(d) \;\approx\; \sum_i r_i'(d)^2 $$

In the general multi-parameter case this approximate Hessian is written $J^TJ$. This $J$ is the Jacobian of the residual vector: the matrix that collects the derivative of each residual with respect to each parameter. It shares its letter with the objective $J(d)$, but we follow convention. In this post, $J$ in $J^TJ$ and $J^T\mathbf{r}$ is the Jacobian, and $J$ in $J(d)$, $$J'$$ and $$J''$$ is the objective.

The discarded second term is a product of the residual $r_i$ and the residual's curvature $$r_i''$$. If the model fits the data well and the residuals are small, this term was small to begin with. The same holds when the model is locally near-linear, so that $$r_i''$$ is small. Either way, dropping it costs little.

The same approximation can be seen from another side: at every step, straighten each residual into a line at the current point.

$$ r_i(d+\Delta d) \approx r_i(d) + r_i'(d)\,\Delta d $$

Choosing the $\Delta d$ that minimizes the sum of squares of these lines, $$\frac{1}{2}\sum_i \big[ r_i(d) + r_i'(d)\,\Delta d \big]^2$$, gives exactly the step formula below. Gauss-Newton, in other words, solves one straight-line fit, a linear least-squares problem, per step. It is like replacing a winding mountain path with a flat map of where you stand, choosing where to go, taking one step, and redrawing the map.

The sum of squares of a linear model is quadratic in $\Delta d$. Its coefficient on $\Delta d^2$ is $$\frac{1}{2}\sum_i r_i'^2 \ge 0$$, so it is always a bowl that opens upward. The good property of the approximate Hessian discussed below comes from here.

The discarded term $$r_i r_i''$$ reads off the same picture. It is how far the residual bends away from its line ($$r_i''$$), multiplied by the size of the residual ($r_i$).

With this approximation the step becomes:

$$ d_{k+1} = d_k - \frac{\sum_i r_i'(d_k)\, r_i(d_k)}{\sum_i r_i'(d_k)^2} $$

In the general multi-parameter case this is the normal equation $(J^TJ)\,\Delta\mathbf{d} = -J^T\mathbf{r}$. In code:

```python
# core of gauss_newton.py (full code: _code/optimization-newton-gauss-newton/)
def gauss_newton(d0, wavelength_nm, measured_R, n_iter=100, h=1e-3):
    d = d0
    d_hist, J_hist = [d], [objective(d, wavelength_nm, measured_R)]
    for _ in range(n_iter):
        r = residual(d, wavelength_nm, measured_R)
        Jr = numerical_jacobian(d, wavelength_nm, measured_R, h)
        step = -np.sum(Jr * r) / np.sum(Jr ** 2)  # (J^T J) Δd = -J^T r
        d = d + step
        d_hist.append(d)
        J_hist.append(objective(d, wavelength_nm, measured_R))
    return np.array(d_hist), np.array(J_hist)
```

This approximate Hessian has an important property that Newton's true Hessian lacks. In this problem the approximate Hessian is $$\sum_i r_i'^2$$, the sum of squared sensitivities. A sum of squares cannot be negative, and it is positive as long as a single wavelength responds to thickness. The same holds with several parameters: $J^TJ$ is always positive semidefinite, and positive definite whenever the Jacobian has full rank. So in Gauss-Newton the sign of the approximate curvature never flips. The negative curvature that made Newton's method diverge in section 3 never arises in the first place.

## 6. Running Gauss-Newton from the same failure point

The green curve in Figs 2 and 3 is Gauss-Newton. From $d_0=1540$ nm, the very starting point at which Newton's method diverged, Gauss-Newton reached the noise floor by the third step. That is faster even than gradient descent ($\alpha=300$), which took five steps under the same conditions.

| Method | Result at $d_0=1540$ nm |
|---|---|
| Gradient descent ($\alpha=300$) | 1490.12 nm, converged in 5 steps |
| Newton | no convergence in 10 steps, over 100 nm from the minimum |
| Gauss-Newton | 1490.12 nm, converged in 3 steps |

The shape of the convergence reveals the character of the method. The distance to the minimum falls 49.9 → 20.3 → 1.77 → 0.0036 nm. From then on it shrinks by a factor of about $7.3\times10^{-4}$ per step. A constant ratio means that, strictly speaking, this is linear convergence. The ratio equals the ratio of the discarded term to the kept one at the solution, $$\lvert \sum_i r_i r_i'' \rvert / \sum_i r_i'^2$$. In this problem the residual is nothing but noise, so the discarded term is small. That is why the convergence, though linear, is hard to tell apart from quadratic.

The whole difference comes from one fact: whatever the sign of the true curvature, $$\sum_i r_i'^2$$ is never negative. That is exactly why metrology software standardizes on Gauss-Newton (or on LM, the subject of the next post) rather than plain Newton. Saving the cost of second derivatives helps, but this structural stability matters more.

## 7. Gauss-Newton is not a cure-all either

Gauss-Newton is not safe in every situation. The discarded term $$\sum_i r_i r_i''$$ is not always negligible. Three failure conditions are known.

First, if the model fits the data poorly and the residuals themselves are large, the discarded term grows too. Then, far from converging quadratically, the method may manage only linear convergence, or diverge. Conversely, on a zero-residual problem, where the residual vanishes at the solution, Gauss-Newton recovers the same quadratic convergence as Newton. Whether the residual is large can be judged by comparing the RMS of the residuals after the fit with the measurement noise. At the minimum of this problem the residual RMS is 0.0040, the same as the noise standard deviation (0.004). When the residual is at the noise level like this, the problem can safely be treated as close to zero-residual.

Second, if the Jacobian lacks rank or is close to singular, the approximate Hessian $J^TJ$ nearly vanishes. In this problem that means $$\sum_i r_i'^2$$ is close to zero: the reflectance barely responds to thickness. The discarded term is then no longer negligible by comparison, and the solution of the normal equation, the step itself, becomes far too large. Section 6 of [post 3](/en/posts/optimization-levenberg-marquardt/) reproduces this situation with a model whose refractive index is wrongly set to 1.02.

Third, if the starting point lies in the basin of a different local minimum, Gauss-Newton converges to that minimum, as it must. A basin is the region from which the method descends to the same local minimum. Indeed, moving $d_0$ to around 1300 nm gives 1293 nm, and moving it to around 1690 nm gives 1689 nm. Both are neighbouring local minima seen in Fig 2 of post 1. The stability of Gauss-Newton does not mean "it finds the global minimum"; it means something closer to "once it has a direction, it goes straight there without wandering."

## Summary

Newton's method promises quadratic convergence in theory. But the promise holds only where the objective is locally convex. On this problem, folded by interference fringes, an initial value just 40 nm off is enough to keep it from converging at all.

Gauss-Newton uses the sum-of-squares structure of the objective to approximate the Hessian by $J^TJ$. Because this approximate curvature never flips sign, Newton's failure mode disappears altogether. The price is a different one: convergence slows when the residuals are large.

For a problem whose objective is a sum of squares and whose residuals are small, then, there is little reason to use plain Newton. Use Gauss-Newton there, and if the steps jump around or the sensitivity is weak, use the LM method of the next post. Neither chooses which basin to end up in; [post 4](/en/posts/optimization-global-heuristics/) takes up that problem.

The next post covers LM. It uses a damping parameter to stabilize the cases where the Gauss-Newton step grows too large or the Jacobian is nearly singular. It is built to move smoothly between gradient descent and Gauss-Newton, and it is the de facto standard in metrology. The first condition of section 7, slow convergence when the residuals are large, remains even with LM, because near the solution it uses the same approximate Hessian as Gauss-Newton.

## References

- D. Bindel, "Gauss-Newton and nonlinear least squares" (lecture notes, 2023-04-10), CS 4220 Numerical Analysis, Cornell University, Spring 2023. [cs.cornell.edu/courses/cs4220/2023sp/lec/2023-04-10.pdf](https://www.cs.cornell.edu/courses/cs4220/2023sp/lec/2023-04-10.pdf)
- K. Madsen, H.B. Nielsen, O. Tingleff, "Methods for Non-Linear Least Squares Problems," 2nd ed., IMM, Technical University of Denmark, 2004. [imm.dtu.dk](https://www2.imm.dtu.dk/pubdb/edoc/imm3215.pdf)
