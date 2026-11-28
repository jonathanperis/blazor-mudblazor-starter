import { defineConfig } from 'astro/config';
import { satteri } from '@astrojs/markdown-satteri';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  integrations: [sitemap()],
  markdown: {
    processor: satteri(),
    // Token colors only; backgrounds come from the site palette. defaultColor: false emits --shiki-light/--shiki-dark.
    shikiConfig: { themes: { light: 'github-light-high-contrast', dark: 'vitesse-dark' }, defaultColor: false },
  },
  output: 'static',
  outDir: 'out',
  // GitHub Pages serves this project under the user site's custom domain at
  // its repository path, so every route and asset lives below the base.
  site: 'https://jonathanperis.dev',
  base: '/blazor-mudblazor-starter',
});
