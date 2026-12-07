export interface ColorToken {
  name: string;
  role: string;
  hex: string;
  mode:
    | 'Dark (Amethyst Clean)'
    | 'Light (Amethyst Light)'
    | 'Dark (Forest Dark)'
    | 'Light (Forest Light)'
    | 'VaelJS Product'
    | 'Shared Accent';
  cssVar: string;
}

export interface BrandAssetItem {
  name: string;
  path: string;
  webpPath?: string;
  dimensions: string;
  format: string;
  origin:
    | 'neotales/brand (canonical)'
    | 'Derived forest green'
    | 'Derived ember copper'
    | 'Derived royal cobalt'
    | 'Derived alpha cutout'
    | 'VaelJS artwork'
    | 'Geometric SVG';
  usage: string;
  darkBgPreview?: boolean;
}

export const colorTokens: ColorToken[] = [
  {
    name: 'Amethyst Clean Canvas',
    role: 'Amethyst dark-mode page background',
    hex: '#100E14',
    mode: 'Dark (Amethyst Clean)',
    cssVar: '--background (purple-clean)',
  },
  {
    name: 'Amethyst Primary',
    role: 'Amethyst dark primary button fill paired with #F7F5FC (6.14:1)',
    hex: '#6D44B8',
    mode: 'Dark (Amethyst Clean)',
    cssVar: '--primary (purple-clean)',
  },
  {
    name: 'Amethyst Link',
    role: 'High-contrast link accent on dark amethyst surfaces (7.8:1)',
    hex: '#B89BF5',
    mode: 'Dark (Amethyst Clean)',
    cssVar: '--link-ink (purple-clean)',
  },
  {
    name: 'Amethyst Light Canvas',
    role: 'Warm alabaster light-mode canvas',
    hex: '#F6F4FA',
    mode: 'Light (Amethyst Light)',
    cssVar: '--background (purple-light)',
  },
  {
    name: 'Amethyst Light Primary',
    role: 'Light-mode primary button fill paired with #FAF8FF (7.74:1)',
    hex: '#5B38A8',
    mode: 'Light (Amethyst Light)',
    cssVar: '--primary (purple-light)',
  },
  {
    name: 'Amethyst Light Link',
    role: 'Crisp light-mode link ink (9.12:1 on #FDFCFE)',
    hex: '#512F9E',
    mode: 'Light (Amethyst Light)',
    cssVar: '--link-ink (purple-light)',
  },
  {
    name: 'Forest Dark Canvas',
    role: 'Forest Dark page background',
    hex: '#0C110D',
    mode: 'Dark (Forest Dark)',
    cssVar: '--background (forest-dark)',
  },
  {
    name: 'Forest Surface 1',
    role: 'Primary card and panel fill on dark mode',
    hex: '#131A15',
    mode: 'Dark (Forest Dark)',
    cssVar: '--card (.dark)',
  },
  {
    name: 'Forest Surface 2',
    role: 'Inset code wells, table headers, and secondary surface',
    hex: '#1A241D',
    mode: 'Dark (Forest Dark)',
    cssVar: '--secondary (.dark)',
  },
  {
    name: 'Forest Green',
    role: 'Primary dark-mode action fill paired with #F7F9F5 ink (4.84:1)',
    hex: '#1F7D40',
    mode: 'Dark (Forest Dark)',
    cssVar: '--primary (.dark)',
  },
  {
    name: 'Verdant Link Green',
    role: 'High-contrast body link and active accent on dark surfaces (9.7:1)',
    hex: '#45D175',
    mode: 'Dark (Forest Dark)',
    cssVar: '--moss-link (.dark)',
  },
  {
    name: 'Forged Gold',
    role: 'Divider hairlines, crest highlights, and frame corner ticks',
    hex: '#D4A338',
    mode: 'Dark (Forest Dark)',
    cssVar: '--brass-rule (.dark)',
  },
  {
    name: 'Forged Gold Ink',
    role: 'High-contrast version badges and secondary markers on dark surfaces',
    hex: '#E8BE5A',
    mode: 'Dark (Forest Dark)',
    cssVar: '--brass-ink (.dark)',
  },
  {
    name: 'Crisp Off-White Ink',
    role: 'Primary readable prose on Forest Dark',
    hex: '#EFF2EB',
    mode: 'Dark (Forest Dark)',
    cssVar: '--foreground (.dark)',
  },
  {
    name: 'Forest Light Canvas',
    role: 'Primary light-mode canvas',
    hex: '#F4F1E8',
    mode: 'Light (Forest Light)',
    cssVar: '--background (:root)',
  },
  {
    name: 'Parchment Card',
    role: 'Light-mode card surface',
    hex: '#FAF8F2',
    mode: 'Light (Forest Light)',
    cssVar: '--card (:root)',
  },
  {
    name: 'Deep Forest Green',
    role: 'Light-mode primary button fill paired with #FAF8F2 (6.75:1)',
    hex: '#166534',
    mode: 'Light (Forest Light)',
    cssVar: '--primary (:root)',
  },
  {
    name: 'Light Gold Ink',
    role: 'Light-mode secondary gold badges and markers (5.0:1 on #E8E3D5)',
    hex: '#7D5419',
    mode: 'Light (Forest Light)',
    cssVar: '--brass-ink (:root)',
  },
  {
    name: 'Terracotta',
    role: 'RSS feed indicators and release markers',
    hex: '#D96B52',
    mode: 'Shared Accent',
    cssVar: '--terracotta',
  },
  {
    name: 'VaelJS Jade',
    role: 'Reserved strictly for VaelJS product cards and buttons on dark mode',
    hex: '#4CC38A',
    mode: 'VaelJS Product',
    cssVar: 'text-vaeljs-jade',
  },
  {
    name: 'VaelJS Deep Jade',
    role: 'VaelJS accent on light parchment surfaces',
    hex: '#1C6B47',
    mode: 'VaelJS Product',
    cssVar: 'text-vaeljs-jade-deep',
  },
];

