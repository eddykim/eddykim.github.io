---
layout: post
title: "Optical Critical Dimension Metrology 4 — How Many Slabs Should a Sloped Sidewall Be Sliced Into?"
date: 2027-01-20 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ocd-profile-staircase/
page_id: ocd-profile-staircase
categories: [Optics, Scatterometry]
tags: [ocd, rcwa, scatterometry, staircase-approximation, sidewall-angle]
description: "How to set the width and number of slabs when RCWA slices a sloped sidewall into a staircase, and how to match them to the diffraction orders."
math: true
---

[Post 3](/en/posts/ocd-rcwa-tm-factorization/) left one piece of homework. The sidewall of the reference target leans at 86°, while RCWA can only solve gratings whose walls stand upright within each layer. So the sidewall is replaced by a staircase, a stack of thin rectangular slabs. More slabs bring the shape closer to the real one, but they also add corners, and the p-polarized calculation converged more slowly for it. How many slabs should it be, then?

This post answers three questions. At what height should the width of a slab be read? How are the number of slabs and the number of orders chosen together? And what happens when the staircase changes in the middle of a shape fit?

The answers first. Read the width at the mid-height of the slab. A slab thickness of about $P/2M$ is enough: the pitch divided by twice the number of orders, which is the length that the finest diffraction order kept in the calculation can tell apart. Slicing thinner than that hardly lowers the total error, because the truncation error is still there. For the reference target this comes down to about as many slabs as there are orders on each side. And decide how the slabs are shared among the segments of the profile once, when the fit starts, then keep that allocation to the end.

Notation and the reference target are those of the earlier posts: a silicon line of 100 nm pitch $P$, 45 nm CD, 80 nm height and 86° sidewall angle, at 65° incidence. $M$ is the number of diffraction orders on each side, and $N$ in this post is the number of slabs, not the refractive index. p polarization is solved with the inverse rule of post 3.

## 1. Which Numbers Describe the Shape of a Sidewall

Before building a staircase we have to decide what is being sliced. The shape model of OCD is a cross-section written as a few numbers, and those numbers are what a fit looks for.

The simplest model is a trapezoid. Once the height is set, four numbers remain: the top width (cd_top), the middle width (cd_mid), the bottom width (cd_bot) and the sidewall angle (swa) (Fig 1(a)). The four are tied together.

$$ \mathrm{cd_{bot}} - \mathrm{cd_{top}} = \frac{2\,\mathrm{ht}}{\tan(\mathrm{swa})}, \qquad \mathrm{cd_{mid}} = \frac{\mathrm{cd_{top}} + \mathrm{cd_{bot}}}{2} $$

Here ht is the height. With two equations, only two of the four are free. In other words, a trapezoid is fixed by three numbers, the height included. For the reference target the bottom is 11.2 nm wider than the top: 39.4 nm at the top and 50.6 nm at the bottom. An angle of 86° looks almost vertical, yet in terms of width the line spreads by a quarter of its CD.

Whichever two are chosen, the trapezoid is the same. As fitting parameters, however, they are not equivalent. With the middle width and the sidewall angle, changing the angle leaves the cross-sectional area of the line unchanged. With the bottom width and the sidewall angle, changing the angle changes the area as well. How this choice alters the correlations in a fit is a topic for post 6. This series uses the middle width, the sidewall angle and the height.

<img src="/assets/img/posts/ocd-profile-staircase/en/fig1-profile-staircase.png" alt="Trapezoidal cross-section with its parameters, top rounding and bottom footing, and one wall sliced into a staircase of eight slabs" width="900">
_Fig 1. (a) The trapezoid of the reference target and the numbers that describe it. The height and any two of the other four fix the shape. (b) A cross-section with top rounding and bottom footing added to the trapezoid (dotted line). (c) The right wall sliced into eight slabs, with the horizontal axis stretched far more than the vertical one. Only the staircase built from the width at mid-height passes alternately inside and outside the actual wall._

Real lines depart from the trapezoid. Two departures are common: rounding, where the top corners are worn off, and footing, where the wall flares outward at the bottom (Fig 1(b)). Whether such a parameter belongs in the model is judged by the size of its signal. I computed 300 to 800 nm in 10 nm steps and collected the largest movement of $\Psi$ and $\Delta$ for small changes in shape.

