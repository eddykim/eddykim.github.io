---
layout: post
title: "Optical Critical Dimension Metrology 6 — Why Can Some Shape Parameters Not Be Determined Separately?"
date: 2027-01-22 20:00:00 +0900
lang: en
lang-exclusive: ["en"]
permalink: /posts/ocd-sensitivity-correlation/
page_id: ocd-sensitivity-correlation
categories: [Optics, Scatterometry]
tags: [ocd, scatterometry, sensitivity, parameter-correlation, uncertainty]
description: "Why sidewall angle and height move together in OCD, read from the covariance matrix, and which wavelengths tell the two apart."
math: true
---

Up to [post 4](/en/posts/ocd-profile-staircase/) the calculation ran from shape to spectrum. Now it turns around and goes from spectrum to shape. A measurement carries noise, so the answer carries an error. It is tempting to assume that a parameter with a large signal is determined well and one with a small signal less well. Yet there are parameters whose signal is plenty large and which still cannot be determined.

This post answers three questions. Why can a parameter with a large signal remain undetermined? What do the shapes that a spectrum cannot tell apart look like? And what else has to be measured to separate them?

The answers first. A parameter stays undetermined not because its signal is small but because its signal has the same form as another one. If the reference target is measured only at wavelengths longer than 520 nm, a line made 1 nm taller with its sidewall laid back by 1.3° gives almost the same spectrum as the original line. What separates the two is not more data but data of a different form. Here a few points near 410 nm do the job.

The reference target is that of the earlier posts: a silicon line of 100 nm pitch, 45 nm width at mid-height (CD), 80 nm height and 86° sidewall angle, at 65° incidence. The calculations use 20 orders on each side and 16 slabs. At every wavelength three quantities are measured: $N = \cos 2\Psi$, $C = \sin 2\Psi \cos\Delta$ and $S = \sin 2\Psi \sin\Delta$. In this post $N$ is not the number of slabs. The noise is taken to be independent in all three, with a standard deviation of 0.001. In terms of $\Psi$ that is around 0.03°.

## 1. Does a Large Sensitivity Determine a Parameter

Section 6 of [post 1](/en/posts/ocd-subwavelength-grating/) looked at how far $\Psi$ and $\Delta$ move when the shape changes a little. Let us do the same with $N$, $C$ and $S$. Change one parameter by one unit, write down the change of the spectrum wavelength after wavelength, and the result is the mark that this parameter leaves on the spectrum. In this post I call it the signal of the parameter.

<img src="/assets/img/posts/ocd-sensitivity-correlation/en/fig1-signals.png" alt="Change of N, C and S against wavelength for a unit change of CD, sidewall angle and height, with the band above 520 nm enlarged" width="1000">
_Fig 1. How much 1 nm of CD, 1° of sidewall angle and 1 nm of height change $N$, $C$ and $S$. The top row covers 300 to 800 nm. The bottom row enlarges the grey band above 520 nm, with the sidewall angle scaled up to 1.31°. In the three bottom panels the sidewall angle (orange) and the height (green dashed) nearly coincide._

Look at the size of the signals first. Even above 520 nm, 1 nm of height changes $C$ by up to 0.019, close to twenty times the noise of 0.001, and there are 29 wavelengths. If the other two parameters were known exactly, the height would be determined with a standard deviation of 0.01 nm. There is no shortage of signal.

Fit the CD, the sidewall angle and the height together, and things change. The table below collects the standard deviation $\sigma$ that the noise produces in each parameter. How it is computed is explained in section 2.

| Wavelengths used | Fit | $\sigma$ of CD | $\sigma$ of sidewall angle | $\sigma$ of height |
|---|---|---|---|---|
| 300–800 nm | one alone | 0.0049 nm | 0.0057° | 0.0073 nm |
| 300–800 nm | all three | 0.0061 nm | 0.0096° | 0.0139 nm |
| 520–800 nm | one alone | 0.0101 nm | 0.0124° | 0.0099 nm |
| 520–800 nm | all three | 0.0178 nm | 0.197° | 0.150 nm |

