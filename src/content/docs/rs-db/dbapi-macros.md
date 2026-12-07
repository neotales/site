---
title: "neotales-dbapi-macros"
description: "Procedural macros (FromRow, Table, and sql!) for neotales-dbapi."
library: "rs-db"
librarySlug: "rs-db"
entityKind: "library"
routeBase: "/libraries"
docKind: "package"
sectionLabel: "Crates"
sourcePath: "dbapi-macros/README.md"
sourceUrl: "https://github.com/neotales/rs-db/blob/dev/dbapi-macros/README.md"
language: "Rust"
version: "0.0.0-alpha.3"
order: 1
pageOrder: 103
pubDate: 2026-11-20
updatedDate: 2026-12-04
repoUrl: "https://github.com/neotales/rs-db"
packageRegistry: "crates.io"
packageName: "neotales-dbapi-macros"
tags: ["rust", "rs-db", "dbapi", "database", "sql", "sqlite", "postgres", "migrations"]
---

Procedural macros (`FromRow`, `Table`, and `sql!`) for `neotales-dbapi`.

By [x0craft](https://github.com/x0craft).

[![Neotales](https://github.com/neotales/brand/raw/main/assets/logo.png)](https://github.com/neotales/rs-db)

<!-- badges: crates.io, docs.rs, CI. Add once the crate name and first version exist. -->

## Install 📦

Enable the `macros` feature on `neotales-dbapi`:

```sh
cargo add neotales-dbapi --features macros
```

## What you can do 🔧

**Decode rows with `#[derive(FromRow)]`.** Supports named structs (column lookup by name) and tuple structs (positional column lookup), plus `#[db(rename = "...")]`, `#[db(default)]`, `#[db(flatten)]`, and `#[db(try_from = "...")]`.

**Build compile-time typed predicates with `#[derive(Table)]`.** Generates `TABLE`, `SCHEMA`, `table()`, `columns()`, `primary_key()`, and `TypedCol<T>` constants so mismatched column comparisons fail at compile time without a database connection.

**Bind interpolated parameters and list splats with `sql!`.** Converts `{expr}` and `{...list}` into bound `Parameter` values validated by `neotales_dbapi::bind::compile_raw_fragment` across all 8 dialects, rejecting empty lists with `InvalidArgumentReason::EmptyListParameter`.

See the `neotales-dbapi` crate documentation (with `--features macros`) for full runnable examples.

## Licence

[MIT](https://github.com/neotales/rs-db/blob/dev/dbapi-macros/LICENSE.md)
