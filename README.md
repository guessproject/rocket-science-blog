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

| # | Topic | Level | Article | Companion notebook |
|---|---|---|---|---|
| 1 | Astrodynamics | 🟢 | Why doesn't a satellite fall? *(draft)* | Astrodynamics/01 Two-Body Problem |
| 2 | Astrodynamics | 🟢 | Kepler's laws and the six orbital elements | Astrodynamics/02 Orbital Elements |
| 3 | Astrodynamics | 🟡 | The rocket equation, Δv and the Hohmann transfer | Astrodynamics/05, 06 |
| 4 | Astrodynamics | 🟡 | Earth isn't a sphere: J2, perturbations and TLEs | Astrodynamics/03, 04 |
| 5 | Astrodynamics | 🟡 | Rendezvous and docking: the HCW equations | Astrodynamics/10 |
| 6 | Astrodynamics | 🔴 | Patched conics, Lambert and porkchop plots to Mars | Astrodynamics/07, 08 |
| 7 | Astrodynamics | 🔴 | Orbiting the Moon: lumpy gravity and frozen orbits | Astrodynamics/09 |
| 8 | Astrodynamics | 🔴 | Three-body problem, Lagrange points and the Jacobi constant | Astrodynamics/11 |
| 9 | Dynamical systems | 🟢 | What is a state? Linear and nonlinear systems | Dynamic_Systems/02 |
| 10 | Dynamical systems | 🟡 | How computers solve equations: Newton, Euler, Runge-Kutta | Dynamic_Systems/01 |
| 11 | Dynamical systems | 🟡 | Stability from eigenvalues | Dynamic_Systems/03 |
| 12 | Dynamical systems | 🔴 | The state transition matrix of an orbit | Dynamic_Systems/04 |
| 13 | Estimation | 🟢 | The estimation problem: forward, inverse, observability | Observation_and_Estimation/01 |
| 14 | Estimation | 🟢 | Mean, variance and the normal distribution | Observation_and_Estimation/02 |
| 15 | Estimation | 🟡 | Random walks and Gauss-Markov processes | Observation_and_Estimation/03 |
| 16 | Estimation | 🟡 | Least squares, from line fitting to sensor fusion | Observation_and_Estimation/04, 06 |
| 17 | Estimation | 🔴 | Least squares for nonlinear systems | Observation_and_Estimation/07 |
| 18 | Estimation | 🔴 | The Kalman filter, step by step | Observation_and_Estimation/08, 09 |
| 19 | Estimation | 🔴 | The extended Kalman filter: tracking a ship | Observation_and_Estimation/10 |
| 20 | Orbit determination | 🟡 | What is orbit determination? | Orbit_Determination/01 |
| 21 | Orbit determination | 🟡 | What we measure: range, Doppler, angles, GPS | Orbit_Determination/04, 06, 07 |
| 22 | Orbit determination | 🔴 | Forces that matter: geopotential, third bodies, SRP, drag | Orbit_Determination/03 |
| 23 | Orbit determination | 🔴 | Batch least squares for an orbit | Orbit_Determination/02 |
| 24 | Orbit determination | 🔴 | Process noise: modelling what we don't know | Orbit_Determination/05 |

Suggested publishing order alternates topics: 1, 9, 13, 2, 14, 3, …
