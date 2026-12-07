export interface PublishedPackage {
  name: string;
  version: string;
  registry: 'crates.io' | 'JSR & npm';
  cratesIoUrl?: string;
  jsrUrl?: string;
  npmUrl?: string;
  summary?: string;
}

export interface LibrarySuite {
  slug: string;
  name: string;
  docSlug: string;
  docsPath: string;
  language: 'Rust' | 'TypeScript / JS';
  registry: 'crates.io' | 'JSR & npm';
  installCommand: string;
  repoUrl: string;
  updatedDate: string;
  tagline: string;
  description: string;
  packageCountLabel: string;
  runtimeTargets: string[];
  packages: PublishedPackage[];
  highlights: string[];
}

function rustCrate(name: string, version: string, summary?: string): PublishedPackage {
  return {
    name,
    version,
    registry: 'crates.io',
    cratesIoUrl: `https://crates.io/crates/${name}`,
    summary,
  };
}

function jsPkg(slug: string, summary?: string): PublishedPackage {
  const fullName = `@neotales/${slug}`;
  return {
    name: fullName,
    version: '0.0.0',
    registry: 'JSR & npm',
    jsrUrl: `https://jsr.io/${fullName}`,
    npmUrl: `https://www.npmjs.com/package/${fullName}`,
    summary,
  };
}

export const vaeljsCrates: PublishedPackage[] = [
  'vaeljs',
  'vaeljs-builtins',
  'vaeljs-core',
  'vaeljs-dbapi',
  'vaeljs-dts',
  'vaeljs-lite',
  'vaeljs-lite-core',
  'vaeljs-lsp',
  'vaeljs-manifest',
  'vaeljs-messaging-core',
  'vaeljs-module-policy',
  'vaeljs-node-core',
  'vaeljs-npm',
  'vaeljs-remote',
  'vaeljs-std',
].map((name) => rustCrate(name, '0.0.0-alpha.7', 'Published VaelJS runtime crate'));

