---
layout: post
title: "Optical Critical Dimension Metrology 3 — Why Does p Polarization Converge So Slowly as Orders Are Added?"
date: 2027-01-18 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ocd-rcwa-tm-factorization/
page_id: ocd-rcwa-tm-factorization
categories: [Optics, Scatterometry]
tags: [ocd, rcwa, scatterometry, fourier-factorization, tm-polarization]
description: "Fields that break at the line walls make p-polarized RCWA converge slowly. Li's factorization rules, and what the 408 nm dip of post 1 was."
math: true
---

In [post 2](/en/posts/ocd-rcwa-fourier-modes/) I built s-polarized RCWA from scratch. Fourier-expanding the permittivity of a grating layer and splitting the field into the plane waves of the diffraction orders left one eigenvalue problem per layer. With 10 orders on each side, that calculation got the reflection coefficient right to the $10^{-5}$ level. Post 2 ended on a remark, though: post 1 and opticore use 30 orders on each side for the reference target not because of s polarization but because of p polarization.

This post takes on p polarization. It asks two questions. Why does the p calculation converge so slowly as orders are added? And what was the narrow dip in [post 1](/en/posts/ocd-subwavelength-grating/), where $\Psi$ fell to 20.5° near 408 nm?

The answer first. In p polarization the transverse component of the electric field jumps every time it crosses a line wall, by the ratio of the permittivities of silicon and air, which at 400 nm is more than a factor of 30. If that broken field is multiplied by the broken permittivity with the convolution matrix of post 2, the error falls only as $1/M$ however many orders are added. A rule that says to divide by the reciprocal of the permittivity instead of multiplying by the permittivity (Li 1996) fixes this. The same break also sends p-polarized light strongly into diffraction orders inside the silicon. The place where that share peaks is the dip of post 1.

Notation and the reference target are those of posts 1 and 2. $x$ is the periodic direction, $y$ runs along the lines, $z$ is the depth toward the substrate, and the plane of incidence is perpendicular to the lines. The time dependence is $e^{-i\omega t}$, the complex refractive index is $N = n + ik$, and the transverse wavenumber of a diffraction order is $$k_m = \sin\theta - m\lambda/P$$. The reference target is a silicon line of 100 nm pitch, 45 nm CD, 80 nm height and 86° sidewall angle, at 65° incidence.

## 1. What Changes in p Polarization

Start with the easiest way to carry the code of post 2 over to p polarization. Write the field as the magnetic field alone, and wherever the permittivity multiplies something, put in the convolution matrix $$[\![\varepsilon]\!]$$ as in post 2. The resulting calculation looks perfectly healthy. On a lossless grating the reflected and transmitted powers of all orders add up to 1 within $10^{-14}$, and the reflection coefficient comes out at plausible values. But put in a rectangular line (fill factor 0.45, height 80 nm) at 400 nm and raise the orders on each side from 10 to 120, twelve times as many, and the error in $$r_p$$ falls from $1.6 \times 10^{-2}$ to $1.3 \times 10^{-3}$, only twelve times. For s polarization on the same line it falls from $2.5 \times 10^{-5}$ to $1.6 \times 10^{-8}$, by a factor of 1500. The error shrinks only in proportion to the number of orders; it goes as $1/M$.

What is different becomes clear from the fields. In p polarization the magnetic field lies along the lines. It has the single component $$H_y$$, while the electric field has the two in-plane components $$E_x$$ and $$E_z$$. Writing the magnetic field as $$h = Z_0 H_y$$, with the vacuum impedance $$Z_0$$, gives it the same units as the electric field, and Maxwell's equations become three lines.

$$ \varepsilon E_x = -\frac{i}{k_0}\frac{\partial h}{\partial z}, \qquad \varepsilon E_z = \frac{i}{k_0}\frac{\partial h}{\partial x}, \qquad \frac{\partial E_x}{\partial z} - \frac{\partial E_z}{\partial x} = i k_0 h $$

For s polarization one Helmholtz equation in $$E_y$$ was all there was. Here the permittivity enters in two separate places, and the two places behave differently.

A line wall is a plane of constant $x$. At the wall the tangential electric field $$E_z$$ must be continuous, and so must the normal electric displacement $$D_x = \varepsilon E_x$$. Then $$E_x$$ itself cannot be continuous. Since $$D_x$$ is the same on both sides of the wall, $$E_x$$ jumps by the ratio of the permittivities. At 400 nm the permittivity of silicon is $30.8 + 4.3i$, with magnitude 31. In other words, the transverse component of the electric field jumps by more than a factor of 30 at every wall it crosses.

