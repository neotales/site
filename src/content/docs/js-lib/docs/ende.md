---
title: "Ende"
description: "Ende should load chars, slices, strings, args, env, dotenv, and path, plus is-elevated."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/ende.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/ende.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 15
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

Ende should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path), plus [is-elevated](/libraries/js-lib/os/is-elevated). The registry and credential modules have no Ende FFI backend and report themselves unavailable.

Ende uses the same JSR import as Deno, runs TypeScript source, and resolves names from the workspace. `bun run sync:ende` copies `deno.json` onto `ende.json`; do not edit `ende.json`.

```ts
import { isSpace } from "@neotales/chars";
console.log(isSpace(32));
```

`is-elevated` requires `--allow-sys`.