Comparing the first row with the third, little is lost by using long wavelengths only. The $\sigma$ of a parameter fitted alone grows by a factor of about two. The trouble is in the fourth row. When all three are fitted together, the $\sigma$ of the sidewall angle jumps 16 times and that of the height 15 times, while the CD gets away with 1.8 times. Sensitivity alone gives no hint of this difference.

The reason is in the bottom row of Fig 1. The signal of 1.31° of sidewall angle and the signal of 1 nm of height nearly coincide. When the spectrum changes in this way, there is no telling whether the line has grown taller or its sidewall steeper. The signal of the CD has a different form and does not mix with the other two.

## 2. How Do Similar Signals Magnify the Error

A signal is a long list of numbers. With $N$, $C$ and $S$ at 29 wavelengths there are 87 of them. Think of the list as an arrow in a space of 87 dimensions. Fitting means building the difference between measurement and model as a sum of such arrows. The value of a parameter is how many times its arrow was used.

If two arrows point in clearly different directions, a small noise is built from small multiples. If they point in almost the same direction, it is not. To build noise that lies across the narrow gap between them, one has to go a long way along one arrow and come a long way back along the other (Fig 2(a)). The height goes up a lot and the sidewall angle down a lot. Both are wrong, yet their sum is no larger than the noise.

<img src="/assets/img/posts/ocd-sensitivity-correlation/en/fig2-ellipse.png" alt="The same noise built as a sum of two signals, and the scatter of sidewall angle and height over repeated fits with fresh noise" width="1000">
_Fig 2. (a) How noise of the same size (black) is built from the height signal (green) and the sidewall signal (orange). The angle between the two signals is the computed one; their lengths are set to 1. (b) Results of 300 refits, each with fresh noise. The black lines are the 2σ ellipses predicted by Eq. (1). (c) The center of (b), enlarged._

The similarity of two signals is measured by the cosine of the angle between them. For height and sidewall angle the cosine is 0.763 over 300–800 nm, an angle of 40°. Above 520 nm it is 0.9955, an angle of 5.4°. If these two were the only parameters, the $\sigma$ from fitting both would be that from fitting one alone multiplied by

$$ \frac{1}{\sqrt{1 - c^2}} $$

where $c$ is the cosine between the two signals. In other words, one divides by the sine of the angle. That gives a factor of 1.5 at 40° and 10.6 at 5.4°. A cosine of 0.99 looks hardly different from 1, but it is the distance from 1 that sets the error. Letting the CD float as well brings the factor to the 15 of the table.

With several parameters, a matrix does it all at once. Let $J$ be the matrix whose columns are the signals and $$\sigma_0$$ the noise of a single measured value. The covariance matrix of the answer is

$$ \mathbf{C} = \sigma_0^2 \left( J^{\mathsf T} J \right)^{-1} \tag{1} $$

The square roots of the diagonal elements are the $\sigma$ of the parameters. Dividing an off-diagonal element by the $\sigma$ of its two parameters gives their correlation coefficient. The [Levenberg–Marquardt method](/en/posts/optimization-levenberg-marquardt/) already builds $J^{\mathsf T} J$ to choose its steps, so all of this comes free at the end of a fit. In code it takes four lines.

```python
# J: (number of measured values, number of parameters), s0: noise of one measured value
C = s0**2 * np.linalg.inv(J.T @ J)
s = np.sqrt(np.diag(C))          # sigma of each parameter
corr = C / np.outer(s, s)        # correlation coefficients
```

These are the correlation coefficients of the reference target.

| Wavelengths used | CD and sidewall angle | CD and height | Sidewall angle and height |
|---|---|---|---|
| 300–800 nm | +0.40 | −0.58 | −0.80 |
| 520–800 nm | −0.75 | +0.72 | −0.997 |

