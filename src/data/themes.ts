export type ThemeId =
  | 'purple-clean'
  | 'purple-light'
  | 'forest-dark'
  | 'parchment-light'
  | 'ember-forge'
  | 'cobalt-archive'
  | 'fantasy-rpg'
  | 'xmas';

export interface ThemeDefinition {
  id: ThemeId;
  label: string;
  mode: 'dark' | 'light';
  swatch: string;
  canvasHex: string;
  cardHex: string;
  secondaryHex: string;
  borderHex: string;
  primaryHex: string;
  primaryTextHex: string;
  linkHex: string;
  brassHex: string;
  crestPng: string;
  crestWebp?: string;
  crestSmallPng: string;
  summary: string;
}

export const THEME_STORAGE_KEY = 'neotales-theme-v2';
export const LEGACY_THEME_STORAGE_KEY = 'neotales-theme';
export const DEFAULT_THEME_ID: ThemeId = 'xmas';

export const THEMES: ThemeDefinition[] = [
  {
    id: 'purple-clean',
    label: 'Amethyst Clean',
    mode: 'dark',
    swatch: '#B89BF5',
    canvasHex: '#100E14',
    cardHex: '#17141E',
    secondaryHex: '#201C29',
    borderHex: '#312B3E',
    primaryHex: '#6D44B8',
    primaryTextHex: '#F7F5FC',
    linkHex: '#B89BF5',
    brassHex: '#E0BE78',
    crestPng: '/brand/neotales-mark-original-transparent.png',
    crestSmallPng: '/brand/neotales-mark-original-transparent.png',
    summary: 'Clean dark amethyst palette honoring the canonical github.com/neotales/brand purple crest.',
  },
  {
    id: 'purple-light',
    label: 'Amethyst Light',
    mode: 'light',
    swatch: '#5B38A8',
    canvasHex: '#F6F4FA',
    cardHex: '#FDFCFE',
    secondaryHex: '#ECE7F5',
    borderHex: '#D3CCE3',
    primaryHex: '#5B38A8',
    primaryTextHex: '#FAF8FF',
    linkHex: '#512F9E',
    brassHex: '#764F14',
    crestPng: '/brand/neotales-mark-original-transparent.png',
    crestSmallPng: '/brand/neotales-mark-original-transparent.png',
    summary: 'Warm alabaster light mode pairing crisp amethyst primaries with the canonical purple crest.',
  },
  {
    id: 'forest-dark',
    label: 'Forest Dark',
    mode: 'dark',
    swatch: '#45D175',
    canvasHex: '#0C110D',
    cardHex: '#131A15',
    secondaryHex: '#1A241D',
    borderHex: '#28382C',
    primaryHex: '#1F7D40',
    primaryTextHex: '#F7F9F5',
    linkHex: '#45D175',
    brassHex: '#D4A338',
    crestPng: '/brand/neotales-mark-forest-256.png',
    crestWebp: '/brand/neotales-mark-forest-256.webp',
    crestSmallPng: '/brand/neotales-mark-forest-64.png',
    summary: 'Dark forest-charcoal palette with verdant green links and forged gold accents.',
  },
  {
    id: 'parchment-light',
    label: 'Forest Light',
    mode: 'light',
    swatch: '#166534',
    canvasHex: '#F4F1E8',
    cardHex: '#FAF8F2',
    secondaryHex: '#E8E3D5',
    borderHex: '#CCC6B6',
    primaryHex: '#166534',
    primaryTextHex: '#FAF8F2',
    linkHex: '#156132',
    brassHex: '#7D5419',
    crestPng: '/brand/neotales-mark-forest-256.png',
    crestWebp: '/brand/neotales-mark-forest-256.webp',
    crestSmallPng: '/brand/neotales-mark-forest-64.png',
    summary: 'Warm parchment light mode with deep forest green fills and antique bronze markers.',
  },
  {
    id: 'ember-forge',
    label: 'Ember Orange',
    mode: 'dark',
    swatch: '#F28D49',
    canvasHex: '#120E0C',
    cardHex: '#1B1512',
    secondaryHex: '#251D18',
    borderHex: '#3A2D25',
    primaryHex: '#B84B10',
    primaryTextHex: '#FAF6F2',
    linkHex: '#F28D49',
    brassHex: '#EBC162',
    crestPng: '/brand/neotales-mark-ember-256.png',
    crestWebp: '/brand/neotales-mark-ember-256.webp',
    crestSmallPng: '/brand/neotales-mark-ember-256.png',
    summary: 'Volcanic charcoal surfaces paired with copper-orange primary actions and forged gold trim.',
  },
  {
    id: 'cobalt-archive',
    label: 'Royal Blue',
    mode: 'dark',
    swatch: '#7BA7FA',
    canvasHex: '#0C1018',
    cardHex: '#131A26',
    secondaryHex: '#1A2434',
    borderHex: '#29374F',
    primaryHex: '#2454B5',
    primaryTextHex: '#F5F8FC',
    linkHex: '#7BA7FA',
    brassHex: '#ECC265',
    crestPng: '/brand/neotales-mark-cobalt-256.png',
    crestWebp: '/brand/neotales-mark-cobalt-256.webp',
    crestSmallPng: '/brand/neotales-mark-cobalt-256.png',
    summary: 'Midnight slate-navy with heraldic royal cobalt blue (220 deg hue, zero cyan) and antique gold.',
  },
  {
    id: 'fantasy-rpg',
    label: 'Fantasy 8-Bit',
    mode: 'dark',
    swatch: '#D1A13D',
    canvasHex: '#161224',
    cardHex: '#1B162C',
    secondaryHex: '#241D38',
    borderHex: '#7D5C22',
    primaryHex: '#1F7D40',
    primaryTextHex: '#F7F9F5',
    linkHex: '#56D47E',
    brassHex: '#EBC367',
    crestPng: '/brand/neotales-mark-forest-256.png',
    crestWebp: '/brand/neotales-mark-forest-256.webp',
    crestSmallPng: '/brand/neotales-mark-forest-64.png',
    summary: 'HD-2D twilight valley biome (1600×900 WebP + PNG) with diagonal light shafts, warm amber lantern pools, foreground silhouette foliage, midnight-velvet 9-slice windows, 12 240×288 HD-2D character PNGs, 5 128×128 prop PNGs, and 1440×540 / 1440×420 diorama scenes.',
  },
  {
    id: 'xmas',
    label: 'Christmas',
    mode: 'dark',
    swatch: '#D43642',
    canvasHex: '#0B1310',
    cardHex: '#121D18',
    secondaryHex: '#192922',
    borderHex: '#2D4539',
    primaryHex: '#B82935',
    primaryTextHex: '#FFFDF9',
    linkHex: '#56D47E',
    brassHex: '#F2CE74',
    crestPng: '/brand/neotales-mark-forest-256.png',
    crestWebp: '/brand/neotales-mark-forest-256.webp',
    crestSmallPng: '/brand/neotales-mark-forest-64.png',
    summary: 'Current seasonal default: winter pine palette with draped Christmas string lights, ambient and cursor-following snow, and HD-2D reindeer, small Santa, and starry cabin diorama.',
  },
];

