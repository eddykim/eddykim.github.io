---
title: "XPS Fundamentals 3 — Why Does One Element Give Several Peaks?"
lang: en
lang-exclusive: ["en"]
permalink: /posts/xps-spectrum-structure-satellites/
page_id: xps-spectrum-structure-satellites
date: 2026-10-16 20:00:00 +0900
categories: [Surface Analysis, Photoelectron Spectroscopy]
tags: [xps, spin-orbit, shake-up, auger-parameter, lineshape]
description: "One element does not make just one peak. Where each structure in an XPS spectrum comes from, from spin-orbit splitting to satellites and Auger peaks."
math: true
---

Measure the core level of a single element at high resolution, and it rarely gives just one peak. Titanium always shows two peaks, whatever its chemical state, and oxidized copper comes with a small extra peak beside the main one. Do all these peaks come from atoms in different chemical states?

The picture set up in [Part 1](/en/posts/xps-photoemission-binding-energy/) was simple. One core level gives one peak, and a change of chemical state shifts that peak slightly. [Part 2](/en/posts/xps-surface-sensitivity-imfp/) started from the fact that only electrons escaping without loss contribute to a peak area, worked out the information depth from there, and treated the spectrum itself according to this picture.

In real spectra a single element produces several peaks, and many of them have nothing to do with chemical state. Some are pairs dictated by atomic quantum mechanics. Some are traces of another electron being excited at the moment of photoionization. Some are not photoelectrons at all but electrons from a different process.

The distinction matters because of peak fitting in Part 4. Fitting splits a spectrum into components. The data, however, do not tell you what counts as a "component." Count a satellite or a multiplet as a separate chemical species and a compound that does not exist lands in the composition table, and all the quantification after that goes wrong. This post sorts out where each structure in a spectrum comes from, to give criteria for what should and should not be counted as a component.

## 1. Why Does Ti 2p Always Show Two Peaks, Whatever the Chemical State?

A Ti 2p spectrum always has two peaks. That is not because titanium is in two chemical states. Whether it is metallic titanium or TiO₂, the 2p level always shows up as two peaks.

The cause is spin-orbit coupling of the core hole. When an electron is removed from a level with orbital angular momentum $l$, the spin and orbital angular momentum of the remaining hole couple into two states with total angular momentum $j = l \pm 1/2$. The two states have different energies, so the peak splits into a doublet. This is spin-orbit splitting. An s level ($l = 0$) has no orbital angular momentum and does not split, which is why O 1s and C 1s show no spin-orbit doublet.

The area ratio of the two peaks comes from the degeneracy $2j+1$ of each state. For a p level ($l = 1$), $j = 1/2$ and $3/2$ have degeneracies 2 and 4, giving an area ratio of 1:2. For d levels, $j = 3/2 : 5/2$ = 4:6 = 2:3; for f levels, $j = 5/2 : 7/2$ = 6:8 = 3:4. These are ratios of areas, not peak heights. If the two components have different widths, the height ratio departs from these values.

<img src="/assets/img/posts/xps-spectrum-structure-satellites/en/fig1-spin-orbit-doublet.png" alt="Synthetic TiO2-like Ti 2p doublet and d-level doublet with components and area ratios" width="720">
_Figure 1. Synthetic spin-orbit doublets. (a) TiO₂-like Ti 2p (2p₃/₂ at 458.5 eV, splitting 5.7 eV), with 2p₁/₂ made broader. The area ratio was set to 0.50, but integrating within the 452–470 eV window gives 0.48, because the tail of the broad 2p₁/₂ runs past the window. (b) A d-level doublet with an arbitrary 6 eV splitting. Its two components have equal widths, so the in-window integral matches the set value of 0.67._

The splitting grows with atomic number. According to Thermo Fisher's XPS reference data, Al 2p splits by only 0.44 eV. It barely separates, and the metal peak merely looks slightly asymmetric. Ti 2p splits by about 6 eV, Cu 2p by 19.75 eV and Zn 2p by about 23 eV. Within a given element, levels closer to the nucleus generally split more.