Mind the sign. The signals of sidewall angle and height have a positive cosine, yet their correlation coefficient is negative. Because the signals point the same way, an answer that is too large in one must be too small in the other for the sum to come out right. The similarity $\rho$ in section 6 of [paper review 1](/en/posts/paper-review-ocd-azimuth-rcwa/) is the cosine between signals, whereas the correlation coefficient here says how far the errors of the answers move together. With only two parameters the two have the same magnitude and opposite signs.

Eq. (1) treats the model as a straight line near the answer. Can it be trusted at a correlation as extreme as 0.997? I made 300 spectra with fresh noise and refitted each of them with the full model (Fig 2(b), (c)). The scatter of the answers is 0.94 to 1.06 times the $\sigma$ of Eq. (1). A standard deviation estimated from 300 samples has an error of about 4 % of its own, so the two can be taken to agree. The correlation between sidewall angle and height is −0.82 over the full band (predicted −0.80) and −0.997 over the long band (predicted −0.997). Even for an ellipse this elongated, the linear approximation holds.

This $\sigma$ must not be read as accuracy. It is only the scatter caused by noise. In the table of post 4, the numerical error of the setting used here (20 orders, 16 slabs) shifted the CD by 0.074 nm, more than ten times the $\sigma$ of a full-band fit of all three parameters. Biases of this kind are left for post 8. What matters in this post is not the absolute values but their ratios as the band and the parameters change.

## 3. What Does the Hidden Combination Look Like

A correlation coefficient of −0.997 is abstract. Which line cannot be told from which? The covariance matrix says so directly. When the answer for the height is off by 1 nm, the amount by which the other parameters follow on average is the height column of the covariance divided by the variance of the height. Above 520 nm this gives

$$ \text{height} +1\ \mathrm{nm}, \qquad \text{sidewall angle} -1.31^\circ, \qquad \mathrm{CD} +0.085\ \mathrm{nm} $$

<img src="/assets/img/posts/ocd-sensitivity-correlation/en/fig3-hidden-combination.png" alt="Wall of the reference profile and of the profile 1 nm taller with its sidewall laid back by 1.31 degrees, and the size of the mark three changes leave on the spectrum" width="950">
_Fig 3. (a) Right wall of the reference target and of a line 1 nm taller with its sidewall laid back by 1.31°. The horizontal axis is stretched strongly. (b) Root mean square change of $N$, $C$ and $S$, obtained by actually moving the model. In the grey band, changing both together (red dashed) changes the spectrum far less than changing either one, and from 540 nm on the change is around the noise of 0.001 or below it._

The two walls in Fig 3(a) are plainly different. The top is 1.9 nm narrower and the bottom 2.0 nm wider. Yet above 520 nm, $\Delta$ of the two lines never differs by more than 0.08°. Changing the height alone by 1 nm moves it by up to 1.25°. As a root mean square over the band, the spectrum changes by 0.0107 for the height alone and by 0.0008 for the combination. The latter is smaller than the noise of 0.001. At any single wavelength the difference drowns in the noise, and only all 29 wavelengths together bring it out. A model that is wrong by as little as 0.1° would cover it up.

Why this particular combination? Taking the reflection coefficients apart by polarization gives a clue. At 600 nm the combination changes $$r_p$$ by $-0.0032 + 0.0079i$ and $$r_s$$ by $-0.0040 + 0.0082i$, in relative terms. Both do change, but by almost the same factor. Ellipsometry measures their ratio $$r_p / r_s$$, so whatever they share is gone the moment one is divided by the other.

Most of the shared part is imaginary, which means it is a phase. I understand it this way. When the height grows by 1 nm, the top face moves toward the light. The phase of the reflected wave, referred to the top face, shifts by the round trip, which at 600 nm is $2 \cdot 2\pi\cos 65^\circ/600 = 0.0089$. That is close to the computed 0.0079 and 0.0082. Changing the height alone also produces, on top of this common phase, a part that differs between p and s. Laying back the sidewall shaves the upper part of the line and cancels that part. What remains is the common phase, which vanishes in the ratio.

