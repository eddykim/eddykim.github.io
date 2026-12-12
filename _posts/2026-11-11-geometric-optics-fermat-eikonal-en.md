---
layout: post
date: 2026-11-11 20:00:00 +0900
title: "Geometrical Optics Foundations 1 — If Light Is a Wave, Why Can We Draw It as Rays?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/geometric-optics-fermat-eikonal/
page_id: geometric-optics-fermat-eikonal
categories: [Optics, Geometrical Optics]
tags: [geometric-optics, fermat-principle, eikonal, mirage, caustic]
description: "Send the wavelength to zero and rays fall out of the wave equation. Mirages and caustics show what that limit means and where it fails."
math: true
---

Look far down a straight asphalt road on a summer afternoon and you will see a pool of water lying across it. Walk towards it and it retreats at the same pace; you never reach it (Figure 1). What the pool reflects is the sky. Light is a wave. Is it fair to explain this scene with a few drawn rays?

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/ext-hot-road-mirage.jpg" alt="An inferior mirage that looks like a puddle on a hot road" width="600">
_Figure 1. An inferior mirage over a hot road. The distant cars appear reflected upside down in the road surface, as if the road were wet. (Source: Brocken Inaglory, [Hot road mirage](https://commons.wikimedia.org/wiki/File:Hot_road_mirage.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/))_

Textbooks explain this with geometrical optics. The air near the ground is hot, its refractive index is lower, and the index gradient bends rays upwards. In 1959, however, C. V. Raman, who won the Nobel Prize for the scattering effect that bears his name, called this explanation "a kind of make-believe" [5]. His reasoning went as follows. In a layered medium, Snell's law tilts a ray closer and closer to the horizontal until it runs level. From then on it simply travels parallel to the layers. With no interface, there can be no reflection. Raman, together with S. Pancharatnam, therefore reworked the mirage with wave optics.

Raman's objection was wrong. Saying exactly why, however, requires first asking what a ray is. As [Ellipsometry Foundations 1](/en/posts/ellipsometry-electromagnetic-fresnel/) showed, light is an electromagnetic wave governed by Maxwell's equations, and a wave has no lines in it. [Ray Tracing 1](/en/posts/raytracing-spherical-lens-refraction/) drew light as straight lines that bend only at interfaces. It never asked why that picture holds.

This series builds the theoretical frame of geometrical optics in four parts. Part 1 deals with the concept of a ray itself; Part 2 with paraxial optics and ray transfer matrices; Part 3 with stops and pupils; Part 4 with aberrations.

This post derives rays from the limit of vanishing wavelength. It uses those rays to compute the mirage, which answers Raman. It then shows why Fermat's principle is about a *stationary* path rather than a *least* one, and ends at the caustic, where the approximation breaks down.

## 1. Under What Conditions Can Light Be Drawn as Lines?

In his *Opticks*, Newton asked whether rays of light are streams of very small particles emitted by shining bodies. His contemporary Huygens saw light as a wave spreading out in all directions [4]. We now know that light is a wave. Why, then, may we draw it as lines?

Compare the sizes involved. Visible light has a wavelength of about 0.5 µm, while a lens is tens of millimetres across. The ratio is below $10^{-4}$.

Pass light through a small hole in an opaque screen and you get a thin pencil of light. Its edge looks sharp at first glance. On closer inspection, however, it carries bright and dark diffraction fringes along it [1]. When the hole is much larger than the wavelength, the fringes can be ignored. Shrinking the hole makes the pencil thinner. Yet once the hole approaches the wavelength in size, the light spreads out instead.

An infinitely thin pencil, that is, a ray, therefore exists only in the limit of zero wavelength. The optics of that limit is geometrical optics. The task is clear: take the wave equation, send the wavelength to zero, and see what survives.

## 2. What Survives When the Wavelength Goes to Zero?

How is the zero-wavelength limit set up in equations? The starting point is the plane wave. A plane wave in a homogeneous medium is written $U = A\,e^{ik_0 n\,\mathbf{s}\cdot\mathbf{r}}$. Here $A$ is the amplitude and $n$ the refractive index. $k_0 = 2\pi/\lambda_0$ is the vacuum wavenumber and $\mathbf{s}$ the direction of travel. In a medium whose index varies from place to place, this form no longer holds as it stands. Over a region only a few wavelengths across, though, the wave should still look like a plane wave. Written as an equation, that expectation reads

$$
U(\mathbf{r}) = A(\mathbf{r})\,e^{ik_0 S(\mathbf{r})}
$$

Here $A$ is a slowly varying amplitude and $S$ is the phase expressed as a length. For a plane wave, $S = n\,\mathbf{s}\cdot\mathbf{r}$. Substituting this form into the scalar Helmholtz equation $\nabla^2 U + k_0^2 n^2 U = 0$ and dividing by $k_0^2$ gives

$$
\left(n^2 - \lvert\nabla S\rvert^2\right)A
+ \frac{i}{k_0}\left(2\nabla A\cdot\nabla S + A\,\nabla^2 S\right)
+ \frac{1}{k_0^2}\nabla^2 A = 0
$$

As the wavelength goes to zero, $k_0$ goes to infinity. The second and third terms vanish and only the first survives:

$$
\lvert\nabla S\rvert^2 = n^2(\mathbf{r})
$$

This is the eikonal equation. The name comes from the Greek word for "image" and was coined by H. Bruns in 1895 [1].

We obtained it from a scalar wave that ignores polarization, but starting from the vector electromagnetic field leads to the same equation. Different textbooks take different routes there. Born and Wolf substitute the same form into Maxwell's equations. They then obtain the eikonal equation as the condition for the resulting simultaneous equations in the electric and magnetic fields to have a non-trivial solution [1]. Orfanidis, from the same substitution, sets one requirement. The electric field, the magnetic field and the direction of travel must form a mutually orthogonal right-handed triad. That requirement can only be met if the direction vector $\nabla S/n$ has unit length, which is the eikonal equation again [3]. All three routes reach the same conclusion. At short wavelengths the electromagnetic field behaves locally like a plane wave, and $\nabla S$ sets that plane wave's direction and wavenumber.

A map makes the equation easy to read. As Section 3 shows, $S$ divided by the speed of light $c$ is the time at which light arrives at a point. $S$ is then a map of arrival times. The surfaces of constant $S$, the contours of equal arrival time, are the wavefronts. Just as closely packed contour lines mark steep ground, a large $\lvert\nabla S\rvert$ marks closely packed wavefronts. The eikonal equation says that the spacing of the wavefronts is inversely proportional to the local slowness $n$. In symbols, the distance between two neighbouring wavefronts $S$ and $S + dS$ is $dS/n$.

Where the index is high, light travels slowly, so it takes less distance to accumulate the same phase. The wavefronts therefore crowd together. Figure 2 shows computed wavefronts from a point source in a medium whose index grows upwards. The index of the medium is set to $n^2 = 1 + 1.5y$. The red wavefronts get closer together towards the top.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/en/fig2-wavefronts-rays.png" alt="Wavefronts and rays from a point source in a graded-index medium" width="700">
_Figure 2. A point source in a medium whose index increases upwards. Red curves are wavefronts, joining points of equal optical path length; blue curves are rays. The two cross at right angles everywhere, and the rays bend upwards towards the higher index._

The two discarded terms come at a price. Dropping them requires the amplitude and the index to change very little over the distance of one wavelength. How generous is this condition? In the road-air model of Section 4, the fractional change of index over one wavelength, that is, over 0.5 µm, $\lambda\lvert\nabla n\rvert/n$, is at most $7.6\times10^{-11}$. For the mirage, there is nothing to worry about. The condition fails where the index jumps, as at a lens surface, and where the amplitude changes abruptly, at shadow edges and foci. Section 5 deals with the first, Section 7 with the second.

## 3. Where Are the Rays, and What Does Optical Path Length Measure?

The eikonal equation gives wavefronts, not lines. Where are the rays? A ray is defined as a curve perpendicular to the wavefronts. With arc length $s$,

$$
n\frac{d\mathbf{r}}{ds} = \nabla S
$$

The left-hand side, $n\,d\mathbf{r}/ds = n\mathbf{s}$, is called the ray vector. The definition is not arbitrary. In this approximation the time-averaged electric and magnetic energies are equal, the time-averaged Poynting vector points along the ray, and energy is carried in that direction at speed $v = c/n$ [1, 3]. A ray is the path along which energy flows. The identification holds only in isotropic media, however. Inside a birefringent crystal, the wavefront normal and the energy flow part ways.

Integrating along a ray gives the optical path length (OPL):

$$
[P_1P_2] = \int_{P_1}^{P_2} n\,ds = S(P_2) - S(P_1) = c\int_{P_1}^{P_2} dt
$$

What does this quantity measure? Since $n\,ds = (c/v)\,ds = c\,dt$, the optical path length is the travel time multiplied by the vacuum speed of light. It is the distance light would have covered in vacuum in the same time, and also the accumulated phase counted in wavelengths [2].

The wavefronts in Figure 2 were drawn from this definition. Optical path length was accumulated along 26 rays from the source, and the points with equal values were joined. In the curves drawn this way, the wavefronts and rays can be seen to meet at right angles.

What about intensity? Setting the $1/k_0$ term from before to zero gives the transport equation $2\nabla A\cdot\nabla S + A\nabla^2 S = 0$. Rearranged, it says that along a thin tube formed by a bundle of rays, the product of intensity and cross-sectional area stays constant [1]. Light brightens where rays converge and dims where they spread. For a point source, the cross-section grows with the square of the distance, which gives the inverse-square law.

This law hides a problem, though. If rays converge to a point or a line, the cross-section goes to zero and the intensity becomes infinite. Section 7 deals with this.

## 4. Why Do Rays Turn Back Up over a Hot Road?

Can rays be drawn from the index distribution alone, without first finding the wavefronts? Differentiating the ray definition once more with respect to $s$ and using the eikonal equation eliminates $S$ [1, 3]:

$$
\frac{d}{ds}\left(n\frac{d\mathbf{r}}{ds}\right) = \nabla n
$$

This is the ray equation. In a uniform medium the right-hand side is zero, so rays are straight lines. Where the index varies, the curvature $1/\rho$ of a ray equals $\boldsymbol{\nu}\cdot\nabla\ln n$ [1]. Here $\rho$ is the radius of curvature, and $\boldsymbol{\nu}$ is the unit vector pointing to the side the ray curves towards. Curvature cannot be negative, so a ray always bends towards the higher index.

Wavefronts make this intuitive. The end of a wavefront in the higher index moves slowly and the other end moves quickly, so the whole wavefront swings towards the higher index.

Raman's objection falls apart on this curvature formula. Even at the moment a ray becomes level, the index gradient still points vertically, and by the curvature formula the ray keeps bending upwards. There is no reason for it to carry on horizontally. S. Vince and W. H. Wollaston had already pointed this out in 1799 and 1800. James Thomson, Lord Kelvin's elder brother, took up the same question in 1873 [5]. Raman and Pancharatnam's wave-optical calculation was itself correct. What was wrong was the premise that geometrical optics falls short.

In a stratified medium, where the index depends only on the height $y$, the horizontal component of the ray vector, $n\cos\theta$, is conserved. Here $\theta$ is the angle the ray makes with the horizontal. Rewritten with the angle from the layer normal, this says that $n\sin\theta_\perp$ is constant. It is Snell's law for an infinite stack of infinitely thin layers.

### Where Does the Puddle on the Road Appear?

The mirage can now be computed. The index of air is very close to 1. In the visible, air at 15 °C and 1 atm has $n - 1 \approx 2.8\times10^{-4}$. The Gladstone–Dale relation makes $n - 1$ proportional to the gas density [2]. At constant pressure the density is inversely proportional to absolute temperature. Hotter air therefore has a lower index.

The air above the road is modelled as follows. Take the air just above the ground as 50 °C and the air above as 30 °C, joined by an exponential boundary layer 10 cm thick. The index difference between the ground and eye level (1.5 m) is then $\Delta n = 1.63\times10^{-5}$.

How can such a small difference turn a ray around? Trace backwards a ray leaving the eye at an angle $\theta$ below the horizontal. The conserved quantity gives $n(y)\cos\theta(y) = n_{\text{eye}}\cos\theta$. The ray levels off and starts back up at the height where $n(y) = n_{\text{eye}}\cos\theta$. Such a height exists only if the index at the ground is lower still. The condition for the ray to return is therefore

$$
\theta < \theta_c = \arccos\frac{n_{\text{ground}}}{n_{\text{eye}}} \approx \sqrt{2\Delta n} = 5.71\ \text{mrad} = 0.327^\circ
$$

Figure 3(b) shows the ray equation integrated numerically. Rays looking down at less than 0.327° curve upwards before reaching the ground and head off into the sky. An eye looking in those directions receives sky instead of road. Because the eye assumes light travels straight, the sky appears to lie below the road surface, as if reflected. That is the pool.

Rays looking down more steeply hit the road, so the road is what you see. In this model the boundary between the two, where the pool begins, lies about 290 m ahead. What defines the pool is the viewing angle, not the distance. That is why the pool retreats as you approach.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/en/fig3-road-mirage-rays.png" alt="Temperature and index profiles above a road, and rays traced back from the eye" width="760">
_Figure 3. (a) Model temperature (solid) and refractive index (dashed). (b) Rays traced back from an eye 1.5 m high at 0.05°–0.65° below the horizontal, with the vertical scale greatly exaggerated. Rays shallower than the 0.327° critical angle (blue) turn back up and see the sky; steeper rays (grey) hit the road. The orange dotted line is the apparent direction the eye assumes._

Because the critical angle scales as $\sqrt{2\Delta n}$, an index difference of order $10^{-5}$ gives a critical angle of only about 0.3°. In A. T. Young's words, mirages are confined to a narrow strip, a fraction of a finger's width at arm's length [7].

### Why Does a Mirage Show an Inverted Image?

Why does a mirage show an inverted image? Look again at Figure 3(b). The blue rays that turn back up cross one another. Light from a single distant point can therefore reach the eye by two paths, a straight one and one that has curved back up. This places an inverted image beneath the upright one.

Such crossings require the ray curvature to change with height. If the index gradient were the same at every height, all rays would bend alike and never cross, and there would be no inverted image [7]. A boundary layer with the gradient concentrated near the ground is what makes the mirage.

Conversely, when the lower air is colder, as over a cold sea, rays bend downwards. Objects beyond the horizon then appear lifted. This is a superior mirage (Figure 4).

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/ext-farallon-mirages.jpg" alt="Inferior mirage, no mirage and superior mirage of the Farallon Islands" width="600">
_Figure 4. A composite of the same islands (the Farallon Islands) photographed on different days. The top-right panel is an inferior mirage: the island floats above the horizon. The second panel shows a day without a mirage. The two lower panels and the background photograph are superior mirages, in which the island is stretched upwards into towers and stacked in several layers. (Source: Brocken Inaglory, [Farallon Islands at inferior mirage no mirage and superior mirage](https://commons.wikimedia.org/wiki/File:Farallon_Islands_at_inferior_mirage_no_mirage_and_superior_mirage.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0))_

### Why Does the Setting Sun Look Flattened?

On the scale of the whole atmosphere, the index varies with the distance $r$ from the centre of the Earth. In such a spherically symmetric medium, $n r\sin\phi$ is constant along a ray [1]. Here $\phi$ is the angle between the ray and the radial direction. This is Bouguer's formula, the optical counterpart of conservation of angular momentum in mechanics. It is why the Sun remains visible for a while after it has dropped below the horizon [2].

How large is the effect? G. G. Bennett's empirical formula [9] gives about 34.5′ (0.57°) of refraction at the horizon in a standard atmosphere. The Sun is about 32′ (0.53°) across. So when the Sun's lower limb appears to touch the horizon, without refraction the whole disc would already be below it. Refraction is stronger lower down. So the lower limb is lifted about 5′ more than the upper one, and the Sun looks about 16 % shorter vertically (Figure 5). The figures vary with temperature and pressure.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/ext-flattened-sunset.jpg" alt="The Sun flattened vertically just above the horizon" width="600">
_Figure 5. The Sun setting over the horizon of the Namib Desert. It looks like an ellipse, shorter than it is wide, because the lower limb is refracted more strongly and lifted further than the upper limb; the ragged lower edge comes from uneven index layers in the air near the ground. (Source: Giles Laurent, [084 Sun setting in the Namib desert Photo by Giles Laurent](https://commons.wikimedia.org/wiki/File:084_Sun_setting_in_the_Namib_desert_Photo_by_Giles_Laurent.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0), cropped)_

## 5. How Does a Ray Bend Where the Index Jumps?

What happens where the index jumps discontinuously, as at the surface of a lens? The ray equation uses the gradient $\nabla n$, so it cannot be applied across a discontinuity as it stands. Instead, go back to the definition of a ray. The ray vector $n\mathbf{s}$ is the gradient of $S$, so its curl is zero:

$$
\nabla\times(n\mathbf{s}) = 0
$$

Take a long, thin loop straddling the interface and apply Stokes' theorem. As the width of the loop goes to zero, the tangential component of the ray vector must be continuous across the interface [1]. With angles of incidence and refraction $\theta_1$ and $\theta_2$, this condition is $n_1\sin\theta_1 = n_2\sin\theta_2$. It also places the refracted ray in the plane of incidence. Applied to a ray returning into the same medium, it gives the law of reflection.

Ellipsometry Foundations 1 obtained the same law from phase matching of plane waves at a flat interface. That derivation holds at any wavelength but needs a flat boundary. This one works for curved surfaces, but only when the radius of curvature is much larger than the wavelength. Each derivation covers the other's gap. It is this result that let the ray tracer in Ray Tracing 1 apply Snell's law at each point of a spherical lens, measured from the local surface normal.

The argument can also be run in reverse: a continuous medium can be approximated by a stack of thin discrete layers. When the index steps between layers are small, the reflection at each interface is negligible. The ray that reaches the lowest layer, however, is totally reflected at some interface. As the layers get thinner, this total reflection turns into the continuous bending of the smooth medium.

Is this limit clean? M. V. Berry showed that it is subtler than it looks [5]. Near an almost-level ray there is a narrow interval in which the continuum approximation breaks down. However thin the layers are made, the interval only narrows; it never disappears. The difficulty Raman saw in the level ray really does appear in this narrow interval.

## 6. Does Light Really Take the Shortest Path?

So far, bending inside a medium came from the ray equation and bending at an interface from Snell's law, each derived separately. Can the two be stated as one? Fermat's principle does exactly that.

Hero of Alexandria held that reflected light takes the shortest path. In 1657 Fermat proposed extending it to refraction [2]. In 1662 he derived the law of refraction from the statement that light takes the path of least time [8]. Since optical path length is $c$ times travel time, least time means least optical path length.

The ray equation can be derived back from this principle [3]. Parametrize a path as $\mathbf{r}(\tau)$; its optical path length is $\int n(\mathbf{r})\lvert\dot{\mathbf{r}}\rvert\,d\tau$. The dot over a symbol denotes differentiation with respect to $\tau$. Treat the integrand $L = n\lvert\dot{\mathbf{r}}\rvert$ like a Lagrangian in mechanics. The Euler–Lagrange equation then reads

$$
\frac{d}{d\tau}\left(n\frac{\dot{\mathbf{r}}}{\lvert\dot{\mathbf{r}}\rvert}\right) = \lvert\dot{\mathbf{r}}\rvert\,\nabla n
$$

Changing variables to $ds = \lvert\dot{\mathbf{r}}\rvert\,d\tau$ recovers the ray equation of Section 4 exactly. The route from the eikonal and the route from the variational principle meet at the same equation.

A flat interface makes a simple check. Let a path run from $S = (0, 1)$ in air to $P = (2, -1)$ in glass ($n = 1.5$), crossing the interface $y = 0$ at $x$. Plotted against $x$, the optical path length has a single minimum (Figure 6(a)). At that point $n_1\sin\theta_1 = n_2\sin\theta_2$ holds to within $10^{-8}$.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/en/fig5-fermat-opl.png" alt="Minimum optical path length for refraction, and reflected optical path lengths for three mirrors" width="780">
_Figure 6. (a) Optical path length of a path from air into glass. The minimum sits at the point given by Snell's law. (b) Optical path length of reflected paths joining the two foci S and P of an ellipse, plotted against the position of the reflection point. (c) The three mirrors share the same tangent at the vertex Q. For the plane mirror (blue) Q is a minimum; for the elliptical mirror (black) every point gives the same length; for the mirror more curved than the ellipse (red) Q is a maximum._

But does light always take the shortest path? "Least" is not quite right. Figures 6(b) and (c) show reflected paths between the two foci $S$ and $P$ of an ellipse [2]. On an elliptical mirror every reflection point gives the same optical path length, equal to the major axis. A plane mirror tangent to the ellipse at Q makes the path through Q a minimum. A mirror more curved than the ellipse makes it a maximum.

In all three cases the light reflects at Q. The only thing they share is that the first-order change in optical path length vanishes. That is why the modern statement of Fermat's principle says the optical path length is stationary:

$$
\delta\int_{P_1}^{P_2} n\,ds = 0
$$

Here the textbooks disagree. Hecht calls the third case a maximum [2]. Born and Wolf, however, citing Carathéodory, note that the stationary value is never a true maximum [1]. They are comparing against different sets of paths. Among paths that only move the single reflection point along the mirror, Q is a maximum. Once arbitrary wiggly curves are allowed, a path can always be lengthened by jiggling it slightly, so Q becomes a saddle point.

When, then, is a ray a genuine minimum? Born and Wolf prove that it is one within a region where the rays from a point do not cross each other. They also state that the minimum is lost once the ray passes a conjugate point, where neighbouring rays meet again [1].

Great circles on the globe make this concrete. Set off from Seoul along a great circle, and the route is the shortest one until you reach the antipode. There, every great circle leaving Seoul meets again; the antipode is the conjugate point. For a destination beyond it, going round the same great circle the other way is shorter. The longer route is still a great circle, and its first-order change in length is still zero. What breaks at a conjugate point is the minimum, not stationarity.

We checked the optical version numerically. A parabolic medium with $n^2 = n_0^2(1 - \alpha^2 y^2)$ ($n_0 = 1.5$, $\alpha = 0.5$) models a graded-index (GRIN) lens or fibre. In this medium we found the rays that start at the origin and pass through a given end point. We then divided each path into an 80-segment polyline and computed the Hessian of its optical path length. The Hessian is the matrix of second derivatives. Separately, we counted conjugate points as the number of times a neighbouring ray, launched at a slightly different angle, crosses the original ray.

| End point | Launch angle | Conjugate points passed | Negative Hessian eigenvalues |
|---|---|---|---|
| (4, 0.5) | 16.72° | 0 | 0 |
| (4, 0.5) | 43.83° | 1 | 1 |
| (9, 0.5) | −14.51° | 1 | 1 |
| (9, 0.5) | −40.12° | 2 | 2 |

Each negative Hessian eigenvalue is one way of wiggling the path that shortens its optical path length, and each conjugate point passed adds one such direction. Only the ray in the first row is a genuine minimum. Minimizing the optical path length directly, starting from the straight line between the end points, converges onto that ray. The height difference between the two is $1.6\times10^{-5}$. The other three are stationary but not minima. They are nonetheless all paths that light really takes.

Why stationary, of all things? Waves give the answer [2]. Place $S$ and $P$ 10 mm above a plane mirror and 20 mm apart. The wave from $S$ reaches $P$ by way of every point on the mirror. The wave arriving via point $x$ has phase $k\cdot\text{OPL}(x)$. Here $k = 2\pi/\lambda$ is the wavenumber, equal to $k_0$ in air. The field at $P$ is the sum of small arrows, or phasors, with these phases.

Figure 7(a) shows that near the stationary point $x = 0$ the optical path length barely changes, so the phase turns slowly. Farther away, the phase spins rapidly.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/en/fig6-phasor-sum.png" alt="Phase of the wave via each mirror point, and the spiral traced by the running phasor sum" width="760">
_Figure 7. Reflection from a plane mirror, wavelength 0.5 µm. (a) Real part of the phasor, cos(k·OPL), against the reflection point. It varies slowly only near the stationary point (orange band). (b) The running sum of the phasors from the left end (blue) to the right end (red). The region near the stationary point (thick orange line) sets the size of the sum, while each end curls into its own small spiral and circles in place._

Figure 7(b) traces the phasors added one after another. Far from the stationary point, the phasors point every which way and circle in place. Only within ±0.08 mm of the stationary point do they line up and build the sum.

What sets this width? It is the distance over which the phase turns by half a cycle, $$\sqrt{\lambda/\text{OPL}''}$$. Here $$\text{OPL}''$$ is the second derivative of the optical path length with respect to the reflection point. In this arrangement $$\text{OPL}'' = 0.0707\ \text{mm}^{-1}$$, giving a width of 0.084 mm. As the wavelength goes to zero the width shrinks to zero and only the stationary path is left. That path is the ray. The magnitude of the total agrees with the stationary-phase estimate $$\sqrt{2\pi/(k\,\text{OPL}'')}$$ to within 4 %.

A ray is the path that interferes constructively with its neighbours, and that condition is precisely that the first-order change in optical path length vanishes. Whether it is a minimum or a maximum does not matter. This picture leads on to the Huygens–Fresnel principle, which Wave Optics Foundations 3 (diffraction) takes up properly.

## 7. Why Does Geometrical Optics Fail Where Rays Converge?

The terms dropped in Section 2 could be neglected only while the amplitude and the index change very little over one wavelength. Two typical places violate this [1]. The first is the edge of a shadow, where light meets darkness and the amplitude changes abruptly. The second is where rays converge: foci and caustics.

What kind of place is a caustic? A caustic is the envelope of a family of rays [2]. It is the curve or surface joining the points where neighbouring rays meet. Born and Wolf call it the focal surface of the ray congruence [1]. By the intensity law of Section 3, the cross-section of a ray tube shrinks to zero there, so the intensity should be infinite.

Figure 8 shows a caustic formed by sunlight reflecting off the inside of a gold ring onto paper. It is the same kind of cusped bright curve often seen inside a teacup.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/ext-ring-caustic.jpg" alt="A bright curve formed by sunlight reflected inside a gold ring" width="520">
_Figure 8. A reflection caustic formed by the inner surface of a gold ring. Sunlight entering from one side reflects off the curved wall and traces a bright curve with a sharp point, the cusp. (Source: Bautsch, [Katakaustik.Goldring](https://commons.wikimedia.org/wiki/File:Katakaustik.Goldring.jpg), [CC0](https://creativecommons.org/publicdomain/zero/1.0/deed.en))_

Figure 9(a) computes the same situation. Parallel light reflects once off the inside of a circular mirror of radius $R$. The numerically computed envelope of the reflected rays agrees with the closed form of the nephroid, $x = \tfrac{R}{4}(3\cos t - \cos 3t)$, $y = \tfrac{R}{4}(3\sin t - \sin 3t)$, to about $10^{-5}R$. The cusp lies $R/2$ from the centre, at the paraxial focus of a spherical mirror.

The caustic floats in the space inside the ring rather than lying on the wall where the reflection happens. Berry makes the same point to argue that the caustics of a mirage generally do not coincide with the heights at which the rays turn back [5]. Berry calls the boundary between the heights of a distant scene that show up in the mirage and those that do not the "vanishing line". A scene point lies on it when the caustic of its rays passes through the eye.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/en/fig8-caustics.png" alt="Reflection caustic of a circular mirror, refraction caustic of a biconvex lens, and ray density across the caustic" width="780">
_Figure 9. (a) Reflection caustic inside a circular mirror. The computed envelope (red) coincides with the closed-form nephroid (dashed). (b) Refraction caustic behind an N-BK7 biconvex lens (R = ±1000 mm, thickness 100 mm, diameter 200 mm, wavelength 750 nm). Marginal rays cross the axis at 1044.2 mm, near-axis rays at 1060.1 mm. The black bar marks the circle of least confusion, where the blur is smallest, and the grey dotted line is the plane used in (c). z is measured from the front vertex of the lens. (c) Rays counted across the plane z = 1053 mm. The count spikes where the caustic passes (±0.2 mm)._

A lens behaves the same way. Figure 9(b) sends parallel light into an N-BK7 biconvex lens 200 mm in diameter. The glass index is the catalogue value, which is defined relative to air, so the air around the lens is given an index of exactly 1. Near-axis rays cross the axis at 1060.05 mm. This matches the thick-lens formula [4] to $10^{-11}$ mm.

Marginal rays cross at 1044.21 mm, 15.8 mm earlier. This is spherical aberration. The focal shift grows roughly as the square of the ray height [4]. For this lens, the shift divided by the height squared stays constant to within 1.4 % from 10 mm to 100 mm.

The envelope of the rays forms the caustic, and its cusp sits at the paraxial focus [1]. The marginal ray meets the opposite branch of the caustic at 1048.15 mm. The opposite branch is the lower envelope in Figure 9(b). There the cross-section of the bundle is smallest, 0.81 mm across [2]. The position of this circle of least confusion agrees with a direct minimization of the blur to within $10^{-5}$ mm.

Figure 9(c) counts the heights at which rays cross the plane z = 1053 mm, between the two foci. The ray density spikes at ±0.2 mm, where the caustic passes. According to geometrical optics, the intensity there is infinite.

Real light is not. Studying the rainbow in 1838, Airy showed that near a caustic the wave oscillates on one side and dies away exponentially on the other [6]. The function describing this is now called the Airy function. The faint bands stacked inside a rainbow, the supernumerary bows, are exactly these fringes (Figure 10).

How strong, then, is the intensity on the caustic? It is finite. It does, however, grow as the wavenumber $k$ to the power 1/3, while the fringe spacing shrinks as $k^{-2/3}$ [6]. As the wavelength goes to zero, the intensity goes to infinity and the fringe spacing to zero, recovering the geometrical picture. A perfect focus, where a spherical wave collapses to a point, is more extreme still: there the intensity grows as $k^2$ [6]. As Hecht puts it, nature abhors infinities [2]. Geometrical optics fails exactly where it predicts the brightest light. The shape of a focus calls for wave optics.

<img src="/assets/img/posts/geometric-optics-fermat-eikonal/ext-supernumerary-rainbow.jpg" alt="Supernumerary bows, faint coloured bands stacked inside a primary rainbow" width="600">
_Figure 10. Supernumerary bows stacked inside a primary rainbow. The faint pink and green bands repeating inside the violet edge are the Airy fringes on the bright side of the rainbow caustic, and rays alone cannot account for them. (Source: Mika-Pekka Markkanen, [Supernumerary Rainbows](https://commons.wikimedia.org/wiki/File:Supernumerary_Rainbows.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0))_

When, then, does a lens call for wave optics? Compare the blur geometrical optics predicts with the blur diffraction imposes. The lens of Figure 9(b) has an effective focal length of 993.7 mm and a diameter of 200 mm, so its f-number is about 5. At 750 nm, diffraction alone gives a focal disc $2.44\lambda N$ = 9.1 µm across. Here $N$ is the f-number. The 0.81 mm circle of least confusion is 89 times larger. For this lens, rays alone set the blur. Correct the aberrations until the geometrical blur approaches $\lambda N$, and from then on diffraction sets the shape of the focus. Part 4 (aberrations) returns to that boundary, and Wave Optics Foundations 3 (diffraction) treats the diffraction disc itself.

## Summary

- Sending the wavelength to zero in the wave equation leaves the eikonal equation $\lvert\nabla S\rvert = n$. The scalar wave, Born and Wolf's vector derivation and Orfanidis's orthogonality condition all arrive at it. Surfaces of constant $S$ are wavefronts, the curves perpendicular to them are rays, and rays are the paths along which energy flows.
- By the ray equation, a ray always bends towards the higher index. A level ray is no exception, so Raman's objection does not stand. The index difference in the air above a road is only $1.6\times10^{-5}$, yet for lines of sight grazing the road at less than 0.327° the rays turn back up and produce a sky-reflecting pool about 290 m ahead.
- Snell's law and the law of reflection at an interface re-emerge from the vanishing curl of the ray vector, with the proviso that the radius of curvature be much larger than the wavelength.
- The precise form of Fermat's principle is that the optical path length is stationary, and its Euler–Lagrange equation is the ray equation. A ray is a minimum only until it passes a conjugate point. Stationarity is required because it is the condition for constructive interference with neighbouring paths.
- Geometrical optics breaks down at shadow edges, foci and caustics. In wave terms, the intensity on a caustic is finite, scaling as the wavelength to the power −1/3, and it is decorated by Airy-function fringes. When a lens's geometrical blur is much larger than the diffraction disc ($2.44\lambda N$ across), rays are enough; for the example lens the ratio was 89.

In a homogeneous medium a ray is a straight line. Everything interesting happens at interfaces. Lens design starts by linearizing Snell's law at those interfaces with $\sin\theta \approx \theta$. The next post covers paraxial optics and ray transfer (ABCD) matrices. We will see the paraxial focus of 1060.05 mm, found here by real-ray tracing, come straight out of a product of a few 2×2 matrices.

## References

1. M. Born and E. Wolf, *Principles of Optics*, 7th ed. (Cambridge University Press, 1999), Chapter 3. Vector derivation of the eikonal equation, the intensity law, limits of validity of geometrical optics, the ray equation and ray curvature, interface laws, and the minimum property of Fermat's principle with conjugate points.
2. E. Hecht, *Optics*, 5th ed. (Pearson, 2017), Sections 4.5 and 6.3. Hero and Fermat, optical path length in layered media, mirages and the Gladstone–Dale relation, stationary paths seen through phasors, the three cases of the elliptical mirror, spherical aberration and the caustic, and the circle of least confusion.
3. S. J. Orfanidis, *Electromagnetic Waves and Antennas* (Rutgers University, online textbook, 2004), Sections 6.9–6.10. The eikonal equation from the orthogonality condition, the energy transport velocity, and the ray equation from the Euler–Lagrange equations.
4. G. R. Fowles, *Introduction to Modern Optics*, 2nd ed. (Holt, Rinehart and Winston, 1975), Sections 1.1 and 10.2. Newton's and Huygens's views of light, the thick-lens formula, and spherical aberration of a single lens.
5. M. V. Berry, "Raman and the mirage revisited: confusions and a rediscovery," *Eur. J. Phys.* **34**, 1423–1437 (2013). Raman's level-ray objection and its error, the singularity in the discrete-layer limit, mirage caustics and the vanishing line. [Author's copy](https://michaelberryphysics.wordpress.com/wp-content/uploads/2013/06/berry465.pdf)
6. M. V. Berry and C. Upstill, "Catastrophe optics: morphologies of caustics and their diffraction patterns," *Progress in Optics* **18**, 257–346 (1980). Classification of caustics, the Airy function at a fold caustic, and wavelength scaling of intensity and fringe spacing. [Author's copy](https://michaelberryphysics.wordpress.com/wp-content/uploads/2022/02/berry089-1.pdf)
7. A. T. Young, "An Introduction to Mirages". The angular size of mirages and why the index gradient must change with height. [Web page](https://aty.sdsu.edu/mirages/mirintro.html)
8. P. de Fermat, *Œuvres de Fermat*, t. II, P. Tannery and C. Henry, eds. (Gauthier-Villars, 1894), Letters LXXXVI (1657) and CXII (1662).
9. G. G. Bennett, "The calculation of astronomical refraction in marine navigation," *Journal of Navigation* **35**, 255–259 (1982). An empirical formula for atmospheric refraction from apparent altitude.