| Change | Largest change in $\Psi$ | Largest change in $\Delta$ |
|---|---|---|
| CD +1 nm | 2.16° | 4.75° |
| Sidewall angle +0.5° | 0.55° | 2.78° |
| Height +1 nm | 0.25° | 1.44° |
| Top rounding, radius 3 nm | 0.06° | 0.38° |
| Top rounding, radius 6 nm | 0.19° | 1.25° |
| Footing, 8 nm high, 3 nm per side | 1.07° | 3.38° |

Rounding with a 6 nm radius gives a signal comparable to 1 nm of height. The footing gives more than 0.5° of sidewall angle does. If such a feature is really there and the model leaves it out, its signal does not disappear; it moves into errors of the CD or the height. Conversely, rounding with a 3 nm radius stays below 0.4° in $\Delta$, so in a measurement with errors larger than that, adding it to the model will not determine it. Chen et al. (2018) are a good example. They saw in electron micrographs of a photoresist grating that the rounding of the top corners could not be ignored while the bottom corners showed nothing noticeable, and made only the top corners a parameter.

The rounding and footing here were computed with my own code only. opticore does not yet have a function that builds these two shapes, so they could not be compared.

## 2. What Width Should Each Step of the Staircase Have

Now slice the wall. Dividing the height into $N$ equal parts makes each slab $\Delta z = \mathrm{ht}/N$ thick. Inside a slab the actual wall runs at a slant, but the slab has only one width. The width at which height should it take? Let the candidates be the top face, the bottom face and the mid-height of the slab. With ever more slabs, all three tend to the same trapezoid.

<img src="/assets/img/posts/ocd-profile-staircase/en/fig2-width-rule.png" alt="Staircase error of the p reflection coefficient against the number of slabs when the slab width is read at the top face, the bottom face and mid-height" width="900">
_Fig 2. Staircase error for the three places to read the slab width (p polarization, 20 orders on each side). The reference is the value for 1024 slabs at the same number of orders. The widths at the top and bottom faces fall as $N^{-1}$, the width at mid-height as $N^{-2}$._

The difference is large (Fig 2). With 32 slabs at 400 nm, the error is $4.5 \times 10^{-3}$ for the top-face width, $4.0 \times 10^{-3}$ for the bottom-face width and $2.3 \times 10^{-4}$ for the mid-height width, which is nearly 20 times smaller. The slopes differ too. Doubling the slabs halves the error for the top and bottom faces and quarters it for mid-height.

The reason is area. If the wall is straight, the width at mid-height times the thickness equals exactly the area of silicon in that slab. One missing triangle and one extra triangle make up for each other (Fig 1(c)). When the area is right, so is the mean permittivity, the zeroth Fourier coefficient. The only thing still wrong is that inside the slab a little silicon near the wall sits slightly too high or too low. The top-face width leaves out a whole triangle.

Yet the staircase of the top-face width is not a badly shaped staircase. Written out, it is exactly the mid-height staircase of a trapezoid whose CD is smaller by

$$ \frac{\Delta z}{\tan(\mathrm{swa})} $$

which is 0.175 nm for 32 slabs. In other words, using the top-face width means solving, perfectly soundly, a line that is 0.175 nm too narrow.

In practice this is nasty. I took a spectrum computed with 256 slabs as the measurement and fitted the CD, sidewall angle and height with a 32-slab model. The mid-height model recovers the CD within 0.001 nm. The top-face model reports a CD that is 0.176 nm too large. And yet the residual after the fit is the same for both, 0.016° at most. A good residual does not mean a right answer. Reading the width at the wrong place cannot be caught from the fit residual; it shows only when the number of slabs is changed and the answer is seen to move.

Using the mid-height width is not a new prescription. Wei and Li (2008), slicing a photoresist grating with rippled walls into 13.3 nm slabs, also placed the wall at the middle value of each block. In code it is a matter of one line.

