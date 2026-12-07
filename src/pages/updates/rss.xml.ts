import rss from '@astrojs/rss';
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

function escapeXml(value: string): string {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&apos;');
}

export const GET: APIRoute = async (context) => {
  const updates = (await getCollection('updates')).sort(
    (a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf()
  );

  return rss({
    title: 'Neotales | Shipped Updates',
    description:
      'Release feed for shipped Neotales products and published Rust and TypeScript/JS libraries.',
    site: context.site ?? 'https://neotales.dev',
    items: updates.map((u) => ({
      title: `${u.data.title} (${u.data.version ?? u.data.commitOrTag ?? u.data.target})`,
      pubDate: u.data.pubDate,
      description: `${u.data.description} (${u.data.changeUrl})`,
      link: `/updates/${u.slug}`,
      categories: [u.data.category, u.data.target, ...u.data.tags],
      customData: `<source url="${escapeXml(u.data.changeUrl)}">${escapeXml(u.data.commitOrTag ?? u.data.target)}</source>`,
    })),
    customData: '<language>en-us</language>',
  });
};
