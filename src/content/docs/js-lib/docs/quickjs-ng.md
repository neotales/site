---
title: "QuickJS-ng"
description: "QuickJS-ng should load chars, slices, strings, args, env, dotenv, and path; see their module README tables."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/quickjs-ng.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/quickjs-ng.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 19
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

QuickJS-ng should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path); see their module README tables. `path` skips its URL scenarios because the engine has no `URL`. No OS module has a QuickJS-ng FFI backend.

There is no registry install here. Produce one ESM bundle from the TypeScript graph, then run the resulting file with `qjs` or `qjs-linux-x86_64`.

```sh
bun build ../std/jsr/chars/mod.ts --target=browser --format=esm --outfile=chars.mjs
qjs chars.mjs
```