```python
# staircase.py: divide the height into n equal parts, read the width at `where` (top to bottom)
def slice_uniform(hw, ht, n, where="mid"):
    dz = ht / n
    off = {"mid": 0.5, "top": 0.0, "bot": 1.0}[where]
    z = ht - (np.arange(n) + off) * dz
    return [(dz, 2.0 * float(w)) for w in hw(z)]      # hw(z): half-width at height z
```

From Fig 2 alone the story seems to be over. Use the mid-height width, and since every doubling of the slabs cuts the error to a quarter, add a reasonable number of them. But Fig 2 comes with a condition: it was measured with the orders held at 20 on each side.

## 3. Why Does the Staircase Error Fall More Slowly as Orders Are Added

The mid-height width in Fig 2 goes as $N^{-2}$. Does it still when the orders are raised as far as they will go? To see that, the reference has to be the answer for the sloped wall itself, not the answer for a staircase. I computed 256 slabs at 120 and 160 orders on each side, extrapolated in $1/M$, and took the result as the reference. At the end of this section it is checked by an entirely different method.

<img src="/assets/img/posts/ocd-profile-staircase/en/fig3-orders-and-slabs.png" alt="Error left for each number of slabs as orders are added, and the staircase error collapsed on the ratio of orders to slabs" width="900">
_Fig 3. (a) Distance of $$r_p$$ from the sloped-wall value at 400 nm as orders are added. Coarse staircases stop early; 256 slabs keep falling as $1/M$. The grey triangles are a calculation factorized along the wall normal. (b) Staircase error (the difference from 256 slabs at the same number of orders) multiplied by $N$, against $M/N$. Different numbers of slabs fall on one curve. The dotted lines are $0.012\,M/N$ and 0.0225._

Adding orders changes the picture (Fig 3(a)). With 4 slabs the error stops at $5.7 \times 10^{-3}$ even at 400 orders on each side. With 8 slabs it stops at $2.8 \times 10^{-3}$, with 16 at $1.4 \times 10^{-3}$ and with 32 at $6.8 \times 10^{-4}$. The level where it stops is the error of the staircase itself, and every doubling of the slabs cuts it to a half, not to a quarter. In other words, with enough orders even the mid-height staircase goes as $N^{-1}$. The error of 32 slabs was $2.3 \times 10^{-4}$ at 20 orders on each side; adding orders made it three times larger.

That sounds odd. Adding orders should make the calculation more accurate, so why does the staircase error grow? Because as the calculation becomes more accurate, it begins to see the staircase. A flight of stairs seen from far away cannot be told from a slope; come closer and the steps appear. In a calculation that keeps $M$ orders on each side, the finest pattern has the period $P/M$. If the slabs are much thinner than that, the wall as the calculation sees it is a slope, and what is left is the small remainder after the area has been matched ($N^{-2}$). If the slabs are thick, the calculation resolves every single step. The answer is then not that of the slope but that of a different object, the staircase.

Fig 3(b) confirms this in numbers. With the staircase error multiplied by $N$ and plotted against $M/N$, the points from 4 to 64 slabs fall almost on one curve. At 400 nm the two ends of the curve are simple.

$$ N \times (\text{staircase error}) \approx \begin{cases} 0.012\,\dfrac{M}{N} & (N \gg M) \\[2mm] 0.0225 & (N \ll M) \end{cases} $$

The upper line means that the error goes as $N^{-2}$, the lower line that it goes as $N^{-1}$. It is not that one of the two rates is right and the other wrong. They belong to different sides of $M/N$.

Why does a resolved staircase go as $N^{-1}$? I understand it this way. The staircase and the slope differ only within a thin strip of width $\Delta z/\tan(\mathrm{swa})$ along the wall. Inside the strip, silicon and air interlock like the teeth of a saw. As post 3 showed, the p-polarized electric field sees a different average of a mixed layer depending on its direction. So even with the area matched, the strip responds differently from a smooth boundary, and the effect is proportional to the width of the strip, that is, to $1/N$. In s polarization no field breaks at the wall, so this should not happen. Indeed, the staircase error of s polarization has a slope of $-2.01$ at 20 orders on each side and at 80 alike.

