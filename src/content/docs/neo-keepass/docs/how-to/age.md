---
title: "Encrypt and decrypt a field with age"
description: "Use secrets get --age-encrypt to encrypt one selected field."
library: "neo-keepass"
librarySlug: "neo-keepass"
entityKind: "product"
routeBase: "/products"
docKind: "guide"
sectionLabel: "Guides"
sourcePath: "docs/how-to/age.md"
sourceUrl: "https://github.com/neotales/neo-keepass/blob/dev/docs/how-to/age.md"
language: "Rust"
version: "0.0.0-alpha.2"
order: 0
pageOrder: 15
pubDate: 2026-11-26
updatedDate: 2026-11-26
repoUrl: "https://github.com/neotales/neo-keepass"
packageRegistry: "GitHub Releases"
packageName: "nkp"
tags: ["rust", "neo-keepass", "nkp", "keepass", "kdbx", "cli", "secrets"]
---

Use `secrets get --age-encrypt` to encrypt one selected field. Use
`secrets set --age-decrypt` to decrypt input before storing it. Keep private
identity files separate from recipient public keys.

## Encrypt a field

Put one or more public age or SSH recipient keys in a local text file, one key
per line. Do not put private identities in that file. Then run:

```sh
nkp get 'Services/Example' --age-encrypt -r @recipients.txt -o password.age
```

The CLI prompts for the vault password. On success, `password.age` contains
armored ciphertext. The output is private and no-clobber: the command refuses
to replace an existing file. Without `--output`, ciphertext goes to stdout.

You can pass a public key directly with `-r KEY`. Repeat `-r` for multiple
recipients. `-r @PATH` reads a bounded recipient file. `-r gh:USER` fetches
that account's public SSH keys. An HTTPS URL can provide newline-separated age
or SSH public keys. These network lookups happen only when requested, require
`curl`, reject redirects, cap the response at 64 KiB, and time out after five
seconds. The CLI validates returned keys before encrypting.

## Decrypt input into a field

Choose a native age identity or an unencrypted SSH private key file:

```sh
nkp set 'Services/Example' --age-decrypt -i identity.txt -f password.age
```

The command decrypts armored or binary age input, updates the selected field,
and saves the vault. It prompts for the vault password. Encrypted SSH private
key files are not supported.

Age flags belong to `secrets get` and `secrets set`. `field get` and `field
set` do not accept age flags; use the corresponding `secrets` command with
`--field` to select a custom field.

Never paste real identities or decrypted values into logs or support reports.
For complete command options, see [secrets commands](/products/neo-keepass/docs/reference/secrets).
