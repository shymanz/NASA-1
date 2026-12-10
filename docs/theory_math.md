# The math behind the Photograph–Negative–Echo theory

The theory has four ideas: black holes are the photograph, white holes are the negative, echoes are the proof an event happened, and a 4-dimensional grid carries gravity. This note writes each idea in the equations physicists already use, then shows where the theory agrees with them, where it adds something new, and how to test the new parts.

Labels used below:
- **Established**: standard physics, tested.
- **Proposal**: what this theory adds; not established.
- **Test**: a measurement that could prove the proposal wrong.

---

## 1. The 4-dimensional grid (Established)

The "Tron grid" is spacetime: three space axes and one time axis, with coordinates $x^\mu = (ct, x, y, z)$. Distances on the grid are set by the metric $g_{\mu\nu}$:

$$ds^2 = g_{\mu\nu}\,dx^\mu dx^\nu .$$

Mass and energy bend the grid (Einstein's field equations):

$$G_{\mu\nu} + \Lambda g_{\mu\nu} = \frac{8\pi G}{c^4}\,T_{\mu\nu},$$

where $G_{\mu\nu}$ measures the bending, $T_{\mu\nu}$ is the matter and energy present, and $\Lambda$ is dark energy.

**Nothing pushes or pulls.** Objects with no force on them follow the straightest possible path through the bent grid (the geodesic equation):

$$\frac{d^2x^\mu}{d\tau^2} + \Gamma^\mu_{\alpha\beta}\,\frac{dx^\alpha}{d\tau}\frac{dx^\beta}{d\tau} = 0 .$$

What we call the pull of gravity is the $\Gamma$ term, which is the shape of the grid. This already matches the theory's line "gravity only pulls, and direction is set by position."

## 2. Perspective: floor and ceiling (Established)

Far from black holes, the grid's bending reduces to Newton's potential $\Phi = -GM/r$, and the acceleration is

$$\vec a = -\nabla \Phi = -\frac{GM}{r^2}\,\hat r .$$

An observer hanging upside down uses axes flipped by a rotation matrix $R$. With $y$ flipped, $R = \mathrm{diag}(1,-1,1)$, and they measure

$$\vec a\,' = R\,\vec a .$$

The floor observer sees the ball's acceleration as $(0,-g,0)$: down, pulled toward them. The ceiling observer sees $(0,+g,0)$: "up" in their axes, so it looks pushed away from them. **Both are correct.** Direction depends on perspective, as the theory says.

What both must agree on is the distance $s$ between the ball and Earth, which doesn't change under rotation:

$$\frac{d^2 s}{dt^2} < 0 \quad\text{for both observers.}$$

In full general relativity, this agreement is the geodesic-deviation equation. The separation $\xi$ between nearby objects changes by the grid's curvature $R^\mu{}_{\nu\rho\sigma}$, the same for every observer:

$$\frac{D^2\xi^\mu}{d\tau^2} = -R^\mu{}_{\nu\rho\sigma}\,u^\nu \xi^\rho u^\sigma .$$

**So:** "push" versus "pull" is perspective, but "getting closer" is physics. This part of the theory is Einstein's covariance, the rule that physics doesn't depend on which way you face.

### Shape and spin set the direction (Established)

A lopsided body's pull isn't aimed at its center. For a body of radius $R_b$:

$$\Phi(r,\theta) = -\frac{GM}{r}\Big[1 - \sum_{n\ge 2} J_n \Big(\frac{R_b}{r}\Big)^n P_n(\cos\theta)\Big],$$

where the $J_n$ measure the lopsidedness (Earth's $J_2 = 1.08\times10^{-3}$).

A spinning mass with angular momentum $\vec J$ drags the grid around with it (frame dragging):

$$\vec\Omega_{\rm LT} = \frac{G}{c^2 r^3}\Big[3(\vec J\cdot\hat r)\hat r - \vec J\Big].$$

Gravity Probe B measured this around Earth.

---

## 3. The photograph and the negative: black holes and white holes

### The mirror already exists in Einstein's math (Established math)

The complete black-hole solution, in Kruskal coordinates $(T, X)$, is

$$\Big(\frac{r}{r_s} - 1\Big)e^{r/r_s} = X^2 - T^2, \qquad r_s = \frac{2GM}{c^2}.$$

It has four regions:
- I: our universe.
- II: the black hole ($T > |X|$): everything falls in.
- III: a second universe.
- IV: the white hole ($T < -|X|$): everything is thrown out.

The **negative-photograph operation** is time reversal:

$$\mathcal{N}:\ (T, X) \mapsto (-T, X),$$

which turns region II into region IV. **In this exact sense, a white hole is the negative of a black hole.** This is where the theory's core image is strongest.

**Caveat (Established):** white holes are unstable. Anything falling toward one makes it collapse (Eardley 1974), and no white hole has been observed.

### Two-sheet version: positive and negative matter (Proposal)

To let the negative act on what we see, give the universe two sheets: our photograph, with metric $g^+$ and matter $T^+$, and a negative, with $g^-$ and $T^-$. They are coupled so that like attracts like and opposites repel:

$$G_{\mu\nu}[g^+] = \kappa\big(T^+_{\mu\nu} - \tilde T^-_{\mu\nu}\big), \qquad G_{\mu\nu}[g^-] = \kappa\big(T^-_{\mu\nu} - \tilde T^+_{\mu\nu}\big),$$

where $\kappa = 8\pi G/c^4$ and the tilde means the other sheet's matter as seen from this one. This is a simplified form of bimetric "Janus" models, which are contested.

In everyday limits this gives:
- positive attracts positive;
- negative attracts negative;
- positive and negative repel.

These are the theory's "push and pull from the positive and negative photos."

### Equal and opposite, with negative mass (Established math)

Put a mass $+m$ next to $-m$ (Bondi 1957). The negative mass chases the positive one, and both speed up in the same direction with

$$a = \frac{G m}{d^2},$$

where $d$ is the distance between them. Momentum and energy are still conserved:

$$p = m v + (-m) v = 0, \qquad E_{\rm kin} = \tfrac12 m v^2 + \tfrac12(-m) v^2 = 0 .$$

Newton's third law survives, but in a strange form: the pair runs away together without any fuel. This is the cleanest "action and opposite reaction" in a negative-image universe.

### Dark energy: push in the photo, pull in the negative (Proposal, then a test against data)

The expansion of our sheet follows the Friedmann equations:

$$H^2 = \frac{8\pi G}{3}\rho - \frac{kc^2}{a^2} + \frac{\Lambda c^2}{3}, \qquad \frac{\ddot a}{a} = -\frac{4\pi G}{3}\Big(\rho + \frac{3p}{c^2}\Big) + \frac{\Lambda c^2}{3}.$$

Here $a$ is the scale of the universe and $\ddot a$ its acceleration. Suppose dark energy is really negative-sheet matter pushing on ours, so $\Lambda = 0$ and $\rho \to \rho^+ - \rho^-$. Then

$$\frac{\ddot a}{a} = -\frac{4\pi G}{3}(\rho^+ - \rho^-).$$

The universe speeds up when $\rho^- > \rho^+$. To match today's measured acceleration (deceleration parameter $q_0 = \Omega_m/2 - \Omega_\Lambda = -0.535$), we need

$$\Omega_{\rm eff} = \frac{\rho^+ - \rho^-}{\rho_{\rm crit}} = 2q_0 = -1.07 .$$

The first equation then forces the universe to be strongly curved:

$$\Omega_k = 1 - \Omega_{\rm eff} = 2.07 .$$

**Test result:** Planck and BAO measure the universe to be flat: $\Omega_k = 0.0007 \pm 0.0019$. **The simplest negative-photograph cosmology misses by a factor of about 1,000.**

To survive, the negative sector must behave like dark energy itself: pressure $p^- \approx -\rho^- c^2$, with density staying constant as space grows. That gives a definite prediction for how dark energy changes over time, $w(z)$, which DESI and Roman will measure. The dashboard's Echo map section shows DESI's sound-echo distances agreeing with standard cosmology to within 2%.

### The "filter" that shows the negative: lensing (Established tool; the test is the Proposal)

A mass bends light by the angle $\alpha = 4GM/(c^2 b)$, where $b$ is how closely the light passes. A negative mass bends it the other way:

$$\alpha_- = -\frac{4G|M|}{c^2 b}.$$

Light spreads out instead of focusing, so background stars **dim and then brighten** in a pattern with no positive-mass equivalent.

Lensing maps measure the convergence, the projected density in units of a critical density:

$$\kappa = \frac{\Sigma}{\Sigma_{\rm cr}}, \qquad \Sigma_{\rm cr} = \frac{c^2 D_S}{4\pi G D_L D_{LS}},$$

where the $D$ are the distances to the lens, to the source, and between them. Positive mass gives $\kappa > 0$. A negative-mass region would give $\kappa < 0$ beyond what ordinary cosmic voids produce. **That is the negative photograph, made measurable.**

Searches so far:
- 631 gamma-ray bursts from BATSE (Anchordoqui, Romero, Torres & Andruchow 1999).
- About 50,000 SDSS quasars (Takahashi & Asada 2013).

Both found nothing. Roman's lensing map of about a billion galaxies, starting in 2027, is the next test.

---

## 4. Echoes: the faded stamp of every event

### Established stamp: gravitational-wave memory

A burst of gravitational waves leaves space permanently shifted, a real faded stamp (Christodoulou 1991; Thorne 1992). Here $\vec N$ is the direction to us, $\vec n'$ the direction each part of the burst travels, and $r$ the distance:

$$\Delta h^{TT}_{jk} = \frac{4G}{c^4 r}\int \frac{dE}{d\Omega'}\,\Big[\frac{n'_j n'_k}{1 - \vec n'\cdot\vec N}\Big]^{TT} d\Omega' .$$

The energy that makes the stamp is the mass lost in the merger, $E = (m_1 + m_2 - m_f)c^2$. The dashboard's Collisions section lists this for every merger. Memory has been predicted but not yet measured directly. Stacking many LIGO events, or the next generation of detectors, should reach it.

### Proposed stamp: echoes from a bounce (Proposal, already tested)

If a black hole bounces back like a white hole, the ringdown $h_{\rm RD}$ after a merger repeats, fainter each time, with reflection strength $\gamma < 1$ and first-echo amplitude $A$:

$$h(t) = h_{\rm RD}(t) + A\sum_{n\ge1}(-\gamma)^{n-1}\,h_{\rm RD}(t - n\,\Delta t),$$

spaced by approximately

$$\Delta t \approx \frac{4GM}{c^3}\Big(1 + \frac{1}{\sqrt{1-a^2}}\Big)\ln\frac{M}{M_{\rm Planck}},$$

where $M$ is the final mass and $a$ its spin. This is the leading term of Abedi, Dykaar & Afshordi's exact integral (their Eq. 2). For GW150914 ($M = 67.8$ Suns, $a = 0.68$) it gives 0.289 s, about 2% below the paper's 0.296 s. The echo search allows 85–115% of the predicted spacing, so the difference doesn't matter there. For GW250114 the spacing is 0.294 s.

**Test result:** this project's echo search on seven of the loudest mergers found nothing. Every p-value was between 0.12 and 0.89, and combined they give 0.70. Fake echoes added at $A = 0.10$ were caught (p = 0.001), so **quick, strong echoes ($A \gtrsim 0.1$) are ruled out for these black holes.**

Still allowed:
- weaker echoes;
- echoes with a different spacing or shape;
- slow bounces. Haggard and Rovelli's black-to-white-hole transition takes a time $\tau \propto M^2$ in Planck units, which for stellar black holes is far longer than the age of the universe.

### Echoes we already use to map the universe (Established)

These cover radar, light echoes, black-hole echoes and the Big Bang's sound:

$$d = \frac{c\,t_{\rm round\ trip}}{2}, \qquad R_{\rm gas} = c\,\tau, \qquad M_{\rm BH} \approx f\,\frac{v^2 R_{\rm gas}}{G}, \qquad D_M = \frac{D_M}{r_d}\times r_d .$$

Here $\tau$ is the delay before the gas around a black hole lights up, $v$ its speed and $f$ a geometry factor. $D_M$ is a distance measured with the Big Bang's sound ripple, whose size is $r_d$. All four are on the dashboard's Echo map section.

---

## 5. Scorecard

| Idea | Math | Status |
|---|---|---|
| 4D grid carries gravity | Einstein's equations and geodesics | Established |
| Push or pull depends on perspective | $\vec a' = R\vec a$; separation agreed by all | Established (Einstein's covariance) |
| Shape and spin steer the pull | Multipoles $J_n$; frame dragging $\Omega_{\rm LT}$ | Established |
| White hole = negative of black hole | Time reversal $(T,X)\to(-T,X)$ in Kruskal coordinates | Established math; never observed, unstable |
| Positive and negative sheets push and pull | Two-sheet field equations | Proposal |
| Action and reaction with negative mass | Bondi runaway, momentum conserved | Established math; no negative mass found |
| Negative sheet causes dark energy | $\ddot a/a = -\tfrac{4\pi G}{3}(\rho^+ - \rho^-)$ | Simplest form **ruled out** (needs $\Omega_k \approx 2$; measured about 0) |
| Negative mass seen through lensing | $\alpha_- < 0$, $\kappa < 0$ | Test: searches so far found none; Roman next |
| Every event leaves a stamp | Gravitational-wave memory $\Delta h$ | Established prediction, not yet measured |
| Black holes echo | Echo train with spacing $\Delta t$ | Test: strong echoes ($A \gtrsim 0.1$) ruled out by this project |

