// @ts-check
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import sitemap from '@astrojs/sitemap';
import { CASE_STUDIES } from './src/data/home';

export default defineConfig({
  site: 'https://ahmadbayrakdar.github.io',
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'auto' },
  integrations: [
    react(),
    sitemap({
      filter: (page) => {
        if (page.includes('/admin/')) return false;
        const slug = page.match(/\/projects\/([^/]+)\/$/)?.[1];
        return !page.endsWith('/projects/') && (!slug || CASE_STUDIES.includes(slug));
      },
    }),
  ],
  devToolbar: { enabled: false },
});