In practice the area ratio and the splitting are imposed as constraints in fitting. Leave both free and the fit matches well, but often at the cost of a physically meaningless solution. Still, these values should not be treated as immutable constants. Three caveats apply.

First, the splitting varies slightly with chemical state. In the same reference data, the Ti 2p splitting is 6.1 eV for the metal and 5.7 eV for TiO₂.

Second, the two components need not have the same width. A Ti 2p₁/₂ hole decays quickly through a Coster–Kronig transition, in which the hole moves to 2p₃/₂ within the same shell and the energy is released. A shorter lifetime means a broader natural linewidth, so 2p₁/₂ is noticeably broader than 2p₃/₂. Figure 1(a) reflects this by giving 2p₁/₂ four times the Lorentzian width. For such elements, tying the two widths together is wrong.

Third, measured area ratios also deviate slightly from $2j+1$. Thermo Fisher gives the intensity ratio of the two Cu 2p components as 0.508 rather than 0.5. The gap between the set 0.50 and the in-window 0.48 in Figure 1(a) is a related problem, and as the caption notes it comes from the unequal widths. An area depends on where the integration range is cut, and this problem returns in Section 4 and in Part 4.

## 2. Which Peaks Tell Us About the Sample's Chemistry?

Some structures in a spectrum report the chemistry of the sample; others are made by the measurement itself. Telling them apart means going back to the equation in Section 3 of Part 1.

$$ E_B = E_f(N-1) - E_i(N) $$

The binding energy is the energy difference between the $N$-electron system before photoionization and the $(N-1)$-electron system after. Part 1 drew two strands from this equation. Initial-state effects change $E_i(N)$, the charge state of the atom before photoionization, and are the main cause of chemical shifts. Final-state effects come from $E_f(N-1)$, the state the system is left in after the core hole forms.

Is there, then, only one final state? There need not be. Right after the core hole forms, the system does not only go to its lowest-energy state. Several final states with slightly different energies are possible: one in which a valence electron is excited at the same time, others in which the hole's spin pairs with valence spins in different ways.

It helps to think of the photon energy as a fixed budget. Each final state the ion can settle into has its own cost, and the photoelectron leaves with whatever is left of the budget. If $E_f(N-1)$ can take several values, photoelectrons from the same core level emerge with several kinetic energies and the peak splits into several. Each accessible final state is a candidate for a peak of its own. That is the origin of satellite structure.

In this framework, the spin-orbit splitting of Section 1 is also a final-state effect, because the hole has two final states, $j = 1/2$ and $3/2$. Being fixed for each atom, though, it carries almost no chemical information. The satellites of Section 3 and the asymmetric metal line shape of Section 4 are variations on this principle: one initial state with several final states gives several peaks. Plasmon losses in Section 4 belong here only in part. Most of them are energy lost on the way to the surface. The Auger peaks of Section 5 are different electrons emitted as the core hole decays. Plasmon losses and Auger peaks lie outside this equation and are treated separately.

## 3. What Is the Small Peak Beside the Main Peak?

The most common bump beside a main peak is a shake-up satellite. At the moment a core electron leaves, the atom's potential changes abruptly, and that jolt can excite a valence electron into an empty higher level. It is much like the dishes rattling when a tablecloth is yanked out from under them. The photoelectron's kinetic energy is reduced by the energy spent on that excitation, so a shake-up satellite appears on the high-binding-energy side of the main peak.

Two examples are typical. One is the $$\pi \to \pi^*$$ satellite in the C 1s of aromatic polymers. The π electrons of the benzene ring are excited into π* orbitals and produce a small peak a few eV from the main line. The other is copper. Here the satellite becomes the decisive evidence for the chemical state.