export interface RpgSpriteItem {
  id: string;
  label: string;
  role: string;
  alt: string;
  path: string;
  caption: string;
}

export const RPG_SPRITES: RpgSpriteItem[] = [
  {
    id: 'sprite-01',
    label: 'Fighter',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D emerald shield fighter character sprite',
    path: '/brand/sprites/knight.png',
    caption: 'Forest cloak, steel helm, and broadsword modeled on the Neotales crest figure.',
  },
  {
    id: 'sprite-02',
    label: 'Caster',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D staff caster character sprite',
    path: '/brand/sprites/mage.png',
    caption: 'Pointed indigo hat with gold band, robes, and lantern-tipped oak staff.',
  },
  {
    id: 'sprite-03',
    label: 'Scout',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D hooded scout character sprite',
    path: '/brand/sprites/ranger.png',
    caption: 'Hooded green cloak, leather jerkin, quiver, and recurve bow.',
  },
  {
    id: 'sprite-04',
    label: 'Smith',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D hammer smith character sprite',
    path: '/brand/sprites/artificer.png',
    caption: 'Horned iron helm, braided auburn beard, and forged smithing hammer.',
  },
  {
    id: 'sprite-05',
    label: 'Dragon',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D emerald dragon character sprite',
    path: '/brand/sprites/dragon.png',
    caption: 'Jade-and-gold dragon matching VaelJS mascot artwork.',
  },
  {
    id: 'sprite-06',
    label: 'Champion',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D crested armor champion character sprite',
    path: '/brand/sprites/paladin.png',
    caption: 'Plumed steel helm, gold shoulder plates, and kite shield.',
  },
  {
    id: 'sprite-07',
    label: 'Brewer',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D flask brewer character sprite',
    path: '/brand/sprites/alchemist.png',
    caption: 'Leather satchel, brass goggles, and emerald glass vials.',
  },
  {
    id: 'sprite-08',
    label: 'Scholar',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D ledger scholar character sprite',
    path: '/brand/sprites/scribe.png',
    caption: 'Burgundy vest, parchment scroll, and brass quill pen.',
  },
  {
    id: 'sprite-09',
    label: 'Minstrel',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D lute minstrel character sprite',
    path: '/brand/sprites/bard.png',
    caption: 'Feathered cap, russet tunic, and wooden lute.',
  },
  {
    id: 'sprite-10',
    label: 'Keykeeper',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D hooded keykeeper character sprite',
    path: '/brand/sprites/rogue.png',
    caption: 'Dark charcoal hood, leather belt, and forged gold skeleton key.',
  },
  {
    id: 'sprite-11',
    label: 'Construct',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D stone and bronze construct character sprite',
    path: '/brand/sprites/golem.png',
    caption: 'Carved stone automaton with bronze shoulder plates and emerald core.',
  },
  {
    id: 'sprite-12',
    label: 'Owl',
    role: '240×288 HD-2D character PNG',
    alt: 'HD-2D horned owl character sprite',
    path: '/brand/sprites/owl.png',
    caption: 'Watchful barn-owl companion perched on an oak branch.',
  },
];

