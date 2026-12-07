---
title: "rs-config"
description: "neotales-config merges ordered configuration sources into one immutable, typed snapshot: later sources win per key, nested maps merge, and every node records the source that wrote it."
library: "rs-config"
librarySlug: "rs-config"
entityKind: "library"
routeBase: "/libraries"
docKind: "overview"
sectionLabel: "Overview"
sourcePath: "README.md"
sourceUrl: "https://github.com/neotales/rs-config/blob/dev/README.md"
language: "Rust"
version: "0.0.0-alpha.0"
order: 5
pageOrder: 0
pubDate: 2026-11-21
updatedDate: 2026-12-05
repoUrl: "https://github.com/neotales/rs-config"
packageRegistry: "crates.io"
packageName: "neotales-config, neotales-config-keepass"
tags: ["rust", "config", "keepass", "toml", "yaml", "json5"]
---

`neotales-config` merges ordered configuration sources into one immutable, typed snapshot: later
sources win per key, nested maps merge, and every node records the source that wrote it.
`neotales-config-keepass` adds an opt-in KeePass KDBX source in a separate crate, so the core never
compiles a vault codec.

By [x0craft](https://github.com/x0craft).

[![Neotales](https://github.com/neotales/brand/raw/main/assets/logo.png)](https://github.com/neotales/rs-config)

This repository is a virtual Cargo workspace. There is no root package: every crate is a top-level
directory, and a crate that shares this group's version gets its own directory rather than a place
under `crates/`.

| Crate | Directory | README |
| --- | --- | --- |
| `neotales-config` | `config/` | [config/README.md](/libraries/rs-config/config) |
| `neotales-config-keepass` | `keepass/` | [keepass/README.md](/libraries/rs-config/keepass) |

A member exists only when it ships, so there are no placeholder crates. Planned remote and cloud
configuration store crates are tracked in [TODO.md](https://github.com/neotales/rs-config/blob/dev/TODO.md). The shared toolchain, formatting,
lint, audit, and release configuration live at the root and apply to every member.

## Licence

[MIT](https://github.com/neotales/rs-config/blob/dev/LICENSE.md)

The core crate contracts are documented in [config/docs/contracts.md](https://github.com/neotales/rs-config/blob/dev/config/docs/contracts.md).