Now look at the opposite side. What becomes of the truncation error when there are very many slabs? In section 5 of post 3, p convergence slowed as slabs were added. That slowing has a limit. In Fig 3(a), 32 and 256 slabs nearly overlap up to 30 orders on each side. Adding still more slabs does not make the truncation error any worse; at 400 nm it settles on a tail of $0.041/M$. As the staircase gets finer, the problem changes from the corners of the staircase to the sloped wall itself.

This $1/M$ tail comes from treating the wall as upright. The inverse rule of post 3 was built on taking $$E_x$$ as the component normal to the wall. The normal of the actual wall is turned 4° away from $x$. What is continuous at a sloped wall is not $$D_x$$ and $$E_z$$ but $$D_n$$ along the normal and $$E_t$$ along the tangent. A share of $\sin 4°$, or 7 %, of the discontinuous normal component leaks into $$E_z$$. The product rules of section 2 of post 3 are violated by that much, and as seen there, a wrongly taken product of discontinuous functions converges only as $1/M$.

If so, rewriting the products in terms of the normal and the tangent should remove the tail. Popov and Nevière (2000) set up such a formulation for gratings of arbitrary profile and named it fast Fourier factorization. According to the abstract, TM efficiencies then converge about as fast as TE. Following this idea, I wrote a separate solver that splits the field into components normal and tangential to the wall (grey triangles in Fig 3(a)). At 20 orders on each side the error drops tenfold, from $2.1 \times 10^{-3}$ to $2.1 \times 10^{-4}$, and at 60 orders it goes down to $1.6 \times 10^{-5}$. The direction of the wall was indeed the cause of the tail. This is also the check promised above. The reference obtained by extrapolation and this calculation, which uses no extrapolation, agree within $1.6 \times 10^{-5}$ at 400 nm and $1.9 \times 10^{-5}$ at 600 nm. The price is an eigenvalue problem twice the size.

This also settles a question left open in post 3. In section 5 of that post I wrote that extrapolating the 32-slab reference target in $1/M$ does not work. The red line in Fig 3(a) shows why. Up to around 40 orders on each side, 32 slabs follow the tail of the slope; after that the curve bends toward the value of the staircase itself. The 120 and 200 orders used for the extrapolation in post 3 were already past the bend. The extrapolation was not at fault. A curve with two destinations had been taken for a curve with one.

A paper that warns against the staircase approximation should be mentioned too. Popov et al. (2002) solved deep sinusoidal aluminium gratings with three theories and reported that replacing the profile by a staircase creates sharp field peaks at every corner, which the original profile does not have. The effect is especially pronounced in TM, and more slabs mean more peaks, which take more orders. They concluded that even in the limit of infinitely many slabs a staircase is not suited to represent the actual profile. I have read only the abstract. The target of this post is a silicon line whose walls stand nearly upright at 86°, and the quantity observed is the zeroth-order reflection coefficient, not the field near the wall. Under these conditions the answer of the staircase approaches that of the slope as $1/N$. The numbers of this post should not be carried over to metals or to gratings with strongly inclined walls.

## 4. How Are the Number of Slabs and the Number of Orders Chosen Together

There are two errors. The one from truncating the orders does not shrink with more slabs, and the staircase error does not shrink with more orders. Raising only one of them is wasted effort.

<img src="/assets/img/posts/ocd-profile-staircase/en/fig4-error-map.png" alt="Map of the total error of the p reflection coefficient for each combination of orders and slabs at 400 nm and 600 nm" width="900">
_Fig 4. Distance of $$r_p$$ from the sloped-wall value for each combination of orders and slabs. The numbers in the cells are in units of $10^{-3}$. Going up a column, the numbers stop changing from a certain height. The red dashed line is $N = M$._

Read Fig 4 by columns. At 400 nm the column for 30 orders on each side falls from 6.1 with 4 slabs to 3.2 with 8, 1.8 with 16 and 1.4 with 32, then stays at 1.4 all the way to 256. The column for 60 orders stops at 64 slabs. For every number of orders there is a height beyond which more slabs are of no use, and that height climbs along the line $N = M$. At 400 and 600 nm, with $(M, N)$ of (30, 32), (60, 64) or (120, 128), the total error is within 1.05 times that of 256 slabs. At 600 nm half as many slabs do about as well. Reading by rows shows the opposite waste. With 8 slabs, going beyond 30 orders on each side to more than five times as many only turns 3.2 into 2.8.

