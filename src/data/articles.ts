import { getCollection } from 'astro:content';

const ORDER = { basic: 0, intermediate: 1, advanced: 2 } as const;

export async function publishedArticles() {
  const all = await getCollection('articles', ({ data }) => import.meta.env.DEV || !data.draft);
  return all.sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf());
}

export function byLevel<T extends { data: { level: keyof typeof ORDER; pubDate: Date } }>(list: T[]) {
  return [...list].sort((a, b) => ORDER[a.data.level] - ORDER[b.data.level] || a.data.pubDate.valueOf() - b.data.pubDate.valueOf());
}

/** Number of the companion notebook ("Astrodynamics/04-..." -> 4); articles without one come first. */
export function notebookNumber(notebook?: string) {
  const m = notebook?.match(/\/(\d+)-/);
  return m ? Number(m[1]) : 0;
}

/** Reading order inside a topic: follow the notebooks, then publication date. */
export function byReadingOrder<T extends { data: { notebook?: string; pubDate: Date } }>(list: T[]) {
  return [...list].sort((a, b) => notebookNumber(a.data.notebook) - notebookNumber(b.data.notebook) || a.data.pubDate.valueOf() - b.data.pubDate.valueOf());
}
