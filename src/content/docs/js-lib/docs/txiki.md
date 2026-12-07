---
title: "txiki.js"
description: "txiki.js should load chars, slices, strings, args, env, dotenv, and path, plus is-elevated, win-registry, win-cred, darwin-keychain, and linux-libsecret; see each module README for its support table."
library: "js-lib"
librarySlug: "js-lib"
entityKind: "library"
routeBase: "/libraries"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/txiki.md"
sourceUrl: "https://github.com/neotales/js-lib/blob/dev/docs/txiki.md"
language: "TypeScript / JS"
version: "0.0.0"
order: 14
pageOrder: 20
pubDate: 2026-11-10
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/js-lib"
packageRegistry: "JSR & npm"
packageName: "19 @neotales/* packages"
tags: ["javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"]
---

txiki.js should load [chars](/libraries/js-lib/std/chars), [slices](/libraries/js-lib/std/slices), [strings](/libraries/js-lib/std/strings), [args](/libraries/js-lib/std/args), [env](/libraries/js-lib/std/env), [dotenv](/libraries/js-lib/std/dotenv), and [path](/libraries/js-lib/std/path), plus [is-elevated](/libraries/js-lib/os/is-elevated), [win-registry](/libraries/js-lib/os/win-registry), [win-cred](/libraries/js-lib/os/win-cred), [darwin-keychain](/libraries/js-lib/os/darwin-keychain), and [linux-libsecret](/libraries/js-lib/os/linux-libsecret); see each module README for its support table. The OS modules use `tjs:ffi`; `win-cred` and `win-registry` are Windows-only, `darwin-keychain` is macOS-only, and `linux-libsecret` has no published Linux txiki.js binary; the Linux CI lane clones tag `v26.11.0`, builds it with CMake, and runs the suite. A local source build loaded the real libsecret and GIO backends and passed.

`eng/scripts/build-txiki.sh` prints exactly one line on stdout: the absolute path to the built `tjs`. Clone, submodule, CMake configure, and CMake build output go to stderr, so the CI step can capture the value into `GITHUB_ENV` without parsing it. A second run with an executable binary already at the versioned temporary root is a no-op. `eng/scripts/build-txiki.test.mjs` proves the contract against fake commands, including every failure path, without a clone or a build.

There is no registry install here. Bundle as ESM and run it with `tjs run`. There is no Linux binary; support is still claimed, and binaries are available for macOS and Windows. The `is-elevated` and `win-registry` Windows backends use `tjs:ffi`. The `win-registry` binding table is covered by mock tests on every lane; native registry calls require a Windows host.

Windows CI runs the disposable win-registry write test with `WIN_REGISTRY_WRITE_TESTS=1` and `REQUIRE_WIN_REGISTRY_FFI=1`. It creates only a newly-created unique `HKCU\Software` key and deletes it. Local runs without both variables write nothing. The Windows win-cred leg reads only a randomly named missing target; the macOS darwin-keychain leg opens the real frameworks and reports availability without touching a keychain item.

```sh
bun build ../std/jsr/chars/mod.ts --target=browser --format=esm --outfile=chars.mjs
tjs run chars.mjs
```
