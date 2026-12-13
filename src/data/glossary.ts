// Shared notation and terms. Keep entries short; link to articles for depth.
export const GLOSSARY: { term: string; symbol?: string; definition: string }[] = [
  { term: 'Gravitational parameter', symbol: '\\mu = GM', definition: 'Product of the gravitational constant and the mass of the central body. For Earth, about 398 600 km³/s².' },
  { term: 'Semi-major axis', symbol: 'a', definition: 'Half of the longest diameter of an elliptical orbit. It alone sets the orbital period and energy.' },
  { term: 'Eccentricity', symbol: 'e', definition: 'How stretched an orbit is: 0 for a circle, between 0 and 1 for an ellipse, 1 for a parabola, above 1 for a hyperbola.' },
  { term: 'Delta-v', symbol: '\\Delta v', definition: 'Change in velocity a manoeuvre requires. The basic "currency" of mission design.' },
  { term: 'State vector', symbol: '\\mathbf{x}', definition: 'The set of numbers that fully describes a system at one instant, e.g. position and velocity of a spacecraft.' },
  { term: 'State transition matrix', symbol: '\\Phi(t, t_0)', definition: 'Maps a small change in the state at time t₀ to the resulting change at time t, for a linear or linearised system.' },
  { term: 'Covariance matrix', symbol: 'P', definition: 'Describes the uncertainty of an estimate: variances on the diagonal, correlations off the diagonal.' },
  { term: 'Kalman gain', symbol: 'K', definition: 'Weight that decides how much a new measurement corrects the current estimate.' },
  { term: 'Residual', symbol: '\\mathbf{y} - h(\\mathbf{x})', definition: 'Difference between what was measured and what the current estimate predicts.' },
];