<img src="/assets/img/posts/ocd-rcwa-tm-factorization/en/fig1-wall-fields.png" alt="Magnitudes of E_x, D_x and E_z across one period of a rectangular silicon line" width="900">
_Fig 1. p-polarized fields at mid-height of a rectangular silicon line (grey, fill factor 0.45), computed at 400 nm, 65° incidence, 60 orders on each side. (a) $$\lvert E_x\rvert$$ jumps by a little over a factor of 30 at the walls; the ripples next to the walls are traces of truncating the orders. (b) $$\lvert D_x\rvert$$ is continuous across the walls. The notch just inside the left wall stays at the same place and depth when the orders go from 30 to 120, so it is a real feature of the field. (c) $$\lvert E_z\rvert$$, parallel to the walls, is continuous too._

Fig 1 shows these boundary conditions in a computed field. $$\lvert E_x\rvert$$ is 0.4–0.7 on the air side and drops below 0.15 once it enters the silicon (a). At the same places $$\lvert D_x\rvert$$ does not break, and swells to 4.5 inside the silicon (b). $$\lvert E_z\rvert$$, parallel to the walls, only bends at the walls without breaking (c). Compared 0.5 nm on either side of a wall, the ratio of $$\lvert E_z\rvert$$ is 0.99 and that of $$\lvert D_x\rvert$$ is 0.90. $$D_x$$ is steep just inside the wall, so it changes that much even across 1 nm.

For s polarization the field was parallel to the walls and smooth everywhere. For p polarization the smooth $$D_x$$ has to be obtained by multiplying the broken $$E_x$$ by the broken $\varepsilon$. The convolution matrix of post 2 does not do that product properly. The next section explains why.

## 2. Where Does a Fourier Product of Two Broken Functions Go Wrong

Take the product $u = fg$ of two periodic functions. Its Fourier coefficients are the convolution of the coefficients of the two functions.

$$ u_n = \sum_{m} f_{n-m}\, g_m $$

With infinite series this is exact. In a calculation the coefficients of $g$ are kept only from $-M$ to $+M$, so the sum is cut to that range too. The coefficients of the product are then the convolution matrix $$[\![f]\!]$$ of post 2 applied to the coefficient vector of $g$. Computing a product from truncated coefficients this way is called **Laurent's rule**. It is what post 2 did when it wrote $$\varepsilon E_y$$ as $$[\![\varepsilon]\!]\mathbf{S}$$.

The trouble starts when the two functions break at the same place. Look at it with the simplest possible toy. $f = \varepsilon(x)$ is a step equal to 12 over a width of 0.45 in the middle of the period and 1 elsewhere. $g = 1/\varepsilon$ breaks at the same places in the opposite direction. Their product is 1 everywhere and of course does not break (Fig 2(a)). This has the same shape as p polarization, where $\varepsilon$ times $$E_x$$ gives a continuous $$D_x$$. The question is this: knowing the coefficients of $g$, can we recover the coefficients of the product $fg = 1$?

<img src="/assets/img/posts/ocd-rcwa-tm-factorization/en/fig2-factorization-toy.png" alt="Two broken functions and their product, the product rebuilt near a wall by the two rules, and the error against the number of orders" width="900">
_Fig 2. (a) The permittivity $\varepsilon$ (fill factor 0.45, line value 12) and $1/\varepsilon$ break in opposite directions at the walls, and their product is a continuous 1. (b) The product rebuilt from truncated orders, near the right wall (dotted line). Laurent's rule overshoots to about 2.3 at the wall however many orders are used; the inverse rule gives 1 at every order. (c) The error of coefficient 0 under Laurent's rule falls as $M^{-1}$, and the overshoot at the wall does not fall at all. The error of the inverse rule is at round-off level._

Laurent's rule gets it wrong. Coefficient 0 of the product should be 1, but it is off by 0.093 with 10 orders on each side, 0.013 with 80 and 0.0032 with 320. The slope is $-0.98$: it falls exactly as $1/M$ (Fig 2(c)). In space the picture is even clearer (Fig 2(b)). Far from the wall the product approaches 1 as orders are added. At the wall, though, it does not come out as 1 but shoots up to about 2.3. Adding orders only narrows the spike; its height stays. With 320 orders the overshoot is 1.27.

Li (1996) found the value this overshoot tends to as a theorem. If two functions jump by $\hat f$ and $\hat g$ at the same point, the product under Laurent's rule overshoots there by $$\lvert\hat f\hat g\rvert/8$$. In the toy $\hat f = 11$ and $\hat g = -11/12$, which gives $121/96 = 1.26$. The computed 1.27 is heading for this value. Mathematicians call this nonuniform convergence. At each point the series does converge in the end, but somewhere near the wall there is always a place where it is badly wrong.

Why does this happen? A step synthesized from finitely many terms overshoots and ripples at the wall (the Gibbs phenomenon in Fig 2 of post 2). If only one of the two functions breaks at a point, the series of the other converges smoothly near it and only one side ripples. If both break at the same point, both series ripple together, and their ripples are multiplied at the same place. The product of the ripples does not average to zero, so it does not go away, and it drags coefficient 0 along with it.