export const RPG_PROPS: RpgSpriteItem[] = [
  {
    id: 'prop-01',
    label: 'Chest',
    role: '128×128 HD-2D prop PNG',
    alt: 'HD-2D iron-bound chest prop',
    path: '/brand/sprites/prop-chest.png',
    caption: 'Oak and forged-gold supply chest with brass clasp.',
  },
  {
    id: 'prop-02',
    label: 'Scroll',
    role: '128×128 HD-2D prop PNG',
    alt: 'HD-2D rolled parchment scroll prop',
    path: '/brand/sprites/prop-scroll.png',
    caption: 'Tied vellum scroll with wax seal.',
  },
  {
    id: 'prop-03',
    label: 'Campfire',
    role: '128×128 HD-2D prop PNG',
    alt: 'HD-2D stone-ringed campfire prop',
    path: '/brand/sprites/prop-campfire.png',
    caption: 'Crisp amber hearth fire encircled by cobblestones.',
  },
  {
    id: 'prop-04',
    label: 'Anvil',
    role: '128×128 HD-2D prop PNG',
    alt: 'HD-2D iron anvil prop',
    path: '/brand/sprites/prop-anvil.png',
    caption: 'Heavy forged-iron smithing anvil on an oak block.',
  },
  {
    id: 'prop-05',
    label: 'Signpost',
    role: '128×128 HD-2D prop PNG',
    alt: 'HD-2D wooden directional signpost prop',
    path: '/brand/sprites/prop-signpost.png',
    caption: 'Twin timber directional post with forged iron brackets.',
  },
];

export interface XmasAssetItem {
  id: string;
  label: string;
  role: string;
  alt: string;
  path: string;
  webpPath?: string;
  dimensions: string;
  caption: string;
}

export const XMAS_ASSETS: XmasAssetItem[] = [
  {
    id: 'xmas-reindeer',
    label: 'Reindeer',
    role: '240×240 HD-2D transparent PNG',
    alt: 'HD-2D winter reindeer sprite facing three-quarters right',
    path: '/brand/xmas/reindeer.png',
    dimensions: '240×240',
    caption: 'Warm chestnut winter reindeer with crimson collar and brass bell, rendered at 3/4 stance with zero cyan.',
  },
  {
    id: 'xmas-santa',
    label: 'Small Santa',
    role: '192×224 HD-2D transparent PNG',
    alt: 'HD-2D compact small Santa sprite in crimson winter coat',
    path: '/brand/xmas/santa.png',
    dimensions: '192×224',
    caption: 'Compact small-scale Santa sprite in crimson coat, fur trim, and brass buckle, scaled to stand beside the reindeer.',
  },
  {
    id: 'xmas-scene-winter-night',
    label: 'Starry Cabin Diorama',
    role: '1440×420 HD-2D scene (WebP + PNG)',
    alt: 'HD-2D snowy pine cabin beneath a clear starry winter night sky',
    path: '/brand/xmas/scene-winter-night.png',
    webpPath: '/brand/xmas/scene-winter-night.webp',
    dimensions: '1440×420',
    caption: 'Panoramic snowy pine and timber cabin diorama with warm amber lantern windows and a stone foreground ledge.',
  },
];