Can $N \approx M$ be used for other lines, then? Not as it stands. If the explanation of section 3 is right, the thing to compare is not the number of slabs but their thickness. The reference target has a height (80 nm) close to its pitch (100 nm), which simply kept the two from being told apart. I solved five lines of different height and pitch to compare two rules. One is $N = M$, the other sets the slab thickness to $P/2M$. The table gives the total error as a multiple of that of a very fine staircase (0.625 nm slabs) at the same number of orders.

| Pitch, height (400 nm, $M = 40$) | $N = M$ | Thickness $P/2M$ ($N$ in parentheses) |
|---|---|---|
| 100 nm, 40 nm | 1.04 | 1.07 (32) |
| 100 nm, 80 nm (reference target) | 1.05 | 1.01 (64) |
| 100 nm, 160 nm | 2.17 | 1.10 (128) |
| 200 nm, 80 nm | 1.06 | 1.10 (32) |
| 200 nm, 160 nm | 1.19 | 1.08 (64) |

For the line 160 nm high at 100 nm pitch, $N = M$ doubles the error. With the thickness set to $P/2M$ the factor stays within 1.15 for all five lines, at 400 and 600 nm, at 20 and 40 orders on each side. This is the rule to carry over.

$$ \Delta z \approx \frac{P}{2M}, \qquad N \approx 2M\,\frac{\mathrm{ht}}{P} $$

In other words, match the slab thickness to half the period of the finest pattern the kept orders can draw. The shorter the pitch and the taller the line, the more slabs are needed relative to the orders. For the reference target the formula gives 48 slabs at 30 orders on each side, where 32 already gave almost the same accuracy, so it errs on the generous side. Keep in mind that the rule was tested on silicon lines with an 86° sidewall. For a new structure the surest check is to double the number of slabs once and see whether the answer moves.

Now for the cost. The time of an eigenvalue problem follows the cube of the matrix size, so the computing time is proportional to $N(2M+1)^3$. Halving the error takes doubling $M$ and $N$ together, and the time goes up sixteenfold. I solved the reference target from 300 to 800 nm in 10 nm steps and measured the error and the time of each setting. The three columns on the right are linear estimates of how far the answer would shift if an exact spectrum were fitted with a model at that setting. The time is for one wavelength of p polarization on a single Mac, so please read it only as a ratio.

| $(M, N)$ | Largest $\Psi$ error | Largest $\Delta$ error | Time | CD bias | Sidewall angle bias | Height bias |
|---|---|---|---|---|---|---|
| (10, 8) | 0.34° | 0.72° | 1.9 ms | +0.15 nm | −0.027° | −0.23 nm |
| (10, 32) | 0.32° | 0.51° | 7.6 ms | +0.15 nm | +0.051° | −0.19 nm |
| (20, 16) | 0.17° | 0.33° | 16 ms | +0.074 nm | −0.012° | −0.099 nm |
| (20, 32) | 0.16° | 0.25° | 31 ms | +0.073 nm | +0.012° | −0.087 nm |
| (30, 16) | 0.13° | 0.28° | 39 ms | +0.051 nm | −0.027° | −0.070 nm |
| (30, 32) | 0.11° | 0.18° | 78 ms | +0.049 nm | +0.001° | −0.058 nm |
| (60, 32) | 0.06° | 0.13° | 0.48 s | +0.027 nm | −0.010° | −0.032 nm |
| (60, 64) | 0.05° | 0.08° | 0.96 s | +0.024 nm | +0.002° | −0.027 nm |

The errors at 30 orders on each side are larger than in the table of section 5 of post 3 (0.08°, 0.10°) because the reference is different. Post 3 measured from the 32-slab staircase at 200 orders, which leaves out the distance still to go to the slope.

What to read from the table is where each error leaks. Adding orders shrinks the biases of the CD and the height. What moves visibly when the number of slabs changes is the sidewall angle. In other words, the truncation error leaks mainly into the CD and the height, and the staircase error mainly into the sidewall angle. Fits with the orders fixed at 20 on each side, which isolate the staircase error, say the same. With 8, 16 and 32 slabs the sidewall angle shifts by $-0.107$°, $-0.032$° and $-0.009$°, while the CD stays within 0.003 nm.

