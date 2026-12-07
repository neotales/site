---
title: "neotales-args"
description: "Splits, joins, parses, and builds command-line arguments without ever evaluating a shell."
library: "rs-args"
librarySlug: "rs-args"
entityKind: "library"
routeBase: "/libraries"
docKind: "overview"
sectionLabel: "Overview"
sourcePath: "README.md"
sourceUrl: "https://github.com/neotales/rs-args/blob/dev/README.md"
language: "Rust"
version: "0.0.0-alpha.1"
order: 11
pageOrder: 0
pubDate: 2026-11-20
updatedDate: 2026-11-20
repoUrl: "https://github.com/neotales/rs-args"
packageRegistry: "crates.io"
packageName: "neotales-args"
tags: ["rust", "rs-args", "argv", "cli", "process"]
---

Splits, joins, parses, and builds command-line arguments without ever evaluating a shell.

By [x0craft](https://github.com/x0craft).

[![Neotales](https://github.com/neotales/brand/raw/main/assets/logo.png)](https://github.com/neotales/rs-args)

<!-- badges: crates.io, docs.rs, CI. Add once the first version exists. -->

## Install 📦

```sh
cargo add neotales-args
```

## What you can do 🧰

**Split command text into arguments.** `split` handles single and double quotes, escaped quotes, and
line continuation with `\` or a backtick. `$HOME`, `$(whoami)`, `|`, and `&&` stay literal, because
there is nothing to expand them.

```rust
use neotales_args::split;

let args = split("git commit -m 'Initial commit'");
assert_eq!(args, ["git", "commit", "-m", "Initial commit"]);

let quoted = split("docker run \"my container\"");
assert_eq!(quoted, ["docker", "run", "my container"]);
```

Only a space separates arguments. An empty quoted argument produces no argument, matching the
reference implementation, and a tab or newline outside quotes stays inside the argument.

**Join arguments back into text.** `join` uses the current platform; `unix_join` and `windows_join`
are available when the target must be explicit.

```rust
use neotales_args::{join, unix_join, windows_join};

assert_eq!(join(["git", "commit", "-m", "Initial commit"]), "git commit -m \"Initial commit\"");
assert_eq!(unix_join(["echo", "$HOME"]), "echo \"\\$HOME\"");
assert_eq!(windows_join(["cmd", "C:\\Program Files\\app.exe"]), "cmd \"C:\\Program Files\\app.exe\"");
```

Quoting is escaping for a reader, not execution. `join` does not run the command.

**Parse an argument vector into typed values.** `parse` reads a vector you already have. It never
falls back to the process arguments, so a test cannot pick up its own command line. Positional
arguments are separate from option values, repeated options become arrays, and `--no-name` sets
`name` to `false`.

```rust
use neotales_args::{parse_with, ParseOptions};

let options = ParseOptions::new()
    .boolean(["v"])
    .alias("name", ["n"])
    .default_value("color", "blue");

let parsed = parse_with(&["-n", "neo", "--count=2", "-v", "input.txt"], &options);
assert_eq!(parsed.positional(), ["input.txt"]);
assert_eq!(parsed.get_str("name"), Some("neo"));
assert_eq!(parsed.get_str("n"), Some("neo"));
assert_eq!(parsed.get_number("count"), Some(2.0));
assert_eq!(parsed.get_bool("v"), Some(true));
assert_eq!(parsed.get_str("color"), Some("blue"));
```

`--` can keep its tail separately:

```rust
use neotales_args::{parse_with, ParseOptions};

let parsed = parse_with(
    &["--id", "001", "--", "--not-parsed"],
    &ParseOptions::new().string(["id"]).keep_double_dash(),
);
assert_eq!(parsed.get_str("id"), Some("001"));
assert_eq!(
    parsed.trailing().and_then(|values| values.first()).map(String::as_str),
    Some("--not-parsed"),
);
assert!(parsed.positional().is_empty(), "no positionals");
```

**Build an argument vector from a description.** `splat` turns named options and values into
arguments: a one-character key becomes `-x`, other keys become `--kebab-case`, `false` becomes
`--no-name`, arrays repeat the option, and `assign` joins a value with `=` or `:`.

```rust
use neotales_args::{splat_with, SplatObject, SplatOptions};

let object = SplatObject::new()
    .command("git clone")
    .positional(["src", "dest"])
    .option("depth", 1_i32)
    .flag("verbose", true)
    .option("label", ["fast", "small"]);

assert_eq!(
    splat_with(&object, &SplatOptions::new().assign("=")),
    [
        "git", "clone", "src", "dest",
        "--depth=1", "--verbose", "--label=fast", "--label=small",
    ],
);
```

Remaining and extra arguments have their own places:

```rust
use neotales_args::{splat, SplatObject};

let object = SplatObject::new()
    .flag("recursive", true)
    .remaining(["tail"])
    .extra(["--help"]);

assert_eq!(splat(&object), ["--recursive", "tail", "--", "--help"]);
```

**Keep an argument vector.** `Args` owns a `Vec<String>` for editing and for
`std::process::Command`.

```rust
use neotales_args::{split, Args};

let args = Args::from(split("git 'log --oneline'"))
    .prepended("env")
    .appended("--no-pager");
assert_eq!(args.get(0), Some("env"));
assert_eq!(args.into_os_strings().len(), 4);
```

## No shell execution 🚫

None of these functions starts a process, reads a shell's configuration, expands a variable,
substitutes a command, or interprets a pipe, `&&`, glob, redirect, or here-document. `split` and
`join` produce and consume argument strings; whether anything is later executed, and with which
program, is entirely up to the caller.

## Differences from the JavaScript reference 📝

This crate ports `@neotales/args` (`jsr/args/split.ts`, `join.ts`, `parse.ts`, `splat.ts`). The
tested behaviour is reproduced, including the quirks listed below. The following are deliberate
differences, all documented on the items themselves:

- `parse` takes an explicit argument slice. There is no `std::env::args` default.
- `parse` returns [`ParsedArgs`] with separate accessors for positionals and the `--` tail instead
  of a JavaScript object with `_` and `--` keys, so an option name cannot collide with them.
- `splat` takes a typed [`SplatObject`] rather than an object with symbol keys.
- `split` reads a space followed by a backslash and a line ending as a continuation. The reference
  code checks for a single quote there, contradicting its own documentation; no reference test
  covers it.
- `unix_join` and `windows_join` reproduce the reference's empty-argument behaviour: an empty
  argument disappears instead of becoming `""`.
- An alias for a boolean flag with `assign` set emits the alias alone. The reference appends the
  text `undefined`, which is a string-interpolation accident rather than a value.
- Number rendering in `splat` matches JavaScript for integers below `10^21`; outside that range Rust
  uses a different exponent form. `dasherize` uses Rust's Unicode character classes instead of the
  reference's own tables.

## Licence

[MIT](https://github.com/neotales/rs-args/blob/dev/LICENSE.md)