## 6. What would make this a new theory

1. **Choose the negative sector's equation of state, $w^-$.** It has to keep the universe flat and still produce the measured acceleration. Then predict $w(z)$ and compare it with DESI.
2. **Predict a negative-lensing rate:** how many negative-$\kappa$ spots Roman should see per square degree.
3. **Predict an echo amplitude $A$ and a bounce time for a given mass.** Anything below 0.1, or slower than these searches cover, is still allowed.

Each of these gives a number the data can confirm or rule out, which is what turns an idea into a theory.

## References

Each reference was checked on 2026-12-10 against Crossref or arXiv (title, journal, volume and page). The specific numbers and formulas quoted from Planck, Abedi et al., Haggard & Rovelli, Takahashi & Asada, Anchordoqui et al. and the memory formula (as restated in Favata 2010, arXiv:1003.3486) were checked against the papers' text.


- Abedi, Dykaar & Afshordi 2017, Phys. Rev. D 96, 082004: echo delay.
- Bondi 1957, Rev. Mod. Phys. 29, 423: negative mass.
- Christodoulou 1991, Phys. Rev. Lett. 67, 1486; Thorne 1992, Phys. Rev. D 45, 520: gravitational-wave memory.
- DESI Collaboration 2025, arXiv:2503.14738: DR2 BAO.
- Eardley 1974, Phys. Rev. Lett. 33, 442: white-hole instability.
- Haggard & Rovelli 2015, Phys. Rev. D 92, 104020: black-to-white-hole transition.
- Petit & d'Agostini 2014, Astrophys. Space Sci. 354, 611: Janus bimetric model.
- Planck Collaboration 2020, A&A 641, A6: cosmological parameters.
- Takahashi & Asada 2013, ApJ 768, L16 (arXiv:1303.1301): no negative-mass or wormhole lensing among about 50,000 SDSS quasars.
- Anchordoqui, Romero, Torres & Andruchow 1999, "In search for natural wormholes", arXiv:astro-ph/9904399: 631 BATSE gamma-ray bursts.