export const brandAssets: BrandAssetItem[] = [
  {
    name: 'Neotales Forest Mark (256px)',
    path: '/brand/neotales-mark-forest-256.png',
    webpPath: '/brand/neotales-mark-forest-256.webp',
    dimensions: '512 to 16 px',
    format: 'PNG + WebP',
    origin: 'Derived forest green',
    usage: 'Primary transparent crest re-toned to rich forest green and forged gold with metallic silver tales lettering.',
  },
  {
    name: 'Neotales Forest Wordmark (256px)',
    path: '/brand/neotales-wordmark-forest-256.png',
    webpPath: '/brand/neotales-wordmark-forest-256.webp',
    dimensions: '256×67',
    format: 'PNG + WebP',
    origin: 'Derived forest green',
    usage: 'Transparent horizontal wordmark with forest green neo and silver tales for banners and documentation headers.',
  },
  {
    name: 'Neotales Original Mark (Transparent Cutout)',
    path: '/brand/neotales-mark-original-transparent.png',
    dimensions: '256×256',
    format: 'PNG',
    origin: 'Derived alpha cutout',
    usage: 'Clean alpha-cutout of the canonical purple github.com/neotales/brand mark; default active crest for Amethyst Clean & Amethyst Light.',
  },
  {
    name: 'Neotales Ember Mark (256px)',
    path: '/brand/neotales-mark-ember-256.png',
    webpPath: '/brand/neotales-mark-ember-256.webp',
    dimensions: '256×256',
    format: 'PNG + WebP',
    origin: 'Derived ember copper',
    usage: 'Transparent crest re-toned to copper-orange (#B84B10 / #F28D49) and forged gold; active crest for Ember Orange.',
  },
  {
    name: 'Neotales Cobalt Mark (256px)',
    path: '/brand/neotales-mark-cobalt-256.png',
    webpPath: '/brand/neotales-mark-cobalt-256.webp',
    dimensions: '256×256',
    format: 'PNG + WebP',
    origin: 'Derived royal cobalt',
    usage: 'Transparent crest re-toned to heraldic royal cobalt (#2454B5 / #7BA7FA, zero cyan) and forged gold; active crest for Royal Blue.',
  },
  {
    name: 'Canonical Crest (logo.png)',
    path: '/brand/logo.png',
    dimensions: '256×256',
    format: 'PNG',
    origin: 'neotales/brand (canonical)',
    usage: 'Unmodified canonical raster mark from github.com/neotales/brand (original dark square background and violet palette).',
    darkBgPreview: true,
  },
  {
    name: 'Canonical Wordmark (wordmark-256.png)',
    path: '/brand/wordmark-256.png',
    dimensions: '256×256',
    format: 'PNG',
    origin: 'neotales/brand (canonical)',
    usage: 'Unmodified canonical wordmark from github.com/neotales/brand.',
    darkBgPreview: true,
  },
  {
    name: 'Geometric Shield Favicon (favicon.svg)',
    path: '/favicon.svg',
    dimensions: '64×64 viewBox',
    format: 'SVG',
    origin: 'Geometric SVG',
    usage: 'Crisp vector shield icon in deep amethyst (#181226), amethyst violet (#6544B0), and forged gold (#D4A338).',
  },
  {
    name: 'VaelJS Dragon Wordmark',
    path: '/brand/vaeljs-logo.png',
    webpPath: '/brand/vaeljs-logo.webp',
    dimensions: 'Transparent raster',
    format: 'PNG + WebP',
    origin: 'VaelJS artwork',
    usage: 'Official VaelJS jade dragon wordmark; reserved strictly for VaelJS (vjs / vjs-lite).',
  },
  {
    name: 'VaelJS Dragon Mascot',
    path: '/brand/vaeljs-mascot.png',
    webpPath: '/brand/vaeljs-mascot.webp',
    dimensions: 'Transparent raster',
    format: 'PNG + WebP',
    origin: 'VaelJS artwork',
    usage: 'Official Vael* dragon mascot for VaelJS product cards, docs badges, and release notes.',
  },
];

