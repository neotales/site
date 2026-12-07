# Neotales Design System (`neotales-site`)

This visual system follows the anti-slop discipline of [`heydamir/unslop`](https://github.com/heydamir/unslop) (CC BY 4.0) alongside direct, craft-focused frontend and brand standards.

## Core Principles

1. **Shipped-Only Honesty:** Every product, crate, package, version, and update on the site corresponds to published releases on GitHub, `crates.io`, `jsr.io`, or `npmjs.com`.
2. **Zero Blur & Zero Slop:** No `blur-*`, `backdrop-blur*`, `drop-shadow`, radial glow blobs, `animate-pulse`, `hover:scale`, `hover:-translate-y`, `transition-all`, or `bg-clip-text text-transparent`. Depth comes from solid surface stepping, crisp 1px borders, and 0px-blur bevels.
3. **Zero Cyan & WCAG 2.1 AA+ Contrast:** Cyan (`#06b6d4`, `#00ffff`, `#22d3ee`, etc.) is prohibited across all eight themes, marks, badges, and UI surfaces. Every primary button fill and link color meets WCAG 2.1 AA+ contrast against its surfaces.
4. **Imagery vs. Technical Prose:** Keep the fantasy aesthetic strictly in visual artwork (crests, mascots, RPG window chrome, pixel scenes, and 8-bit sprites) while keeping product copy and technical docs direct, concrete, and focused on what the software does.

## Multi-Theme System (`data-nt-theme`)

Theme selection is managed by `<neotales-theme-select>` (`src/components/ThemeSelect.astro`), persisted in `localStorage` under `neotales-theme-v2` (defaulting to `xmas` / Christmas for fresh visitors while migrating legacy `neotales-theme` `light`/`dark` values to `purple-light`/`purple-clean`), and applied before first paint in `src/layouts/BaseLayout.astro`.

All dark themes toggle `.dark` on `<html>`; `purple-light` and `parchment-light` remove `.dark` and add `.light` so Shiki switches cleanly to `github-light-default`.

### 1. Amethyst Clean (`purple-clean`)

Clean, disciplined purple dark theme honoring the canonical violet crest without neon bloom or gradient text.

- **Active crest:** `/brand/neotales-mark-original-transparent.png` (canonical `github.com/neotales/brand` violet crest)

| Token | Hex | Role |
| --- | --- | --- |
| Canvas / Card / Secondary | `#100E14` / `#17141E` / `#201C29` | `260 18% 7%` / `258 20% 10%` / `258 19% 14%` |
| Border (`--border`) | `#312B3E` | `258 18% 21%` |
| Primary (`--primary`) | `#6D44B8` | Paired with `#F7F5FC` (`--primary-foreground`, 6.14:1) |
| Link Ink (`--link-ink`) | `#B89BF5` | 7.8:1 on `#100E14`, 6.5:1 on `#201C29` |
| Forged Gold (`--brass` / `--brass-ink`) | `#C9A45C` / `#E0BE78` | Gold frame and version accents |
| Destructive (`--destructive`) | `#E05C6E` | Paired with `#100E14` |
| Ink Ramp | `#F0EDF7` / `#ABA4BC` | Primary and muted text |

### 2. Amethyst Light (`purple-light`)

Warm alabaster light mode pairing crisp amethyst primaries with the canonical purple crest.

- **Active crest:** `/brand/neotales-mark-original-transparent.png`

| Token | Hex | Role |
| --- | --- | --- |
| Canvas (`--background`) | `#F6F4FA` | Warm alabaster canvas (`260 33% 97%`) |
| Surface 1 (`--card`) | `#FDFCFE` | Light card surface (`260 50% 99%`) |
| Surface 2 (`--secondary`) | `#ECE7F5` | Table wells and secondary fills (`261 38% 93%`) |
| Primary (`--primary`) | `#5B38A8` | Paired with `#FAF8FF` (`--primary-foreground`, 7.74:1) |
| Link Ink (`--link-ink`) | `#512F9E` | Body links (9.12:1 on `#FDFCFE`, 7.70:1 on `#ECE7F5`) |
| Forged Gold (`--brass` / `--brass-ink`) | `#8C6018` / `#764F14` | Secondary bronze/gold markers (5.97:1 on `#ECE7F5`) |
| Destructive (`--destructive`) | `#B83227` | RSS and alert markers |
| Ink Ramp | `#181326` / `#554B6B` | Primary and muted text |

### 3. Forest Dark (`forest-dark`)

- **Active crest:** `/brand/neotales-mark-forest-256.png` (`.webp`)

| Token | Hex | Role |
| --- | --- | --- |
| Canvas (`--background`) | `#0C110D` | Deep forest-charcoal page canvas (`132 17% 6%`) |
| Surface 1 (`--card`) | `#131A15` | Card and panel fill (`137 15% 9%`) |
| Surface 2 (`--secondary`) | `#1A241D` | Inset wells, tables, badges (`138 16% 12%`) |
| Border (`--border`) | `#28382C` | Primary 1px architectural hairline (`135 17% 19%`) |
| Primary Fill (`--primary`) | `#1F7D40` | Rich Forest Green fill paired with `#F7F9F5` ink (4.84:1) |
| Link Ink (`--link-ink` / `--moss-link`) | `#45D175` | High-contrast verdant links (9.7:1 on `#0C110D`, 8.1:1 on `#1A241D`) |
| Forged Gold (`--brass` / `--brass-ink`) | `#D4A338` / `#E8BE5A` | Borders, corner ticks, and version badges |
| Destructive (`--destructive`) | `#D96B52` | RSS and alert markers paired with `#0C110D` |
| Ink Ramp | `#EFF2EB` / `#A5B0A8` | Primary and muted text |

### 4. Forest Light (`parchment-light`)

- **Active crest:** `/brand/neotales-mark-forest-256.png` (`.webp`)

| Token | Hex | Role |
| --- | --- | --- |
| Canvas (`--background`) | `#F4F1E8` | Warm parchment canvas (`45 33% 93%`) |
| Surface 1 (`--card`) | `#FAF8F2` | Card surface (`45 40% 96%`) |
| Surface 2 (`--secondary`) | `#E8E3D5` | Table wells and secondary fills (`44 26% 87%`) |
| Border (`--border`) | `#CCC6B6` | Crisp ink-and-paper rules (`44 17% 76%`) |
| Primary (`--primary`) | `#166534` | Deep Forest Green fill paired with `#FAF8F2` (6.75:1) |
| Link Ink (`--link-ink` / `--moss-link`) | `#156132` | Body links (6.9:1 on `#FAF8F2`, 5.7:1 on `#E8E3D5`) |
| Forged Gold (`--brass` / `--brass-ink`) | `#9A6B1E` / `#7D5419` | Secondary bronze/gold markers (5.0:1 on `#E8E3D5`) |
| Destructive (`--destructive`) | `#9E3322` | RSS and alert markers paired with `#FAF8F2` |
| Ink Ramp | `#171C18` / `#4A544C` | Primary and muted text |

### 5. Ember Orange (`ember-forge`)

Warm volcanic charcoal paired with copper-orange and forged gold.

- **Active crest:** `/brand/neotales-mark-ember-256.png` (`.webp`)

| Token | Hex | Role |
| --- | --- | --- |
| Canvas / Card / Secondary | `#120E0C` / `#1B1512` / `#251D18` | `20 20% 6%` / `20 20% 9%` / `22 21% 12%` |
| Border (`--border`) | `#3A2D25` | `23 22% 19%` |
| Primary (`--primary`) | `#B84B10` | Paired with `#FAF6F2` (`--primary-foreground`, 4.84:1) |
| Link Ink (`--link-ink`) | `#F28D49` | 7.6:1 on `#120E0C`, 6.3:1 on `#251D18` |
| Forged Gold (`--brass` / `--brass-ink`) | `#D6A53A` / `#EBC162` | Gold accents |
| Destructive (`--destructive`) | `#E0634D` | Paired with `#120E0C` |
| Ink Ramp | `#F3ECE6` / `#B5A69B` | Primary and muted text |

### 6. Royal Blue (`cobalt-archive`)

Midnight slate-navy with heraldic royal cobalt blue (hue 220°, strictly zero cyan) and antique gold.

- **Active crest:** `/brand/neotales-mark-cobalt-256.png` (`.webp`)

| Token | Hex | Role |
| --- | --- | --- |
| Canvas / Card / Secondary | `#0C1018` / `#131A26` / `#1A2434` | `220 33% 7%` / `221 33% 11%` / `221 32% 15%` |
| Border (`--border`) | `#29374F` | `220 30% 23%` |
| Primary (`--primary`) | `#2454B5` | Paired with `#F5F8FC` (`--primary-foreground`, 6.38:1) |
| Link Ink (`--link-ink`) | `#7BA7FA` | 7.8:1 on `#0C1018`, 6.2:1 on `#1A2434` (pure royal blue) |
| Forged Gold (`--brass` / `--brass-ink`) | `#D6A844` / `#ECC265` | Antique gold accents |
| Destructive (`--destructive`) | `#E06C59` | Paired with `#0C1018` |
| Ink Ramp | `#ECF1F8` / `#9EAAC0` | Primary and muted text |

### 7. Fantasy 8-Bit (`fantasy-rpg`)

Full CSS Zen Garden HD-2D RPG skin with a fixed twilight valley overworld biome (`bg-biome-overworld.webp`, `1600×900` WebP + PNG), diagonal light shafts, warm amber lantern pools, dark foreground silhouette foliage, oak timber header/footer bars, midnight-indigo velvet RPG windows, `.rpg-plaque` dialogue title boxes, 9-slice pixel borders, panoramic HD-2D diorama scenes (`1440×540` / `1440×420` WebP + PNG), and 12 `240×288` HD-2D character PNGs + 5 `128×128` prop PNGs.

- **Active crest:** `/brand/neotales-mark-forest-256.png` (`.webp`)

| Token | Hex | Role |
| --- | --- | --- |
| Canvas / Card / Secondary | `#161224` / `#1B162C` / `#241D38` | Midnight-indigo velvet RPG window chrome |
| Border (`--border`) | `#7D5C22` | Antique gold border |
| Primary (`--primary`) | `#1F7D40` | Tavern-forest fill paired with `#F7F9F5` (4.84:1) |
| Link Ink (`--link-ink`) | `#56D47E` | Emerald-leaf link ink |
| Forged Gold (`--brass` / `--brass-ink`) | `#D1A13D` / `#EBC367` | Antique gold bevel highlights |
| Destructive (`--destructive`) | `#E67D65` | Heraldic wax red paired with `#161224` |
| Ink Ramp | `#F2E9D5` / `#B5A88F` | Warm parchment ivory prose |

#### RPG Chrome Rules (`:root[data-nt-theme="fantasy-rpg"]`)
- **9-slice pixel borders & diorama elevation (`.rpg-panel`, `.rpg-panel-emerald`, `.rpg-scene-frame`, `.rpg-plaque`, `.rpg-subpanel`):** Crisp 0-blur `border-image` frames (`frame-gold-9slice.png` & `frame-emerald-9slice.png` at `14px` for main windows and VaelJS, `frame-bronze-9slice.png` at `10px` for nested wells and `.rpg-plaque` title boxes) paired with `#161224` + `bg-panel-weave.png`, stepped 0-blur diorama shadow (`0 6px 0 0 rgba(7, 5, 14, 0.78), 0 0 0 1px #090612`), golden inner hairline accent rule beneath `.rpg-plaque` `h1`/`h2`, `bg-biome-overworld.webp` (`1600×900`, `image-rendering: auto`) fixed overworld backdrop, and `bg-wood-header.png` oak bars.
- **Pixel filigree dividers (`.brass-rule`, `.prose hr`):** Centered `divider-filigree.png` strip at 24px height with `image-rendering: pixelated` (kept pixelated strictly on 9-slice borders and `divider-filigree.png`).
- **HD-2D typography:** Classical `Newsreader` serif (`600` weight, `-0.01em` tracking, `#FAF2DF`) on headings (`h1`–`h4`, `.rpg-hud-heading`, header wordmark) with crisp 0-blur `0 2px 0 #090612, 1px 1px 0 #090612` drop shadow; `Silkscreen` on compact HUD nav tabs, buttons, table `th`, and `<neotales-theme-select>`. Prose and code stay `IBM Plex Sans` + `JetBrains Mono`.
- **Code blocks & terminals:** Recessed `#100D1B` background with double-bevel `#9E752B` border and 0-blur shadow.
- **HD-2D Scenes & Sprites (`.rpg-only`, `.rpg-only-block`):** Hidden in all other 7 themes; displayed exclusively in `fantasy-rpg` across every page (`RpgSceneBanner` with `scene-overworld-hero.webp` at `1440×540` / `scene-camp-footer.webp` at `1440×420`, `240×288` character PNGs and `128×128` prop PNGs in portrait tiles with `image-rendering: auto`, and the nocturnal `scene-camp-footer.webp` strip atop the oak footer).

### 8. Christmas (`xmas`, Current Seasonal Default)

Winter pine dark theme with draped C9 Christmas string lights (`XmasLights.astro`), ambient and cursor-following canvas snowfall (`XmasSnow.astro`), dark spruce header/footer chrome with forged-gold borders (`#B88A32`), crisp snow-cap top inset hairlines (`inset 0 2px 0 0 rgba(247, 244, 236, 0.14)`), and HD-2D reindeer (`240×240`), small Santa (`192×224`), and starry cabin diorama (`1440×420` WebP + PNG) assets in `public/brand/xmas/`.

- **Active crest:** `/brand/neotales-mark-forest-256.png` (`.webp`)

| Token | Hex | Role |
| --- | --- | --- |
| Canvas / Card / Secondary | `#0B1310` / `#121D18` / `#192922` | `154 27% 6%` / `152 24% 9%` / `153 24% 13%` |
| Border (`--border`) | `#2D4539` | `150 21% 22%` |
| Primary (`--primary`) | `#B82935` | Holly crimson paired with `#FFFDF9` (`--primary-foreground`) |
| Link Ink (`--link-ink` / `--moss-link`) | `#56D47E` | Pine-emerald link ink |
| Forged Gold (`--brass` / `--brass-ink`) | `#D6A844` / `#F2CE74` | Forged gold accents and header/footer rules |
| Destructive (`--destructive`) | `#E86F66` | Paired with `#0B1310` |
| Ink Ramp | `#F7F4EC` / `#B5C4B8` | Primary and muted text |

#### Christmas Chrome & Motion Rules (`:root[data-nt-theme="xmas"]`)
- **Strict theme isolation (`.xmas-only`, `.xmas-only-block`, `.xmas-only-grid`):** Hidden (`display: none`) in all other 7 themes. `XmasSnow` stops its `requestAnimationFrame` loop, clears the canvas, purges trail particles, and removes `pointermove` listeners whenever another theme is active.
- **Zero blur & zero cyan:** Bulb colors (`#E53E49`, `#F5C84C`, `#3CD470`, `#F28D42`, `#4E82F5` royal sapphire hue 220°, `#FFF3CF`), SVG specular dots, and canvas snowflakes use crisp solid shapes and stepped opacity keyframes (`xmas-bulb-twinkle`) with zero `blur`, `drop-shadow`, or `feGaussianBlur`.
- **Reduced motion (`prefers-reduced-motion: reduce`):** String lights remain steadily lit without animation and `XmasSnow` renders a single static scattered snow frame with zero `requestAnimationFrame` loop and zero pointer-trail spawning.

### Product Exception: VaelJS

VaelJS retains its distinct Jade accent (**VaelJS Jade**: `#4CC38A` dark / `#1C6B47` light) paired with its official dragon artwork (`vaeljs-logo.{png,webp}`, `vaeljs-mascot.{png,webp}`), applied strictly on VaelJS cards and buttons.

## Typography

Self-hosted via `@fontsource/*`:
- **Headings (`font-display`):** `Newsreader` (400, 500, 600, 700), sentence case, weights 500–600 (also used in `fantasy-rpg` with `#FAF2DF` and 0-blur stepped shadow for HD-2D contrast against pixel UI).
- **Body (`font-sans`):** `IBM Plex Sans` (400, 500, 600).
- **Code & Tables (`font-mono`):** `JetBrains Mono` (400, 500, 600).
- **Fantasy 8-Bit HUD Only (`Silkscreen`):** `Silkscreen` (400, 700) on compact HUD nav tabs, buttons, table headers, and theme selector when `data-nt-theme="fantasy-rpg"` is active.

## Image Generation Prompts (Visual Artwork Only)

Fantasy themes belong exclusively in visual artwork. Use these prompts when commissioning future editorial illustrations so generated art stays cohesive with Forest Dark and Parchment Light:

1. **Hero / Editorial Banner (Forest Ridge & Watchtower):**
   > Painterly fantasy book illustration in gouache and ink wash, three travelers walking a forest ridge at dusk toward a distant stone watchtower: a cloaked adventurer with a leather map tube, a ranger with a lantern staff, and a caster carrying a brass-bound grimoire. Palette restricted to deep forest charcoal (#0C110D), rich forest green (#1F7D40, #45D175), warm parchment cream (#FAF8F2), and forged gold (#D4A338). Crisp ink linework, zero cyan, zero neon purple, zero lens flare or digital bloom.

2. **Vault & Security Tools Still-Life (neo-keepass):**
   > Tactile tabletop still-life in classic fantasy field-guide ink and watercolor style: an open stitched vellum ledger beside a weathered forged-gold key, an iron clasp lockbox, and oak leaves on dark timber. Rich forest green (#1F7D40), dark charcoal (#131A15), forged gold (#D4A338), and warm parchment (#F4F1E8). Clean natural shadows, zero glowing runes, zero cyan.

3. **Jade Dragon & Scriptorium (VaelJS Editorial Companion):**
   > Hand-painted storybook illustration of a small jade-scaled dragon perched atop a stack of leather-bound manuals beside a forged-gold astrolabe and inkwell. Jade green (#4CC38A), forged gold horns (#D4A338, #E8BE5A), deep forest backdrop (#0C110D). Crisp contours, matte pigment finish, zero neon glow.
