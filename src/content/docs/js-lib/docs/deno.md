---
title: "Deno"
description: "Deno should load chars, slices, strings, args, env, dotenv, and path, plus is-elevated, win-registry, win-cred, darwin-keychain, and linux-libsecret; see each module README for its support table."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/deno.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/deno.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 14
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

Deno should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path), plus [is-elevated](/libraries/js-lib/os/is-elevated), [win-registry](/libraries/js-lib/os/win-registry), [win-cred](/libraries/js-lib/os/win-cred), [darwin-keychain](/libraries/js-lib/os/darwin-keychain), and [linux-libsecret](/libraries/js-lib/os/linux-libsecret); see each module README for its support table. The three credential modules are OS-specific and need `--allow-ffi` where the runtime asks for it.

Install and import `chars` from JSR; Deno runs TypeScript source and resolves workspace imports from `deno.json`.

```sh
deno add jsr:@neotales/chars
```

```ts
import { isSpace } from "@neotales/chars";
console.log(isSpace(32));
```

For `is-elevated`, use `--allow-sys --allow-ffi`. For `win-registry` on Windows, use `--allow-ffi`.

Deno 2.9.8 reports `Deno.permissions.querySync({name:"ffi"})` as granted without `--allow-ffi`; grant it explicitly on versions that require it. The denial probe in the test suite is a printed skip on a runtime that grants FFI by default.
