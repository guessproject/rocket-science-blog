// Learning paths: ordered reading lists across topics.
// Each step names an article slug (file name without extension) and a title.
// Steps whose article is not published yet are shown as "coming soon".
export const PATHS = [
  {
    id: 'first-steps',
    title: 'First steps in orbital mechanics',
    blurb: 'No prior knowledge needed. From "why doesn\'t it fall?" to your first orbit transfer.',
    steps: [
      { slug: 'why-satellites-dont-fall', title: 'Why doesn\'t a satellite fall?' },
      { slug: 'kepler-and-orbital-elements', title: 'Six numbers for an orbit: the orbital elements' },
      { slug: 'orbital-manoeuvres', title: 'Changing orbit: the rocket equation and where to burn' },
      { slug: 'vis-viva-and-hohmann-transfer', title: 'Vis-viva, Δv and the Hohmann transfer' },
    ],
  },
  {
    id: 'to-mars',
    title: 'From Earth orbit to Mars',
    blurb: 'From your first orbit transfer to a real launch window: Hohmann, patched conics, Lambert and porkchop plots.',
    steps: [
      { slug: 'vis-viva-and-hohmann-transfer', title: 'Vis-viva, Δv and the Hohmann transfer' },
      { slug: 'interplanetary-transfers', title: 'To Mars on half an ellipse: interplanetary transfers and patched conics' },
      { slug: 'lambert-and-porkchop-plots', title: 'Lambert\'s problem and porkchop plots: picking the day to leave for Mars' },
    ],
  },
  {
    id: 'kepler-to-kalman',
    title: 'From Kepler to the orbital Kalman filter',
    blurb: 'The full journey: dynamics, uncertainty and estimation, ending with real orbit determination.',
    steps: [
      { slug: 'why-satellites-dont-fall', title: 'Why doesn\'t a satellite fall?' },
      { slug: 'what-is-a-state-space', title: 'What is a state space? Linear systems, nonlinear systems and the state transition matrix' },
      { slug: 'normal-distribution', title: 'Mean, variance and the normal distribution: describing a measurement error' },
      { slug: 'least-squares', title: 'Least squares, from line fitting to sensor fusion' },
      { slug: 'kalman-filter-step-by-step', title: 'The Kalman filter, step by step' },
      { slug: 'extended-kalman-filter', title: 'The extended Kalman filter: tracking a ship by radar' },
      { slug: 'what-is-orbit-determination', title: 'What is orbit determination? From Piazzi\'s lost planet to the best estimate of an orbit' },
      { slug: 'batch-least-squares-od', title: 'Batch least squares for an orbit: residuals, the STM and the differential correction' },
      { slug: 'process-noise-and-stochastic-models', title: 'Process noise and stochastic models: modelling what we don\'t know' },
    ],
  },
  {
    id: 'taming-uncertainty',
    title: 'Taming uncertainty: from the bell curve to the Kalman filter',
    blurb: 'The estimation toolkit in order: describe errors, fit models by least squares, then estimate in real time with Kalman filters.',
    steps: [
      { slug: 'the-estimation-problem', title: 'The estimation problem: from noisy measurements back to what caused them' },
      { slug: 'normal-distribution', title: 'Mean, variance and the normal distribution: describing a measurement error' },
      { slug: 'random-processes', title: 'Random walks and Gauss–Markov processes: errors that change in time' },
      { slug: 'least-squares', title: 'Least squares, from line fitting to sensor fusion' },
      { slug: 'nonlinear-least-squares', title: 'Least squares for nonlinear systems: guess, linearise, correct, repeat' },
      { slug: 'kalman-filter-step-by-step', title: 'The Kalman filter, step by step' },
      { slug: 'extended-kalman-filter', title: 'The extended Kalman filter: tracking a ship by radar' },
    ],
  },
  {
    id: 'orbit-determination',
    title: 'Orbit determination, from measurements to orbit',
    blurb: 'The whole orbit determination chain: the problem, batch least squares, the forces, the measurements, process noise, and the sensors that collect the data.',
    steps: [
      { slug: 'what-is-orbit-determination', title: 'What is orbit determination? From Piazzi\'s lost planet to the best estimate of an orbit' },
      { slug: 'batch-least-squares-od', title: 'Batch least squares for an orbit: residuals, the STM and the differential correction' },
      { slug: 'forces-on-a-satellite', title: 'Forces that matter: geopotential, Sun and Moon, sunlight and drag' },
      { slug: 'measurement-model', title: 'What a sensor sees: the measurement model, information and observability' },
      { slug: 'process-noise-and-stochastic-models', title: 'Process noise and stochastic models: modelling what we don\'t know' },
      { slug: 'optical-and-radar-tracking', title: 'Telescopes and radars: angles, range, Doppler and the speed of light' },
      { slug: 'gps-orbit-determination', title: 'GPS in orbit: pseudoranges, dilution of precision and data for orbit determination' },
    ],
  },
];