The same combination comes out of a singular value decomposition (SVD). With the columns of $J$ scaled to unit length, the singular values above 520 nm are 1.56, 0.76 and 0.045. The direction belonging to the smallest is 1 nm of height with −1.32° of sidewall angle and +0.087 nm of CD, almost the same as before. Singular values and their directions, however, depend on whether a parameter is expressed in nanometres or degrees and on how the columns are scaled. The values read from the covariance do not rest on such choices, so I recommend those.

## 4. Do More Wavelengths or Angles Separate Them

The table already showed that the full band lowers $\sigma$. Are all the short wavelengths needed, then, or are some of them special? I recomputed the $\sigma$ of the height while moving the short end of the band.

<img src="/assets/img/posts/ocd-sensitivity-correlation/en/fig4-wavelengths.png" alt="Sigma of the height against the short end of the band, sigma after adding one wavelength to the long band, and the response of each polarization to the hidden combination" width="1000">
_Fig 4. (a) σ of the height as the short end of a band reaching to 800 nm is moved. (b) σ of the height when one wavelength is added to 520–800 nm. It is lowest at 410 nm. (c) Relative change of $$r_p$$ and $$r_s$$ for the combination of section 3. Above 520 nm the two overlap and their difference (red dashed) is small; near 410 nm only $$r_p$$ changes strongly._

Read Fig 4(a) from right to left. The $\sigma$ of 0.150 nm at 520 nm falls to 0.028 nm once the band reaches down to 440 nm and to 0.015 nm at 400 nm. There it stops. Going all the way to 300 nm still gives 0.014 nm. Over the same range the $\sigma$ of the height fitted alone (grey) only drops from 0.010 nm to 0.007 nm. The work of separation is done between 400 and 450 nm.

Fig 4(b) is more dramatic. Adding the single wavelength 410 nm to the 29 wavelengths of 520–800 nm brings the $\sigma$ of the height from 0.150 nm down to 0.018 nm. To get the same effect by repetition, the long band would have to be measured 67 times and averaged. Averaging only shrinks the ellipse; it cannot change its form. Nor will just any wavelength do. Adding 500 nm gives 0.113 nm and adding 380 nm gives 0.112 nm, not much of an improvement. Going down to 300 nm helps a good deal more, to 0.050 nm, but still falls far short of 410 nm. Shorter is not simply better; the neighborhood of 410 nm is especially good.

We have met 410 nm before. It is the p-polarization dip of section 6 of [post 3](/en/posts/ocd-rcwa-tm-factorization/), where light escapes into a diffraction order inside silicon and $$\lvert r_p\rvert$$ drops sharply. Fig 4(c) shows what the dip does. For the combination of section 3, the relative changes of $$r_p$$ and $$r_s$$ at 520 nm are 0.013 and 0.009, similar enough that their ratio changes by only 0.004. At 410 nm the change of $$r_s$$ is still small, 0.003, while that of $$r_p$$ is 0.121, nine times larger than at 520 nm. Of two quantities that moved together, one has broken away. The factor of nine is a product of two parts: $$r_p$$ itself changes five times as much, and the $$\lvert r_p\rvert$$ it is divided by is half as large.

I varied the conditions to test this explanation. With the pitch stepped from 80 to 130 nm in 10 nm increments and the CD kept at 0.45 times the pitch, the dip moves through 390, 400, 410, 420, 430 and 450 nm on a 10 nm wavelength grid. The wavelength with the greatest power to separate is 390, 400, 410, 420, 440 and 450 nm. It follows the dip. Switching off the absorption of silicon does not remove the response at 410 nm but nearly doubles it, so this is the work of the dip and not of absorption. A calculation that keeps only the zeroth order has no dip, and no peak at 410 nm either.

When choosing the band of an instrument, then, ask first whether it contains the dip, and only then how wide it is. Once the pitch is known, the position of the dip can be computed in advance with the method of post 3. But this same band is, as posts 3 and 4 showed, where the calculation is hardest. To borrow its power to separate, do not economize on orders.

