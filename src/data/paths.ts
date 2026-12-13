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
      { slug: 'vis-viva-delta-v-hohmann', title: 'Vis-viva, Δv and the Hohmann transfer' },
    ],
  },
  {
    id: 'kepler-to-kalman',
    title: 'From Kepler to the orbital Kalman filter',
    blurb: 'The full journey: dynamics, uncertainty and estimation, ending with real orbit determination.',
    steps: [
      { slug: 'why-satellites-dont-fall', title: 'Why doesn\'t a satellite fall?' },
      { slug: 'what-is-a-state-space', title: 'What is a state space?' },
      { slug: 'normal-distribution', title: 'The uncertainty of a measurement: the normal distribution' },
      { slug: 'least-squares', title: 'Least squares, from line fitting to weighted least squares' },
      { slug: 'kalman-filter-step-by-step', title: 'The Kalman filter, step by step' },
      { slug: 'batch-least-squares-od', title: 'Batch least squares for an orbit' },
      { slug: 'sequential-od-ekf', title: 'Sequential orbit determination with the EKF' },
    ],
  },
];
