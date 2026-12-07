---
title: "ClearScript"
description: "ClearScript should load chars, slices, strings, args, env, dotenv, and path; see their module README tables."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/clearscript.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/clearscript.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 13
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

ClearScript should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path); see their module README tables. `path` skips its URL scenarios because the host has no `URL` global. No OS module has a ClearScript FFI backend.

The loader transpiles the TypeScript graph to `.js`, then the C# host creates a `V8ScriptEngine`, enables file loading, sets the entry directory as `SearchPath`, and executes the entry as a standard module. It adds the `Console` host type and maps `console.log` to `Console.WriteLine`.

The test lane runs the repo host with the transpiled entry using `dotnet run --project eng/scripts/clearscript/ClearScriptHost.csproj -c Release -- <entry.js>`; the host project references Microsoft.ClearScript.V8 7.5.0.

```sh
dotnet run --project eng/scripts/clearscript/ClearScriptHost.csproj -c Release -- .build/clearscript/modules/entry.js
```