The fix is to read the product backwards. Write $g = (1/f)\,u$. In this product $1/f$ breaks but $u$ is continuous. No two functions break together, so Laurent's rule is valid: $$\mathbf{g} = [\![1/f]\!]\,\mathbf{u}$$. Solving for $u$ gives

$$ \mathbf{u} = [\![1/f]\!]^{-1}\,\mathbf{g} $$

This is called the **inverse rule**. Instead of multiplying by the permittivity, it divides by the matrix built from the reciprocal of the permittivity. In the toy it returns a product equal to 1 within $2 \times 10^{-15}$ at every order (Fig 2(b), (c)). The toy is reproduced to round-off only because the product is a constant. In general the product from the inverse rule does not overshoot at the wall and converges uniformly.

Capacitors in series give the picture. Stack two dielectric plates and apply an electric field normal to them: what is the same in both plates is $D$, and the electric field divides in inverse proportion to the permittivities. The combined permittivity is therefore the mean of the reciprocals, the harmonic mean. That is exactly the situation of $$E_x$$ crossing a wall. Laurent's rule is a calculation built on the arithmetic mean of the permittivity; the inverse rule is one built on the harmonic mean. The next section shows that this statement holds exactly as equations.

## 3. What Do Li's Rules Say to Multiply, and When

Li sorted products of two broken functions into three types. For two periodic functions that are bounded and smooth in pieces:

- If they never break at the same place, multiply them with Laurent's rule.
- If they break at the same places but fill in each other's breaks so that the product is continuous, Laurent's rule cannot be used, and in most cases the inverse rule can.
- If they break at the same place and the product breaks too, neither rule can be used.

The "in most cases" of the second type comes with a condition on the signs of the real or imaginary part of $1/f$. A grating whose two materials both have a positive real permittivity, such as silicon and air, satisfies it. The third type appears in conical incidence, where the plane of incidence is oblique to the lines. There the field components have to be rewritten as normal and tangential to the walls, and that is left for a later post.

Now apply the rules to the three equations of section 1. The permittivity enters two products.

- $$D_x = \varepsilon E_x$$: $\varepsilon$ and $$E_x$$ break in opposite directions at the walls, and the product is continuous. This is the second type, so the inverse rule gives $$\mathbf{D}_x = [\![1/\varepsilon]\!]^{-1}\mathbf{E}_x$$, that is, $$\mathbf{E}_x = [\![1/\varepsilon]\!]\,\mathbf{D}_x$$.
- $$\varepsilon E_z$$: $\varepsilon$ breaks but $$E_z$$ is continuous. This is the first type, so Laurent's rule gives $$[\![\varepsilon]\!]\mathbf{E}_z$$.

The point is that the same permittivity enters through different matrices depending on the field component. Expanding $h$ into order amplitudes as in post 2, inserting it in the three equations and eliminating $$E_x$$ and $$E_z$$ leaves an equation for the vector $\mathbf{h}$ of order amplitudes.

$$ \frac{d^2\mathbf{h}}{dz^2} = -k_0^2\,[\![1/\varepsilon]\!]^{-1}\left(\mathbf{I} - \mathbf{K}\,[\![\varepsilon]\!]^{-1}\mathbf{K}\right)\mathbf{h}, \qquad \mathbf{K} = \mathrm{diag}(k_m) $$

It becomes an eigenvalue problem of the same form as in post 2.

$$ [\![1/\varepsilon]\!]^{-1}\left(\mathbf{I} - \mathbf{K}\,[\![\varepsilon]\!]^{-1}\mathbf{K}\right)\mathbf{w}_j = q_j^2\,\mathbf{w}_j $$

The easy way of section 1, which uses Laurent's rule only, has $$[\![\varepsilon]\!]$$ in place of the leading $$[\![1/\varepsilon]\!]^{-1}$$. This is the form of the TM equations in the 1995 formulation (Moharam et al.), and this post calls it the Laurent form.

Check the equation in two limits. First a uniform layer. If the permittivity is a constant, $$[\![1/\varepsilon]\!]^{-1} = \varepsilon\mathbf{I}$$ and $$[\![\varepsilon]\!]^{-1} = \mathbf{I}/\varepsilon$$, and the eigenvalues become $$q_m^2 = \varepsilon - k_m^2$$, the same as for s polarization. In a uniform medium polarization does not change the depth wavenumber, so this is as it should be.

The more interesting limit keeps the zeroth order alone ($M = 0$). Every matrix shrinks to a single number: $$[\![\varepsilon]\!]$$ becomes the mean permittivity $$\langle\varepsilon\rangle$$, and $$[\![1/\varepsilon]\!]^{-1}$$ becomes the reciprocal of the mean reciprocal, $$\langle 1/\varepsilon\rangle^{-1}$$. These are the two effective permittivities of section 3 of post 1, the arithmetic mean $$\varepsilon_\parallel$$ and the harmonic mean $$\varepsilon_\perp$$. The eigenvalue is

$$ q^2 = \varepsilon_\perp\left(1 - \frac{\sin^2\theta}{\varepsilon_\parallel}\right) $$

