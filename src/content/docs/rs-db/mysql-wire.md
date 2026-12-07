---
title: "neotales-mysql-wire"
description: "Clean-room pure-Rust implementation of the MySQL classic v10 wire protocol for neotales-dbapi, built on Tokio TCP streams and neotales-dbapi-tls (rustls)."
library: "rs-db"
librarySlug: "rs-db"
entityKind: "library"
routeBase: "/libraries"
docKind: "package"
sectionLabel: "Crates"
sourcePath: "mysql-wire/README.md"
sourceUrl: "https://github.com/neotales/rs-db/blob/dev/mysql-wire/README.md"
language: "Rust"
version: "0.0.0-alpha.3"
order: 1
pageOrder: 121
pubDate: 2026-11-20
updatedDate: 2026-12-04
repoUrl: "https://github.com/neotales/rs-db"
packageRegistry: "crates.io"
packageName: "neotales-mysql-wire"
tags: ["rust", "rs-db", "dbapi", "database", "sql", "sqlite", "postgres", "migrations"]
---

Clean-room pure-Rust implementation of the MySQL classic v10 wire protocol for
`neotales-dbapi`, built on Tokio TCP streams and `neotales-dbapi-tls` (`rustls`).

- `#![forbid(unsafe_code)]`
- Zero SQL/secret logging and sanitized `DbError` classification
- Supports TLS verification (`WebPKI` / PEM CA), explicit insecure TLS, and plaintext
- Text protocol (`COM_QUERY`) for scripts/utilities and prepared binary protocol
  (`COM_STMT_PREPARE` / `COM_STMT_EXECUTE` / `COM_STMT_CLOSE`) for parameterized queries
- `mysql_native_password`, `caching_sha2_password` (fast auth + TLS cleartext fallback),
  and `mysql_clear_password` (TLS only; fails closed on plaintext)
