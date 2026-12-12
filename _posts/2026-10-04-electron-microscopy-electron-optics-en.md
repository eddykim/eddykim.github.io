---
title: "Electron Microscopy Foundations 2 — Why Can a Lens Made of Magnetic Field Never Be Concave?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/electron-microscopy-electron-optics/
date: 2026-10-04 20:00:00 +0900
page_id: electron-microscopy-electron-optics
categories: [Electron Microscopy, Electron Optics]
tags: [electron-microscopy, electron-optics, magnetic-lens, spherical-aberration, scherzer]
description: Why a magnetic lens can only ever converge, and how Scherzer's theorem fixes the optimum aperture angle and the resolution limit.
math: true
---

A camera lens is built from several convex and concave elements stacked together, so that one element undoes the blur another introduces. The lens of an electron microscope is not glass but a magnetic field made by a coil. Can a lens made of magnetic field be concave?

[Post 1](/en/posts/electron-microscopy-why-electrons/) ended by naming a suspect. The wavelength of a 200 kV electron is 2.51 pm, yet resolution stalls at 0.2 nm, and the reason is not the wavelength but the aperture semi-angle. Electron microscopes work at 10 mrad, one hundredth of an optical objective, and what prevents that value from growing is spherical aberration.

But glass lenses suffer spherical aberration too. [Ray Tracing 1](/en/posts/raytracing-spherical-lens-refraction/) traced rays through a spherical surface and found exactly this: the further a ray sits from the axis, the earlier it crosses. Optical designers cancel it with a concave element. Why can an electron lens not do the same? This post answers that. It first builds up how a magnetic field acts as a lens. From there it arrives at Scherzer's conclusion that the very structure of such a lens forbids the concave counterpart, and derives the optimum aperture angle and resolution limit from there.

## 1. How does a magnetic field become a lens?

A glass lens bends light at a boundary between two refractive indices. Inside an electron column there is no such boundary. What bends the electron?

The Lorentz force.

$$ \mathbf{F} = -e\,(\mathbf{v} \times \mathbf{B}) $$

The force is perpendicular to both velocity and field, and that matters. If the electron flies straight along the axis and the field has only its axial component $B_z$, then $\mathbf{v} \times \mathbf{B} = 0$ and nothing happens. A lens needs a radial field component.

Where does that component come from? In an axially symmetric field it appears on its own. The field has no divergence, $\nabla\cdot\mathbf{B}=0$, and solving that condition near the axis gives

$$ B_r \approx -\frac{r}{2}\frac{dB_z}{dz} $$

The field of a coil strengthens at the lens entrance and weakens at the exit, so $dB_z/dz$ is non-zero. A radial field therefore exists at any distance $r$ off the axis.

A real magnetic lens makes that gradient steep on purpose. An iron yoke encloses the copper coil, and the only way out for the field is a narrow gap at the iron tips called the pole piece (Fig 1). The field is thereby squeezed into a few millimetres of the axis. This is how a high-resolution objective becomes a short, strong lens with a peak field of about 2 T and a half-width of 1–2 mm.

