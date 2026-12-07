---
title: "Node.js"
description: "Node.js should load chars, slices, strings, args, is-elevated, and win-registry; see the module README tables, slices, strings, args, is-elevated, and win-registry."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/node.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/node.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 17
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

Node.js should load `chars`, `slices`, `strings`, `args`, `is-elevated`, and `win-registry`; see the [module README tables](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [is-elevated](/libraries/js-lib/os/is-elevated), and [win-registry](/libraries/js-lib/os/win-registry).

Node loads the published npm ESM twin and requires `node >= 22`.

```sh
npm install @neotales/chars
```

```js
import { isSpace } from "@neotales/chars";
console.log(isSpace(32));
```

`is-elevated` uses experimental `node:ffi` (Node 26.1.0) when available and koffi `^2.9.0` as the optional fallback. `win-registry` and `win-cred` are Windows only; `darwin-keychain` is macOS only; `linux-libsecret` is Linux only. All four use `node:ffi` and need Node >= 26 with FFI enabled. The npm twins for the registry and credential modules have no koffi fallback.