which is the p-polarized equation of a uniaxial film with permittivity $$\varepsilon_\perp$$ across the layer and $$\varepsilon_\parallel$$ along the depth. It is the film of post 1, where the transverse component of p-polarized light sees $$\varepsilon_\perp$$ and the depth component sees $$\varepsilon_\parallel$$. Slicing the reference target into 32 layers and solving with $M = 0$ gives a reflection coefficient equal to that of the uniaxial effective-medium film of post 1 within $7 \times 10^{-16}$. Just as the s-polarized effective medium of post 2 was RCWA with one order, the p-polarized effective medium is RCWA with one order and the inverse rule.

With the Laurent form, $M = 0$ puts $$\langle\varepsilon\rangle$$ in both places and gives an isotropic film. Form birefringence disappears. At 600 nm with fill factor 0.45, $$\varepsilon_\parallel = 7.57$$ and $$\varepsilon_\perp = 1.73$$. The Laurent form shows the field crossing the walls a permittivity of 7.57 instead of 1.73. This is where the capacitor picture of section 2 holds as an equation.

Adding orders shrinks the difference between the two forms, but the matrices never become equal. The convolution matrix of a broken function is a Toeplitz matrix, and the inverse of a Toeplitz matrix is in general not Toeplitz. So $$[\![\varepsilon]\!]^{-1}$$ and $$[\![1/\varepsilon]\!]$$ differ however many orders are kept (Li 1996, section 4). Even so, the two forms end at the same reflection coefficient. In Li's words, both forms are mathematically rigorous. What differs is whether the convergence is uniform, and in numerical work that difference decides the outcome.

The rule has a history. Li and Haggans (1993) showed that TM calculations for metallic gratings converge slowly as orders are added. In 1996 Lalanne and Morris, and separately Granet and Guizal, rewrote the TM equations and sped up the convergence dramatically. The same year Li wrote that their discovery appeared empirical, and established with the theorems above why it works. The code of post 1 uses this form as well. opticore started out with the Laurent form and switched to the inverse rule in a code review (R1). According to its header notes, before the switch the result for a dielectric grating was off by about 0.2 %, and the −1st-order efficiency of a silver grating by 14 % with 15 orders on each side and still 7 % with 60.

## 4. What Changes in Joining Layers and Checking the Result

Layers are joined by the folding of section 5 of post 2, unchanged. Starting from the substrate, the calculation climbs one layer at a time and summarizes the whole structure below as one matrix. What changes is the pair of fields being matched. For s polarization it was $$E_y$$ and $$H_x$$; for p polarization it is $h$ and $$E_x$$, which are continuous across the interfaces. Let $\mathbf{Z}$ be the matrix that gives the order amplitudes of $$E_x$$ at a plane from those of $h$ ($$\mathbf{E}_x = \mathbf{Z}\mathbf{h}$$). The substrate holds only downgoing plane waves, so the fold starts from $$\mathbf{Z} = \mathrm{diag}(q_{\mathrm{sub},m}/\varepsilon_\mathrm{sub})$$.

For the modes of a layer, the matrix on the $h$ side is the eigenvector matrix $\mathbf{W}$, and the matrix on the $$E_x$$ side, after the inverse rule, is $$\mathbf{V} = [\![1/\varepsilon]\!]\,\mathbf{W}\mathbf{Q}$$. Replacing $\mathbf{W}\mathbf{Q}$ by $\mathbf{V}$ in the equations of post 2 is all it takes.

$$ \mathbf{R} = (\mathbf{V} + \mathbf{Z}\mathbf{W})^{-1}(\mathbf{V} - \mathbf{Z}\mathbf{W}), \qquad \mathbf{Z}_\text{top} = \mathbf{V}\,(\mathbf{I} - \mathbf{X}\mathbf{R}\mathbf{X})\left[\mathbf{W}(\mathbf{I} + \mathbf{X}\mathbf{R}\mathbf{X})\right]^{-1} $$

$\mathbf{X}$ is $$\mathrm{diag}(e^{i k_0 q_j d})$$ as in post 2. At the top, comparing with air, $$\mathbf{Z}_\mathrm{inc} = \mathrm{diag}(q_{\mathrm{inc},m})$$, gives $$\mathbf{r} = (\mathbf{Z}_\mathrm{inc} + \mathbf{Z})^{-1}(\mathbf{Z}_\mathrm{inc} - \mathbf{Z})\,\boldsymbol{\delta}$$. For a uniform film this $r$ equals $$r_p = (N_2\cos\theta_i - N_1\cos\theta_t)/(N_2\cos\theta_i + N_1\cos\theta_t)$$ of [Ellipsometry Theory 1](/en/posts/ellipsometry-electromagnetic-fresnel/), the form that defines the reflection coefficient as a ratio of magnetic fields.

