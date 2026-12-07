---
title: "Command and option aliases"
description: "Use this page to find alternate spellings."
library: "neo-keepass"
librarySlug: "neo-keepass"
entityKind: "product"
routeBase: "/products"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/commands.md"
sourceUrl: "https://github.com/neotales/neo-keepass/blob/dev/docs/commands.md"
language: "Rust"
version: "0.0.0-alpha.2"
order: 0
pageOrder: 13
pubDate: 2026-11-26
updatedDate: 2026-11-26
repoUrl: "https://github.com/neotales/neo-keepass"
packageRegistry: "GitHub Releases"
packageName: "nkp"
tags: ["rust", "neo-keepass", "nkp", "keepass", "kdbx", "cli", "secrets"]
---

Use this page to find alternate spellings. For the command's purpose,
invocation, options, output, and failures, open the linked reference page.

| Canonical spelling | Accepted aliases | Reference |
| --- | --- | --- |
| `alias ls` | `alias list` | [Vault, context, and alias commands](/products/neo-keepass/docs/reference/vault#alias) |
| `alias rm` | `alias remove` | [Vault, context, and alias commands](/products/neo-keepass/docs/reference/vault#alias) |
| `files` | `attachment`, `attachments` | [Attachments, groups, and custom fields](/products/neo-keepass/docs/reference/entries#attachments) |
| `files ls` | `files list`, and the same under attachment aliases | [Attachments](/products/neo-keepass/docs/reference/entries#attachments) |
| `files add` | `files import`, and the same under attachment aliases | [Attachments](/products/neo-keepass/docs/reference/entries#attachments) |
| `files get` | `files export`, and the same under attachment aliases | [Attachments](/products/neo-keepass/docs/reference/entries#attachments) |
| `files rm` | `files remove`, and the same under attachment aliases | [Attachments](/products/neo-keepass/docs/reference/entries#attachments) |
| `config ls` | `config list` | [System commands](/products/neo-keepass/docs/reference/system#config) |
| `config get` | `config show` | [System commands](/products/neo-keepass/docs/reference/system#config) |
| `config rm` | `config remove` | [System commands](/products/neo-keepass/docs/reference/system#config) |
| `context ls` | `context list` | [Vault, context, and alias commands](/products/neo-keepass/docs/reference/vault#context-and-use) |
| `context rm` | `context remove` | [Vault, context, and alias commands](/products/neo-keepass/docs/reference/vault#context-and-use) |
| `context use` | Root `use` | [Vault, context, and alias commands](/products/neo-keepass/docs/reference/vault#context-and-use) |
| `exec` | `x` | [System commands](/products/neo-keepass/docs/reference/system#exec) |
| `shell completions` | `shell completion`, root `completion` | [Shell integration](/products/neo-keepass/docs/how-to/shell-integration) |
| `field` | `custom-field` | [Attachments, groups, and custom fields](/products/neo-keepass/docs/reference/entries#custom-fields) |
| `field ls` | `field list` | [Custom fields](/products/neo-keepass/docs/reference/entries#custom-fields) |
| `field get` | `field reveal` | [Custom fields](/products/neo-keepass/docs/reference/entries#custom-fields) |
| `field set` | `field edit` | [Custom fields](/products/neo-keepass/docs/reference/entries#custom-fields) |
| `field rm` | `field remove` | [Custom fields](/products/neo-keepass/docs/reference/entries#custom-fields) |
| `group` | `groups` | [Attachments, groups, and custom fields](/products/neo-keepass/docs/reference/entries#groups) |
| `group ls` | `group list` | [Groups](/products/neo-keepass/docs/reference/entries#groups) |
| `group add` | `group create`, `group ensure` | [Groups](/products/neo-keepass/docs/reference/entries#groups) |
| `group rm` | `group remove` | [Groups](/products/neo-keepass/docs/reference/entries#groups) |
| `secrets ls` | `secrets list` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#list-and-search) |
| `secrets env` | `secrets environment` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#read-selected-values) |
| `secrets show` | Root `show` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#secrets-show) |
| `secrets ensure` | Root `ensure` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#secrets-ensure) |
| `secrets otp` | Root `otp` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#secrets-otp) |
| `secrets rm` | `secrets remove` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#secrets-rm) |
| Root `ls` | Root `list` | [Root shortcuts](/products/neo-keepass/docs/reference/system#root-shortcuts) |
| Root `rm` | Root `remove` | [Root shortcuts](/products/neo-keepass/docs/reference/system#root-shortcuts) |
| `version` | Root `--version` | [System commands](/products/neo-keepass/docs/reference/system#version) |
| `-h` | `--help` | [Global flags](/products/neo-keepass/docs/reference/system#global-flags) |
| `-V PATH` | `--vault PATH` | [Global flags](/products/neo-keepass/docs/reference/system#global-flags) |
| `-k PATH` | `--key PATH` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#read-selected-values) |
| `-F FIELD` | `--field FIELD` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#change-entries-and-fields) |
| `-f PATH` | `--file PATH` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#change-entries-and-fields) |
| `-n NAME` | `--name NAME` | [Secrets env and files add](/products/neo-keepass/docs/reference/secrets#read-selected-values) |
| `-o PATH` | `--output PATH` | [Export, files get, get, and inject](/products/neo-keepass/docs/reference/secrets#read-selected-values) |
| `-y` | `--yes` | [Destructive removals](/products/neo-keepass/docs/reference/secrets#secrets-rm) |
| `-B NAME=ENTRY` | `--bind NAME=ENTRY` | [System commands](/products/neo-keepass/docs/reference/system#exec) |
| `-b NAME=FILE_PATH` | `--bin NAME=FILE_PATH` | [Secrets set](/products/neo-keepass/docs/reference/secrets#change-entries-and-fields) |
| `-r KEY` | `--age-recipient KEY` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#read-selected-values) |
| `-i PATH` | `--age-identity PATH` | [Secrets commands](/products/neo-keepass/docs/reference/secrets#change-entries-and-fields) |
| Shell completion name `powershell` | `pwsh` | [System commands](/products/neo-keepass/docs/reference/system#completion) |

Root `ls`/`list`, `get` (including `get many`), `search`, `show`, `set`,
`rm`/`remove`, `ensure`, `otp`, `import`, `export`, `sync`, and `env` are
shortcuts for the same `secrets` subcommand. Root `use` is a shortcut for
`context use`. Root `inject`, `trust`, `untrust`, and `shell` (`init`,
`completions`, `load`, `unload`, `status`) live in
[System commands](/products/neo-keepass/docs/reference/system) and
[Shell integration](/products/neo-keepass/docs/how-to/shell-integration). The aliases `field-get`,
`field-set`, and `attachment-add` are internal dispatch action names, not public
command routes.
`__complete` and `__hook` are private protocols used by generated shell
completion and directory hooks, not public commands.

Entry selection accepts `--key PATH` or `-k PATH`; `get`, `set`, `rm` /
`remove`, `show`, `ensure`, `otp`, `field`, and `files` routes also accept the
entry path or alias positionally. `group add` and `group rm` accept a group
path positionally. Do not supply both forms. `PATH` may be an entry path or
configured entry alias (group routes take group paths). For a selector
beginning with `-`, place `--` after options immediately before it, such as
`nkp show -- -DashEntry`.
`--field` also accepts `-F`; `--file` accepts `-f`; `--name` accepts `-n`;
`--output` accepts `-o`; `--yes` accepts `-y`; `--bind` accepts `-B` (on
`exec`/`x`).
`set` additionally accepts repeatable `--field NAME=VALUE`. Its `--value-file`
and `--value-stdin` sources alias `--file` and `--stdin`.
Generator `--chars` / `-c` aliases `--size`; class flags are `--upper` / `-U`,
`--lower` / `-L`, `--digits` / `-D`, and `--symbols` / `-S`. These apply to
`ensure` and to `set --generate`.
`--bin NAME=FILE_PATH` accepts `-b` and may be repeated. Short options are not
rewritten after an `exec --` child separator. The global vault option is
`-V PATH` or `--vault PATH` (accepted on vault-opening commands).