The sidewall angle bias of 0.001° at (30, 32), however, must not be read as a sign of accuracy. The truncation error raises the sidewall angle and the staircase error lowers it, and at this setting the two happen to cancel. Raise only the orders, to (60, 32), and the bias grows to $-0.010$°. The verification report of opticore records the same thing. Fitting the same target at (30, 32) leaves biases of +0.051 nm in the CD, +0.001° in the sidewall angle and $-0.061$ nm in the height, almost the same as in the table above even though the form of the measured quantity and the wavelength step differ. When only the truncation error is removed there by extrapolation, the CD and the height return to their places and about $-0.02$° remains in the sidewall angle, 1.4 to 1.7 standard deviations at the noise the report assumes. What remains is the staircase of 32 slabs. Correcting the orders while leaving the slabs alone can make the sidewall angle worse.

Which setting to use, then? If the measurement error is around 0.1° in $\Psi$ and $\Delta$, (30, 32) is enough. For an instrument better than that, go up to (60, 64) or include the bias in the uncertainty. If time is short, (20, 16) is better than (10, 32): twice the time halves the biases of the CD and the height. Weighing the bias against the standard deviation is left for post 8.

The map of this section was compared with opticore cell by cell. Over 256 cells, four wavelengths by eight numbers of orders by eight numbers of slabs, $$r_p$$ agrees within $8 \times 10^{-11}$ (opticore code at commit 1740b0e, number files at 8e065b2). The table with other heights and pitches was computed with my code only.

## 5. What Happens When the Staircase Changes During a Fit

So far the shape has stood still. In a fit, the height and the widths change at every step. The staircase is rebuilt each time, and there is a trap in that: the number of slabs is an integer. Even if the height changes smoothly, at some moment the count goes up by one, and at that moment the spectrum jumps. Optimization works its way down along derivatives, and it does not like functions that jump.

First, the case that need not cause worry. If the cross-section is a single trapezoid and the mid-height width is used, the jumps are negligible. With the slab thickness held at 2.5 nm and the height swept from 71 to 89 nm, each added slab causes a jump worth 0.0004° of sidewall angle and 0.0004 nm of height. Even with a coarse thickness of 10 nm it is 0.02° and 0.014 nm. The top-face width is another matter. At a thickness of 10 nm the CD jumps by 0.1 nm at a time, because the $\Delta z/\tan(\mathrm{swa})$ of section 2 changes with every added slab.

The trouble comes with cross-sections that have a kink. In a line with footing, the slope of the wall changes at the top of the footing. Such a cross-section needs a slab boundary at the height of the kink. If the boundary misses it, the slab containing the kink has the wrong area. When a line with an 8 nm footing is sliced into 64 slabs, the error at 400 nm is $5.9 \times 10^{-5}$ with the boundary aligned and $1.3 \times 10^{-4}$ with the height divided evenly. A rounded corner, incidentally, converges slowly even though it has no kink. The width changes steeply at the very top of the corner, and rounding with a 6 nm radius only reaches a slope of about $-1.6$.

With a boundary in place, we have to decide how many slabs each segment gets. The natural way is to share them in proportion to the height of the segments, so that a taller footing gets more. If 16 slabs are shared this way, the footing gets one or two, and the count changes from one to two as the footing height passes 7.5 nm.

<img src="/assets/img/posts/ocd-profile-staircase/en/fig5-footing-jump.png" alt="Delta at 440 nm against footing height, and the cost curves of fits with the footing height held" width="900">
_Fig 5. A footing 3 nm wide per side, solved with 16 slabs and 15 orders on each side. (a) $\Delta$ at 440 nm against the footing height. It jumps at 7.5 nm when the slabs are reallocated every time and is smooth when the footing is fixed at two. (b) Cost of fitting the CD, sidewall angle and height with the footing height held, for a true footing height of 7.0 nm. The thick lines are the ranges the reallocating model actually uses, the dotted lines those it does not. The lowest valley lies on a dotted line._

