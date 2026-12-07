export interface CrateLink {
  name: string;
  version: string;
  cratesIoUrl: string;
}

export interface ProductItem {
  slug: string;
  name: string;
  cliCommand: string;
  subtitle: string;
  tagline: string;
  description: string;
  theme: 'vaeljs' | 'neotales';
  version: string;
  releaseDate: string;
  binarySummary: string;
  images: {
    primary: string;
    primaryWebp?: string;
    secondary?: string;
    secondaryWebp?: string;
    alt: string;
  };
  accentDark: string;
  accentLight: string;
  stack: string[];
  highlights: string[];
  hasProductSite: boolean;
  externalDocsUrl: string;
  externalDocsLabel: string;
  repoUrl: string;
  releaseUrl: string;
  crates?: CrateLink[];
}

const VAELJS_CRATE_NAMES = [
  'vaeljs',
  'vaeljs-builtins',
  'vaeljs-core',
  'vaeljs-dbapi',
  'vaeljs-dts',
  'vaeljs-lite',
  'vaeljs-lite-core',
  'vaeljs-lsp',
  'vaeljs-manifest',
  'vaeljs-messaging-core',
  'vaeljs-module-policy',
  'vaeljs-node-core',
  'vaeljs-npm',
  'vaeljs-remote',
  'vaeljs-std',
];

export const vaeljsProductCrates: CrateLink[] = VAELJS_CRATE_NAMES.map((name) => ({
  name,
  version: '0.0.0-alpha.7',
  cratesIoUrl: `https://crates.io/crates/${name}`,
}));

export const products: ProductItem[] = [
  {
    slug: 'vaeljs',
    name: 'VaelJS',
    cliCommand: 'vjs / vjs-lite',
    subtitle: 'V8 and QuickJS-NG JavaScript/TypeScript runtime',
    tagline: 'Dual-engine JavaScript and erasable TypeScript runtime with explicit capability boundaries.',
    description:
      'VaelJS ships vjs (V8 via deno_core with 80 built-in modules) alongside vjs-lite (QuickJS-NG with 62 default modules). Includes Go-style standard modules (vael:http, vael:db, vael:template, vael:ssh, vael:cron), opt-outable node:* compatibility, a zero-node_modules npm: content-addressed cache resolved from deterministic vael.lock manifests, built-in vjs lsp, and 15 embeddable Rust crates.',
    theme: 'vaeljs',
    version: 'v0.0.0-alpha.7',
    releaseDate: '2026-12-06',
    binarySummary: '24 prebuilt binary assets across Linux, macOS, and Windows (x86_64 and arm64)',
    images: {
      primary: '/brand/vaeljs-logo.png',
      primaryWebp: '/brand/vaeljs-logo.webp',
      secondary: '/brand/vaeljs-mascot.png',
      secondaryWebp: '/brand/vaeljs-mascot.webp',
      alt: 'VaelJS wordmark and mascot',
    },
    accentDark: '#4CC38A',
    accentLight: '#1C6B47',
    stack: [
      'Rust',
      'V8 (deno_core)',
      'QuickJS-NG',
      'Erasable TypeScript',
      'npm: CAS + vael.lock',
      'vjs lsp',
    ],
    highlights: [
      'Two engines from one toolchain: vjs (V8, 80 modules) for server workloads and vjs-lite (QuickJS-NG, 62 modules) for tight embedded footprints.',
      'Zero-node_modules npm: CAS cache resolved from deterministic vael.lock manifests.',
      'Built-in vael:http, vael:db, vael:template, vael:ssh, vael:cron, and opt-outable node:* compatibility.',
      'Ships an integrated language server (vjs lsp), 15 crates on crates.io, and a live Wasm playground at vaeljs.com.',
    ],
    hasProductSite: true,
    externalDocsUrl: 'https://vaeljs.com',
    externalDocsLabel: 'vaeljs.com (Product Site & Docs)',
    repoUrl: 'https://github.com/neotales/vaeljs',
    releaseUrl: 'https://github.com/neotales/vaeljs/releases/tag/v0.0.0-alpha.7',
    crates: vaeljsProductCrates,
  },
  {
    slug: 'neo-keepass',
    name: 'neo-keepass',
    cliCommand: 'nkp',
    subtitle: 'KeePass KDBX CLI and terminal UI',
    tagline: 'Single-binary KeePass KDBX command-line tool and interactive TUI.',
    description:
      'nkp reads, edits, and injects secrets from KeePass KDBX archives without leaking plaintext to terminal scrollback. Supports vault aliases (nkp use), redacted listing (nkp ls), entry lookup (nkp get), child-process secret injection (nkp x), template rendering (nkp inject), TOTP codes, age field encryption, and shell completions. Built directly on neotales-keepass and neotales-age.',
    theme: 'neotales',
    version: 'v0.0.0-alpha.2',
    releaseDate: '2026-11-26',
    binarySummary: '23 prebuilt binary assets across Linux, macOS, and Windows',
    images: {
      primary: '/brand/neotales-mark-original-transparent.png',
      alt: 'Neotales shield emblem for neo-keepass',
    },
    accentDark: '#B89BF5',
    accentLight: '#5B38A8',
    stack: [
      'Rust',
      'KDBX 3.1 / 4.0 / 4.1',
      'TOTP',
      'neotales-keepass',
      'neotales-age',
      'Shell Completions',
    ],
    highlights: [
      'Vault alias switching (nkp use) and redacted entry listing (nkp ls) keep secrets off terminal scrollback by default.',
      'Injects secrets directly into child processes (nkp x) or renders configuration templates (nkp inject).',
      'Computes live TOTP codes and supports age-encrypted fields backed by neotales-age.',
      'Built directly on published neotales-keepass and neotales-age crates.',
    ],
    hasProductSite: false,
    externalDocsUrl: '/products/neo-keepass',
    externalDocsLabel: 'Read nkp Docs',
    repoUrl: 'https://github.com/neotales/neo-keepass',
    releaseUrl: 'https://github.com/neotales/neo-keepass/releases/tag/v0.0.0-alpha.2',
  },
];