export const forestMarkSizes = [
  { label: '512×512 PNG', path: '/brand/neotales-mark-forest-512.png' },
  { label: '256×256 PNG', path: '/brand/neotales-mark-forest-256.png' },
  { label: '256×256 WebP', path: '/brand/neotales-mark-forest-256.webp' },
  { label: '128×128 PNG', path: '/brand/neotales-mark-forest-128.png' },
  { label: '64×64 PNG', path: '/brand/neotales-mark-forest-64.png' },
  { label: '32×32 PNG', path: '/brand/neotales-mark-forest-32.png' },
  { label: '16×16 PNG', path: '/brand/neotales-mark-forest-16.png' },
];

export interface RpgChromeAsset {
  name: string;
  filename: string;
  path: string;
  webpPath?: string;
  dimensions: string;
  category: '9-Slice Frame' | 'Surface Tile' | 'Divider' | 'Pixel Scene';
  usage: string;
}

export const rpgChromeAssets: RpgChromeAsset[] = [
  {
    name: 'Gold 9-Slice Frame',
    filename: 'frame-gold-9slice.png',
    path: '/brand/rpg/frame-gold-9slice.png',
    dimensions: '96×96',
    category: '9-Slice Frame',
    usage: 'Primary RPG window border with 32px corner slices.',
  },
  {
    name: 'Emerald 9-Slice Frame',
    filename: 'frame-emerald-9slice.png',
    path: '/brand/rpg/frame-emerald-9slice.png',
    dimensions: '96×96',
    category: '9-Slice Frame',
    usage: 'Dedicated jade-emerald 9-slice border for VaelJS cards.',
  },
  {
    name: 'Bronze 9-Slice Frame',
    filename: 'frame-bronze-9slice.png',
    path: '/brand/rpg/frame-bronze-9slice.png',
    dimensions: '96×96',
    category: '9-Slice Frame',
    usage: 'Compact 8px bronze sub-panel border for stat wells and bullet boxes.',
  },
  {
    name: 'Overworld Twilight Valley Biome',
    filename: 'bg-biome-overworld.webp',
    path: '/brand/rpg/bg-biome-overworld.png',
    webpPath: '/brand/rpg/bg-biome-overworld.webp',
    dimensions: '1600×900',
    category: 'Pixel Scene',
    usage: 'Fixed HD-2D twilight valley biome (WebP + PNG) with diagonal light shafts, lantern pools, and foreground foliage framing.',
  },
  {
    name: 'Tapestry Weave Tile',
    filename: 'bg-panel-weave.png',
    path: '/brand/rpg/bg-panel-weave.png',
    dimensions: '64×64',
    category: 'Surface Tile',
    usage: 'Seamless low-contrast woven panel fill for RPG windows.',
  },
  {
    name: 'Oak Timber Tile',
    filename: 'bg-wood-header.png',
    path: '/brand/rpg/bg-wood-header.png',
    dimensions: '128×64',
    category: 'Surface Tile',
    usage: 'Dark oak plank tile for header and footer bars.',
  },
  {
    name: 'Filigree Divider Strip',
    filename: 'divider-filigree.png',
    path: '/brand/rpg/divider-filigree.png',
    dimensions: '320×24',
    category: 'Divider',
    usage: 'Centered pixel filigree rule ornament.',
  },
  {
    name: 'Twilight Village Diorama Scene',
    filename: 'scene-overworld-hero.webp',
    path: '/brand/rpg/scene-overworld-hero.png',
    webpPath: '/brand/rpg/scene-overworld-hero.webp',
    dimensions: '1440×540',
    category: 'Pixel Scene',
    usage: 'Panoramic HD-2D village diorama (WebP + PNG) with cobblestone road, warm lantern pools, light shafts, and foreground foliage.',
  },
  {
    name: 'Nocturnal Camp Diorama Scene',
    filename: 'scene-camp-footer.webp',
    path: '/brand/rpg/scene-camp-footer.png',
    webpPath: '/brand/rpg/scene-camp-footer.webp',
    dimensions: '1440×420',
    category: 'Pixel Scene',
    usage: 'Nighttime bridge, brook ripples, and hearth strip (WebP + PNG) with warm ground pools anchored above the footer.',
  },
];
