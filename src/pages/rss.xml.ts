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
  const updates = await getCollection('updates');
  const overviewDocs = await getCollection('docs', (d) => d.data.docKind === 'overview');

  const items = [
    ...updates.map((u) => ({
      title: `[${u.data.category}] ${u.data.title}`,
      pubDate: u.data.pubDate,
      description: `${u.data.description} (${u.data.changeUrl})`,
      link: `/updates/${u.slug}`,
      categories: [u.data.category, u.data.target, ...u.data.tags],
      customData: `<source url="${escapeXml(u.data.changeUrl)}">${escapeXml(u.data.commitOrTag ?? u.data.target)}</source>`,
    })),
    ...overviewDocs.map((d) => ({
      title:
        d.data.entityKind === 'product'
          ? `[Product Docs: ${d.data.library}] ${d.data.title}`
          : `[Library Docs: ${d.data.library}] ${d.data.title}`,
      pubDate: d.data.updatedDate ?? d.data.pubDate,
      description: d.data.description,
      link: `${d.data.routeBase}/${d.slug}`,
      categories: [
        d.data.entityKind === 'product' ? 'Product Docs' : 'Library Docs',
        d.data.language,
        ...d.data.tags,
      ],
    })),
  ].sort((a, b) => b.pubDate.valueOf() - a.pubDate.valueOf());

  return rss({
    title: 'Neotales | Shipped Releases & Library Docs',
    description:
      'Official RSS feed for shipped Neotales products (VaelJS, neo-keepass) and published libraries across crates.io, JSR, and npm.',
    site: context.site ?? 'https://neotales.dev',
    items,
    customData: '<language>en-us</language>',
  });
};
