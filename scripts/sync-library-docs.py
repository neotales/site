#!/usr/bin/env python3
"""Sync Neotales library and product documentation from local repo checkouts.

Generates clean Astro content-collection Markdown files under `src/content/docs/`
from the real `README.md`, `docs/**/*.md`, and public crate/package `README.md`
files across all 14 published library repositories plus `neo-keepass`.
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

EXCLUDED_DIRS: frozenset[str] = frozenset(
    {
        "tests",
        "fixtures",
        "e2e",
        "eng",
        "emulator",
        "conformance",
        "syntaxes",
        "tables",
        "node_modules",
        "target",
        ".git",
        ".github",
        "docs",
    }
)

SHIKI_LANG_MAP: dict[str, str] = {
    "vrun": "sh",
    "env": "ini",
    "dotenv": "ini",
    "gotmpl": "html",
    "tmpl": "html",
    "go-template": "html",
    "template": "html",
    "kdl": "txt",
    "text": "txt",
    "plain": "txt",
    "plaintext": "txt",
    "console": "sh",
    "shellsession": "sh",
    "shell-session": "sh",
    "mermaid": "txt",
    "pwsh": "powershell",
    "cfg": "ini",
    "conf": "ini",
    "tree": "txt",
    "ascii": "txt",
    "output": "txt",
    "ebnf": "txt",
    "bnf": "txt",
}

ALLOWED_SHIKI_LANGS: frozenset[str] = frozenset(
    {
        "rust",
        "rs",
        "ts",
        "typescript",
        "js",
        "javascript",
        "tsx",
        "jsx",
        "json",
        "jsonc",
        "json5",
        "yaml",
        "yml",
        "toml",
        "sql",
        "bash",
        "sh",
        "shell",
        "zsh",
        "fish",
        "powershell",
        "ps1",
        "cmd",
        "bat",
        "dockerfile",
        "docker",
        "html",
        "css",
        "scss",
        "xml",
        "svg",
        "markdown",
        "md",
        "mdx",
        "diff",
        "patch",
        "http",
        "ini",
        "c",
        "cpp",
        "csharp",
        "cs",
        "go",
        "python",
        "py",
        "rb",
        "ruby",
        "java",
        "kotlin",
        "kt",
        "swift",
        "zig",
        "lua",
        "perl",
        "php",
        "make",
        "makefile",
        "cmake",
        "nginx",
        "csv",
        "tsv",
        "log",
        "txt",
        "properties",
        "ssh-config",
        "ron",
        "hcl",
        "terraform",
        "graphql",
        "proto",
        "protobuf",
        "wasm",
        "wit",
        "asm",
        "nix",
    }
)


@dataclass(frozen=True)
class RepoMeta:
    """Static metadata for a synced Neotales repository."""

    slug: str
    order: int
    entity_kind: str
    route_base: str
    include_packages: bool
    language: str
    version: str
    repo_url: str
    package_registry: str
    package_name: str
    pub_date: str
    updated_date: str
    tagline: str
    tags: tuple[str, ...]


REPOS: tuple[RepoMeta, ...] = (
    RepoMeta(
        slug="neo-keepass",
        order=0,
        entity_kind="product",
        route_base="/products",
        include_packages=False,
        language="Rust",
        version="0.0.0-alpha.2",
        repo_url="https://github.com/neotales/neo-keepass",
        package_registry="GitHub Releases",
        package_name="nkp",
        pub_date="2026-11-26",
        updated_date="2026-11-26",
        tagline="Single-binary KeePass KDBX command-line tool and interactive TUI.",
        tags=("rust", "neo-keepass", "nkp", "keepass", "kdbx", "cli", "secrets"),
    ),
    RepoMeta(
        slug="rs-db",
        order=1,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.2",
        repo_url="https://github.com/neotales/rs-db",
        package_registry="crates.io",
        package_name="26 neotales-dbapi* / neotales-migration* crates",
        pub_date="2026-11-20",
        updated_date="2026-12-04",
        tagline="Driver-neutral SQL contract, 8 engine providers, caller-authorized paging, and migration runners.",
        tags=("rust", "rs-db", "dbapi", "database", "sql", "sqlite", "postgres", "migrations"),
    ),
    RepoMeta(
        slug="rs-docker",
        order=2,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.3",
        repo_url="https://github.com/neotales/rs-docker",
        package_registry="crates.io",
        package_name="5 neotales-docker* / neotales-oci-distribution crates",
        pub_date="2026-11-20",
        updated_date="2026-12-04",
        tagline="Five Rust crates for Docker Engine API 1.55, Compose resolution, Bake planning, BuildKit, and OCI registries.",
        tags=("rust", "rs-docker", "docker", "compose", "bake", "buildkit", "oci"),
    ),
    RepoMeta(
        slug="rs-exec",
        order=3,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.3",
        repo_url="https://github.com/neotales/rs-exec",
        package_registry="crates.io",
        package_name="neotales-exec, neotales-run-script, neotales-exec-script",
        pub_date="2026-11-22",
        updated_date="2026-12-07",
        tagline="Shell-free command runner, 28-runtime script builders, and portable .vrun script runner.",
        tags=("rust", "rs-exec", "process", "scripts", "vrun", "cli"),
    ),
    RepoMeta(
        slug="rs-retry",
        order=4,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.1",
        repo_url="https://github.com/neotales/rs-retry",
        package_registry="crates.io",
        package_name="neotales-retry, neotales-resilience, neotales-resilience-http",
        pub_date="2026-11-20",
        updated_date="2026-11-20",
        tagline="Runtime-agnostic retry policies, ordered resilience pipelines, and HTTP status classifiers.",
        tags=("rust", "rs-retry", "resilience", "retry", "http"),
    ),
    RepoMeta(
        slug="rs-config",
        order=5,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.0",
        repo_url="https://github.com/neotales/rs-config",
        package_registry="crates.io",
        package_name="neotales-config, neotales-config-keepass",
        pub_date="2026-11-21",
        updated_date="2026-12-05",
        tagline="Layered process-local configuration with per-key provenance and opt-in KeePass KDBX mounting.",
        tags=("rust", "config", "keepass", "toml", "yaml", "json5"),
    ),
    RepoMeta(
        slug="rs-gotmpl",
        order=6,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.1",
        repo_url="https://github.com/neotales/rs-gotmpl",
        package_registry="crates.io",
        package_name="neotales-gotmpl, neotales-sprig",
        pub_date="2026-11-20",
        updated_date="2026-11-20",
        tagline="Pure Go text/template engine paired with the deterministic Sprig helper library.",
        tags=("rust", "rs-gotmpl", "gotmpl", "sprig", "templates"),
    ),
    RepoMeta(
        slug="rs-keepass",
        order=7,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.3",
        repo_url="https://github.com/neotales/rs-keepass",
        package_registry="crates.io",
        package_name="neotales-keepass, neotales-keepass-platform",
        pub_date="2026-11-20",
        updated_date="2026-12-04",
        tagline="Headless, bounded KeePass KDBX 3.1 / 4.0 / 4.1 codec with OS memory protection adapters.",
        tags=("rust", "rs-keepass", "keepass", "kdbx", "security"),
    ),
    RepoMeta(
        slug="rs-age",
        order=8,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.4",
        repo_url="https://github.com/neotales/rs-age",
        package_registry="crates.io",
        package_name="neotales-age",
        pub_date="2026-11-20",
        updated_date="2026-12-04",
        tagline="Age v1 file encryption in Rust with X25519, post-quantum recipients, passphrases, SSH keys, and ASCII armor.",
        tags=("rust", "rs-age", "age", "encryption", "crypto", "x25519"),
    ),
    RepoMeta(
        slug="rs-x509",
        order=9,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.4",
        repo_url="https://github.com/neotales/rs-x509",
        package_registry="crates.io",
        package_name="neotales-x509",
        pub_date="2026-11-19",
        updated_date="2026-12-04",
        tagline="X.509 DER/PEM codecs, OpenSSH keypair conversion, and RFC 6187 SSH certificate codecs.",
        tags=("rust", "rs-x509", "x509", "ssh", "certificates", "pki"),
    ),
    RepoMeta(
        slug="rs-ssh",
        order=10,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.3",
        repo_url="https://github.com/neotales/rs-ssh",
        package_registry="crates.io",
        package_name="neotales-ssh",
        pub_date="2026-11-19",
        updated_date="2026-12-04",
        tagline="Pure-Rust SSH-2 client/server, post-quantum KEX, -L/-R tunnels, and rooted SFTP/SCP.",
        tags=("rust", "rs-ssh", "ssh", "sftp", "scp", "security"),
    ),
    RepoMeta(
        slug="rs-args",
        order=11,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.1",
        repo_url="https://github.com/neotales/rs-args",
        package_registry="crates.io",
        package_name="neotales-args",
        pub_date="2026-11-20",
        updated_date="2026-11-20",
        tagline="Literal argv splitting and cross-platform joining with zero shell evaluation.",
        tags=("rust", "rs-args", "argv", "cli", "process"),
    ),
    RepoMeta(
        slug="rs-dotenv",
        order=12,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.1",
        repo_url="https://github.com/neotales/rs-dotenv",
        package_registry="crates.io",
        package_name="neotales-dotenv",
        pub_date="2026-11-19",
        updated_date="2026-11-20",
        tagline="Lossless, zero-I/O dotenv parser, editor, and serializer.",
        tags=("rust", "rs-dotenv", "dotenv", "configuration", "parser"),
    ),
    RepoMeta(
        slug="rs-env",
        order=13,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="Rust",
        version="0.0.0-alpha.1",
        repo_url="https://github.com/neotales/rs-env",
        package_registry="crates.io",
        package_name="neotales-env",
        pub_date="2026-11-19",
        updated_date="2026-11-20",
        tagline="Scoped environment interpolation and PATH composition without global process mutation.",
        tags=("rust", "rs-env", "environment", "interpolation", "path"),
    ),
    RepoMeta(
        slug="js-lib",
        order=14,
        entity_kind="library",
        route_base="/libraries",
        include_packages=True,
        language="TypeScript / JS",
        version="0.0.0",
        repo_url="https://github.com/neotales/js-lib",
        package_registry="JSR & npm",
        package_name="19 @neotales/* packages",
        pub_date="2026-11-10",
        updated_date="2026-11-20",
        tagline="19 cross-runtime TypeScript/JavaScript packages published on JSR and npm under @neotales/*.",
        tags=("javascript", "typescript", "bun", "deno", "node", "vaeljs", "workerd", "quickjs"),
    ),
)


@dataclass
class DocTarget:
    """Resolved output target for a single upstream Markdown document."""

    repo: RepoMeta
    source_path: str
    abs_source: Path
    out_rel: str
    astro_slug: str
    doc_kind: str
    section_label: str
    page_order: int
    package_name: str
    version: str


@dataclass
class RepoStats:
    """Per-repo generation counts for summary reporting."""

    slug: str
    entity_kind: str
    overviews: int = 0
    guides: int = 0
    packages: int = 0
    missing_root: bool = False

    @property
    def total(self) -> int:
        return self.overviews + self.guides + self.packages


_FENCE_OPEN_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
_FENCE_CLOSE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*$")
_H1_ATX_RE = re.compile(r"^#\s+(.+?)\s*#*\s*$")
_REF_DEF_RE = re.compile(r"^(\s{0,3}\[[^\]]+\]:\s*)(<[^>]+>|\S+)(.*)$")


def slugify_segment(raw: str) -> str:
    """Convert a path segment into lowercase kebab-case."""
    cleaned = re.sub(r"[^a-z0-9-]+", "-", raw.strip().lower())
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-")
    return cleaned or "index"


def slugify_relative_md(rel_md: str) -> str:
    """Slugify a nested relative markdown path (e.g. `reviews/spec_coverage.md`)."""
    parts = [p for p in rel_md.split("/") if p]
    if not parts:
        return "overview"
    if parts[-1].lower() == "readme.md":
        if len(parts) == 1:
            return "overview"
        dir_parts = [slugify_segment(p) for p in parts[:-1]]
        return "/".join([*dir_parts, "overview"])
    stem = parts[-1][:-3] if parts[-1].lower().endswith(".md") else parts[-1]
    slug_parts = [slugify_segment(p) for p in parts[:-1]] + [slugify_segment(stem)]
    return "/".join(slug_parts)


def readable_title_from_slug(raw: str) -> str:
    """Turn a file stem or directory name into a readable fallback title."""
    stem = raw.rsplit("/", 1)[-1]
    if stem.lower().endswith(".md"):
        stem = stem[:-3]
    words = [w for w in re.split(r"[-_]+", stem) if w]
    return " ".join(w.capitalize() for w in words) if words else raw


def detect_git_branch(repo_dir: Path) -> str:
    """Detect the checked-out branch of a repository, falling back to `dev`."""
    if not (repo_dir / ".git").exists():
        return "dev"
    try:
        res = subprocess.run(
            ["git", "-C", str(repo_dir), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        branch = res.stdout.strip()
        if res.returncode == 0 and branch and branch != "HEAD":
            return branch
        sym_head = subprocess.run(
            ["git", "-C", str(repo_dir), "symbolic-ref", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if sym_head.returncode == 0 and sym_head.stdout.strip():
            return sym_head.stdout.strip()
        sym = subprocess.run(
            ["git", "-C", str(repo_dir), "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        remote_head = sym.stdout.strip()
        if sym.returncode == 0 and remote_head:
            return remote_head.removeprefix("origin/")
    except (OSError, subprocess.SubprocessError):
        pass
    return "dev"


def clone_or_pull_repos(src_dir: Path) -> None:
    """Shallow-clone missing repositories or fast-forward pull existing ones."""
    src_dir.mkdir(parents=True, exist_ok=True)
    for meta in REPOS:
        target = src_dir / meta.slug
        if (target / ".git").exists():
            print(f"[sync] pulling {meta.slug}...", file=sys.stderr)
            subprocess.run(
                ["git", "-C", str(target), "pull", "--ff-only"],
                check=True,
            )
        else:
            if target.exists() and any(target.iterdir()):
                raise RuntimeError(
                    f"Target directory {target} exists and is non-empty without .git"
                )
            remote_url = f"git@github.com:neotales/{meta.slug}.git"
            print(f"[sync] cloning {remote_url}...", file=sys.stderr)
            subprocess.run(
                ["git", "clone", "--depth=1", remote_url, str(target)],
                check=True,
            )


def read_workspace_version(repo_dir: Path) -> str | None:
    """Read `[workspace.package].version` from a root Cargo.toml if present."""
    cargo_toml = repo_dir / "Cargo.toml"
    if not cargo_toml.is_file():
        return None
    try:
        data = tomllib.loads(cargo_toml.read_text(encoding="utf-8"))
        ws_pkg = data.get("workspace", {}).get("package", {})
        ver = ws_pkg.get("version")
        return ver if isinstance(ver, str) and ver else None
    except (OSError, tomllib.TOMLDecodeError):
        return None


def read_rust_crate_meta(
    crate_dir: Path,
    workspace_version: str | None,
    fallback_pkg: str,
    fallback_ver: str,
) -> tuple[str, str]:
    """Extract crate `(name, version)` from Cargo.toml when available."""
    cargo_toml = crate_dir / "Cargo.toml"
    if not cargo_toml.is_file():
        return fallback_pkg, fallback_ver
    try:
        data = tomllib.loads(cargo_toml.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return fallback_pkg, fallback_ver
    pkg = data.get("package", {})
    name = pkg.get("name")
    pkg_name = name if isinstance(name, str) and name else fallback_pkg
    raw_ver = pkg.get("version")
    if isinstance(raw_ver, str) and raw_ver:
        return pkg_name, raw_ver
    if isinstance(raw_ver, dict) and raw_ver.get("workspace") and workspace_version:
        return pkg_name, workspace_version
    return pkg_name, fallback_ver


def read_js_package_meta(pkg_dir: Path, pkg_slug: str, fallback_ver: str) -> tuple[str, str]:
    """Extract JS `(name, version)` from jsr.json, deno.json, or package.json."""
    default_name = f"@neotales/{pkg_slug}"
    for filename in ("jsr.json", "deno.json", "package.json"):
        manifest = pkg_dir / filename
        if not manifest.is_file():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        name = data.get("name")
        version = data.get("version")
        return (
            name if isinstance(name, str) and name else default_name,
            version if isinstance(version, str) and version else fallback_ver,
        )
    return default_name, fallback_ver


def discover_repo_docs(
    repo_dir: Path,
    meta: RepoMeta,
) -> tuple[list[DocTarget], dict[str, str], bool]:
    """Discover all Markdown targets and build the intra-repo route lookup table."""
    root_readme = repo_dir / "README.md"
    if not root_readme.is_file():
        return [], {}, True

    targets: list[DocTarget] = []
    lookup: dict[str, str] = {}

    # 1. Root README.md
    root_slug = meta.slug
    targets.append(
        DocTarget(
            repo=meta,
            source_path="README.md",
            abs_source=root_readme,
            out_rel=f"{meta.slug}/index.md",
            astro_slug=root_slug,
            doc_kind="overview",
            section_label="Overview",
            page_order=0,
            package_name=meta.package_name,
            version=meta.version,
        )
    )

    # 2. ./docs/**/*.md
    docs_dir = repo_dir / "docs"
    if docs_dir.is_dir():
        doc_files = sorted(
            (p for p in docs_dir.rglob("*.md") if p.is_file()),
            key=lambda p: p.relative_to(repo_dir).as_posix().lower(),
        )
        # Keep docs/README.md first at pageOrder=10
        doc_files.sort(
            key=lambda p: (
                0 if p.relative_to(repo_dir).as_posix() == "docs/README.md" else 1,
                p.relative_to(repo_dir).as_posix().lower(),
            )
        )
        next_guide_order = 11
        for md_file in doc_files:
            rel_posix = md_file.relative_to(repo_dir).as_posix()
            rel_inside_docs = md_file.relative_to(docs_dir).as_posix()
            if rel_posix == "docs/README.md":
                slugified_sub = "overview"
                page_order = 10
            else:
                slugified_sub = slugify_relative_md(rel_inside_docs)
                page_order = next_guide_order
                next_guide_order += 1

            astro_slug = f"{meta.slug}/docs/{slugified_sub}"
            out_rel = f"{astro_slug}.md"
            targets.append(
                DocTarget(
                    repo=meta,
                    source_path=rel_posix,
                    abs_source=md_file,
                    out_rel=out_rel,
                    astro_slug=astro_slug,
                    doc_kind="guide",
                    section_label="Guides",
                    page_order=page_order,
                    package_name=meta.package_name,
                    version=meta.version,
                )
            )

    # 3. Public workspace crate / package READMEs (libraries only)
    if meta.include_packages:
        if meta.slug == "js-lib":
            pkg_order = 100
            for group in ("std", "os"):
                jsr_group = repo_dir / group / "jsr"
                if not jsr_group.is_dir():
                    continue
                pkg_readmes = sorted(
                    (
                        p
                        for p in jsr_group.iterdir()
                        if p.is_dir() and (p / "README.md").is_file()
                    ),
                    key=lambda p: p.name.lower(),
                )
                for pkg_dir in pkg_readmes:
                    pkg_name_raw = pkg_dir.name
                    pkg_slug = slugify_segment(pkg_name_raw)
                    rel_posix = (pkg_dir / "README.md").relative_to(repo_dir).as_posix()
                    astro_slug = f"js-lib/{group}/{pkg_slug}"
                    out_rel = f"{astro_slug}.md"
                    pkg_name, pkg_ver = read_js_package_meta(pkg_dir, pkg_name_raw, meta.version)
                    targets.append(
                        DocTarget(
                            repo=meta,
                            source_path=rel_posix,
                            abs_source=pkg_dir / "README.md",
                            out_rel=out_rel,
                            astro_slug=astro_slug,
                            doc_kind="package",
                            section_label="Packages",
                            page_order=pkg_order,
                            package_name=pkg_name,
                            version=pkg_ver,
                        )
                    )
                    pkg_order += 1

                    # Map both jsr/ and npm/ relative paths to the deduplicated route
                    route = f"{meta.route_base}/{astro_slug}"
                    for variant in ("jsr", "npm"):
                        lookup[f"{group}/{variant}/{pkg_name_raw}/README.md"] = route
                        lookup[f"{group}/{variant}/{pkg_name_raw}"] = route
        else:
            ws_version = read_workspace_version(repo_dir)
            crate_readmes: list[Path] = []
            for readme_path in sorted(
                repo_dir.rglob("README.md"),
                key=lambda p: p.relative_to(repo_dir).as_posix().lower(),
            ):
                rel = readme_path.relative_to(repo_dir)
                if rel.as_posix() == "README.md":
                    continue
                dir_parts = rel.parts[:-1]
                if any(
                    part.lower() in EXCLUDED_DIRS or part.startswith(".")
                    for part in dir_parts
                ):
                    continue
                crate_readmes.append(readme_path)

            for idx, readme_path in enumerate(crate_readmes):
                rel = readme_path.relative_to(repo_dir)
                dir_parts = [slugify_segment(p) for p in rel.parts[:-1]]
                astro_slug = f"{meta.slug}/{'/'.join(dir_parts)}"
                out_rel = f"{astro_slug}.md"
                fallback_name = rel.parts[-2]
                pkg_name, pkg_ver = read_rust_crate_meta(
                    readme_path.parent,
                    ws_version,
                    fallback_name,
                    meta.version,
                )
                targets.append(
                    DocTarget(
                        repo=meta,
                        source_path=rel.as_posix(),
                        abs_source=readme_path,
                        out_rel=out_rel,
                        astro_slug=astro_slug,
                        doc_kind="package",
                        section_label="Crates",
                        page_order=100 + idx,
                        package_name=pkg_name,
                        version=pkg_ver,
                    )
                )

    for target in targets:
        route = f"{meta.route_base}/{target.astro_slug}"
        lookup[target.source_path] = route
        if target.source_path == "README.md":
            lookup[""] = route
            lookup["."] = route
        elif target.source_path.endswith("/README.md"):
            lookup[target.source_path[: -len("/README.md")]] = route

    return targets, lookup, False


def strip_leading_frontmatter(text: str) -> str:
    """Remove leading YAML frontmatter (`--- ... ---`) if present."""
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            return "".join(lines[idx + 1 :]).lstrip("\r\n")
    return text


def clean_inline_markdown(text: str) -> str:
    """Strip inline Markdown/HTML formatting to plain text."""
    # Replace Markdown images with alt text
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    # Replace Markdown inline links with link text
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    # Replace Markdown reference links
    text = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", text)
    # Remove HTML tags
    text = re.sub(r"<[^>]+>", "", text)
    # Remove backticks and emphasis markers while keeping identifier underscores
    text = text.replace("`", "")
    text = re.sub(r"(?<!\w)__([^_\n]+)__(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)_([^_\n]+)_(?!\w)", r"\1", text)
    text = re.sub(r"(\*\*|\*|~~)", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def is_badge_or_html_line(stripped: str) -> bool:
    """Return True if a line consists solely of HTML markup or Markdown badges."""
    if not stripped:
        return True
    if stripped.startswith("<!--") and stripped.endswith("-->"):
        return True
    if re.fullmatch(r"(?:<[^>]+>\s*)+", stripped):
        return True
    # Line made only of [![alt](img)](url) or ![alt](img) badges
    without_badges = re.sub(
        r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)|!\[[^\]]*\]\([^)]*\)|\[!\[[^\]]*\]\[[^\]]*\]\]\[[^\]]*\]",
        "",
        stripped,
    )
    without_badges = re.sub(r"<[^>]+>", "", without_badges).strip()
    return without_badges == ""


def extract_title_and_strip_first_h1(lines: list[str], fallback_title: str) -> tuple[str, list[str]]:
    """Extract first H1 outside code fences and drop ONLY that first H1 line."""
    in_fence = False
    fence_char = ""
    fence_len = 0
    extracted_title: str | None = None
    remove_idx: int | None = None

    for idx, line in enumerate(lines):
        if not in_fence:
            m_open = _FENCE_OPEN_RE.match(line)
            if m_open:
                marker = m_open.group(2)
                info = m_open.group(3)
                if not (marker[0] == "`" and "`" in info):
                    in_fence = True
                    fence_char = marker[0]
                    fence_len = len(marker)
                    continue
            m_h1 = _H1_ATX_RE.match(line)
            if m_h1:
                cleaned = clean_inline_markdown(m_h1.group(1))
                if cleaned:
                    extracted_title = cleaned
                    remove_idx = idx
                    break
        else:
            m_close = _FENCE_CLOSE_RE.match(line)
            if m_close and m_close.group(1)[0] == fence_char and len(m_close.group(1)) >= fence_len:
                in_fence = False

    if remove_idx is not None:
        new_lines = lines[:remove_idx] + lines[remove_idx + 1 :]
        # Trim leading blank lines left right after removing the H1
        while new_lines and not new_lines[0].strip():
            new_lines.pop(0)
        return extracted_title or fallback_title, new_lines
    return fallback_title, lines


def extract_description(lines: list[str], fallback: str) -> str:
    """Extract a 1-sentence <=200-char plain-text summary from the first prose paragraph."""
    in_fence = False
    fence_char = ""
    fence_len = 0
    in_html_comment = False
    para_lines: list[str] = []

    for line in lines:
        stripped = line.strip()
        if not in_fence:
            m_open = _FENCE_OPEN_RE.match(line)
            if m_open:
                marker = m_open.group(2)
                info = m_open.group(3)
                if not (marker[0] == "`" and "`" in info):
                    if para_lines:
                        break
                    in_fence = True
                    fence_char = marker[0]
                    fence_len = len(marker)
                    continue
        else:
            m_close = _FENCE_CLOSE_RE.match(line)
            if m_close and m_close.group(1)[0] == fence_char and len(m_close.group(1)) >= fence_len:
                in_fence = False
            continue

        if in_html_comment:
            if "-->" in stripped:
                in_html_comment = False
            continue
        if stripped.startswith("<!--"):
            if "-->" not in stripped:
                in_html_comment = True
            continue

        if not stripped:
            if para_lines:
                break
            continue

        # Skip headings, rules, tables, lists, blockquotes, badges, HTML blocks before paragraph starts
        if (
            stripped.startswith("#")
            or re.fullmatch(r"[-*_]{3,}", stripped)
            or stripped.startswith("|")
            or is_badge_or_html_line(stripped)
        ):
            if para_lines:
                break
            continue

        if not para_lines and (
            stripped.startswith(">")
            or re.match(r"^[-*+]\s+", stripped)
            or re.match(r"^\d+[.)]\s+", stripped)
            or re.match(r"^\[[^\]]+\]:\s*", stripped)
        ):
            continue

        para_lines.append(stripped)

    if not para_lines:
        return fallback

    cleaned = clean_inline_markdown(" ".join(para_lines))
    if len(cleaned) < 10:
        return fallback

    # Take first sentence if clearly terminated
    sentence_match = re.match(r"^(.+?[.!?])(?:\s+|$)", cleaned)
    sentence = sentence_match.group(1).strip() if sentence_match else cleaned
    if len(sentence) < 20 and len(cleaned) > len(sentence):
        sentence = cleaned

    if len(sentence) > 200:
        truncated = sentence[:197].rsplit(" ", 1)[0].rstrip(",;:-")
        return f"{truncated}..."
    return sentence


def normalize_shiki_lang(raw_info: str) -> str:
    """Normalize a code-fence info string to a known safe Shiki language."""
    stripped = raw_info.strip()
    if not stripped:
        return ""
    tokens = stripped.split(None, 1)
    lang_raw = tokens[0].split(",", 1)[0].lower()
    tail = f" {tokens[1]}" if len(tokens) > 1 else ""

    if lang_raw in SHIKI_LANG_MAP:
        mapped = SHIKI_LANG_MAP[lang_raw]
    elif lang_raw in ALLOWED_SHIKI_LANGS:
        mapped = lang_raw
    else:
        mapped = "txt"
    return f"{mapped}{tail}"


def rewrite_relative_url(
    raw_url: str,
    source_dir: str,
    repo_dir: Path,
    meta: RepoMeta,
    branch: str,
    lookup: dict[str, str],
    is_image: bool,
) -> str:
    """Rewrite a relative Markdown URL to an internal route, GitHub blob/tree, or raw image."""
    url = raw_url.strip()
    wrapped = url.startswith("<") and url.endswith(">")
    if wrapped:
        url = url[1:-1].strip()

    if not url or url.startswith("#"):
        return raw_url

    lower = url.lower()
    if lower.startswith(("http://", "https://", "mailto:", "tel:", "data:", "//")):
        return raw_url
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url):
        return raw_url
    if url.startswith(("/libraries/", "/products/")):
        return raw_url

    path_and_query, sep, anchor = url.partition("#")
    path_only = path_and_query.split("?", 1)[0]
    had_trailing_slash = path_only.endswith("/") and path_only != "/"

    if path_only.startswith("/"):
        joined = path_only.lstrip("/")
    elif source_dir:
        joined = f"{source_dir}/{path_only}" if path_only else source_dir
    else:
        joined = path_only

    norm = posixpath.normpath(joined) if joined else ""
    if norm == ".":
        norm = ""

    anchor_suffix = f"#{anchor}" if sep else ""

    if norm == ".." or norm.startswith("../"):
        cleaned = re.sub(r"^(?:\.\./)+", "", norm)
        if cleaned in ("", ".."):
            rewritten = f"https://github.com/neotales/{meta.slug}/tree/{branch}{anchor_suffix}"
            return f"<{rewritten}>" if wrapped else rewritten
        norm = cleaned

    if is_image:
        if not norm:
            return raw_url
        rewritten = f"https://raw.githubusercontent.com/neotales/{meta.slug}/{branch}/{norm}{anchor_suffix}"
        return f"<{rewritten}>" if wrapped else rewritten

    # Check internal synced doc lookup
    candidate_keys = [norm]
    if norm.endswith("/"):
        candidate_keys.append(norm.rstrip("/"))
    for key in candidate_keys:
        if key in lookup:
            rewritten = f"{lookup[key]}{anchor_suffix}"
            return f"<{rewritten}>" if wrapped else rewritten

    # Otherwise rewrite to GitHub tree/blob
    is_dir = had_trailing_slash or (norm != "" and (repo_dir / norm).is_dir())
    if is_dir:
        suffix_slash = "/" if had_trailing_slash and norm else ""
        rewritten = (
            f"https://github.com/neotales/{meta.slug}/tree/{branch}/{norm}{suffix_slash}{anchor_suffix}"
            if norm
            else f"https://github.com/neotales/{meta.slug}/tree/{branch}{anchor_suffix}"
        )
    else:
        rewritten = f"https://github.com/neotales/{meta.slug}/blob/{branch}/{norm}{anchor_suffix}"
    return f"<{rewritten}>" if wrapped else rewritten


def _find_matching_bracket(text: str, open_idx: int) -> int | None:
    """Find the matching `]` for `[` at `open_idx`, respecting escapes and code spans."""
    depth = 0
    i = open_idx
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "`":
            ticks = 1
            while i + ticks < n and text[i + ticks] == "`":
                ticks += 1
            end = text.find("`" * ticks, i + ticks)
            if end != -1:
                i = end + ticks
                continue
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return None


def _parse_paren_destination(text: str, open_paren_idx: int) -> tuple[str, str, int] | None:
    """Parse `(url optional_title)` starting at `(`, returning `(url, tail, close_idx)`."""
    n = len(text)
    i = open_paren_idx + 1
    while i < n and text[i].isspace():
        i += 1
    if i >= n:
        return None

    if text[i] == "<":
        end_angle = i + 1
        while end_angle < n:
            if text[end_angle] == "\\" and end_angle + 1 < n:
                end_angle += 2
                continue
            if text[end_angle] == ">":
                break
            end_angle += 1
        if end_angle >= n:
            return None
        url = text[i : end_angle + 1]
        cursor = end_angle + 1
    else:
        url_start = i
        paren_depth = 0
        while i < n:
            ch = text[i]
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "(":
                paren_depth += 1
            elif ch == ")":
                if paren_depth == 0:
                    break
                paren_depth -= 1
            elif ch.isspace():
                break
            i += 1
        url = text[url_start:i]
        cursor = i

    if not url:
        return None

    tail_start = cursor
    in_quote: str | None = None
    paren_depth = 0
    while cursor < n:
        ch = text[cursor]
        if ch == "\\" and cursor + 1 < n:
            cursor += 2
            continue
        if in_quote is not None:
            if ch == in_quote:
                in_quote = None
        else:
            if ch in ('"', "'"):
                in_quote = ch
            elif ch == "(":
                paren_depth += 1
            elif ch == ")":
                if paren_depth == 0:
                    return url, text[tail_start:cursor], cursor
                paren_depth -= 1
        cursor += 1
    return None


def rewrite_inline_markdown_links(
    line: str,
    source_dir: str,
    repo_dir: Path,
    meta: RepoMeta,
    branch: str,
    lookup: dict[str, str],
) -> str:
    """Rewrite Markdown links & images on a single line outside inline code spans."""
    out: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch == "\\" and i + 1 < n:
            out.append(line[i : i + 2])
            i += 2
            continue
        if ch == "`":
            ticks = 1
            while i + ticks < n and line[i + ticks] == "`":
                ticks += 1
            end = line.find("`" * ticks, i + ticks)
            if end != -1:
                out.append(line[i : end + ticks])
                i = end + ticks
                continue

        is_image = ch == "!" and i + 1 < n and line[i + 1] == "["
        if is_image or ch == "[":
            bracket_start = i + 1 if is_image else i
            close_bracket = _find_matching_bracket(line, bracket_start)
            if close_bracket is not None and close_bracket + 1 < n and line[close_bracket + 1] == "(":
                parsed = _parse_paren_destination(line, close_bracket + 1)
                if parsed is not None:
                    raw_url, tail, close_paren = parsed
                    inner = line[bracket_start + 1 : close_bracket]
                    rewritten_inner = rewrite_inline_markdown_links(
                        inner, source_dir, repo_dir, meta, branch, lookup
                    )
                    rewritten_url = rewrite_relative_url(
                        raw_url, source_dir, repo_dir, meta, branch, lookup, is_image=is_image
                    )
                    prefix = "![" if is_image else "["
                    out.append(f"{prefix}{rewritten_inner}]({rewritten_url}{tail})")
                    i = close_paren + 1
                    continue

        out.append(ch)
        i += 1

    return "".join(out)


def transform_markdown_body(
    lines: list[str],
    source_dir: str,
    repo_dir: Path,
    meta: RepoMeta,
    branch: str,
    lookup: dict[str, str],
) -> str:
    """Normalize code fences, demote secondary H1s, and rewrite relative links outside fences."""
    transformed: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    prev_text_outside_fence = False

    for line in lines:
        if not in_fence:
            m_open = _FENCE_OPEN_RE.match(line)
            if m_open:
                indent, marker, info = m_open.group(1), m_open.group(2), m_open.group(3)
                if not (marker[0] == "`" and "`" in info):
                    in_fence = True
                    fence_char = marker[0]
                    fence_len = len(marker)
                    norm_info = normalize_shiki_lang(info)
                    transformed.append(f"{indent}{marker}{norm_info}")
                    prev_text_outside_fence = False
                    continue

            if prev_text_outside_fence and re.match(r"^ {0,3}=+\s*$", line):
                transformed.append("---")
                prev_text_outside_fence = False
                continue

            m_h1 = re.match(r"^( {0,3})#(\s+.*)$", line)
            if m_h1:
                line = f"{m_h1.group(1)}##{m_h1.group(2)}"
                prev_text_outside_fence = False
            else:
                prev_text_outside_fence = bool(
                    line.strip()
                    and not re.match(r"^ {0,3}(?:#{1,6}(?:\s|$)|>|[-*_]{3,}\s*$)", line)
                )

            m_ref = _REF_DEF_RE.match(line)
            if m_ref:
                prefix, raw_url, suffix = m_ref.group(1), m_ref.group(2), m_ref.group(3)
                rewritten_url = rewrite_relative_url(
                    raw_url, source_dir, repo_dir, meta, branch, lookup, is_image=False
                )
                transformed.append(f"{prefix}{rewritten_url}{suffix}")
                prev_text_outside_fence = False
                continue

            transformed.append(
                rewrite_inline_markdown_links(line, source_dir, repo_dir, meta, branch, lookup)
            )
        else:
            m_close = _FENCE_CLOSE_RE.match(line)
            if m_close and m_close.group(1)[0] == fence_char and len(m_close.group(1)) >= fence_len:
                in_fence = False
            transformed.append(line)
            prev_text_outside_fence = False

    body = "\n".join(transformed).strip()
    return f"{body}\n" if body else ""


def format_frontmatter(
    *,
    title: str,
    description: str,
    target: DocTarget,
    source_url: str,
) -> str:
    """Render properly YAML-quoted Astro content-collection frontmatter."""
    meta = target.repo
    q = lambda value: json.dumps(value, ensure_ascii=False)
    lines = [
        "---",
        f"title: {q(title)}",
        f"description: {q(description)}",
        f"library: {q(meta.slug)}",
        f"librarySlug: {q(meta.slug)}",
        f"entityKind: {q(meta.entity_kind)}",
        f"routeBase: {q(meta.route_base)}",
        f"docKind: {q(target.doc_kind)}",
        f"sectionLabel: {q(target.section_label)}",
        f"sourcePath: {q(target.source_path)}",
        f"sourceUrl: {q(source_url)}",
        f"language: {q(meta.language)}",
        f"version: {q(target.version)}",
        f"order: {meta.order}",
        f"pageOrder: {target.page_order}",
        f"pubDate: {meta.pub_date}",
        f"updatedDate: {meta.updated_date}",
        f"repoUrl: {q(meta.repo_url)}",
        f"packageRegistry: {q(meta.package_registry)}",
        f"packageName: {q(target.package_name)}",
        f"tags: {json.dumps(list(meta.tags), ensure_ascii=False)}",
        "---",
    ]
    return "\n".join(lines)


def render_doc(
    target: DocTarget,
    repo_dir: Path,
    branch: str,
    lookup: dict[str, str],
) -> str:
    """Clean, rewrite, and format a single Markdown document with frontmatter."""
    raw = target.abs_source.read_text(encoding="utf-8")
    stripped = strip_leading_frontmatter(raw)
    lines = stripped.splitlines()

    if target.doc_kind == "overview":
        fallback_title = target.repo.slug
    elif target.doc_kind == "package":
        fallback_title = target.package_name
    else:
        fallback_title = readable_title_from_slug(target.source_path)

    title, body_lines = extract_title_and_strip_first_h1(lines, fallback_title)
    description = extract_description(body_lines, target.repo.tagline)

    source_dir = posixpath.dirname(target.source_path)
    body = transform_markdown_body(body_lines, source_dir, repo_dir, target.repo, branch, lookup)
    source_url = f"https://github.com/neotales/{target.repo.slug}/blob/{branch}/{target.source_path}"

    frontmatter = format_frontmatter(
        title=title,
        description=description,
        target=target,
        source_url=source_url,
    )
    return f"{frontmatter}\n\n{body}" if body else f"{frontmatter}\n"


def print_summary_table(stats_list: list[RepoStats]) -> None:
    """Print a concise per-repo summary table to stdout."""
    header = (
        f"{'Repo':<15} {'Kind':<8} {'Overview':>8} {'Guides':>8} {'Packages':>8} {'Total':>7}  Status"
    )
    print(header)
    print("-" * len(header))
    totals = [0, 0, 0, 0]
    for st in stats_list:
        status = "MISSING README.md" if st.missing_root else "ok"
        print(
            f"{st.slug:<15} {st.entity_kind:<8} {st.overviews:>8} {st.guides:>8} "
            f"{st.packages:>8} {st.total:>7}  {status}"
        )
        totals[0] += st.overviews
        totals[1] += st.guides
        totals[2] += st.packages
        totals[3] += st.total
    print("-" * len(header))
    print(
        f"{'TOTAL':<15} {'':<8} {totals[0]:>8} {totals[1]:>8} {totals[2]:>8} {totals[3]:>7}"
    )


def sync_all(src_dir: Path, out_dir: Path, do_clone: bool) -> int:
    """Run the full documentation sync across all configured repositories."""
    if do_clone:
        clone_or_pull_repos(src_dir)
    elif not src_dir.is_dir():
        print(f"Error: source directory does not exist: {src_dir}", file=sys.stderr)
        return 1

    # Cleanly wipe & recreate destination directory so stale files never linger
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    stats_list: list[RepoStats] = []
    missing_repos: list[str] = []

    for meta in REPOS:
        repo_dir = src_dir / meta.slug
        st = RepoStats(slug=meta.slug, entity_kind=meta.entity_kind)
        targets, lookup, missing_root = discover_repo_docs(repo_dir, meta)
        if missing_root:
            st.missing_root = True
            missing_repos.append(meta.slug)
            stats_list.append(st)
            continue

        branch = detect_git_branch(repo_dir)
        for target in targets:
            rendered = render_doc(target, repo_dir, branch, lookup)
            dest_path = out_dir / target.out_rel
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            dest_path.write_text(rendered, encoding="utf-8")

            if target.doc_kind == "overview":
                st.overviews += 1
            elif target.doc_kind == "guide":
                st.guides += 1
            else:
                st.packages += 1

        stats_list.append(st)

    print_summary_table(stats_list)
    if missing_repos:
        print(
            f"\nError: missing root README.md for {len(missing_repos)} repo(s): "
            + ", ".join(missing_repos),
            file=sys.stderr,
        )
        return 1
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Sync Neotales library and product Markdown docs into Astro content collections."
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=Path("/home/dev/work/tmp/neotales-site/repo-docs-src"),
        help="Directory containing cloned <repo>/ checkouts (default: %(default)s)",
    )
    parser.add_argument(
        "--clone",
        action="store_true",
        help="Shallow-clone missing repos or git pull --ff-only existing repos into --src before syncing.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=repo_root / "src" / "content" / "docs",
        help="Destination docs content directory (default: %(default)s)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint."""
    args = parse_args(argv)
    return sync_all(args.src.resolve(), args.out.resolve(), args.clone)


if __name__ == "__main__":
    raise SystemExit(main())