Now change the angle of incidence. Measuring at another angle sounds as if it should bring in independent information. Over 520–800 nm the result is not what one would expect.

| Angle of incidence (520–800 nm) | Correlation of sidewall angle and height | $\sigma$ of height |
|---|---|---|
| 45° | −0.998 | 0.122 nm |
| 65° | −0.997 | 0.150 nm |
| 75° | −0.996 | 0.209 nm |
| 45° and 75° together | −0.995 | 0.074 nm |

Whichever angle is chosen, and even with two together, the correlation stays where it was. That $\sigma$ falls to 0.074 nm is mostly due to having twice the data. The reason lies in the common phase of section 3. At 600 nm, changing the angle shrinks the common phase from 0.011 at 45° to 0.005 at 75°, but it shrinks in the same proportion for $$r_p$$ and $$r_s$$. It vanishes in the ratio all the same. The sidewall angle that does the cancelling differs slightly, −1.14° at 45° and −1.40° at 75°, and using both angles gains only as much as that difference allows.

Two caveats. The smaller $\sigma$ at 45° must not be read as 45° being the better angle. It was obtained by assuming the same noise in $N$, $C$ and $S$ at every angle. If instead the noise is a uniform 0.03° in $\Psi$ and 0.06° in $\Delta$, the full-band correlation changes greatly at 45° alone, to −0.48. Above 520 nm the correlation is −0.996 to −0.998 with either noise. And the statement that the angle of incidence does not help is limited to the long wavelengths of this target. As section 9 of [ellipsometry theory 3](/en/posts/ellipsometry-thin-film-multilayer-reflectance/) showed, the angle does a great deal to separate the thickness of a thin film from its refractive index. The azimuth, which turns the plane of incidence obliquely to the lines, is another knob. For the target of paper review 1, turning the azimuth from 0° to 90° reduced the similarity of the line-width and height signals from 0.72 to 0.33.

## 5. Does Changing Parameters Remove the Correlation

Section 1 of post 4 noted that a trapezoid can be described in several ways. The top and bottom widths can replace the middle width and the sidewall angle. Would the correlation go away with a good choice of parameters? I kept the height and described the rest in four ways.

| Two parameters (height in common) | Largest correlation, 300–800 nm | Largest correlation, 520–800 nm |
|---|---|---|
| Middle width, sidewall angle | 0.80 | 0.997 |
| Top width, bottom width | 0.86 | 0.998 |
| Top width, sidewall angle | 0.94 | 0.999 |
| Bottom width, sidewall angle | 0.91 | 0.999 |

It does make a difference. Over the full band the middle width gives 0.80 and the top width 0.94, one more reason for this series to use the middle width. But no pair undoes the 0.997 of the long band.

A different correlation does not mean a better measurement. The four rows are the same trapezoid under different names. Compute the $\sigma$ of the width at every height, and the same curve comes out whichever pair was used in the fit (Fig 5(a)). In other words, a correlation coefficient is not a property of the data alone; the data and the names of the parameters make it together. When a report quotes nothing but correlation coefficients, check first which parameters were used.

<img src="/assets/img/posts/ocd-sensitivity-correlation/en/fig5-width-band.png" alt="Sigma of the width against the fraction of the height, and 40 walls drawn from the covariance matrix overlaid for two bands" width="1000">
_Fig 5. (a) σ of the width at each height. The dots mark the bottom, the middle and the top. (b), (c) Forty profiles drawn from the covariance matrix and overlaid. The departure from the reference wall (black) is magnified 30 times. In the long band the wall tilts about its middle._