At that point $\Delta$ at 440 nm jumps by 0.26° (Fig 5(a)). The model fixed at two slabs has no jump anywhere. It too is 0.07 to 0.22° away from the fine staircase, but that distance only changes slowly.

See how this jump ruins a fit. I set the true footing height to 7.0 nm, made the measurement with a fine staircase, and fitted four parameters with a 16-slab model: the CD, the sidewall angle, the height and the footing height. The optimizer is the Levenberg–Marquardt method, started from two points, 1.5 nm below and above the true value. The model fixed at two slabs goes to 6.86 nm from either start. The model that reallocates every time gives a different answer for each start. Starting from above, it gets stuck at 7.50 nm, the very place of the jump. Starting from below, it goes to 6.69 nm. The costs are three and ten times that of the fixed model.

Fig 5(b) shows why. The model has two valleys, one with the footing cut into one slab and one with it cut into two. The deepest point is at 6.88 nm in the two-slab valley, but below 7.5 nm the reallocating model uses only one slab. In other words, the best answer lies where the model cannot go. The optimizer coming down from above stops at the cliff at 7.5 nm with the valley in plain sight. Scattering more starting points does not help.

<img src="/assets/img/posts/ocd-profile-staircase/en/fig6-footing-fits.png" alt="Bias of the fitted footing height from two starting points for a range of true footing heights, with 16 and 32 slabs" width="900">
_Fig 6. Fits from two starting points for a range of true footing heights. (a) With 16 slabs, the model that reallocates every time (red) gives two different answers when the true value is below 7.5 nm. The model allocated once (blue) always gives the same answer from both starts. (b) With 32 slabs the answers do not split, but the bias of the reallocating model jumps as the true value passes 8.75 nm. The vertical scales of the two panels differ._

Nor is it an accident of the true value I happened to pick. In all six cases with the true value between 6.4 and 7.4 nm, the reallocating model gave different answers from the two starts, up to 1.4 nm apart (Fig 6(a)). Even at 7.6 nm it went wrong when started from below. The fixed model gave the same answer from both starts for all twelve true values, with a bias within 0.16 nm.

With 32 slabs the jump shrinks to 0.03°, and for the nine true values examined the answer did not depend on the start (Fig 6(b)). But a trace remains. As the true value passes 8.75 nm, the bias jumps from +0.08 nm to +0.02 nm. If footing were measured at many sites and drawn as a wafer map, a step made by the calculation, not by the process, would appear on the map. Judged by the size of the bias alone, reallocating is the better one in this range. Fixing is still preferable. A smooth bias is carried in much the same way by every site and cancels in a comparison; a bias that jumps does not.

opticore ran into the same thing. The case is a fin of alternating silicon and silicon-germanium layers, solved with six segments and 16 slabs. The blog code has no optical constants for this material, so I did not recompute it here and quote the numbers of the verification report. Although the spectrum was noise-free, the fit stopped where the silicon layer thickness was off by 0.47 nm and the silicon-germanium layer thickness by 0.50 nm, and reported success. The correlation between the germanium composition and the silicon thickness computed at that point was 0.13; with the allocation fixed it came out as 0.77. A model that jumps gets not only the answer wrong but the uncertainty of the answer as well.

In this case the jump in the spectrum is, if anything, small. For this post opticore solved 400 nm while moving the silicon-germanium layer in steps of 0.05 nm. The allocation flips eighteen times in 41 steps, and each flip moves $\Psi$ and $\Delta$ by 0.002°, far less than the change over one step (0.035°, 0.20°). My reading of why the fit stopped all the same is that the optimizer obtains its derivatives from differences over very small steps. The smaller the step, the steeper the slope that a small jump is mistaken for. A spectrum that looks smooth to the eye may not be smooth to an optimizer.

The remedy is simple. Decide the number of slabs for each segment once, from the nominal shape, and do not change it during the fit. When the shape changes, only the slab thicknesses stretch and shrink. The fits in opticore now work this way too. The basis should be the nominal shape and not the starting point; if it is decided at the starting point, every start uses a different model.

## Summary

