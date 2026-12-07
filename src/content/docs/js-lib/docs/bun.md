---
title: "Bun"
description: "Bun should load chars, slices, strings, args, env, dotenv, and path, plus is-elevated, win-registry, win-cred, darwin-keychain, and linux-libsecret; see the module README tables."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/bun.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/bun.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 12
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

Bun should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path), plus [is-elevated](/libraries/js-lib/os/is-elevated), [win-registry](/libraries/js-lib/os/win-registry), [win-cred](/libraries/js-lib/os/win-cred), [darwin-keychain](/libraries/js-lib/os/darwin-keychain), and [linux-libsecret](/libraries/js-lib/os/linux-libsecret); see the module README tables. Bun runs the TypeScript source; the OS modules select `bun:ffi` only on their own platform.

Install the npm twin with `bun add @neotales/chars`, or run TypeScript source. Bun does not read the Deno workspace.

```sh
bun add @neotales/chars
```

```ts
import { isSpace } from "@neotales/chars";
console.log(isSpace(32));
```
