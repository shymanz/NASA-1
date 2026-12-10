# The Inverse Theory: Black Holes, White Holes, Echoes and Gravity as a Photograph and Its Negative

**Author:** ShyAnn Desilets

**Date:** December 2026

**Companion files:** [theory_math.md](theory_math.md) (full derivations); the project dashboard (Collisions, Echo map and echo-search sections)

---

## Abstract

We present the *Inverse Theory*, a conceptual model of gravity built on three images: a photograph, its negative, and the echo an event leaves behind. Black holes are the photograph, white holes are the negative, echoes are the trace evidence that an event occurred, and a four-dimensional grid carries gravity. We translate each idea into standard general relativity and cosmology and classify every claim as established physics, a new proposal, or a proposal already tested against data. Three elements are fully established: gravity as the geometry of spacetime, the perspective dependence of "push" versus "pull", and the exact time-reversal relation between black-hole and white-hole regions. Two proposals fail in their simplest form: a negative-mass sector that drives cosmic acceleration requires spatial curvature $\Omega_k \approx 2.07$, while Planck and BAO measure $\Omega_k = 0.0007 \pm 0.0019$; and our own search of seven binary black-hole mergers excludes strong, prompt gravitational-wave echoes (amplitude $A \gtrsim 0.1$). Weaker variants survive. Laboratory results from CERN show that antimatter falls downward, so it cannot be the theory's negative sector. Dark matter also attracts, so we place it in the photograph as hidden detail revealed only through gravity, and identify the negative sheet with dark energy. CERN's results also confirm the matter–antimatter mirror symmetry the theory builds on. We close with three quantitative predictions that would turn the idea into a falsifiable theory, testable with DESI, the Nancy Grace Roman Space Telescope and future gravitational-wave detectors.

---

## 1. Introduction

Visible light shows us stars and galaxies, but much of the universe's content and history is hidden from it: dark matter, dark energy, and the gravitational effects of events long past. This paper develops an analogy for that hidden side.

A photograph taken with a phone is the *primary* image. Its negative inverts every color and reveals blemishes that were invisible in the original. The Inverse Theory proposes that the universe has a comparable negative: a view in which forces and structures invisible to us become apparent, and in which the push we observe appears as a pull. It also proposes that every event leaves an *echo*, a faded stamp that persists after the event itself has passed.

The aim is twofold: to state the idea clearly, and to test it honestly. Each claim is written in the language physicists already use, so that it can be checked against existing theory and data.

**Labels used throughout:**

- **Established:** standard, tested physics.
- **Proposal:** what this theory adds; not established.
- **Test:** a measurement that could prove a proposal wrong.

---

## 2. Conceptual Framework

### 2.1 The photograph and the negative

We see galaxies in visible light; that is the photograph. Inverting it would show gases and forces the eye cannot see. In the Inverse Theory, **black holes are the photograph** and **white holes are its negative**: where a black hole draws everything in, a white hole expels everything.

### 2.2 Echoes

Newton's third law states that every action has an equal and opposite reaction. When a star collapses on itself, the theory asks what the opposite reaction looks like in the inverted view. The answer proposed here is an **echo**: a trace of the event, carried in a form we cannot see directly, that serves as proof the event occurred.

### 2.3 The four-dimensional plane

Imagine a large grid of $x$, $y$ and $z$ axes that objects move through freely, much like the grid in *Tron*, with time as the fourth axis. This grid holds the three-dimensional objects we see and allows forces to act in every direction. It is the basis for understanding Einstein's gravity.

### 2.4 Perspective: the floor and the ceiling

Suppose you stand on the floor holding a ball while another person stands on the ceiling above you. You drop the ball. To you, gravity pulled it down toward you. To the person on the ceiling, it was pushed away from them. Reverse the positions and the description reverses too. Gravity only pulls, and the apparent direction depends on position and perspective.

### 2.5 Positive and negative matter

Newton's first law adds a condition: motion continues *unless acted upon by an external force*. In this theory, that force comes from positive matter and energy, the solid objects of the universe. Their mass bends the grid and deflects light in proportion to their mass. **Negative energy** is the counterpart we cannot see directly: it acts as an echo, present and effective but invisible.

