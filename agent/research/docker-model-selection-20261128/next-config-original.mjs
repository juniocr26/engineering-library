// Public historical projection: private legacy redirect entries omitted; original retained locally.
import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(import.meta.url);

const config = {
  // Container dependencies live one directory above the mounted frontend.
  outputFileTracingRoot: path.resolve(import.meta.dirname, '..'),
  async redirects() {
    const migratedImages = {
    "/icon.png": "/assets/icon-512.webp",
    "/assets/image-missing.svg": "/assets/image-missing.webp",
    "/assets/project-fallback.svg": "/assets/project-fallback.webp",
    "/assets/writer-library.jpg": "/assets/writer-library.webp",
    "/assets/icon-512.png": "/assets/icon-512.webp",
    "/assets/manuscript/ink/absorbed-splatter.svg": "/assets/manuscript/ink/absorbed-splatter.webp",
    "/assets/manuscript/wax/amber-candle-ring.svg": "/assets/manuscript/wax/amber-candle-ring.webp",
    "/assets/manuscript/erasures/faded-corrections.svg": "/assets/manuscript/erasures/faded-corrections.webp",
    "/assets/manuscript/parchment/aged-fibers-master.svg": "/assets/manuscript/parchment/aged-fibers-master.webp",
    "/assets/manuscript/burns/scorched-frame.svg": "/assets/manuscript/burns/scorched-frame.webp",
    "/assets/manuscript/ornaments/writing-quill.svg": "/assets/manuscript/ornaments/writing-quill.webp",
    "/assets/notes/persistence.svg": "/assets/notes/persistence.webp",
    "/api/shared-assets/go-image-optimizer/img/icon.svg": "/api/shared-assets/go-image-optimizer/img/icon.webp",
    "/api/document-assets/go-image-optimizer/img/icon.svg": "/api/document-assets/go-image-optimizer/img/icon.webp",
    "/api/shared-assets/payment-reconciliation-lab/img/icon.svg": "/api/shared-assets/payment-reconciliation-lab/img/icon.webp",
    "/api/document-assets/payment-reconciliation-lab/img/icon.svg": "/api/document-assets/payment-reconciliation-lab/img/icon.webp",
    "/api/shared-assets/rust-event-relay/img/icon.svg": "/api/shared-assets/rust-event-relay/img/icon.webp",
    "/api/document-assets/rust-event-relay/img/icon.svg": "/api/document-assets/rust-event-relay/img/icon.webp",
    "/api/shared-assets/url-shortener/img/icon.svg": "/api/shared-assets/url-shortener/img/icon.webp",
    "/api/document-assets/url-shortener/img/icon.svg": "/api/document-assets/url-shortener/img/icon.webp",
    "/api/shared-assets/engineering-library/img/icon.svg": "/api/shared-assets/engineering-library/img/icon.webp",
    "/api/document-assets/engineering-library/img/icon.svg": "/api/document-assets/engineering-library/img/icon.webp",
    "/api/shared-assets/engineering-library/img/diagrams/reader-storage.svg": "/api/shared-assets/engineering-library/img/diagrams/reader-storage.webp",
    "/api/document-assets/engineering-library/img/diagrams/reader-storage.svg": "/api/document-assets/engineering-library/img/diagrams/reader-storage.webp",
};
    return Object.entries(migratedImages).map(([source, destination]) => ({ source, destination, permanent: true }));
  },
  webpack(config) {
    // Markdown's browser entity decoder requires document. Use its equivalent
    // DOM-free implementation so the same parser can run in a Web Worker.
    config.resolve.alias['decode-named-character-reference'] = require.resolve('decode-named-character-reference');
    return config;
  },
};

export default config;
