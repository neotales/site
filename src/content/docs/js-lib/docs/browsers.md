---
title: "browsers"
description: "Browsers should load chars, slices, strings, args, env, dotenv, and path; see their module README tables."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/browsers.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/browsers.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 11
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

Browsers should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path); see their module README tables. `path` needs a `URL` global, and Firefox drops non-local file hosts. No OS module has a browser FFI backend.

Bundle as ESM and import with `<script type="module">`. No syntax rewrite is applied.

```html
<script type="module">
  import { isSpace } from "./chars.mjs";
  console.log(isSpace(32));
</script>
```

`is-elevated` can be imported with `ffi_*.ts` left out of the bundle, but that is not support: `isElevatedAvailable()` is false and `isElevated()` throws. The same is true of `win-registry`: `isRegistryAvailable()` is false and registry operations throw.

## Test lanes

`bun run test:chromium` uses a Chromium on `PATH`. Firefox and WebKit are separate lanes and use the browser builds of the Playwright version pinned in `package.json` and `pnpm-lock.yaml`; a host Firefox or WebKit is not used.

```sh
pnpm install
pnpm exec playwright install firefox webkit
bun run test:firefox -- std/chars std/slices std/strings std/args
bun run test:webkit -- std/chars std/slices std/strings std/args
bun run test:chromium -- os/win-registry
bun run test:firefox -- os/win-registry
```

On Linux, install the system libraries too: `pnpm exec playwright install --with-deps firefox webkit`.

The lanes reuse the ESM bundle that the Chromium lane loads. They wait for the page to mark the suite complete, so a suite that finishes after a top-level `await` is not read early. A missing Playwright package or browser prints `not run <lane>` and exits non-zero. An assertion failure, an uncaught error, or a timeout fails the lane.

`PLAB_TEST_BROWSER_TIMEOUT` sets the Playwright launch, navigation and suite-wait timeout in milliseconds (default 20000). Cleanup uses normal `browser.close()` and cleanup errors fail the lane. A browser or driver that hangs during local cleanup can require manual cleanup; the timeout does not guarantee process containment. CI runs each browser in a separate ephemeral GitHub-hosted Linux job with a job timeout.