Dark energy pushes everything apart in our view; in the negative image, it would pull. Because mass curves spacetime according to its density, a positive and a negative image of the universe's mass together produce both the push and the pull, and the echoes remain as trace evidence of change.

---

## 3. Mathematical Formulation

Full derivations appear in [theory_math.md](theory_math.md). This section states the key results.

### 3.1 The grid is spacetime (Established)

The four-dimensional grid is spacetime, with coordinates $x^\mu = (ct, x, y, z)$ and distances set by the metric:

$$ds^2 = g_{\mu\nu}\,dx^\mu dx^\nu .$$

Mass and energy bend the grid according to Einstein's field equations:

$$G_{\mu\nu} + \Lambda g_{\mu\nu} = \frac{8\pi G}{c^4}\,T_{\mu\nu},$$

where $G_{\mu\nu}$ describes curvature, $T_{\mu\nu}$ the matter and energy present, and $\Lambda$ dark energy. A free object follows the straightest available path, the geodesic:

$$\frac{d^2x^\mu}{d\tau^2} + \Gamma^\mu_{\alpha\beta}\frac{dx^\alpha}{d\tau}\frac{dx^\beta}{d\tau} = 0 .$$

What we call the pull of gravity is the $\Gamma$ term, the shape of the grid. Nothing is pushed; objects simply follow the curvature. This supports the theory's statement that gravity only pulls.

### 3.2 Perspective (Established)

In the weak-field limit, the acceleration toward a mass $M$ is $\vec a = -GM\hat r/r^2$. An observer hanging upside down uses axes flipped by the rotation $R = \mathrm{diag}(1,-1,1)$ and measures $\vec a^{\,\prime} = R\,\vec a$. The floor observer records $(0,-g,0)$, a pull toward them; the ceiling observer records $(0,+g,0)$, which looks like a push away. Both are correct.

What every observer must agree on is that the ball and the Earth approach each other, $d^2s/dt^2 < 0$. In general relativity this agreement is the geodesic-deviation equation:

$$\frac{D^2\xi^\mu}{d\tau^2} = -R^\mu{}_{\nu\rho\sigma}\,u^\nu \xi^\rho u^\sigma ,$$

where the Riemann tensor $R^\mu{}_{\nu\rho\sigma}$ is the same for all observers. **Push versus pull is perspective; convergence is physics.** This is Einstein's principle of general covariance.

Shape and spin also steer the pull. A non-spherical body's field includes multipole terms $J_n$ (Earth's $J_2 = 1.08 \times 10^{-3}$), and a spinning body drags the grid around it (frame dragging), an effect measured by Gravity Probe B.

### 3.3 The white hole as the negative of the black hole (Established mathematics)

The complete Schwarzschild solution in Kruskal coordinates $(T, X)$ satisfies

$$\left(\frac{r}{r_s} - 1\right)e^{r/r_s} = X^2 - T^2, \qquad r_s = \frac{2GM}{c^2},$$

and contains four regions: our universe (I), the black hole (II), a second universe (III), and the white hole (IV). The "negative photograph" is time reversal,

$$N: (T, X) \mapsto (-T, X),$$

which maps region II onto region IV exactly. **In this precise sense, a white hole is the negative of a black hole.** This is the theory's strongest point of contact with established physics.

*Caveat:* white holes are unstable; any infalling matter causes them to collapse (Eardley 1974), and none has been observed.

### 3.4 Two sheets: positive and negative matter (Proposal)

To let the negative act on what we observe, we give the universe two coupled sheets: our photograph, with metric $g^{+}$ and matter $T^{+}$, and the negative, with $g^{-}$ and $T^{-}$:

$$G_{\mu\nu}[g^{+}] = \kappa\left(T^{+}_{\mu\nu} - \tilde T^{-}_{\mu\nu}\right), \qquad G_{\mu\nu}[g^{-}] = \kappa\left(T^{-}_{\mu\nu} - \tilde T^{+}_{\mu\nu}\right),$$

