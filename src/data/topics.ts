export type TopicId = 'astrodynamics' | 'dynamical-systems' | 'estimation' | 'orbit-determination';

export const TOPICS: { id: TopicId; title: string; blurb: string }[] = [
  {
    id: 'astrodynamics',
    title: 'Astrodynamics',
    blurb: 'How spacecraft move: Kepler, orbital elements, manoeuvres, perturbations, cislunar and interplanetary trajectories.',
  },
  {
    id: 'dynamical-systems',
    title: 'Dynamical Systems',
    blurb: 'State space, linear and nonlinear systems, stability, equilibria and chaos, with orbital examples.',
  },
  {
    id: 'estimation',
    title: 'Estimation & Observation',
    blurb: 'Uncertainty and how to tame it: the normal distribution, least squares, covariance and Kalman filters.',
  },
  {
    id: 'orbit-determination',
    title: 'Orbit Determination',
    blurb: 'Where everything meets: turning noisy measurements into the best estimate of an orbit.',
  },
];

export const LEVELS = {
  basic: { label: 'Basic', dot: '🟢' },
  intermediate: { label: 'Intermediate', dot: '🟡' },
  advanced: { label: 'Advanced', dot: '🔴' },
} as const;
