import rss from '@astrojs/rss';
import { SITE_TITLE, SITE_DESCRIPTION } from '../data/site';
import { publishedArticles } from '../data/articles';

export async function GET(context) {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  const items = (await publishedArticles()).map((e) => ({
    title: e.data.title,
    description: e.data.description,
    pubDate: e.data.pubDate,
    link: `${base}/articles/${e.id}/`,
  }));
  return rss({ title: SITE_TITLE, description: SITE_DESCRIPTION, site: context.site, items });
}