with $\kappa = 8\pi G/c^4$. In the everyday limit, like attracts like and opposites repel. This is a simplified form of the contested bimetric "Janus" models (Petit & d'Agostini 2014).

### 3.5 Action and reaction with negative mass (Established mathematics)

Place a mass $+m$ beside $-m$ at separation $d$ (Bondi 1957). The negative mass chases the positive one, and both accelerate in the same direction at

$$a = \frac{Gm}{d^2}.$$

Momentum and kinetic energy remain conserved, because both sum to zero:

$$p = mv + (-m)v = 0, \qquad E_\text{kin} = \tfrac12 mv^2 + \tfrac12(-m)v^2 = 0 .$$

Newton's third law survives in an unusual form: the pair accelerates indefinitely without fuel. This is the clearest example of action and reaction in a negative-image universe.

### 3.6 Dark energy from the negative sheet (Proposal, tested)

Cosmic expansion obeys the Friedmann equations:

$$H^2 = \frac{8\pi G}{3}\rho - \frac{kc^2}{a^2} + \frac{\Lambda c^2}{3}, \qquad \frac{\ddot a}{a} = -\frac{4\pi G}{3}\left(\rho + \frac{3p}{c^2}\right) + \frac{\Lambda c^2}{3}.$$

If dark energy is really the negative sheet acting on ours, then $\Lambda = 0$ and $\rho \to \rho^{+} - \rho^{-}$, giving

$$\frac{\ddot a}{a} = -\frac{4\pi G}{3}\left(\rho^{+} - \rho^{-}\right).$$

The universe accelerates when $\rho^{-} > \rho^{+}$. Matching today's deceleration parameter, $q_0 = \Omega_m/2 - \Omega_\Lambda \approx 0.155 - 0.69 = -0.535$, requires $\Omega_\text{eff} = 2q_0 = -1.07$, and the first Friedmann equation then forces strong curvature:

$$\Omega_k = 1 - \Omega_\text{eff} = 2.07 .$$

### 3.7 Lensing: the filter that reveals the negative (Established tool; Proposal under test)

A positive mass bends light toward itself by $\alpha = 4GM/(c^2 b)$. A negative mass bends it outward:

$$\alpha_{-} = -\frac{4G|M|}{c^2 b}.$$

Light diverges instead of focusing, so a background star first dims and then brightens, a pattern no positive mass can produce. Lensing surveys measure the convergence $\kappa = \Sigma/\Sigma_\text{cr}$; positive mass gives $\kappa > 0$, and a negative-mass region would give $\kappa < 0$ beyond what ordinary cosmic voids produce. **This is the negative photograph made measurable.**

### 3.8 Echoes

**Gravitational-wave memory (Established prediction).** A burst of gravitational waves permanently displaces the spacetime it passes through (Christodoulou 1991; Thorne 1992):

$$\Delta h^{TT}_{jk} = \frac{4G}{c^4 r}\int \frac{dE}{d\Omega'}\left[\frac{n'_j n'_k}{1 - \vec n^{\,\prime}\cdot\vec N}\right]^{TT} d\Omega' .$$

The energy that creates this stamp is the mass lost in the merger, $E = (m_1 + m_2 - m_f)c^2$. Memory is the most direct counterpart of the theory's "faded stamp". It has been predicted but not yet measured.

**Echoes from a bounce (Proposal, tested).** If a black hole partly reflects like a white hole, the post-merger ringdown $h_\text{RD}$ repeats with decreasing strength:

$$h(t) = h_\text{RD}(t) + A\sum_{n\ge1}(-\gamma)^{n-1}\,h_\text{RD}(t - n\Delta t),$$

with first-echo amplitude $A$, reflectivity $\gamma < 1$, and spacing (Abedi, Dykaar & Afshordi 2017)

$$\Delta t \approx \frac{4GM}{c^3}\left(1 + \frac{1}{\sqrt{1-a^2}}\right)\ln\frac{M}{M_\text{Planck}},$$

where $M$ is the remnant mass and $a$ its dimensionless spin. For GW150914 ($M = 67.8\,M_\odot$, $a = 0.68$) this gives 0.289 s, within 2% of the published 0.296 s.

### 3.9 Dark matter: hidden detail in the photograph (Established evidence; Proposal for its role)

Since antimatter falls like ordinary matter (Section 4.1), it cannot fill the negative sheet. Dark matter is a natural second candidate, but the evidence places it in the photograph, not the negative, because it attracts ordinary matter:

- **Rotation curves.** Stars and gas in the outer parts of galaxies orbit faster than the visible mass can hold them, starting with Rubin & Ford's (1970) survey of Andromeda. The extra pull comes from unseen mass.
- **Lensing.** Around galaxies and clusters, light bends inward ($\kappa > 0$). Negative mass would bend it outward (Section 3.7).
- **The Bullet Cluster.** In this collision of two galaxy clusters, weak lensing places most of the mass with the galaxies, offset at 8σ from the hot gas that holds most of the ordinary matter (Clowe et al. 2006).
- **The cosmic microwave background.** Planck measures $\Omega_c h^2 = 0.120$ for dark matter against $\Omega_b h^2 = 0.0224$ for ordinary matter, a ratio of about 5 to 1 (Planck Collaboration 2020).

Dark matter therefore has positive mass. It does, however, match the theory's original image closely: a negative reveals "blemishes you never knew were there." In ordinary light dark matter is invisible; seen through gravity's filter, lensing and orbital speeds, it appears and outweighs visible matter about five to one. This gives a three-part version of the theory that agrees with every observation discussed here:

| Component | Role in the theory | Evidence |
|---|---|---|
| Visible matter | The photograph | Light |
| Dark matter | Hidden detail in the photograph, revealed only through gravity's filter | Rotation curves, lensing, Bullet Cluster, CMB |
| Dark energy | The negative sheet: a push in our view, a pull in the negative | Accelerating expansion (Section 3.6) |

In this version, the only new claim is that dark energy is the negative sheet, which requires the dark-energy-like behavior described in Section 3.6 and is tested by prediction 1 in Section 6.

*CERN's searches for the dark-matter particle.* CERN experiments have searched for what dark matter is made of, using every route except gravity:

| Experiment | What it looks for | Result |
|---|---|---|
| ATLAS (LHC) | Dark-matter particles produced in 13 TeV collisions, seen as one energetic jet and missing momentum | No excess over the Standard Model in 139 fb⁻¹ of data (ATLAS Collaboration 2021) |
| NA64 (SPS) | Light dark matter produced through a "dark photon", seen as missing energy in a beam dump | No signal in the 2016–2022 data; the most sensitive limits on dark-photon couplings in its mass range (Andreev et al. 2023) |
| FASER (LHC) | Dark photons decaying to an electron and positron far from the collision point | No events, in a search with almost no background; world-leading limits (FASER Collaboration 2024) |
| CAST | Axions, a dark-matter candidate, produced in the Sun | No signal; axion–photon coupling below $0.66 \times 10^{-10}\ \text{GeV}^{-1}$ for axion masses up to about 0.02 eV (CAST Collaboration 2017) |
| AMS-02 (International Space Station) | Positrons that dark-matter annihilation could produce | An excess above 25 GeV with a sharp drop above about 284 GeV, from either dark-matter annihilation or other astrophysical sources; not yet resolved (Aguilar et al. 2019) |

These searches neither support nor contradict the theory directly, because the theory uses only dark matter's gravity, not its particle identity. They do strengthen one point: despite decades of searching, dark matter has been detected only through gravity. That is what this section's picture predicts: detail invisible in the photograph and revealed only through gravity's filter. A confirmed particle detection would not change dark matter's role here, since its mass would still be positive.

*A riskier alternative.* Farnes (2018) proposed that a single negative-mass fluid explains both dark matter and dark energy. Socas-Navarro (2019) showed that the model predicts the wrong shape and density for galaxy halos and that its runaway effect would send galaxies moving at nearly the speed of light. This paper therefore keeps dark matter as positive mass.

---

## 4. Observational Tests and Results

| Proposal | Data | Result |
|---|---|---|
| Negative sheet drives cosmic acceleration (simplest form) | Planck + BAO: $\Omega_k = 0.0007 \pm 0.0019$ | **Ruled out.** The prediction $\Omega_k = 2.07$ lies about 1,000 standard deviations from the measurement. |
| Negative mass visible through lensing | 631 BATSE gamma-ray bursts (Anchordoqui et al. 1999); ~50,000 SDSS quasars (Takahashi & Asada 2013) | **No detection.** Roman's survey of about a billion galaxies, beginning in 2027, is the next test. |
| Black holes echo | This project's search of seven loud LIGO–Virgo mergers | **No detection.** Individual p-values 0.12–0.89, combined 0.70. Injected echoes at $A = 0.10$ were recovered ($p = 0.001$), so strong, prompt echoes ($A \gtrsim 0.1$) are excluded for these remnants. |
| Distance scale from the Big Bang's sound echo | DESI DR2 BAO | Consistent with standard cosmology to within 2%. |

What remains allowed:

- A negative sector that behaves like dark energy itself (pressure $p^{-} \approx -\rho^{-}c^2$, density constant as space expands), which keeps the universe flat.
- Echoes weaker than $A \approx 0.1$, or with different spacing or shape.
- Slow bounces: in the Haggard–Rovelli black-to-white-hole transition, the bounce time scales as $M^2$ in Planck units, far longer than the age of the universe for stellar black holes (Haggard & Rovelli 2015).

### 4.1 Laboratory tests at CERN

Four results from CERN bear on the theory. One rules out an obvious candidate for the negative sector, two confirm the established mirror symmetry the theory relies on, and one supports its choice of a four-dimensional grid.

**Antimatter falls down (disproves antimatter as the negative sheet).** The ALPHA-g experiment released trapped antihydrogen atoms and recorded whether they escaped upward or downward. Most fell, giving an acceleration toward Earth of

$$a_{\bar g} = \left[0.75 \pm 0.13\,(\text{stat.+syst.}) \pm 0.16\,(\text{sim.})\right]g,$$

consistent with ordinary gravity (Anderson et al. 2023). Repulsion, $a_{\bar g} = -g$, is excluded. If antimatter were the negative mass of Section 3.4, opposites would repel and antihydrogen would have risen. **The negative sheet therefore cannot be made of antimatter.** It must be a different, so far unobserved, form of negative energy; Section 3.9 explains why dark matter cannot fill that role either, and why dark energy remains the candidate. This removes the most natural laboratory candidate, but not the proposal itself. AEgIS and GBAR at CERN aim to improve the precision.

**The mirror symmetry holds (supports the established foundation).** The combined operation of swapping matter for antimatter (C), mirroring space (P) and reversing time (T) is an exact symmetry of known physics, the CPT theorem. Its time-reversal part is the same operation $N$ that turns a black hole into a white hole in Section 3.3. ALPHA measured the 1S–2S transition of antihydrogen and found it matches hydrogen to a relative precision of $2 \times 10^{-12}$ (Ahmadi et al. 2018). The "negative photograph" in this exact, symmetry-based sense is confirmed to very high precision. This supports the established part of the theory, not its new proposals.

**The negative is not a perfect copy (refines the theory).** LHCb observed that $\Lambda_b$ baryons and their antiparticles decay at different rates, with an asymmetry of $(2.45 \pm 0.47)\%$, a 5.2-standard-deviation result (LHCb Collaboration 2025). CP symmetry, the mirror without time reversal, is broken. In the theory's language, the photograph and its negative do not match exactly, and the differences are measurable. This is consistent with the theory's idea of blemishes visible only in the negative, but it is ordinary particle physics and does not involve negative mass or gravity.

**No microscopic black holes (supports the four-dimensional grid).** Some theories with extra spatial dimensions predict that the Large Hadron Collider could create tiny black holes. CMS found none and excluded such black holes with minimum masses up to about 10 TeV in the models tested (CMS Collaboration 2018). Within that energy range, this is consistent with the theory's choice of ordinary four-dimensional spacetime as the grid that carries gravity.

| CERN result | What it tests | Effect on the theory |
|---|---|---|
| ALPHA-g: antihydrogen falls at about $0.75\,g$, consistent with $1\,g$ | Whether antimatter is negative mass | **Disproves** antimatter as the negative sheet |
| ALPHA: antihydrogen spectrum matches hydrogen to $2 \times 10^{-12}$ | CPT mirror symmetry | **Supports** the established foundation |
| LHCb: 5.2σ CP violation in baryon decays | Whether matter and antimatter are exact mirrors | **Refines:** the negative is not a perfect copy |
| CMS: no black holes below about 10 TeV | Extra dimensions | **Supports** a four-dimensional grid |

---

## 5. Discussion

The Inverse Theory's central images map onto real physics more closely than one might expect. The four-dimensional grid is spacetime. The floor-and-ceiling thought experiment is a correct statement of general covariance: observers disagree on direction but agree on convergence. The negative photograph has an exact mathematical form, since time reversal in Kruskal coordinates turns the black-hole region into the white-hole region. And the "faded stamp" has a direct analogue in gravitational-wave memory.

The theory's new claims fare less well in their simplest forms. A negative-mass sector strong enough to explain cosmic acceleration would curve the universe far beyond what is observed, and strong, prompt echoes are absent from the loudest mergers. These results do not refute the idea outright; they constrain it. A negative sector must mimic a cosmological constant, and any echoes must be faint or slow.

Two broader caveats apply. First, white holes are unstable and have never been observed, so the negative photograph is at present a mathematical object rather than an astronomical one. Second, negative mass has never been detected, and CERN's ALPHA-g experiment shows that antimatter, the most natural candidate, falls down like ordinary matter (Section 4.1). Negative mass's runaway behavior raises open questions about the stability of any theory that includes it.

---

## 6. Conclusion and Predictions

The Inverse Theory offers an intuitive picture of gravity as a photograph and its negative, connected by echoes on a four-dimensional grid. Its established elements agree with Einstein's theory; its new elements are testable, and the simplest versions are already excluded. Its most consistent form treats visible matter as the photograph, dark matter as hidden detail in that photograph revealed through gravity, and dark energy as the negative. To become a complete, falsifiable theory, it must make three quantitative predictions:

1. **The negative sector's equation of state, $w^{-}(z)$**, chosen to keep the universe flat while producing the observed acceleration. Its predicted dark-energy history can be compared directly with DESI and Roman.
2. **A negative-lensing rate**: the number of $\kappa < 0$ regions per square degree, beyond ordinary voids, that Roman should detect.
3. **An echo amplitude $A$ and bounce time** as functions of black-hole mass. Values below $A \approx 0.1$, or bounces slower than current searches cover, remain allowed and can be tested with stacked LIGO–Virgo–KAGRA events and next-generation detectors.

Each prediction yields a number that data can confirm or rule out. That is what turns an idea into a theory.

---

## References

- Abedi, J., Dykaar, H. & Afshordi, N. 2017, *Phys. Rev. D* 96, 082004.
- Aguilar, M., et al. (AMS Collaboration) 2019, *Phys. Rev. Lett.* 122, 041102.
- Ahmadi, M., et al. (ALPHA Collaboration) 2018, *Nature* 557, 71.
- Anchordoqui, L. A., Romero, G. E., Torres, D. F. & Andruchow, I. 1999, "In search for natural wormholes", arXiv:astro-ph/9904399.
- Anderson, E. K., et al. (ALPHA-g Collaboration) 2023, *Nature* 621, 716.
- Andreev, Yu. M., et al. (NA64 Collaboration) 2023, *Phys. Rev. Lett.* 131, 161801.
- ATLAS Collaboration 2021, *Phys. Rev. D* 103, 112006.
- Bondi, H. 1957, *Rev. Mod. Phys.* 29, 423.
- CAST Collaboration 2017, *Nature Physics* 13, 584.
- Christodoulou, D. 1991, *Phys. Rev. Lett.* 67, 1486.
- Clowe, D., et al. 2006, *ApJ* 648, L109.
- CMS Collaboration 2018, *J. High Energy Phys.* 11, 042.
- DESI Collaboration 2025, arXiv:2503.14738.
- Eardley, D. M. 1974, *Phys. Rev. Lett.* 33, 442.
- Farnes, J. S. 2018, *A&A* 620, A92.
- FASER Collaboration 2024, *Phys. Lett. B* 848, 138378.
- Favata, M. 2010, arXiv:1003.3486.
- Haggard, H. M. & Rovelli, C. 2015, *Phys. Rev. D* 92, 104020.
- LHCb Collaboration 2025, *Nature* 643, 1223.
- Petit, J.-P. & d'Agostini, G. 2014, *Astrophys. Space Sci.* 354, 611.
- Planck Collaboration 2020, *A&A* 641, A6.
- Rubin, V. C. & Ford, W. K. 1970, *ApJ* 159, 379.
- Socas-Navarro, H. 2019, *A&A* 626, A5.
- Takahashi, R. & Asada, H. 2013, *ApJ* 768, L16.
- Thorne, K. S. 1992, *Phys. Rev. D* 45, 520.
