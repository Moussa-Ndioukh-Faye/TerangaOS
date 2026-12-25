// @ts-check
import { defineConfig } from "astro/config";

// Adresse publique du site (sitemap, URL canoniques, Open Graph)
const SITE_URL = process.env.SITE_URL || "https://terangaos.vercel.app";

export default defineConfig({
  site: SITE_URL,
  trailingSlash: "ignore",
  compressHTML: true,
  build: {
    format: "directory",
    // Feuilles de style en fichiers séparés : permet une CSP stricte (style-src 'self')
    inlineStylesheets: "never",
  },
  devToolbar: { enabled: false },
});