const rawLibraries: Omit<LibrarySuite, 'docsPath'>[] = [
  {
    slug: 'rs-db',
    name: 'neotales/rs-db',
    docSlug: 'rs-db',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-dbapi neotales-dbapi-sqlite neotales-migration',
    repoUrl: 'https://github.com/neotales/rs-db',
    updatedDate: '2026-12-04',
    tagline: 'Driver-neutral SQL contract, 8 engine providers, caller-authorized paging, and migration runners.',
    description:
      'Virtual Cargo workspace providing one SQL contract (neotales-dbapi) and schema migration runners (neotales-migration) across SQLite, PostgreSQL, MySQL, MariaDB, SQL Server, ClickHouse, libSQL/Turso, and Cloudflare D1.',
    packageCountLabel: '26 crates',
    runtimeTargets: ['SQLite', 'PostgreSQL', 'MySQL', 'MariaDB', 'MSSQL', 'ClickHouse', 'libSQL', 'D1'],
    packages: [
      rustCrate('neotales-dbapi', '0.0.0-alpha.2', 'Core driver-neutral SQL traits, Parameter/Value bindings, and PageSource'),
      rustCrate('neotales-dbapi-macros', '0.0.0-alpha.2', 'Derive and query helper macros for neotales-dbapi'),
      rustCrate('neotales-dbapi-tls', '0.0.0-alpha.2', 'Shared TLS configuration adapters for DBAPI providers'),
      rustCrate('neotales-dbapi-sqlite', '0.0.0-alpha.2', 'SQLite provider implementing neotales-dbapi'),
      rustCrate('neotales-dbapi-sqlite-direct', '0.0.0-alpha.0', 'Direct synchronous/FFI SQLite DBAPI adapter'),
      rustCrate('neotales-dbapi-postgres', '0.0.0-alpha.2', 'PostgreSQL provider implementing neotales-dbapi'),
      rustCrate('neotales-dbapi-postgres-tls', '0.0.0-alpha.0', 'PostgreSQL TLS connector support'),
      rustCrate('neotales-dbapi-mysql', '0.0.0-alpha.2', 'MySQL provider implementing neotales-dbapi'),
      rustCrate('neotales-dbapi-mariadb', '0.0.0-alpha.2', 'MariaDB provider implementing neotales-dbapi'),
      rustCrate('neotales-dbapi-mssql', '0.0.0-alpha.2', 'SQL Server (MSSQL) provider implementing neotales-dbapi'),
      rustCrate('neotales-dbapi-clickhouse', '0.0.0-alpha.2', 'ClickHouse provider implementing neotales-dbapi'),
      rustCrate('neotales-dbapi-libsql', '0.0.0-alpha.2', 'libSQL / Turso provider implementing neotales-dbapi'),
      rustCrate('neotales-dbapi-d1', '0.0.0-alpha.2', 'Cloudflare D1 provider implementing neotales-dbapi'),
      rustCrate('neotales-migration', '0.0.0-alpha.2', 'Checksum-verified SQL migration engine'),
      rustCrate('neotales-migration-sqlite', '0.0.0-alpha.2', 'SQLite migration backend'),
      rustCrate('neotales-migration-postgres', '0.0.0-alpha.2', 'PostgreSQL migration backend'),
      rustCrate('neotales-migration-mysql', '0.0.0-alpha.2', 'MySQL migration backend'),
      rustCrate('neotales-migration-mariadb', '0.0.0-alpha.2', 'MariaDB migration backend'),
      rustCrate('neotales-migration-mssql', '0.0.0-alpha.2', 'SQL Server migration backend'),
      rustCrate('neotales-migration-clickhouse', '0.0.0-alpha.2', 'ClickHouse migration backend'),
      rustCrate('neotales-migration-libsql', '0.0.0-alpha.2', 'libSQL migration backend'),
      rustCrate('neotales-mysql-wire', '0.0.0-alpha.2', 'MySQL wire-protocol transport crate'),
      rustCrate('neotales-tokio-postgres', '0.0.0-alpha.2', 'Tokio PostgreSQL wire transport fork'),
      rustCrate('neotales-klickhouse', '0.0.0-alpha.2', 'ClickHouse native protocol client'),
      rustCrate('neotales-libsql', '0.0.0-alpha.2', 'libSQL client adapter'),
      rustCrate('neotales-sqlx-mssql', '0.0.0-alpha.0', 'MSSQL protocol driver support'),
    ],
    highlights: [
      '26 published crates keeping driver wire types separate from application SQL traits.',
      'Powers vaeljs-dbapi in VaelJS (vael:db) with identical Parameter/Value contracts.',
    ],
  },
  {
    slug: 'rs-docker',
    name: 'neotales/rs-docker',
    docSlug: 'rs-docker',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-docker neotales-docker-compose neotales-docker-bake neotales-docker-buildkit neotales-oci-distribution',
    repoUrl: 'https://github.com/neotales/rs-docker',
    updatedDate: '2026-12-04',
    tagline: 'Five Rust crates for Docker Engine API 1.55, Compose resolution, Bake planning, BuildKit, and OCI registries.',
    description:
      'Owned HTTP/Unix/TLS/SSH Docker Engine API 1.55 client paired with a daemon-free Compose resolver, Bake target planner, BuildKit solve contracts, and OCI Distribution registry client.',
    packageCountLabel: '5 crates',
    runtimeTargets: ['Docker Engine API 1.55', 'Unix / HTTP / TLS / SSH', 'OCI Registry'],
    packages: [
      rustCrate('neotales-docker', '0.0.0-alpha.3', 'Owned HTTP/Unix/TLS/SSH Engine API 1.55 client'),
      rustCrate('neotales-docker-bake', '0.0.0-alpha.3', 'Bake target graph parser and inheritance planner'),
      rustCrate('neotales-docker-buildkit', '0.0.0-alpha.3', 'BuildKit builder and solve contracts'),
      rustCrate('neotales-docker-compose', '0.0.0-alpha.3', 'Daemon-free Compose resolver with provenance and openat2 extends'),
      rustCrate('neotales-oci-distribution', '0.0.0-alpha.3', 'OCI registry client, digest checks, and media-type negotiation'),
    ],
    highlights: [
      'Zero Bollard dependency with owned transport and streaming decoders.',
      'Compose resolver tracks per-field provenance without reading ambient process env.',
    ],
  },
  {
    slug: 'rs-exec',
    name: 'neotales/rs-exec',
    docSlug: 'rs-exec',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-exec neotales-run-script neotales-exec-script',
    repoUrl: 'https://github.com/neotales/rs-exec',
    updatedDate: '2026-12-07',
    tagline: 'Shell-free command runner, 28-runtime script builders, and portable .vrun script runner.',
    description:
      'Three crates separated by dependency depth: neotales-exec runs external processes and pipelines without invoking a shell; neotales-run-script constructs exact argv vectors for 28 shells and scripting runtimes; neotales-exec-script parses and runs portable .vrun command scripts with gotmpl, sprig, env, and dotenv.',
    packageCountLabel: '3 crates',
    runtimeTargets: ['Linux', 'macOS', 'Windows', '28 Script Runtimes', '.vrun Scripts'],
    packages: [
      rustCrate('neotales-exec', '0.0.0-alpha.3', 'Owned chainable command runner, executable lookup, and pipelines'),
      rustCrate('neotales-run-script', '0.0.0-alpha.3', 'Command builders across 28 shell and scripting runtimes'),
      rustCrate('neotales-exec-script', '0.0.0-alpha.3', 'Portable .vrun command script parser and runner with gotmpl, sprig, env, and dotenv'),
    ],
    highlights: [
      'Callers that only run processes depend on neotales-exec with zero template or script overhead.',
      'neotales-exec-script integrates neotales-gotmpl, neotales-sprig, neotales-env, and neotales-dotenv for portable .vrun tasks.',
    ],
  },
  {
    slug: 'rs-retry',
    name: 'neotales/rs-retry',
    docSlug: 'rs-retry',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-retry neotales-resilience neotales-resilience-http',
    repoUrl: 'https://github.com/neotales/rs-retry',
    updatedDate: '2026-11-20',
    tagline: 'Runtime-agnostic retry policies, ordered resilience pipelines, and HTTP status classifiers.',
    description:
      'Three zero-runtime crates: neotales-retry defines backoff and jitter policies, neotales-resilience composes ordered retry/timeout/circuit-breaker pipelines, and neotales-resilience-http classifies transient HTTP responses and Retry-After headers.',
    packageCountLabel: '3 crates',
    runtimeTargets: ['Runtime-Agnostic', 'Sync & Async', 'HTTP Clients'],
    packages: [
      rustCrate('neotales-retry', '0.0.0-alpha.1', 'Immutable backoff, attempt-limit, and jitter policies'),
      rustCrate('neotales-resilience', '0.0.0-alpha.1', 'Ordered resilience pipelines with method/client/global precedence'),
      rustCrate('neotales-resilience-http', '0.0.0-alpha.1', 'Transient HTTP status (408/429/502/503/504) and Retry-After classifiers'),
    ],
    highlights: [
      'No Tokio or async-executor lock-in.',
      'Method -> client -> global precedence makes policy overrides explicit.',
    ],
  },
  {
    slug: 'rs-config',
    name: 'neotales/rs-config',
    docSlug: 'rs-config',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-config neotales-config-keepass',
    repoUrl: 'https://github.com/neotales/rs-config',
    updatedDate: '2026-12-05',
    tagline: 'Layered process-local configuration with per-key provenance and opt-in KeePass KDBX mounting.',
    description:
      'Merges ordered configuration layers (JSON, JSON5, JSONC, TOML, YAML, INI, dotenv, env, CLI args) into an immutable snapshot where every node tracks its source layer, paired with opt-in KDBX secret mounting.',
    packageCountLabel: '2 crates',
    runtimeTargets: ['Memory-Only Default', 'TOML / YAML / JSON5 / INI / Dotenv', 'KeePass KDBX'],
    packages: [
      rustCrate('neotales-config', '0.0.0-alpha.0', 'Layered configuration snapshot, reload polling, and provenance'),
      rustCrate('neotales-config-keepass', '0.0.0-alpha.0', 'Opt-in KeePass KDBX source adapter for neotales-config'),
    ],
    highlights: [
      'Core neotales-config crate stays free of vault dependencies unless neotales-config-keepass is added.',
      'Redacts secret values in debug output while retaining source-layer provenance.',
    ],
  },
  {
    slug: 'rs-gotmpl',
    name: 'neotales/rs-gotmpl',
    docSlug: 'rs-gotmpl',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-gotmpl neotales-sprig',
    repoUrl: 'https://github.com/neotales/rs-gotmpl',
    updatedDate: '2026-11-20',
    tagline: 'Pure Go text/template engine paired with the deterministic Sprig helper library.',
    description:
      'Two decoupled crates: neotales-gotmpl lexes, parses, and evaluates Go text/template syntax, and neotales-sprig supplies deterministic Sprig string, math, list, and dict helpers registered via register_group.',
    packageCountLabel: '2 crates',
    runtimeTargets: ['Pure Rust', 'Deterministic Templates'],
    packages: [
      rustCrate('neotales-gotmpl', '0.0.0-alpha.1', 'Safe Go text/template parser and evaluator'),
      rustCrate('neotales-sprig', '0.0.0-alpha.1', 'Deterministic Sprig template function set'),
    ],
    highlights: [
      'Neither crate depends on the other; wire neotales-sprig only when needed.',
      'Used by neotales-docker-compose, neotales-docker-bake, and neotales-exec-script.',
    ],
  },
  {
    slug: 'rs-keepass',
    name: 'neotales/rs-keepass',
    docSlug: 'rs-keepass',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-keepass neotales-keepass-platform',
    repoUrl: 'https://github.com/neotales/rs-keepass',
    updatedDate: '2026-12-04',
    tagline: 'Headless, bounded KeePass KDBX 3.1 / 4.0 / 4.1 codec with OS memory protection adapters.',
    description:
      'Reads, writes, and edits KeePass KDBX vaults with bounded allocations, Argon2/AES-KDF support, protected streams, custom data, and optional OS-locked memory pages.',
    packageCountLabel: '2 crates',
    runtimeTargets: ['KDBX 3.1 / 4.0 / 4.1', 'Linux / macOS / Windows'],
    packages: [
      rustCrate('neotales-keepass', '0.0.0-alpha.3', 'Headless bounded KDBX vault parser and writer'),
      rustCrate('neotales-keepass-platform', '0.0.0-alpha.3', 'OS memory-locking and platform helpers'),
    ],
    highlights: [
      'Powers the neo-keepass (nkp) CLI and neotales-config-keepass.',
      'Rejects malformed header sizes before allocating unbounded buffers.',
    ],
  },
  {
    slug: 'rs-age',
    name: 'neotales/rs-age',
    docSlug: 'rs-age',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-age',
    repoUrl: 'https://github.com/neotales/rs-age',
    updatedDate: '2026-12-04',
    tagline: 'Age v1 file encryption in Rust with X25519, post-quantum recipients, passphrases, SSH keys, and ASCII armor.',
    description:
      'Complete Rust implementation of the age v1 file encryption specification supporting single and multi-recipient headers, X25519 and post-quantum recipients, scrypt passphrases, SSH identities, plugins, and ASCII armor.',
    packageCountLabel: '1 crate',
    runtimeTargets: ['age v1 Spec', 'X25519 / Post-Quantum / SSH / Scrypt'],
    packages: [
      rustCrate('neotales-age', '0.0.0-alpha.4', 'Age v1 encryption/decryption, recipients, identities, and armor'),
    ],
    highlights: [
      'Separates AgeRecipient (encryption) from AgeIdentity (decryption).',
      'Used by neo-keepass (nkp) for age field encryption.',
    ],
  },
  {
    slug: 'rs-x509',
    name: 'neotales/rs-x509',
    docSlug: 'rs-x509',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-x509',
    repoUrl: 'https://github.com/neotales/rs-x509',
    updatedDate: '2026-12-04',
    tagline: 'X.509 DER/PEM codecs, OpenSSH keypair conversion, and RFC 6187 SSH certificate codecs.',
    description:
      'Converts OpenSSH key pairs (Ed25519, P-256 ECDSA, RSA) into self-signed X.509 certificates, encodes DER certificates as RFC 6187 authorized_keys lines, and parses/verifies OpenSSH certificates without OpenSSL.',
    packageCountLabel: '1 crate',
    runtimeTargets: ['Ed25519 / P-256 / RSA', 'RFC 6187 & OpenSSH Certs'],
    packages: [
      rustCrate('neotales-x509', '0.0.0-alpha.4', 'X.509 DER/PEM and RFC 6187 OpenSSH certificate codecs'),
    ],
    highlights: [
      'Pure Rust DER/PEM handling without system OpenSSL dependencies.',
      'Keeps trust policy decisions explicitly in the caller.',
    ],
  },
  {
    slug: 'rs-ssh',
    name: 'neotales/rs-ssh',
    docSlug: 'rs-ssh',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-ssh',
    repoUrl: 'https://github.com/neotales/rs-ssh',
    updatedDate: '2026-12-04',
    tagline: 'Pure-Rust SSH-2 client/server, post-quantum KEX, -L/-R tunnels, and rooted SFTP/SCP.',
    description:
      'SSH-2 protocol implementation verified end-to-end against live OpenSSH 10.6 peers. Supports Ed25519, ECDSA, RSA, sntrup761x25519-sha512 post-quantum KEX, ML-DSA keys, agent auth, port forwarding, and openat2-rooted SFTP/SCP.',
    packageCountLabel: '1 crate',
    runtimeTargets: ['OpenSSH 10.6 Verified', 'sntrup761x25519', 'SFTP / SCP'],
    packages: [
      rustCrate('neotales-ssh', '0.0.0-alpha.3', 'Pure-Rust SSH-2 transport, agent auth, tunnels, and SFTP/SCP'),
    ],
    highlights: [
      'Refuses unknown host keys by default via required known_hosts verification.',
      'Powers vael:ssh inside VaelJS.',
    ],
  },
  {
    slug: 'rs-args',
    name: 'neotales/rs-args',
    docSlug: 'rs-args',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-args',
    repoUrl: 'https://github.com/neotales/rs-args',
    updatedDate: '2026-11-20',
    tagline: 'Literal argv splitting and cross-platform joining with zero shell evaluation.',
    description:
      'Splits, joins, and builds command-line argument vectors while keeping $VAR, $(cmd), backticks, and pipes strictly literal.',
    packageCountLabel: '1 crate',
    runtimeTargets: ['Linux', 'macOS', 'Windows (unix_join & windows_join)'],
    packages: [
      rustCrate('neotales-args', '0.0.0-alpha.1', 'Shell-free argv split, join, unix_join, and windows_join'),
    ],
    highlights: [
      'Provides explicit unix_join and windows_join alongside host-native join.',
      'Never evaluates shell metacharacters.',
    ],
  },
  {
    slug: 'rs-dotenv',
    name: 'neotales/rs-dotenv',
    docSlug: 'rs-dotenv',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-dotenv',
    repoUrl: 'https://github.com/neotales/rs-dotenv',
    updatedDate: '2026-11-20',
    tagline: 'Lossless, zero-I/O dotenv parser, editor, and serializer.',
    description:
      'Parses, edits, merges, and formats .env documents in pure memory while preserving key ordering, blank lines, comments, quote styles, and export prefixes.',
    packageCountLabel: '1 crate',
    runtimeTargets: ['Pure Memory / Zero I/O'],
    packages: [
      rustCrate('neotales-dotenv', '0.0.0-alpha.1', 'Lossless .env AST parser, editor, and serializer'),
    ],
    highlights: [
      'Round-trips .env files with comments and export prefixes intact.',
      'Performs zero hidden disk reads or implicit environment mutation.',
    ],
  },
  {
    slug: 'rs-env',
    name: 'neotales/rs-env',
    docSlug: 'rs-env',
    language: 'Rust',
    registry: 'crates.io',
    installCommand: 'cargo add neotales-env',
    repoUrl: 'https://github.com/neotales/rs-env',
    updatedDate: '2026-11-20',
    tagline: 'Scoped environment interpolation and PATH composition without global process mutation.',
    description:
      'Expands $VAR, ${NAME:-default}, and ${NAME:=default} references and composes PATH lists using injectable get/set closures.',
    packageCountLabel: '1 crate',
    runtimeTargets: ['Linux', 'macOS', 'Windows'],
    packages: [
      rustCrate('neotales-env', '0.0.0-alpha.1', 'Scoped variable expansion and cross-platform PATH composition'),
    ],
    highlights: [
      'Injectable with_get and with_set closures keep expansion isolated from host env.',
      'Disables command substitution and Windows %NAME% expansion by default.',
    ],
  },
  {
    slug: 'js-lib',
    name: 'neotales/js-lib',
    docSlug: 'js-lib',
    language: 'TypeScript / JS',
    registry: 'JSR & npm',
    installCommand: 'npx jsr add @neotales/chars @neotales/strings @neotales/args @neotales/results',
    repoUrl: 'https://github.com/neotales/js-lib',
    updatedDate: '2026-11-20',
    tagline: '19 cross-runtime TypeScript/JavaScript packages published on JSR and npm under @neotales/*.',
    description:
      'Zero-bloat standard library (14 std packages) and OS credential/registry bindings (5 os packages) published at v0.0.0 on JSR and npm. Tested across Bun, Node.js, Deno, Cloudflare workerd, QuickJS-ng, VaelJS, and ClearScript V8.',
    packageCountLabel: '19 packages',
    runtimeTargets: ['Bun', 'Node.js', 'Deno', 'VaelJS', 'QuickJS-ng', 'Cloudflare workerd'],
    packages: [
      jsPkg('ansi', 'ANSI terminal styling with NO_COLOR detection'),
      jsPkg('args', 'Command-line argument tokenizer and splitter'),
      jsPkg('chars', 'Unicode code-point classification and ASCII case folding'),
      jsPkg('dotenv', 'Multiline .env parser and serializer'),
      jsPkg('env', 'Environment variable access and ${VAR:-default} expansion'),
      jsPkg('exec', 'Child-process runner and output capture'),
      jsPkg('fmt', 'Terminal string and table formatting helpers'),
      jsPkg('fs', 'Cross-runtime filesystem primitives'),
      jsPkg('path', 'Lexical POSIX and Windows path helpers'),
      jsPkg('process', 'Runtime-agnostic cwd, pid, argv, and stream helpers'),
      jsPkg('results', 'Result<T, E> and Option<T> primitives'),
      jsPkg('secrets', 'In-memory secret masking and Web Crypto CSPRNG helpers'),
      jsPkg('slices', 'Typed array and slice manipulation helpers'),
      jsPkg('strings', 'UTF-8 string utilities, case conversion, and StringBuilder'),
      jsPkg('darwin-keychain', 'macOS Security.framework Keychain bindings'),
      jsPkg('is-elevated', 'Unix root/sudo and Windows Administrator detection'),
      jsPkg('linux-libsecret', 'Linux Secret Service / libsecret bindings'),
      jsPkg('win-cred', 'Windows Credential Manager bindings'),
      jsPkg('win-registry', 'Synchronous and disposable Windows Registry API'),
    ],
    highlights: [
      'Every package is published simultaneously to JSR and npm at v0.0.0.',
      'Dry-run publish verification in CI guards against workspace or test-file leaks.',
    ],
  },
];

export const libraries: LibrarySuite[] = rawLibraries.map((lib) => ({
  ...lib,
  docsPath: `/libraries/${lib.docSlug}`,
}));

export const allPublishedCrates: PublishedPackage[] = [
  ...libraries
    .filter((l) => l.registry === 'crates.io')
    .flatMap((l) => l.packages.map((p) => ({ ...p, summary: p.summary ?? l.name }))),
  ...vaeljsCrates,
];

export const allPublishedJsPackages: PublishedPackage[] = libraries
  .filter((l) => l.registry === 'JSR & npm')
  .flatMap((l) => l.packages);
