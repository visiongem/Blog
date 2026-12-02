import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const posts = defineCollection({
  loader: glob({
    pattern: '**/*.md',
    base: './content/posts',
    generateId: ({ entry }) => entry.replace(/\.md$/i, '').toLowerCase(),
  }),
  schema: z.object({
    title: z.string().optional(),
    date: z.coerce.date().optional(),
    lastmod: z.coerce.date().optional(),
    draft: z.boolean().optional().default(false),
    description: z.string().optional(),
    summary: z.string().optional(),
    categories: z.array(z.string()).optional().default([]),
    tags: z.array(z.string()).optional().default([]),
    series: z.string().optional(),
    series_order: z.coerce.number().optional(),
    aliases: z.array(z.string()).optional().default([]),
    isCJKLanguage: z.boolean().optional(),
    cover: z
      .object({
        image: z.string().optional(),
        alt: z.string().optional(),
        caption: z.string().optional(),
        relative: z.boolean().optional(),
        hiddenInSingle: z.boolean().optional(),
      })
      .optional(),
  }),
});

export const collections = { posts };
