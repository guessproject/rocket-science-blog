# Orbits & Estimates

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

| # | Topic | Level | Article |
|---|---|---|---|
| 1 | Astrodynamics | 🟢 | Why doesn't a satellite fall? *(draft)* |
| 2 | Astrodynamics | 🟢 | Kepler's laws and the six orbital elements |
| 3 | Astrodynamics | 🟡 | Vis-viva, Δv and the Hohmann transfer |
| 4 | Astrodynamics | 🟡 | Perturbations: J2, drag, Sun-synchronous orbits |
| 5 | Astrodynamics | 🔴 | Restricted three-body problem, Lagrange points, halo and NRHO orbits |
| 6 | Astrodynamics | 🔴 | Patched conics, porkchop plots and gravity assists |
| 7 | Dynamical systems | 🟢 | What is a state space? |
| 8 | Dynamical systems | 🟡 | Linear systems: eigenvalues, stability, the state transition matrix |
| 9 | Dynamical systems | 🟡 | Linearising a nonlinear system (and when it is not enough) |
| 10 | Dynamical systems | 🔴 | Equilibria, stable/unstable manifolds and chaos, with orbital examples |
| 11 | Estimation | 🟢 | The uncertainty of a measurement: the normal distribution |
| 12 | Estimation | 🟡 | Least squares, from line fitting to weighted least squares |
| 13 | Estimation | 🟡 | Covariance and error ellipses |
| 14 | Estimation | 🔴 | The Kalman filter, step by step |
| 15 | Estimation | 🔴 | EKF and UKF: estimating nonlinear systems |
| 16 | Orbit determination | 🟡 | What we measure: range, range-rate, angles, GNSS |
| 17 | Orbit determination | 🟡 | Initial orbit determination: Gauss and Gibbs methods |
| 18 | Orbit determination | 🔴 | Batch least squares for an orbit |
| 19 | Orbit determination | 🔴 | Sequential orbit determination with the EKF |
| 20 | Orbit determination | 🔴 | Case study: navigating a cislunar or interplanetary mission |

Suggested publishing order alternates topics: 1, 7, 11, 2, 8, 12, …
