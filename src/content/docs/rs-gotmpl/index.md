---
title: "rs-gotmpl"
description: "Two crates that do not depend on each other:"
library: "rs-gotmpl"
librarySlug: "rs-gotmpl"
entityKind: "library"
routeBase: "/libraries"
docKind: "overview"
sectionLabel: "Overview"
sourcePath: "README.md"
sourceUrl: "https://github.com/neotales/rs-gotmpl/blob/dev/README.md"
language: "Rust"
version: "0.0.0-alpha.1"
order: 6
pageOrder: 0
pubDate: 2026-11-20
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/rs-gotmpl"
packageRegistry: "crates.io"
packageName: "neotales-gotmpl, neotales-sprig"
tags: ["rust", "rs-gotmpl", "gotmpl", "sprig", "templates"]
---

Two crates that do not depend on each other:

- `neotales-gotmpl` renders a pure, safe subset of Go `text/template`, and has no helper
  library of its own. The functions a template calls are registered by the caller.
- `neotales-sprig` supplies the deterministic Sprig helpers, and knows nothing about a
  template engine.

That is the direction Go keeps: `text/template` does not depend on Sprig, and Sprig does not
depend on `text/template`. A program that wants both loads the helpers into the engine with
`register_group`, and the [`neotales-sprig` README](/libraries/rs-gotmpl/sprig) has the sample that
does it.

By [x0craft](https://github.com/x0craft).

[![Neotales](https://github.com/neotales/brand/raw/main/assets/logo.png)](https://github.com/neotales/rs-gotmpl)

| Crate | Directory | README |
| --- | --- | --- |
| `neotales-gotmpl` | `gotmpl/` | [gotmpl/README.md](/libraries/rs-gotmpl/gotmpl) |
| `neotales-sprig` | `sprig/` | [sprig/README.md](/libraries/rs-gotmpl/sprig) |

`adapter/` is not published: it holds the value conversion between the two, which neither
library can own without depending on the other. The tests of both crates and the sprig
README sample compile against it.