<img src="/assets/img/posts/electron-microscopy-electron-optics/ext-magnetic-lens-cross-section.png" alt="Cross-section of a magnetic lens: an iron yoke enclosing the coil and cooling pipes, with the pole piece around the optic axis" width="600">
_Fig 1. Cross-section of a transmission electron microscope (TEM) magnetic lens. The iron yoke encloses the insulated wire coil and cooling pipes, and the polepiece at the tip of the central pole surrounds the optic axis. The field leaks out only through the narrow gap at the polepiece, which confines the lens action to a short stretch of the axis. (Source: Hat'nCoat, [TEM-lens](https://commons.wikimedia.org/wiki/File:TEM-lens.svg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0))_

The electron now bends in two stages. An electron entering parallel to the axis has only the velocity component $v_z$. Meeting $B_r$, it feels a force along $v_z \times B_r$, which is azimuthal, around the axis, and gives it a rotational velocity $v_\theta$. That new $v_\theta$ then meets the main field $B_z$, and the force along $v_\theta \times B_z$ points inward, toward the axis. This second force is what collects electrons onto the axis.

Converging by way of two successive bends determines everything that follows. The converging force comes from the product of $B_r$ and $B_z$, and $B_r$ is itself proportional to the gradient of $B_z$. The converging force therefore scales with the *square* of the field. Keep the square in mind.

## 2. Do the imaging equations of glass optics apply to electrons?

The electron bends. Can the imaging equations of a glass lens be carried over unchanged?

They can, after one change of coordinates. An electron spirals as it advances, so its path is a helix in the laboratory frame. A frame that rotates with the electron is called the Larmor frame, and viewed from it the rotation disappears and pure convergence remains. In that frame a near-axis electron obeys the paraxial ray equation

$$ \frac{d^2 r}{dz^2} + k(z)\,r = 0, \qquad k(z) = \frac{e\,B_z(z)^2}{8\,m_0\,V^{*}} $$

where $e$ is the electron charge and $m_0$ its rest mass. $V^{*}$ is the accelerating potential with the relativistic correction from post 1, $V(1 + eV/2m_0c^2)$, equal to 239.1 kV at 200 kV. This equation has exactly the form of the paraxial ray equation for light. Focal length, magnification and principal planes therefore carry over intact. When the field region is short enough to treat the lens as thin, the focal length takes a familiar integral form.

$$ \frac{1}{f} = \frac{e}{8\,m_0\,V^{*}} \int B_z(z)^2\,dz $$

Here magnetic and glass lenses part ways. $B_z$ enters the integral squared. A square is never negative, so $1/f$ is always positive and $f > 0$. Reversing the coil current and flipping the whole field changes nothing.

A glass lens becomes diverging when the sign of the curvature or the index ratio flips. A magnetic lens has no such freedom. An axially symmetric magnetic lens can only converge. The square set aside in section 1 settles the matter here.

The same equation carries a practical consequence. $B_z$ is roughly proportional to the coil current, so the focal length of a magnetic lens is varied continuously with a single current knob. Glass optics would need a different lens.

In the model lens of section 3, raising the peak field through 0.15 T, 0.3 T and 0.6 T shortens the focal length from 64.0 mm to 18.0 mm to 7.6 mm. By the thin-lens formula, each doubling of the field should cut the focal length to a quarter. In practice it falls by less, because a stronger lens already bends the electron substantially inside the field and the thin-lens approximation fails.

The denominator also holds $V^{*}$. At a fixed current, then, electrons of different energy focus at different distances. That is the root of the chromatic aberration taken up in section 5.

## 3. What path does an electron take through a weak magnetic lens?

### How is the trajectory calculated?

Equations alone are hard to feel, so integrate them. For the field, the analytically convenient Glaser bell model $B_z(z) = B_0 / (1 + (z/a)^2)$ serves. $$B_0$$ is the peak field, and $a$ is the half-width at half maximum (HWHM), the distance over which the field falls to half its peak. A real objective has a peak field of about 2 T and $a$ of 1–2 mm. To make the trajectory easy to see, this model takes a much weaker lens, $B_0 = 0.3$ T and $a = 5$ mm.

```python
# core of generate_figures.py (full code: _code/electron-microscopy-electron-optics/)
def focusing_k(z, v=V_ACC):
    """k(z) in r'' = -k(z) r. B_z is squared, so k > 0 always — hence always converging."""
    return QE * bz(z) ** 2 / (8.0 * M0 * relativistic_potential(v))

def larmor_rate(z, v=V_ACC):
    """Rate at which the image rotates about the axis, dtheta/dz."""
    return np.sqrt(focusing_k(z, v))

def deriv(z, y):                       # y = [r, r', theta]
    return np.array([y[1], -focusing_k(z) * y[0], larmor_rate(z)])
```

<img src="/assets/img/posts/electron-microscopy-electron-optics/en/fig1-magnetic-lens-trajectory.png" alt="Bell-shaped axial field, paraxial electron trajectories converging within it, and the same path seen along the axis" width="850">
_Fig 2. Paraxial electron trajectories in a Glaser bell field ($$B_0$$ = 0.3 T, $a$ = 5 mm, 200 kV). Left, the axial field; centre, the trajectories in the Larmor frame, which meet at one point whatever their entry height; the focal length is 18.0 mm, and the focus lies about 17 mm behind the lens centre. Right, the same trajectory viewed along the axis, turning through 70° up to the focus within the plotted range._

The left panel is the axial field of the model, and the shading in the centre panel marks the ±10 mm over which the field exceeds a fifth of its peak. In the centre panel, electrons entering parallel to the axis at three heights meet at one point. The rays are symmetric above and below, so there are six of them. The focal length is 18.0 mm, and the electrons meet about 17 mm behind the lens centre.

### How far does the thin-lens formula differ from the integrated trajectory?

How good is the thin-lens formula? Putting the same field into the thin-lens formula of section 2 gives 15.4 mm, so even this weak lens is off by about 15 %. At the level of a real objective, 2 T peak and $a$ = 1.5 mm, the thin-lens formula gives 1.15 mm against 2.27 mm from the integrated trajectory, a factor of two. The shorter and stronger the lens, the more the thin-lens formula becomes a rough estimate.

A real high-resolution objective has a focal length of about 2 mm, so the model is a weak lens roughly ten times longer. A stronger, narrower field brings it down to that scale. That the rays meet at precisely one point regardless of entry height follows from solving the paraxial equation. It is not a statement about real lenses. The paraxial approximation keeps only the first-order term in $r$, and as the height grows the discarded third-order term revives and pulls the focus forward. That discrepancy is spherical aberration, and everything from section 4 onward is the price of the discarded term.

### Why does the image rotate about the axis?

The right-hand panel shows what the Larmor frame cost. Seen along the axis, the electron spirals into the axis rather than running straight, turning through 70° between the left edge of the plot (z = −30 mm) and the focus. With the field's tails included it turns about 75°.

This rotation is not a calculational device but something that physically happens. Changing magnification in an electron microscope changes the lens current, and a change in current changes the rotation, so the whole image rotates. Nothing like it occurs in an optical microscope. Many TEMs therefore combine the currents of several imaging lenses, or add a compensating lens, so that the image does not turn as magnification changes; on instruments without that compensation the rotation has to be calibrated at each magnification.

## 4. Is the spherical aberration limit a matter of principle?

Back to the opening question. Glass optics cancels spherical aberration by pairing convex with concave. Section 2 showed that a magnetic lens cannot be made diverging, so that route is clearly blocked. But is this merely "no one has found the trick yet", or is it impossible in principle?

Scherzer answered in 1936, and his answer amounts to a list of prohibitions. Any electron lens satisfying all four of the following conditions has spherical and chromatic aberration coefficients $C_s$ and $C_c$ that are necessarily positive.

1. It is rotationally symmetric.
2. Its electric and magnetic fields are static.
3. There is no space charge on the axis.
4. It forms a real image of a real object.

Why positive in particular? As section 3 showed, in a round magnetic lens an electron further from the axis is bent more strongly than the paraxial approximation allows. Marginal rays always over-converge, so the focus can only be pulled toward the lens, never pushed the other way. Chromatic aberration is positive for a similar reason: lower-energy electrons are bent more strongly. Scherzer's theorem shows that this intuition holds without exception under the four premises.

Positive means uncorrectable. Stacking any number of lenses with positive spherical aberration leaves a positive sum. The cancellation strategy of glass optics is blocked at the level of principle.

The theorem need not read as purely pessimistic. Listing four premises also hands over a list of escape routes: abandon one of them and negative spherical aberration becomes possible. That is precisely what an aberration corrector does, and section 6 returns to it. Electron mirrors, which reverse the direction of travel, also lie outside these premises and are used for correction.

## 5. How far should the aperture be opened for the sharpest image?

If $C_s$ cannot be removed, the only remaining choice is where to set the aperture angle. Throughout this post, aperture angle means the aperture semi-angle $\alpha$. What decides its value?

Three terms pull in opposing directions, a tug-of-war between diffraction and aberration. The first is diffraction, from post 1, which worsens as the aperture closes.

$$ d_d = 0.61\,\frac{\lambda}{\alpha} $$

The second is spherical aberration. Rays further off-axis miss the focus, so this worsens as the aperture opens, and it worsens as the cube.

$$ d_s = C_s\,\alpha^3 $$

The third is chromatic aberration. Electrons of slightly different energy focus at slightly different distances, and the blur scales with the energy spread.

$$ d_c = C_c\,\alpha\,\frac{\Delta E}{E} $$

Post 1 compared electron guns and said that a cold field emission gun (CFEG) holds its energy spread to 0.3 eV, far below the 3 eV of tungsten. This is where that number enters. The figure below uses the 0.7 eV of a Schottky field emission gun.

Adding the three in quadrature and setting the derivative with respect to $\alpha$ to zero gives the optimum. Keeping only diffraction and spherical aberration yields a closed form.

$$ \alpha_{opt} = \left(\frac{0.61\,\lambda}{\sqrt{3}\,C_s}\right)^{1/4}, \qquad d_{min} \propto C_s^{1/4}\,\lambda^{3/4} $$

<img src="/assets/img/posts/electron-microscopy-electron-optics/en/fig2-aperture-tradeoff.png" alt="Diffraction, spherical and chromatic blur against aperture semi-angle, compared before and after aberration correction" width="800">
_Fig 3. The three blurs set by aperture angle and their sum. Left, before correction; right, after. 200 kV, $$C_c = 1.2$$ mm, $\Delta E = 0.7$ eV for a Schottky field emission gun. The black dot marks the minimum of the sum, which is the optimum aperture angle. After correction, chromatic aberration (green dotted) sets its position._

The left panel is the uncorrected case. At $C_s = 0.5$ mm the optimum is 6.5 mrad, the same order as the 10 mrad quoted loosely in post 1. The sum reaches its minimum near where the blue dashed curve (diffraction) crosses the red one (spherical), and the value there is 0.27 nm. Chromatic aberration sits far below the other two in this range and hardly matters.

How far can a number like 0.27 nm be trusted? The trouble lies in the coefficients. Whether the spherical blur is written $C_s\alpha^3$, $\frac{1}{2}C_s\alpha^3$ or $\frac{1}{4}C_s\alpha^3$ varies between textbooks, as does whether the terms add in quadrature or directly. A figure such as 0.27 nm should therefore not be taken at face value. What carries meaning is the proportionality $d_{min} \propto C_s^{1/4}\lambda^{3/4}$. By convention, the Scherzer point resolution is used.

$$ d = 0.66\,(C_s\,\lambda^3)^{1/4} $$

Substituting $C_s = 0.5$ mm and $\lambda = 2.51$ pm returns 0.197 nm, matching exactly the 0.2 nm quoted in post 1 for uncorrected high-resolution TEM (HRTEM).

The right panel reduces $C_s$ to 1 µm. The red curve shifts far to the right, and on diffraction and spherical aberration alone the optimum would widen to 31 mrad. The minimum of the sum stops at 19 mrad instead, where the resolution is 0.11 nm. The green curve makes the difference: chromatic aberration now enters the sum at the same size as diffraction and holds the aperture back. Once spherical aberration is removed, chromatic aberration becomes the next wall. That is why gun energy spread and power-supply stability matter increasingly in corrected instruments.

Recomputed with the 0.3 eV of a cold FEG, the right panel's optimum becomes 27 mrad and the resolution 0.08 nm. In the left panel, by contrast, 0.7 eV and 0.3 eV both give 0.27 nm. The gun's energy spread barely matters before correction, and decides the resolution only after it.

## 6. How much does reducing spherical aberration improve resolution?

Reducing $C_s$ improves resolution. By how much, for how much reduction?

<img src="/assets/img/posts/electron-microscopy-electron-optics/en/fig3-resolution-vs-cs.png" alt="Scherzer point resolution against spherical aberration coefficient at 200 kV and 300 kV" width="750">
_Fig 4. Scherzer point resolution $$0.66(C_s\lambda^3)^{1/4}$$ at 200 kV (blue) and 300 kV (red). The log-log slope is 1/4, so cutting $$C_s$$ by a factor of 500, from 0.5 mm to 1 µm, improves resolution only 4.7 times, from 0.197 nm to 0.042 nm. The values leave out chromatic aberration._

The log-log slope is $1/4$. Cutting $C_s$ from 0.5 mm to 1 µm, a factor of 500, improves resolution from 0.197 nm to 0.042 nm, a factor of only 4.7. That figure leaves out chromatic aberration, though; include it and the resolution stalls near 0.11 nm, as in Fig 3. A fourth root is that unforgiving. This is why an aberration corrector, for all its cost and complexity, returns so little. Put the other way, even that little was worth building for.

Wavelength fares better, with an exponent of $3/4$. Raising the accelerating voltage from 200 kV to 300 kV shortens the wavelength from 2.51 pm to 1.97 pm. For the same spherical aberration, resolution improves by that ratio to the 3/4 power, about 17 %. That road carries its own toll. The more energy an electron carries, the more readily it knocks atoms out of their sites, which is called knock-on damage. Ionization damage, by contrast, actually decreases. Specimens made of light elements in particular degrade while being observed. What the beam does to the specimen is the subject of [post 3](/en/posts/electron-microscopy-beam-specimen-interaction/).

So how does a corrector reduce $C_s$? It abandons the first condition on Scherzer's list, rotational symmetry. Stacking multipole elements that are not rotationally symmetric, such as quadrupoles and hexapoles, over several stages produces negative spherical aberration, which then cancels the positive value of the objective (Fig 5). Scherzer himself pointed out the possibility in 1947. Yet dozens of elements had to be aligned precisely, and aberrations measured in real time and fed back, so a working device took half a century to arrive.

<img src="/assets/img/posts/electron-microscopy-electron-optics/ext-aberration-corrector-multipole.jpg" alt="Multipole element inside an aberration corrector: twelve wedge-shaped poles around a central bore, each wound with a coil" width="600">
_Fig 5. Inside a hexapole-hexapole third-order aberration corrector for a scanning transmission electron microscope (STEM). Twelve wedge-shaped poles surround the central electron path, each wound with its own coil. Unlike the pole piece of a round lens (Fig 1), the element is not rotationally symmetric, and combinations of coil currents produce fields such as a hexapole. (Source: Materialscientist, [Abbcorr1](https://commons.wikimedia.org/wiki/File:Abbcorr1.JPG), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0))_

## 7. Where does the astigmatism users correct at every session come from?

On an instrument with round lenses only, spherical and chromatic aberration follow from principle, and the user cannot touch them. Sitting down at a microscope, however, one meets another aberration constantly.

That aberration is astigmatism. It arises because the lens is not perfectly rotationally symmetric. Slight ellipticity from machining the pole piece, magnetic inhomogeneity in the material and local charging from contamination on an aperture are the causes. Focal lengths differ between two perpendicular directions, so focusing one way stretches the image along one axis and focusing the other way stretches it along the other.

Since the cause is broken symmetry, the cure breaks symmetry too. A stigmator, a set of coils producing a quadrupole field, generates opposing astigmatism to cancel it. In practice it usually has eight coils, so that both the magnitude and the orientation can be set. Unlike the previous two aberrations, astigmatism is not among Scherzer's prohibitions, which is why it yields so easily. The user rocks the focus back and forth and adjusts the stigmator until the image stretches in neither direction. It drifts back as contamination accumulates, so it has to be reset repeatedly.

## Summary

A magnetic field becomes a lens in two stages. The radial component of an axially symmetric field gives the electron a rotational velocity, and that rotational velocity, meeting the main field, produces a force toward the axis. Because of this structure the converging force scales with the square of the field, and so a magnetic lens converges regardless of current direction. Moving to the Larmor frame makes the paraxial ray equation identical in form to the one for light, so the language of geometrical optics carries over. The price is that the image rotates whenever magnification changes.

That no concave counterpart exists is confirmed at the level of principle by Scherzer's theorem: a rotationally symmetric, static, space-charge-free lens that forms a real image has strictly positive spherical and chromatic aberration. The aperture angle is therefore pinned near 6.5 mrad, where diffraction and aberration balance, and resolution is trapped at a value proportional to $C_s^{1/4}\lambda^{3/4}$. Evaluated as the Scherzer point resolution with $C_s = 0.5$ mm, that is 0.197 nm, which is where the 0.2 nm of post 1 comes from. A corrector escapes by giving up the rotational symmetry Scherzer assumed and producing negative spherical aberration. The fourth-root exponent, however, means a factor of 500 in effort returns a factor of 4.7 in resolution when only spherical aberration is counted.

That covers getting electrons onto the specimen. The next post, [post 3](/en/posts/electron-microscopy-beam-specimen-interaction/), takes up what happens after they arrive. It separates elastic from inelastic collisions and computes the interaction volume the beam spreads into using a Monte Carlo calculation. From that result it establishes the depth from which secondary electrons, backscattered electrons and characteristic X-rays each emerge. Where the contrast in an electron micrograph comes from is decided there.

## References

- P. W. Hawkes and E. Kasper, *Principles of Electron Optics*, 2nd ed., Academic Press, 2018, vol. 1 (paraxial ray equation, aberrations of round lenses), vol. 2 (magnetic lenses, aberration correction).
- D. B. Williams and C. B. Carter, *Transmission Electron Microscopy: A Textbook for Materials Science*, 2nd ed., Springer, 2009, ch. 6 (lenses, apertures, resolution).
- O. Scherzer, "Über einige Fehler von Elektronenlinsen," *Zeitschrift für Physik*, vol. 101, pp. 593–603, 1936 (aberration theorem for rotationally symmetric electron lenses).
- O. Scherzer, "Sphärische und chromatische Korrektur von Elektronen-Linsen," *Optik*, vol. 2, pp. 114–132, 1947 (correction using multipole elements).
- M. Haider et al., "Electron microscopy image enhanced," *Nature*, vol. 392, pp. 768–769, 1998 (demonstration of a hexapole corrector).
- [Aberration correction for TEM, *Materials Today*](https://www.sciencedirect.com/science/article/pii/S1369702104005711) (corrector designs and how they came into use).
