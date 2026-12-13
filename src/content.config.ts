import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const articles = defineCollection({
  loader: glob({ base: './src/content/articles', pattern: '**/*.{md,mdx}' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    topic: z.enum(['astrodynamics', 'dynamical-systems', 'estimation', 'orbit-determination']),
    level: z.enum(['basic', 'intermediate', 'advanced']),
    // "In short": a plain-language summary shown at the top, for readers who skip the maths.
    inShort: z.string(),
    // Path of the companion notebook in the Rocket-Science-Fundamentals repository, e.g. "Astrodynamics/01-Two-Body_Problem.ipynb".
    notebook: z.string().optional(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { articles };
