import { defineCollection, z } from 'astro:content';

const docs = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    library: z.string(),              // e.g. 'rs-db', 'js-lib', 'neo-keepass'
    librarySlug: z.string(),          // e.g. 'rs-db', 'js-lib', 'neo-keepass'
    entityKind: z.enum(['library', 'product']).default('library'),
    routeBase: z.enum(['/libraries', '/products']).default('/libraries'),
    docKind: z.enum(['overview', 'guide', 'package']).default('overview'),
    sectionLabel: z.string().optional(), // e.g. 'Overview', 'Guides', 'Crates', 'Packages'
    sourcePath: z.string(),           // e.g. 'README.md', 'docs/query-builder.md', 'exec/README.md'
    sourceUrl: z.string(),            // e.g. 'https://github.com/neotales/rs-db/blob/dev/README.md'
    language: z.enum(['Rust', 'TypeScript / JS']),
    version: z.string(),
    order: z.number().default(10),    // library order 1..14
    pageOrder: z.number().default(0), // 0 for overview, 10+ for guides, 100+ for crate/package READMEs
    pubDate: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    repoUrl: z.string().optional(),
    packageRegistry: z.string().optional(),
    packageName: z.string().optional(),
    tags: z.array(z.string()).default([]),
  }),
});

const updates = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    pubDate: z.coerce.date(),
    category: z.enum(['Product Ship', 'Library Release', 'Runtime & CLI']),
    target: z.string(),
    version: z.string().optional(),
    commitOrTag: z.string().optional(),
    changeUrl: z.string(),
    docsUrl: z.string().optional(),
    theme: z.enum(['neotales', 'vaeljs', 'library']).default('neotales'),
    highlights: z.array(z.string()).default([]),
    tags: z.array(z.string()).default([]),
  }),
});

export const collections = {
  docs,
  updates,
};