- A trapezoidal cross-section is fixed by three numbers, the height included. Rounding with a 6 nm radius gives a signal comparable to 1 nm of height, and a footing 8 nm high gives more than 0.5° of sidewall angle does, so if they are really there they belong in the model.
- Read the slab width at mid-height. Using the width at the top or bottom face is the same as solving a line whose CD is shifted by $\Delta z/\tan(\mathrm{swa})$, and the fit residual does not reveal it.
- The staircase error of the mid-height width falls as $N^{-2}$ only while the orders do not resolve the staircase. With more orders, p polarization turns to $N^{-1}$, and $M/N$ decides which side applies. s polarization stays at $N^{-2}$ however many orders are added.
- With many slabs the truncation error settles on the $1/M$ tail of the sloped wall itself. It comes from treating the wall as upright, and factorizing along the wall normal cuts it sharply.
- A slab thickness of about $P/2M$ is enough. For the reference target that means about as many slabs as orders on each side, but for a tall line $N = M$ doubles the error.
- The truncation error leaks mainly into the CD and the height, the staircase error mainly into the sidewall angle. The sidewall angle that looks right at (30, 32) is the result of the two cancelling.
- For a cross-section with kinks, put a slab boundary at each kink, decide the number of slabs per segment once from the nominal shape, and keep it fixed. Reallocating every time makes the spectrum jump, and the fit stops at a cliff or gives a different answer for each starting point.

Post 6 turns the direction around. So far spectra were computed from shapes; now the shape is to be recovered from a spectrum. In this post the errors of the calculation did not stay in one parameter but leaked into the CD, the sidewall angle and the height. That means the spectrum does not fully separate these parameters. Which combinations cannot be determined on their own, and how far a choice of wavelengths and angles of incidence can separate them, is the subject of post 6. Conical incidence, where the plane of incidence is oblique to the lines, will appear separately as post 5.

## References

- E. Popov, M. Nevière, "Grating theory: new equations in Fourier space leading to fast converging results for TM polarization," *J. Opt. Soc. Am. A* **17**, 1773 (2000), [doi:10.1364/JOSAA.17.001773](https://doi.org/10.1364/JOSAA.17.001773). Factorization along the wall normal. Only the abstract was read.
- E. Popov, M. Nevière, B. Gralak, G. Tayeb, "Staircase approximation validity for arbitrary-shaped gratings," *J. Opt. Soc. Am. A* **19**, 33 (2002), [doi:10.1364/JOSAA.19.000033](https://doi.org/10.1364/JOSAA.19.000033). Field peaks at the staircase corners and the limits of the staircase approximation. Only the abstract was read.
- L. Li, "Use of Fourier series in the analysis of discontinuous periodic structures," *J. Opt. Soc. Am. A* **13**, 1870 (1996), [doi:10.1364/JOSAA.13.001870](https://doi.org/10.1364/JOSAA.13.001870). Laurent's rule and the inverse rule.
- S. Wei, L. Li, "Measurement of photoresist grating profiles based on multiwavelength scatterometry and artificial neural network," *Appl. Opt.* **47**, 2524 (2008). A staircase model that places the wall at the middle value.
- C. Chen, X. Chen, Y. Shi, H. Gu, H. Jiang, S. Liu, "Metrology of nanostructures by tomographic Mueller-matrix scatterometry," *Appl. Sci.* **8**, 2583 (2018), [doi:10.3390/app8122583](https://doi.org/10.3390/app8122583). An example with top rounding as a parameter.
- D. E. Aspnes, A. A. Studna, "Dielectric functions and optical parameters of Si, Ge, GaP, GaAs, GaSb, InP, InAs, and InSb from 1.5 to 6.0 eV," *Phys. Rev. B* **27**, 985 (1983), [doi:10.1103/PhysRevB.27.985](https://doi.org/10.1103/PhysRevB.27.985). Optical constants of silicon; the table was taken from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si&page=Aspnes) (CC0).
- opticore verification reports (commit 8e065b2): CONICAL_MUELLER_VERIFICATION.md, section 8 (biases in fits of the reference target); SIGE_STACK_VERIFICATION.md, section 0 (a fit whose allocation changes).
- Code: `_code/ocd-profile-staircase/` in the repository (staircase.py, rcwa_slanted.py, study.py, verify.py, generate_figures.py).
