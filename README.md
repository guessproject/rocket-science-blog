# Rocket Science Fundamentals (blog)

A blog about astrodynamics, dynamical systems, estimation and orbit determination, for space enthusiasts and students. Built with [Astro](https://astro.build) and published on GitHub Pages.

## Writing an article

1. Add a file in `src/content/articles/`, e.g. `least-squares.mdx`. The file name becomes the URL: `/articles/least-squares/`.
2. Fill in the front matter:

   ```yaml
   ---
   title: "Least squares, from line fitting to weighted least squares"
   description: "One-sentence summary used in cards and search results."
   pubDate: 2027-01-10
   topic: estimation        # astrodynamics | dynamical-systems | estimation | orbit-determination
   level: intermediate      # basic | intermediate | advanced
   inShort: "Plain-language summary shown at the top for readers who skip the maths."
   notebook: Observation_and_Estimation/04-Regression_Lines_and_Least_Squares.ipynb  # optional companion notebook
   tags: [statistics]
   draft: true              # drafts show in `npm run dev` but are not published
   ---
   ```

3. Write in Markdown. Maths uses LaTeX: `$v = \sqrt{\mu/r}$` inline, `$$ ... $$` for display equations.
   Do not mention the companion notebook in the text (no "the notebook uses…"): the article stands on its own, and the `notebook` field already adds the link at the bottom of the page.
4. Set `draft: false` and push to `main`. The site rebuilds and publishes automatically.

Glossary entries live in `src/data/glossary.ts`, learning paths in `src/data/paths.ts`, topics in `src/data/topics.ts`.

## Running locally

```sh
npm install
npm run dev      # http://localhost:4321
npm run build    # production build in dist/
```

## Editorial plan

Each article is the accessible, intuition-first companion of a notebook in
[Rocket Science Fundamentals](https://github.com/guessproject/Rocket-Science-Fundamentals), which holds the full derivations and code.

| # | Topic | Level | Article | Companion notebook | Status |
|---|---|---|---|---|---|
| 1 | Astrodynamics | 🟢 | [Why doesn't a satellite fall?](https://guessproject.github.io/rocket-science-blog/articles/why-satellites-dont-fall/) | Astrodynamics/01 Two-Body Problem | published |
| 2 | Astrodynamics | 🟡 | [Six numbers for an orbit: the orbital elements](https://guessproject.github.io/rocket-science-blog/articles/kepler-and-orbital-elements/) | Astrodynamics/02 Orbital Elements | published |
| 3 | Astrodynamics | 🟡 | [The Earth is not a sphere: J2 and the orbits it makes possible](https://guessproject.github.io/rocket-science-blog/articles/earth-is-not-a-sphere-j2/) | Astrodynamics/03, 04 | published |
| 4 | Astrodynamics | 🟡 | [Changing orbit: the rocket equation and where to burn](https://guessproject.github.io/rocket-science-blog/articles/orbital-manoeuvres/) | Astrodynamics/05 Orbital Maneuvers | published |
| 5 | Astrodynamics | 🟡 | [Vis-viva, Δv and the Hohmann transfer](https://guessproject.github.io/rocket-science-blog/articles/vis-viva-and-hohmann-transfer/) | Astrodynamics/06 Transfer Orbits | published |
| 6 | Astrodynamics | 🟡 | [To Mars on half an ellipse: interplanetary transfers and patched conics](https://guessproject.github.io/rocket-science-blog/articles/interplanetary-transfers/) | Astrodynamics/07 Interplanetary Transfers | published |
| 7 | Astrodynamics | 🔴 | [Lambert's problem and porkchop plots: picking the day to leave for Mars](https://guessproject.github.io/rocket-science-blog/articles/lambert-and-porkchop-plots/) | Astrodynamics/08 Interplanetary Mission Design | published |
| 8 | Astrodynamics | 🟡 | [Orbiting the Moon: lumpy gravity and frozen orbits](https://guessproject.github.io/rocket-science-blog/articles/lunar-orbits/) | Astrodynamics/09 Lunar Orbits | published |
| 9 | Astrodynamics | 🟡 | [Rendezvous and docking: the Clohessy–Wiltshire equations](https://guessproject.github.io/rocket-science-blog/articles/rendezvous-hcw-equations/) | Astrodynamics/10 Proximity Operations | published |
| 10 | Astrodynamics | 🔴 | [Three bodies: Lagrange points, the Jacobi constant and where a spacecraft can go](https://guessproject.github.io/rocket-science-blog/articles/three-body-problem/) | Astrodynamics/11 Three-Body Problem | published |
| 11 | History | 🟢 | [From Ptolemy to Newton: how we learned how the sky moves](https://guessproject.github.io/rocket-science-blog/articles/from-ptolemy-to-newton/) | none | published |
| 12 | Dynamical systems | 🟡 | [What is a state space? Linear systems, nonlinear systems and the state transition matrix](https://guessproject.github.io/rocket-science-blog/articles/what-is-a-state-space/) | Dynamic_Systems/02 | published |
| 13 | Dynamical systems | 🟡 | [How computers solve equations: Newton, Euler and Runge–Kutta](https://guessproject.github.io/rocket-science-blog/articles/numerical-methods/) | Dynamic_Systems/01 | published |
| 14 | Dynamical systems | 🟡 | [Stability from eigenvalues](https://guessproject.github.io/rocket-science-blog/articles/stability-from-eigenvalues/) | Dynamic_Systems/03 | published |
| 15 | Dynamical systems | 🔴 | [The state transition matrix of an orbit](https://guessproject.github.io/rocket-science-blog/articles/orbit-state-transition-matrix/) | Dynamic_Systems/04 | published |
| 16 | Estimation | 🟢 | [The estimation problem: from noisy measurements back to what caused them](https://guessproject.github.io/rocket-science-blog/articles/the-estimation-problem/) | Observation_and_Estimation/01 | published |
| 17 | Estimation | 🟢 | [Mean, variance and the normal distribution: describing a measurement error](https://guessproject.github.io/rocket-science-blog/articles/normal-distribution/) | Observation_and_Estimation/02 | published |
| 18 | Estimation | 🟡 | [Random walks and Gauss–Markov processes: errors that change in time](https://guessproject.github.io/rocket-science-blog/articles/random-processes/) | Observation_and_Estimation/03 | published |
| 19 | Estimation | 🟡 | [Least squares, from line fitting to sensor fusion](https://guessproject.github.io/rocket-science-blog/articles/least-squares/) | Observation_and_Estimation/04, 06 | published |
| 20 | Estimation | 🔴 | [Least squares for nonlinear systems: guess, linearise, correct, repeat](https://guessproject.github.io/rocket-science-blog/articles/nonlinear-least-squares/) | Observation_and_Estimation/07 | published |
| 21 | Estimation | 🔴 | [The Kalman filter, step by step](https://guessproject.github.io/rocket-science-blog/articles/kalman-filter-step-by-step/) | Observation_and_Estimation/08, 09 | published |
| 22 | Estimation | 🔴 | [The extended Kalman filter: tracking a ship by radar](https://guessproject.github.io/rocket-science-blog/articles/extended-kalman-filter/) | Observation_and_Estimation/10 | published |
| 23 | Orbit determination | 🟡 | [What is orbit determination? From Piazzi's lost planet to the best estimate of an orbit](https://guessproject.github.io/rocket-science-blog/articles/what-is-orbit-determination/) | Orbit_Determination/01 | published |
| 24 | Orbit determination | 🔴 | [Batch least squares for an orbit: residuals, the STM and the differential correction](https://guessproject.github.io/rocket-science-blog/articles/batch-least-squares-od/) | Orbit_Determination/02 | published |
| 25 | Orbit determination | 🟡 | [Forces that matter: geopotential, Sun and Moon, sunlight and drag](https://guessproject.github.io/rocket-science-blog/articles/forces-on-a-satellite/) | Orbit_Determination/03 | published |
| 26 | Orbit determination | 🟡 | [What a sensor sees: the measurement model, information and observability](https://guessproject.github.io/rocket-science-blog/articles/measurement-model/) | Orbit_Determination/04 | published |
| 27 | Orbit determination | 🔴 | [Process noise and stochastic models: modelling what we don't know](https://guessproject.github.io/rocket-science-blog/articles/process-noise-and-stochastic-models/) | Orbit_Determination/05 | published |
| 28 | Orbit determination | 🟡 | [Telescopes and radars: angles, range, Doppler and the speed of light](https://guessproject.github.io/rocket-science-blog/articles/optical-and-radar-tracking/) | Orbit_Determination/06 | published |
| 29 | Orbit determination | 🟡 | [GPS in orbit: pseudoranges, dilution of precision and data for orbit determination](https://guessproject.github.io/rocket-science-blog/articles/gps-orbit-determination/) | Orbit_Determination/07 | published |

Figures for the orbit determination articles: `python3 scripts/od-illustrations.py src/assets/od` (add `--numbers` to print the values quoted in the text).