<img src="/assets/img/posts/xps-spectrum-structure-satellites/en/fig2-satellites.png" alt="Synthetic Cu 2p3/2 spectra for Cu(0)-like and Cu(II)-like cases; only Cu(II) has shake-up satellites" width="720">
_Figure 2. Synthetic Cu 2p₃/₂ spectra with and without satellites. Only the Cu(II)-like case (b) carries shake-up satellites at 940–945 eV, and its main peak also moves up to 933.76 eV and broadens. Main-peak positions follow the measurements of Biesinger et al. (2010), and the satellite position follows Thermo Fisher's data (around 943 eV). Peak widths are approximate, and the satellite shape and intensity are simulated._

The values compiled by Biesinger and co-workers put Cu metal 2p₃/₂ at 932.63 eV and Cu₂O at 932.18 eV, less than 0.5 eV apart. That is on the order of the instrumental resolution, so binding energy alone can hardly separate them.

A Cu(II) compound such as CuO, however, moves its main peak up to 933.76 eV and broadens it to 3 eV. It also carries a distinct shake-up satellite around 940–945 eV (Figure 2(b)). Cu(0) and Cu(I) have no such satellite, or only a very weak one.

The difference comes from the electron configuration. Cu(II) is d⁹, with a vacancy in the 3d shell that leaves room for a valence excitation. Cu(0) and Cu(I) are d¹⁰, with a full 3d shell. Allowing for charge transfer, in which an electron moves over from the ligands, changes the explanation slightly. The main peak is then the 2p⁵3d¹⁰L state, whose 3d shell is filled by a ligand electron, and the satellite is the 2p⁵3d⁹ state (van der Laan et al., 1981). Here L marks the hole left on the ligand. Either way, the final state splits in two only if the ground-state 3d shell has a vacancy. For copper, then, whether a satellite is present is itself evidence of the oxidation state.

The satellite is not a separate chemical species. It is simply where part of the Cu(II) photoelectrons went after losing energy. When counting Cu(II), the satellite area must therefore be added to the main peak. Counting only the main peak undercounts Cu(II). By how much? Biesinger and co-workers measured a main-to-satellite area ratio of 1.89 ± 0.08 on a CuO standard. Leaving out the satellite misses about 35 % of the CuO Cu 2p₃/₂ signal. With this ratio known, the Cu(II) fraction can be computed in samples that mix Cu(0) or Cu(I) with Cu(II).

Shake-up has two relatives. In shake-off, the valence electron is not just excited but leaves the atom altogether. Because the photoelectron and the ejected electron share the energy continuously, the result is usually described as a broad spread rather than a distinct peak.

Shake-down is the opposite case, in which the satellite appears on the lower-binding-energy side of the main peak. In the 3d spectra of Ce(IV) compounds such as CeO₂, a final state is possible in which electrons from the surrounding ligands move into the empty 4f level and screen the core hole better. That state is lower in energy and gives a peak at lower binding energy.

Multiplet splitting is somewhat different. When a core hole forms in an atom with unpaired electrons in its valence shell, the hole's spin and the unpaired valence spins can couple in several ways. Each coupling has a different energy, so one peak splits into several closely spaced components. The effect is prominent in the 2p levels of the 3d transition metals with many unpaired d electrons, namely the period-4 elements Cr, Mn, Fe, Co and Ni, and in rare earths. Gupta and Sen (1974) calculated the 2p and 3p multiplets of Mn²⁺ in MnF₂ and of the free Fe³⁺ ion, and a year later (1975) extended the calculation to 36 3d ions. Conversely, a state with no unpaired electrons, such as V(V), shows no multiplet splitting.

Multiplets are what practitioners most need to watch for. Fit Fe 2p or Mn 2p without knowing about multiplet splitting and each split component gets read as a different chemical species. A sample with a single oxidation state then yields three or four "species." For such elements one should use a model in which the positions and ratios of the multiplet components have been fixed from standard samples, as Biesinger et al. (2011) did.

## 4. Why Do Metal Peaks Have a Long Tail on One Side?

A metal holds a sea of conduction electrons that are not bound to any atom. That sea takes energy from the photoelectron in two ways: one while the photoelectron travels through it, the other at the instant the core hole forms. The first produces loss peaks set apart from the main peak, and the second the long tail of the main peak itself.