Which part of the line is determined well, then? In Fig 5(a), over the full band, the best-determined width is the one 41 % of the way up from the bottom, at 0.0055 nm. The top width has 0.0177 nm and the bottom width 0.0130 nm. In the long band the contrast is far greater. Near the middle the width is known to 0.012 nm, while the top and the bottom have 0.27 nm and 0.30 nm. Even as the sidewall angle and the height drift together, the middle width is held in place. This is why the CD alone came through unharmed in the table of section 1. For a process that controls only the middle width, the long band may be enough. For one that controls the top width or the sidewall angle, it is nowhere near enough.

Drawing several profiles from the covariance and overlaying them is a method I took from Germer et al. (2009). They recommended it because, beyond a few parameters, correlations are hard to spot by looking at a covariance matrix. I too find this one picture more useful than a table of correlation coefficients. Their target was a photoresist line on silicon (pitch 120 nm, height 120 nm, bottom width 45 nm, sidewall angle 88°), with an assumed measurement at 70° incidence over 200–900 nm. There, too, the CD, the sidewall angle and the height were all correlated, and they noted that the profile moved in a way that nearly conserves its volume. The combination in this post is different. The cross-sectional area of 3600 nm² grows by 52 nm², or 1.4 %. With other materials and another band, the hidden combination is another one. Correlations found on someone else's target should not be carried over to your own.

## 6. What Is the Price of Adding or Fixing a Parameter

Real lines have rounding and footing. Post 4 said that when such a feature is left out of the model, its signal moves into errors of the CD or the height. Is it enough, then, to put it in? Putting it in has a price too. These are the $\sigma$ over 300–800 nm.

| Model | CD (nm) | Sidewall angle (°) | Height (nm) | Added parameter |
|---|---|---|---|---|
| The three only | 0.0061 | 0.0096 | 0.0139 | |
| With top rounding | 0.0061 | 0.0098 | 0.0313 | radius 0.22 nm |
| With footing width (footing height fixed) | 0.0064 | 0.0126 | 0.0152 | width 0.053 nm |
| With footing height and width | 0.0081 | 0.0202 | 0.0272 | height 0.43 nm, width 0.15 nm |

The rounding has a radius of 5 nm, and the footing is 8 nm high and 3 nm wide per side. Adding the rounding more than doubles the $\sigma$ of the height and leaves the others alone. Shaving the corners resembles lowering the line, and the correlation between radius and height is 0.90. Footing is expensive when its height and width are both solved for. The two have a correlation of −0.94, and they double the $\sigma$ of the sidewall angle and of the height as well. Yet the cross-sectional area of the footing is determined to 0.45 nm² out of 24 nm², or 1.9 %, while its height and its width are each known only to 5 %. Light sees the amount of footing better than its shape. In such a case it is better to fix the height and let the width alone stand for the amount, which is the third row.

Fixing a parameter, on the other hand, always lowers $\sigma$. That is what makes it dangerous. Suppose the height is really 80 nm but is believed to be 81 nm and fixed there. I refitted the width and the sidewall angle with the full model.

| Wavelengths used | Bias of CD | Bias of sidewall angle | Residual left |
|---|---|---|---|
| 300–800 nm | −0.25 nm | −0.54° | 0.0058 |
| 520–800 nm | +0.07 nm | −1.26° | 0.0007 |

Over the full band the residual is about six times the noise of 0.001, a visible sign that something is wrong. In the long band the sidewall angle is off by 1.26° and the residual is still below the noise. In a real measurement it would mix with the noise and merely turn a residual of 0.0010 into 0.0012. Unless the size of the noise is known precisely, this is hard to notice. Meanwhile the $\sigma$ of the sidewall angle that goes into the report improves, from 0.197° to 0.015°. The answer is wrong by more than eighty times that. Fixing a parameter does not remove the correlation. It only writes down as known something that is not.

If something is known, the right thing is to state how well. Suppose another instrument has measured the height with a standard deviation of $$\sigma_h$$. Then add $$1/\sigma_h^2$$ to the height's diagonal element of $$J^{\mathsf T} J / \sigma_0^2$$ in Eq. (1) and invert. In the long band, a $$\sigma_h$$ of 0.05 nm brings the $\sigma$ of the sidewall angle from 0.197° down to 0.064°. If, conversely, $$\sigma_h$$ is much larger than 0.15 nm, the data already know the height better and there is nothing to add.