In code, what differs from post 2 is the few lines that build the matrix of the eigenvalue problem. The full code is in `_code/ocd-rcwa-tm-factorization/rcwa_tm.py`.

```python
# Core of rcwa_tm.py: matrices of a grating layer (rule picks the form)
def tm_matrices(e_line, e_space, fill, M, k, rule="li"):
    E = conv_matrix(e_line, e_space, fill, M)          # [[eps]]
    Ei = np.linalg.inv(E)                              # E_z place: Laurent's rule
    if rule == "li":
        A = conv_matrix(1 / e_line, 1 / e_space, fill, M)   # E_x = [[1/eps]] D  (inverse rule)
    else:
        A = Ei                                         # E_x = [[eps]]^-1 D (Laurent form)
    K = np.diag(k)
    Mat = np.linalg.solve(A, np.eye(len(k)) - K @ Ei @ K)   # matrix of the eigenvalue problem
    return A, Ei, Mat

# Lines of the layer loop in solve_tm that differ from post 2
q2, W = np.linalg.eig(Mat)
V = A @ (W * q[None, :])                               # takes the place of W Q in post 2
R = np.linalg.solve(V + Z @ W, V - Z @ W)
```

As in post 2, the code was checked in six ways of different kinds.

| Check | Expected | Result |
|---|---|---|
| Uniform film (same material in lines and spaces) | $$r_p$$ of the film | difference $4 \times 10^{-16}$ |
| Lossless grating, $R + T$ over all orders (pitch 100, 400, 700 nm) | 1 | inverse rule $3 \times 10^{-15}$, Laurent form $1 \times 10^{-14}$ |
| Zeroth order only ($M = 0$) | inverse rule: uniaxial effective medium of post 1; Laurent form: isotropic $$\langle\varepsilon\rangle$$ film | difference $7 \times 10^{-16}$ |
| $$r_p$$ of the reference target, five wavelengths | code of post 1 (S-matrix, other time convention) | difference $4 \times 10^{-13}$ |
| $$r_p$$ of the reference target (inverse rule) and of a rectangular line (both forms), 2–200 orders on each side | opticore (commit 1740b0e) | difference $9 \times 10^{-11}$ |
| Efficiency of each order for the reference target with absorption switched off, TE and TM | opticore | difference $8 \times 10^{-13}$ |

The row to notice is the second. The Laurent form conserves energy within $10^{-14}$ too. Energy conservation tests whether the calculator is put together correctly; it does not test whether the truncation error is small. That is why the easy way of section 1 looked perfectly healthy. Catching a wrong rule takes either watching the convergence as the orders change or comparing with another implementation at the same number of orders.