The first is plasmon loss. A plasmon is a collective oscillation of the whole conduction-electron gas, and its energy is fixed by the electron density. Each time a photoelectron excites a plasmon, it loses exactly that amount of energy. Loss peaks therefore line up at regular intervals on the high-binding-energy side of the main peak.

These loss peaks are especially clear in aluminium, which is close to a free-electron metal. In aluminium core-level spectra the bulk plasmon appears 15.3 eV from the main peak and the surface plasmon 10.4 eV away. The bulk plasmon shows several orders lined up at integer multiples of its energy. Balal et al. measured these values in Al 1s and 2s spectra. Thermo Fisher's data warn that these loss peaks are strong enough to obscure other peaks at higher binding energy, such as Si 2p and Si 2s.

The second is an asymmetry of the line shape itself. In a metal, lifting an electron from just below the Fermi level to an empty level just above it costs almost no energy. Such small excitations can occur continuously when the core hole forms, so the photoelectron can lose any amount of energy starting from nearly zero. As a result the main peak itself becomes asymmetric, trailing toward higher binding energy. Doniach and Šunjić (1970) derived this shape theoretically, and it is usually called the DS line shape.

```python
def doniach_sunjic(be, e0, alpha, f):
    """Doniach–Šunjić line shape. alpha: asymmetry, f: lifetime width (HWHM)."""
    u = -(be - e0)          # the original form is in kinetic energy, so flip for the BE axis
    return (np.cos(np.pi * alpha / 2 + (1 - alpha) * np.arctan(u / f))
            / (f**2 + u**2) ** ((1 - alpha) / 2))
```

With $\alpha = 0$ this reduces to a Lorentzian; larger $\alpha$ gives a longer tail. The observed line shape is this convolved with a Gaussian representing instrumental resolution. Figure 3 shows a metal peak built by convolving a DS line shape with $\alpha$ = 0.12 with a Gaussian. For this peak, 64 % of the area lies on the high-binding-energy side of the maximum; a symmetric peak would have 50 %.

<img src="/assets/img/posts/xps-spectrum-structure-satellites/en/fig3-asymmetric-lineshape.png" alt="Asymmetric metal peak compared with a symmetric Voigt, and residuals and a spurious component when fitting with symmetric functions" width="760">
_Figure 3. A synthetic asymmetric metal peak fitted with symmetric functions (DS $\alpha$ = 0.12, lifetime width 0.15 eV, Gaussian FWHM 0.8 eV). (a) DS⊗Gauss and a symmetric Voigt with the same position and area. (b) A single symmetric Voigt leaves structure in the residual (RMS 0.0174). (c) With two, a spurious component holding 43 % of the area appears about 1.3 eV above the main component, and the RMS of 0.0088 still stays above the added noise σ of 0.004._

Insulator and oxide peaks, lacking conduction electrons, are close to symmetric; metal peaks are asymmetric. This difference is why peak fitting so often fails. Fit an asymmetric metal peak with a single symmetric Voigt, as in Figure 3(b), and a clear structure remains in the residual. Add one more component to remove it and you get Figure 3(c). In this synthetic spectrum the fitting program fills the tail with a second component about 1.3 eV above the main component, holding 43 % of the area. A shift of 1.3 eV sits within the typical range of chemical shifts seen in Part 1 (0.5–4 eV), exactly where one would be tempted to read an oxide. A pure metal peak that was never oxidized ends up reporting "43 % oxide."

Moreover, even with two components the root-mean-square (RMS) residual does not drop to the level of the added noise. As this example shows, a function with the wrong shape does not fit no matter how many copies are added.

The DS line shape has one more awkward property. For $\alpha > 0$ the tail falls off slowly enough that the area diverges. Because the area depends on where the integration range is cut, quantification with asymmetric line shapes requires fixing the range and the background together. The Casa Software peak-fitting guide advises against quantifying with asymmetric line shapes unless their intensity has been calibrated. The out-of-window tail problem seen for Ti 2p₁/₂ in Section 1 is worse here.

