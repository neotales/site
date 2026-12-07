---
title: "workerd"
description: "workerd should load chars, slices, strings, args, env, dotenv, and path, plus is-elevated."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/workerd.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/workerd.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 21
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

workerd should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path), plus [is-elevated](/libraries/js-lib/os/is-elevated). The registry and credential modules have no workerd FFI backend.

There is no registry install here. Bundle as ESM, expose it as an `esModule` entry, and import it from the worker.

```js
// worker.mjs
import { isSpace } from "./chars.mjs";
console.log(isSpace(32));
```

```jsonc
// workerd config: modules entry
{ "name": "chars", "esModule": "./chars.mjs" }
```