The comparison with opticore is the second of these. opticore can run both forms, so it solved the rectangular line from 2 to 200 orders on each side with the inverse rule and with the Laurent form, and sent the results. For every number of orders and both forms they agree with my values within $9 \times 10^{-11}$. The numbers came with ten decimal places, so this difference is the size of the rounding. These are the values after aligning the two conventions already met in post 2 (opticore's $n - ik$ and its opposite sign for order numbers). The two implementations agree not only in the converged result but in every truncated answer, including those of the wrong form. The code of post 1 is an S-matrix implementation with the inverse rule, and it too agrees within $4 \times 10^{-13}$ at five wavelengths.

## 5. How Fast Does the Result Converge as Orders Are Added

Now the question of section 1 can be answered in numbers. Fig 3 plots the error in the reflection coefficient of the rectangular line against the number of orders, for two polarizations and two rules, measured from the value at 500 orders on each side.

<img src="/assets/img/posts/ocd-rcwa-tm-factorization/en/fig3-convergence.png" alt="Error in the reflection coefficient of a rectangular line against orders, for p polarization with Laurent's rule and Li's rule, and for s polarization" width="900">
_Fig 3. Error in the reflection coefficient of a rectangular silicon line (fill factor 0.45, height 80 nm) against the number of orders on each side, $M$. The reference is the value at 500 orders on each side. Dotted lines are guides with slopes $-1$, $-2$ and $-3$._

Three branches stand out. p polarization in the Laurent form follows $M^{-1}$ at both 400 nm and 600 nm; the slopes measured between 10 and 80 orders on each side are $-1.02$ and $-1.00$. p polarization with the inverse rule has $-2.00$ at 400 nm and $-1.46$ at 600 nm, and s polarization has $-2.95$ and $-2.89$. At 10 orders on each side the error of the Laurent form is $1.6 \times 10^{-2}$, and that of the inverse rule at 400 nm is $5.0 \times 10^{-4}$, thirty times smaller. At 120 orders it is three hundred times smaller. It is also confirmed that the two forms end at the same value: at 500 orders on each side they differ by $3 \times 10^{-4}$, which is the error the Laurent form still carries at that order.

Even the inverse rule falls short of the $M^{-3}$ of s polarization, because a break remains. The inverse rule handles the jump of the field at the walls, but the places where a wall meets the top face, the upper corners of the line, are left over. Near a right-angled dielectric corner the p-polarized field has a singularity, piling up and growing toward the corner. s polarization, whose field lies along the corner, has no such singularity. I take these corners to be why the inverse rule stays at $M^{-1.5}$ to $M^{-2}$. The lower corners of the rectangular line sit on a substrate of the same silicon and are not corners at all, so only the two upper ones remain.

What happens, then, when there are more corners? The sidewall of the reference target leans at 86°, and the calculation slices it into a staircase of thin rectangular slabs (post 2). Every step adds two corners. Fig 4 shows the convergence of the inverse rule at 400 nm as the number of slabs grows through 1, 4, 8, 16 and 32.

<img src="/assets/img/posts/ocd-rcwa-tm-factorization/en/fig4-slabs.png" alt="Convergence of the p reflection coefficient and its slope against the number of slabs in the sidewall" width="900">
_Fig 4. (a) Error in $$r_p$$ (inverse rule, 400 nm) when the sidewall of the reference target is sliced into 1 to 32 slabs. The reference for each slab count is the value at 400 to 600 orders on each side. The grey dashed line is s polarization with 32 slabs. (b) Slopes measured between 10 and 40 orders on each side. With more slabs, the convergence of p polarization slows toward $M^{-1}$._

More slabs, slower convergence. The slope between 10 and 40 orders on each side is $-2.20$ for one slab, $-1.92$ for four, $-1.53$ for eight, $-1.24$ for sixteen and $-1.12$ for thirty-two. The error at 40 orders grows from $1.9 \times 10^{-5}$ with one slab to $8.8 \times 10^{-4}$ with thirty-two, close to fifty times larger. With the same 32 slabs, s polarization keeps its slope of $-3.0$. A finer staircase brings the sidewall closer to its real shape, but makes the p calculation converge more slowly by the same token. For the reference target, the inverse rule is only about four times more accurate than the Laurent form and falls almost as $1/M$. The number of slices for the sidewall has to be chosen together with the number of orders, and that is the subject of the next post.

In practice the question comes down to how many orders to give the reference target. I solved the 32-slab reference target from 300 to 800 nm in 10 nm steps and converted its difference from the value at 200 orders on each side into $\Psi$ and $\Delta$, using the s value at 60 orders. Times are for solving one wavelength with numpy on a single Mac.

| Orders on each side, $M$ | 10 | 20 | 30 | 60 |
|---|---|---|---|---|
| Largest $$r_p$$ error | $5.2 \times 10^{-3}$ | $2.4 \times 10^{-3}$ | $1.5 \times 10^{-3}$ | $6.7 \times 10^{-4}$ |
| Largest $\Psi$ error (near 410 nm) | 0.30° | 0.13° | 0.08° | 0.03° |
| Largest $\Delta$ error (400–430 nm) | 0.40° | 0.15° | 0.10° | 0.04° |
| $\Psi$, $\Delta$ error above 500 nm | 0.07°, 0.15° | 0.04°, 0.08° | 0.02°, 0.05° | 0.01°, 0.02° |
| Time per wavelength | 8 ms | 33 ms | 79 ms | 0.49 s |

The yardstick is the signal of section 6 of post 1. Widening the CD by 1 nm moved $\Psi$ by 2.2° near 418 nm and $\Delta$ by 5.5° near 406 nm. A 1 nm change in height moved them by 0.3° and 1.4°. By size alone, the error at 10 orders on each side (0.30°, 0.40°) is comparable to the signal of a 1 nm change in height. At 30 orders it drops to a few percent of the signal of 1 nm of CD. Post 1 and opticore fit with 30 orders on each side, and this table shows the error that setting leaves. Doubling the orders roughly halves the error but costs six times the time. In work that repeats the same calculation tens of thousands of times, such as a library (post 7), that difference multiplies.

If the error falls as $1/M$, one might ask whether the limit can simply be extrapolated from the values at two orders. On the reference target it could not. The slope is not exactly $-1$ but about $-1.1$, and uneven from order to order, so the form $a + b/M$ does not fit. The limit extrapolated from 120 and 200 orders on each side was $1.8 \times 10^{-4}$ away from the value at 600 orders, farther than the value at 200 orders itself ($6.9 \times 10^{-5}$). It is also worth noting that the remaining error is not zero. The truncation error has a shape across wavelength, and when a measurement is fitted it can remain as a bias in the shape. That story is for post 8.

## 6. What Was the 408 nm Dip of Post 1

In section 4 of post 1, $\Psi$ of the reference target drew a narrow dip down to 20.5° near 408 nm, and the effective-medium film had no such dip. Post 2 got as far as showing that the dip is not in $$r_s$$ but in $$r_p$$. Now that there is a p-polarized calculator, the properties of the dip can be examined one at a time.

<img src="/assets/img/posts/ocd-rcwa-tm-factorization/en/fig5-dip-vs-pitch.png" alt="Magnitude of r_p of the reference target against the orders kept, and the position of the dip against pitch" width="900">
_Fig 5. (a) $$\lvert r_p\rvert$$ of the reference target for different numbers of orders kept on each side, $M$ (inverse rule). With the zeroth order alone there is no dip; from 2 orders on each side it settles at 407 nm. The dashed line is $$\lvert r_s\rvert$$. (b) Against pitch: the wavelength of minimum $$\lvert r_p\rvert$$, the threshold at which the −1st order grazes inside silicon, and the wavelength at which the second TM mode of the grating layer turns propagating._

First, the dip needs diffraction orders (Fig 5(a)). With 30 orders on each side, $$\lvert r_p\rvert$$ drops to 0.303 at 407 nm. At the same place $$\lvert r_s\rvert$$ is smooth at a little over 0.8. Keep the zeroth order alone, which is the effective-medium film of post 1, and there is no dip. Adding the first order on each side produces a dip down to 0.42 at 397 nm, and from the second order on it settles at 406–407 nm. Solved in the Laurent form, the dip also stands at 407 nm from the second order on, with a depth different by only 0.02–0.07. The dip is physics made by the diffraction orders, not an artifact of the computing rule.

Next, the dip follows the pitch (Fig 5(b)). Changing the pitch from 80 nm to 130 nm in 10 nm steps moves the dip to 387, 396, 407, 421, 436 and 452 nm. As seen in section 2 of post 1, the −1st order (transverse wavenumber $\sin\theta + \lambda/P$) propagates inside silicon from the wavelength at which that value drops below the refractive index of silicon, that is, at shorter wavelengths. For 100 nm pitch this threshold is 420 nm. For each pitch the threshold is at 394, 406, 420, 435, 451 and 468 nm, and the dip always stands 6–16 nm on the short side of it. The angle of incidence, on the other hand, hardly moves it. At 45°, 55°, 65° and 75° the dip stays at 405–408 nm, while its depth changes a lot: 0.02, 0.14, 0.30 and 0.52. At 45°, $$\lvert r_p\rvert$$ falls to 0.02 and almost nothing is reflected.

So where does the p-polarized light go at the dip? Silicon absorbs at 400 nm, which makes it hard to account for the light. So I switched the absorption off by setting the permittivity of silicon to the square of its refractive index ($\varepsilon = n^2$) and counted the efficiency of each reflected and transmitted order (Fig 6). With absorption off, the dip moves 3 nm, to near 404 nm, and otherwise stays. With 100 nm pitch the only order that leaves into air is the zeroth. Into the silicon go the zeroth and the ±1st orders. These four add up to 1 within $10^{-12}$.

<img src="/assets/img/posts/ocd-rcwa-tm-factorization/en/fig6-order-efficiency.png" alt="Efficiency of each order for p and s polarization on the reference target with absorption in silicon switched off" width="900">
_Fig 6. Efficiency of each order for the reference target with absorption in silicon switched off (permittivity $n^2$), 30 orders on each side. The +1st order has transverse wavenumber $\sin\theta - \lambda/P$ and bends back against the incident direction; the −1st order bends forward, and it vanishes at wavelengths longer than 420 nm. (a) For p polarization the zeroth-order reflection falls to 1.4 % near the dip and most of the light goes into the +1st order. (b) For s polarization the zeroth-order reflection stays around 65 % over the same band._

At 404 nm p-polarized light reflects only 1.4 % in the zeroth order and transmits 16 % in the zeroth order. The remaining 82 % is bent into the ±1st orders inside the silicon: 72 % into the +1st order, which bends back against the incident direction, and 11 % into the −1st order, which bends forward. At the same place s-polarized light reflects 66 % in the zeroth order and sends only 10 % into the ±1st orders. The dip, in other words, is where the share of p-polarized light escaping into diffraction orders inside the silicon peaks. Without absorption, zeroth-order reflection drops by as much as is lost to diffraction; in real, absorbing silicon the trace remains as the dip in $$\lvert r_p\rvert$$.

Why does p polarization alone diffract this strongly? Going back to Fig 1 of section 1 suggests an answer. An $$E_x$$ that jumps by a factor of 30 at every wall carries large harmonics in itself, and the harmonics are the diffraction orders. The s-polarized field, parallel to the walls and smooth, has small harmonics. The same break that slows the calculation in section 5 sends the light into the diffraction orders here.

I stop short of naming exactly what resonance the dip is. One piece of supporting evidence is worth recording. Among the eigenmodes of the rectangular grating layer, p polarization too has a second mode, like the s polarization of section 4 of post 2. For 100 nm pitch this mode propagates in the grating layer at wavelengths shorter than 416 nm. When the pitch is varied from 80 to 130 nm, that wavelength moves with the dip, from 390 to 476 nm (dotted purple line in Fig 5(b)), and the dip stands 3–24 nm on its short side. What this calculation shows goes as far as this: the dip forms where the band in which the grating layer carries two paths for light overlaps the band in which the −1st order opens inside the silicon.

The dip matters in practice because of the numbers in section 6 of post 1. The places where 1 nm of CD moves $\Psi$ and $\Delta$ the most are 418 nm and 406 nm, right at this dip. And in the table of section 5, the truncation error is also largest near 410 nm. The band that carries the most shape information is the band where the p calculation is hardest. Both come from the same root, a field that breaks at the walls.

## Summary

- In p polarization the transverse electric field $$E_x$$ jumps at the line walls by the ratio of the permittivities, more than a factor of 30 for silicon at 400 nm. What is continuous across the walls is $$D_x = \varepsilon E_x$$ and $$E_z$$.
- Multiplying two functions that break at the same place with truncated Fourier series (Laurent's rule) leaves an overshoot at the wall that never goes away, and the coefficients of the product converge only as $1/M$. Reading the product backwards, applying Laurent's rule to the side that does not break and inverting the matrix (the inverse rule) removes the overshoot.
- With Li's rules the TM eigenvalue problem becomes $$[\![1/\varepsilon]\!]^{-1}(\mathbf{I} - \mathbf{K}[\![\varepsilon]\!]^{-1}\mathbf{K})\,\mathbf{w} = q^2\mathbf{w}$$. Cut to the zeroth order it is exactly the uniaxial effective medium of post 1; the Laurent form loses the form birefringence.
- The Laurent form conserves energy too. An energy check does not catch a wrong rule; convergence studies and comparisons with other implementations do. My code gives the same answer as the code of post 1 and as opticore, at every number of orders and in both forms.
- On a rectangular line the Laurent form converges as $M^{-1}$, the inverse rule as $M^{-1.5}$ to $M^{-2}$ and s polarization as $M^{-3}$. The finer the staircase of the sidewall, the more corners there are and the closer p convergence slows to $M^{-1}$. With 30 orders on each side the $\Psi$ and $\Delta$ errors of the reference target are below 0.1°.
- The 408 nm dip of post 1 is where the share of p-polarized light escaping into the ±1st orders inside the silicon peaks. With absorption switched off, zeroth-order reflection falls to 1.4 % and 82 % goes into the diffraction orders. The dip follows the pitch, hardly moves with the angle of incidence, and coincides with the band of largest shape sensitivity.

The next post turns to the sidewall. Slicing a sloped sidewall into a staircase brings it closer to its real shape the more slabs are used, but as this post showed, the more corners the staircase has, the more slowly the p calculation converges. It covers how to describe the shape of the sidewall with parameters, how many layers to slice it into, and how to choose the number of slabs and the number of orders together.

## References

- L. Li, "Use of Fourier series in the analysis of discontinuous periodic structures," *J. Opt. Soc. Am. A* **13**, 1870 (1996), [doi:10.1364/JOSAA.13.001870](https://doi.org/10.1364/JOSAA.13.001870). Three theorems on products of discontinuous functions, Laurent's rule and the inverse rule, and their application to TM gratings.
- P. Lalanne, G. M. Morris, "Highly improved convergence of the coupled-wave method for TM polarization," *J. Opt. Soc. Am. A* **13**, 779 (1996), [doi:10.1364/JOSAA.13.000779](https://doi.org/10.1364/JOSAA.13.000779). The new form of the TM equations.
- G. Granet, B. Guizal, "Efficient implementation of the coupled-wave method for metallic lamellar gratings in TM polarization," *J. Opt. Soc. Am. A* **13**, 1019 (1996), [doi:10.1364/JOSAA.13.001019](https://doi.org/10.1364/JOSAA.13.001019). Another remedy from the same year.
- L. Li, C. W. Haggans, "Convergence of the coupled-wave method for metallic lamellar diffraction gratings," *J. Opt. Soc. Am. A* **10**, 1184 (1993), [doi:10.1364/JOSAA.10.001184](https://doi.org/10.1364/JOSAA.10.001184). Showed that TM convergence is slow for metallic gratings.
- M. G. Moharam, E. B. Grann, D. A. Pommet, T. K. Gaylord, "Formulation for stable and efficient implementation of the rigorous coupled-wave analysis of binary gratings," *J. Opt. Soc. Am. A* **12**, 1068 (1995), [doi:10.1364/JOSAA.12.001068](https://doi.org/10.1364/JOSAA.12.001068). TM formulation in the Laurent form.
- D. E. Aspnes, A. A. Studna, "Dielectric functions and optical parameters of Si, Ge, GaP, GaAs, GaSb, InP, InAs, and InSb from 1.5 to 6.0 eV," *Phys. Rev. B* **27**, 985 (1983), [doi:10.1103/PhysRevB.27.985](https://doi.org/10.1103/PhysRevB.27.985). Optical constants of silicon; the table was taken from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si&page=Aspnes) (CC0).
- Code: `_code/ocd-rcwa-tm-factorization/` in the repository (rcwa_tm.py, study.py, verify.py, generate_figures.py).