Plasmon losses, asymmetric tails and the stepped background of Section 7 are all processes that cut into the photoelectron's kinetic energy. A fixed amount of loss (a plasmon) gives a peak; a continuous loss starting from zero gives the tail of a peak; many large losses give the background.

Their origins are two, though. The asymmetric tail is a final-state effect, the response of the conduction electrons at the instant the core hole forms. It is called an intrinsic loss. The stepped background and most of the plasmon loss arise on the way to the surface, through the inelastic scattering seen in Part 2. These are extrinsic losses. Plasmons also have an intrinsic share excited directly by the core hole, about one fifth of the first plasmon loss in aluminium.

## 5. Why Are There Auger Peaks in a Photoelectron Spectrum?

The survey spectrum in Part 1 had peaks labelled O KLL and C KLL, which at the time were only named and passed over. Now we look at what they are.

The core hole created by photoionization does not last long. An electron from an outer level soon drops into it, and the energy difference between the two levels has to go somewhere. There are two routes. One is fluorescence, emission of an X-ray photon. The other is the Auger process, which hands that energy to another electron in the atom and ejects it. The lighter the element, the more the Auger process dominates, and fluorescence gains share as atomic number increases.

Figure 4 shows how a K-shell vacancy divides between the two routes as atomic number changes. On a K-shell basis, the light elements XPS usually deals with emit many Auger electrons, so Auger peaks appear in the spectrum alongside the photoelectron peaks. The figure does not give the yield for L-shell vacancies.

A diagram of the Auger process itself, in terms of orbitals and energy levels, is in [Electron Microscopy Foundations 3](/en/posts/electron-microscopy-beam-specimen-interaction/); there the hole is made by an incident electron, but what follows is the same.