Germer et al. (2009) give a simple criterion for whether to float or fix a parameter. Float it if its uncertainty when floated is smaller than the uncertainty assumed for it when fixed. Floating a parameter increases the part of the uncertainty that comes from noise and reduces the part that comes from fixing it at a wrong value. In their example, floating the pitch, the bow of the wall, the corner radii and even the optical constants raised the noise part of the CD from 0.04 nm to 0.3 nm. The combined uncertainty nonetheless fell from 1.5 nm to 0.9 nm. The model with the smallest $\sigma$ from noise is not the best model.

The numbers of this post were also checked against opticore. The derivatives of the reference target were compared at two settings (20 orders with 16 slabs, 30 orders with 32 slabs), and $\sigma$ and the correlations at nine combinations of three angles of incidence and three bands. The $\sigma$ agree within a relative difference of $2 \times 10^{-6}$ (opticore code at commit 6766eb5, number files at ab5a246). Both codes use the same silicon table and the same Eq. (1), so the comparison vouches for the calculation, not for the assumed noise. The Monte Carlo fits, the calculations with other pitches, and the footing and rounding were done with my code only.

## Summary

- A parameter is undetermined not because its signal is small but because its signal has the same form as that of another parameter. Over 520–800 nm the $\sigma$ of the height is 0.010 nm when fitted alone and 0.150 nm when all three are fitted together.
- If the cosine between two signals is $c$, fitting both multiplies $\sigma$ by $1/\sqrt{1-c^2}$. At the end of a fit, read $\sigma$ and the correlations together from the inverse of $J^{\mathsf T} J$.
- The combination hidden at long wavelengths is +1 nm of height with −1.31° of sidewall angle. It changes $$r_p$$ and $$r_s$$ by almost the same factor and so vanishes in their ratio.
- One point at 410 nm lowers the $\sigma$ of the height from 0.150 nm to 0.018 nm, because in the p-polarization dip only $$r_p$$ changes strongly. This wavelength moves with the dip as the pitch changes. At long wavelengths, changing the angle of incidence does not undo the correlation.
- Correlation coefficients depend on how the parameters are chosen, but the uncertainty of the profile does not. Drawing several profiles from the covariance and overlaying them shows at a glance which parts are held and which drift.
- Fixing a parameter lowers $\sigma$, but the answer can be wrong. In the long band, fixing the height 1 nm off shifts the sidewall angle by 1.26° while the residual stays below the noise.

Post 7 deals with the way to the neighborhood of the answer. Eq. (1) applies once we are already close to it. With nothing but a measured spectrum in hand, the first thing to settle is where to start. The post compares the library approach, which computes a large set of spectra in advance and looks for the closest one, with the regression approach, which starts from a guess and solves the model at every step on the way down.

## References

- T. A. Germer, H. J. Patrick, R. M. Silver, B. Bunday, "Developing an uncertainty analysis for optical scatterometry," *Proc. SPIE* **7272**, 72720T (2009), [doi:10.1117/12.814835](https://doi.org/10.1117/12.814835). Drawing and overlaying profiles from the covariance, and the criterion for floating or fixing a parameter.
- D. E. Aspnes, A. A. Studna, "Dielectric functions and optical parameters of Si, Ge, GaP, GaAs, GaSb, InP, InAs, and InSb from 1.5 to 6.0 eV," *Phys. Rev. B* **27**, 985 (1983), [doi:10.1103/PhysRevB.27.985](https://doi.org/10.1103/PhysRevB.27.985). Optical constants of silicon; the table was taken from [refractiveindex.info](https://refractiveindex.info/?shelf=main&book=Si&page=Aspnes) (CC0).
- Code: `_code/ocd-sensitivity-correlation/` in the repository (uncertainty.py, study.py, verify.py, generate_figures.py).