<img src="/assets/img/posts/xps-spectrum-structure-satellites/ext-auger-fluorescence-yield.png" alt="Auger electron yield and X-ray fluorescence yield per K-shell vacancy versus atomic number" width="560">
_Figure 4. Probability per K-shell vacancy of emitting an Auger electron (red solid line) or an X-ray fluorescence photon (blue dotted line), plotted against atomic number. For C, N and O (atomic numbers 6–8) the Auger yield is close to 1, and the two curves cross just above atomic number 30. (Source: Toshiyouri, [Auger xray wiki in png format](https://commons.wikimedia.org/wiki/File:Auger_xray_wiki_in_png_format.png), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0))_

Auger peaks are named after the three levels involved, written in X-ray notation. In this notation K denotes the 1s shell, L the 2s and 2p, M the 3s, 3p and 3d, and so on. KLL is a process with a hole in the K shell, an L-shell electron filling it and another L-shell electron being ejected. Subshells are sometimes included, as in L₃M₄₅M₄₅ for copper. With binding energies $E_1, E_2, E_3$ for the three levels, the kinetic energy of the Auger electron is roughly

$$ E_K(\text{Auger}) \approx E_1 - E_2 - E_3 $$

In reality the interaction between the two holes and relaxation shift it from this value, but the key point is that the photon energy $h\nu$ does not appear. The Auger kinetic energy is set only by level spacings within the atom, regardless of which source created the initial hole. The photoelectron kinetic energy $E_K = h\nu - E_B - \phi_{sp}$, by contrast, moves with $h\nu$.

This difference makes the two separable. Plotted on a binding-energy axis, photoelectron peaks stay in place when the source changes. Auger peaks have fixed kinetic energies, so their apparent binding-energy position moves by the change in $h\nu$. Switching from Al K$\alpha$ (1486.6 eV) to Mg K$\alpha$ (1253.6 eV) shifts only the Auger peaks, by 233.0 eV on the binding-energy axis.

"The Auger kinetic energy does not depend on $h\nu$" and "Auger peaks move on the binding-energy axis when the source changes" are the same fact seen on two different axes. This is the use of the dual anode anticipated in Section 2 of Part 1. When a photoelectron peak and an Auger peak overlap, taking a second spectrum with the other anode moves only the Auger peak out of the way.

## 6. How Can Chemical States Be Told Apart When Binding Energy Cannot?

Some elements barely show a chemical shift. Zinc is the classic example. In the literature averages compiled by Biesinger and co-workers, Zn 2p₃/₂ sits at 1021.62 eV for the metal and 1021.96 eV for ZnO, only 0.34 eV apart. They are close enough that different sources report the metal and oxide in opposite order. Binding energy alone cannot reliably say whether the zinc is oxidized.

The Auger peak is another matter. The zinc L₃M₄₅M₄₅ transition involves two 3d electrons, from a level close to the valence region. With two holes left in the final state, it responds much more sensitively to how well the surroundings screen those holes. So a quantity combining the photoelectron and Auger peaks is defined, the modified Auger parameter:

$$ \alpha' = E_B(\text{photoelectron}) + E_K(\text{Auger}) $$

The original Auger parameter $\alpha$ was defined as the kinetic-energy difference between the two peaks, and $$\alpha' = \alpha + h\nu$$.

$$\alpha'$$ is powerful in two ways. First, it is independent of the source, since neither $E_B$ nor the Auger $E_K$ depends on $h\nu$. More importantly, it is independent of charging. If an insulating surface charges to a potential $V$, the apparent binding energy of every photoelectron peak rises by $V$ and the kinetic energy of every Auger peak falls by $V$. The two shifts cancel exactly in the sum. Part 1 noted that the binding-energy scale of an insulator is unsettled by charging; $$\alpha'$$ is free of that. The debate over charge correction is taken up in Part 4.

Applied to zinc, the difference is plain. $$\alpha'$$ is 2013.85 eV for the metal and 2010.14 eV for ZnO, 3.7 eV apart. That is more than ten times the binding-energy difference. In Figure 5(b) the two points sit almost on top of each other horizontally but nearly four diagonals apart. Biesinger and co-workers likewise recommend $$\alpha'$$ for identifying zinc chemical states.

<img src="/assets/img/posts/xps-spectrum-structure-satellites/en/fig4-wagner-plot.png" alt="Wagner plots for Cu and Zn with literature averages and α' contours" width="720">
_Figure 5. Wagner plots for copper (a) and zinc (b). Points are the literature averages from Tables 7 and 10 of Biesinger et al. (2010); the horizontal (binding-energy) axis increases to the left by convention, and the grey diagonals are contours of constant $$\alpha'$$ spaced 1 eV apart. (a) Cu₂O differs from the metal by only 0.18 eV in binding energy but lies 2.04 eV lower in $$\alpha'$$, whereas CuO differs by only 0.26 eV in $$\alpha'$$ but sits 0.96 eV higher in binding energy. (b) Zn and ZnO differ by 0.34 eV in binding energy and 3.71 eV in $$\alpha'$$. The Cu 2p₃/₂ values in Section 3 are Biesinger's own measurements, while these points are literature averages, hence a 0.25 eV difference for Cu₂O._

Spreading these two quantities over one plane gives the Wagner plot, also called a chemical state plot. The photoelectron binding energy goes on the horizontal axis and the Auger kinetic energy on the vertical axis, with one point per compound. By convention the horizontal axis runs with binding energy increasing to the left. Points of constant $$\alpha'$$ lie on $$E_K = \alpha' - E_B$$, which in this arrangement is a diagonal of slope +1. With the horizontal axis in the ordinary direction the same lines would appear with slope −1, so check the axis direction first when reading someone else's plot.

Copper in Figure 5(a) shows why both axes are needed. Cu₂O nearly coincides with the metal in binding energy but has an $$\alpha'$$ 2 eV lower, dropping two diagonals down. CuO, conversely, differs from the metal in $$\alpha'$$ by only 0.3 eV but has a binding energy 1 eV higher, moving it sideways. On either axis alone, two of the three chemical states overlap; on both axes together, all three separate.

The change in $$\alpha'$$ also has a physical interpretation. A photoelectron process leaves one hole, and an Auger process leaves two holes in the final state. Let $R$ be the extra-atomic relaxation energy, the energy lowered by neighbouring atoms screening a hole. Because it comes from polarizing the surroundings, it scales with the square of the hole charge, so a two-hole state gains roughly four times as much, $4R$. That is $2R$ more than the $2R$ gained by making two holes separately. Add the approximation that the core levels involved all shift by the same amount through initial-state effects, and the initial-state contribution cancels in $$\alpha'$$, leaving

$$ \Delta\alpha' \approx 2\,\Delta R $$

So a shift in $$\alpha'$$ mainly measures a difference in final-state relaxation. Section 4 of Part 1 said that a binding-energy shift $\Delta E_B$ mixes initial- and final-state effects. Separating out the final-state part with $$\Delta\alpha'$$ lets the remainder be read as the initial-state contribution. This separation holds only as far as the approximation above holds.

## 7. So Why Is the Background Stepped?

Why is the background always higher to the left of a peak, on the high-binding-energy side? All the ingredients for an answer are now in place. As Part 2 showed, photoelectrons that lose energy through inelastic scattering in the solid appear at lower kinetic energy, that is, at higher binding energy. As Section 4 showed, the energy lost varies continuously from small to large amounts. So every peak spreads energy-loss electrons across the whole range above it in binding energy. The background steps up one level each time a peak is passed.

This picture is the physical basis for the background models of Part 4. The widely used Shirley background (its source is given in Part 4) assumes that the background height at a given energy is proportional to the peak area on its lower-binding-energy side. It turns this section's logic, "the larger the peaks already passed, the more loss electrons lie behind them," into an equation.

Going one step further, the background can be treated as information rather than something to discard. The probability of losing energy depends on the distance a photoelectron has travelled in the solid. Electrons from deeper down lose more. The shape of the background under a peak therefore encodes how the element is distributed in depth. Tougaard (source given in Part 5) developed methods from this viewpoint that compute the background from inelastic-scattering cross sections and, conversely, estimate depth distributions from the background. That approach returns in Part 5 on thickness.

## Summary

This post traced why one element produces several peaks. The criterion was Part 1's $E_B = E_f(N-1) - E_i(N)$. One initial state with several final states gives several peaks. Spin-orbit splitting, shake-up satellites, multiplet splitting and the asymmetric tail of a metal line are all variations on this principle. Auger peaks are different electrons from outside this equation, so their kinetic energies do not depend on the source. The modified Auger parameter $$\alpha'$$ builds on this property. It is also independent of charging, and it separates chemical states that binding energy cannot.

The judgements needed in Part 4 can be collected by structure:

| Structure | Origin | How to treat it in fitting |
| --- | --- | --- |
| Spin-orbit doublet | The two $j$ states of the core hole (a final state fixed for each atom) | Two components of one species. Tie the area ratio and splitting, but keep the widths separate |
| Shake-up satellite | A final state with a valence electron excited | Not a separate species. Add its area to the main peak |
| Multiplet splitting | Spin coupling between the core hole and unpaired electrons (final state) | Use a multiplet model fixed from standard samples, as a whole |
| Asymmetric metal tail | Conduction-electron response as the core hole forms (intrinsic loss) | Fit one asymmetric line shape; do not add components to fill the tail |
| Plasmon loss | Mostly losses on the way to the surface (extrinsic loss) | Do not count it as a component. Check first whether it hides another element's peak |
| Auger peak | A different electron, emitted as the core hole decays | Confirm by changing the source; combine it with a photoelectron peak to get $$\alpha'$$ |
| Stepped background | Photoelectrons that scattered inelastically (extrinsic loss) | Remove it with a background model; choosing the model is the subject of Part 4 |

The next part takes this knowledge into quantification. Extracting composition from peak areas needs sensitivity factors. Measuring an area requires deciding where to draw the background, and splitting overlapping peaks requires choosing line shapes and constraints. For an insulator, the energy scale itself has to be rebuilt with charge correction first. Part 4 takes apart, one by one, how a single number in a composition table passes through all these models.

## References

- M. C. Biesinger, L. W. M. Lau, A. R. Gerson, and R. St. C. Smart, "Resolving surface chemical states in XPS analysis of first row transition metals, oxides and hydroxides: Sc, Ti, V, Cu and Zn," *Appl. Surf. Sci.* 257, 887–898 (2010). <https://doi.org/10.1016/j.apsusc.2010.07.086>
- M. C. Biesinger et al., "Resolving surface chemical states in XPS analysis of first row transition metals, oxides and hydroxides: Cr, Mn, Fe, Co and Ni," *Appl. Surf. Sci.* 257, 2717–2730 (2011). <https://doi.org/10.1016/j.apsusc.2010.10.051>
- R. P. Gupta and S. K. Sen, "Calculation of multiplet structure of core p-vacancy levels," *Phys. Rev. B* 10, 71–77 (1974). <https://doi.org/10.1103/PhysRevB.10.71>
- R. P. Gupta and S. K. Sen, "Calculation of multiplet structure of core p-vacancy levels. II," *Phys. Rev. B* 12, 15 (1975). <https://doi.org/10.1103/PhysRevB.12.15>
- G. van der Laan, C. Westra, C. Haas, and G. A. Sawatzky, "Satellite structure in photoelectron and Auger spectra of copper dihalides," *Phys. Rev. B* 23, 4369 (1981). <https://doi.org/10.1103/PhysRevB.23.4369>
- S. Doniach and M. Šunjić, "Many-electron singularity in X-ray photoemission and X-ray line spectra from metals," *J. Phys. C* 3, 285–291 (1970). <https://doi.org/10.1088/0022-3719/3/2/010>
- C. D. Wagner, "Chemical shifts of Auger lines, and the Auger parameter," *Faraday Discuss. Chem. Soc.* 60, 291 (1975). <https://doi.org/10.1039/DC9756000291>
- G. Moretti, "Auger parameter and Wagner plot in the characterization of chemical states by X-ray photoelectron spectroscopy: a review," *J. Electron Spectrosc. Relat. Phenom.* 95, 95–144 (1998). <https://doi.org/10.1016/S0368-2048(98)00249-7>
- M. Balal et al., "Intrinsic and extrinsic plasmons in the hard x-ray photoelectron spectra of nearly free electron metals," *Phys. Rev. B* 109, 205419 (2024). <https://arxiv.org/abs/2404.16620>
- Casa Software Ltd., "Peak Fitting in XPS," 2006. <https://mmrc.caltech.edu/XPS%20software/CASA/Books/peak_fitting_in_xps.pdf>
- Thermo Fisher Scientific, XPS Periodic Table (Cu, Ti, Al, Zn). <https://www.thermofisher.com/us/en/home/materials-science/learning-center/periodic-table.html>
- "Auger Peaks and the Auger Parameter," XPS Reference Pages. <https://www.xpsfitting.com/2012/08/auger-peaks-and-auger-parameter.html>
- "Workshop Exercises: The Auger Parameter and Wagner Plots," XPS Reference Pages. <https://www.xpsfitting.com/2016/09/workshop-exercises-auger-parameter-and.html>
- "Initial vs Final State Effects," HarwellXPS. <https://web.archive.org/web/20260417131843/https://www.harwellxps.guru/xpskb/initial-vs-final-state-effects/> (archived copy, 2026-04-17)
- S. Hüfner, *Photoelectron Spectroscopy: Principles and Applications*, 3rd ed., Springer, 2003.
- D. J. Morgan, "X-Ray Photoelectron Spectroscopy (XPS): An Introduction," Cardiff Catalysis Institute. <https://sites.cardiff.ac.uk/xpsaccess/files/2014/07/AccessXPS_Primer_Paper.pdf>
