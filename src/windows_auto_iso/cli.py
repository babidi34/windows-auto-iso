from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

from .commands import ToolError, extract_iso, inject_setup_files, patch_boot_wim, rebuild_iso
from .config import ConfigError, load_config
from .render import render_templates


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def sha256sum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    work_dir = args.work_dir.resolve()
    rendered_dir = work_dir / "rendered"
    iso_root = work_dir / "iso_root"
    templates_dir = args.templates_dir.resolve()

    if work_dir.exists() and not args.keep_work:
        shutil.rmtree(work_dir)
    rendered = render_templates(config, templates_dir, rendered_dir)

    extract_iso(args.source_iso, iso_root, dry_run=args.dry_run)
    boot_wim = iso_root / "sources" / "boot.wim"
    if not args.dry_run and not boot_wim.exists():
        raise ToolError(f"boot.wim not found after ISO extraction: {boot_wim}")
    patch_boot_wim(boot_wim, rendered["confirm_cmd"], rendered["winpeshl"], dry_run=args.dry_run)
    if not args.dry_run:
        inject_setup_files(iso_root, rendered["autounattend"], rendered["postinstall"], rendered["setupcomplete"])
    rebuild_iso(
        iso_root,
        args.output,
        dry_run=args.dry_run,
    )

    if not args.dry_run:
        print(f"ISO created: {args.output}")
        print(f"SHA256: {sha256sum(args.output)}")
    return 0


def validate(args: argparse.Namespace) -> int:
    load_config(args.config)
    print(f"Config valid: {args.config}")
    return 0


def render(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    rendered = render_templates(config, args.templates_dir.resolve(), args.output_dir.resolve())
    for name, path in rendered.items():
        print(f"{name}: {path}")
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="Build unattended Windows 11 Pro ISO images")
    subparsers = root.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser("validate", help="Validate a YAML profile")
    validate_parser.add_argument("--config", type=Path, required=True)
    validate_parser.set_defaults(func=validate)

    render_parser = subparsers.add_parser("render", help="Render templates only")
    render_parser.add_argument("--config", type=Path, required=True)
    render_parser.add_argument("--templates-dir", type=Path, default=PROJECT_ROOT / "templates")
    render_parser.add_argument("--output-dir", type=Path, default=PROJECT_ROOT / "work" / "rendered")
    render_parser.set_defaults(func=render)

    build_parser = subparsers.add_parser("build", help="Build an ISO from a Microsoft Windows ISO")
    build_parser.add_argument("--config", type=Path, required=True)
    build_parser.add_argument("--source-iso", type=Path, required=True)
    build_parser.add_argument("--output", type=Path, required=True)
    build_parser.add_argument("--templates-dir", type=Path, default=PROJECT_ROOT / "templates")
    build_parser.add_argument("--work-dir", type=Path, default=PROJECT_ROOT / "work")
    build_parser.add_argument("--keep-work", action="store_true")
    build_parser.add_argument("--dry-run", action="store_true")
    build_parser.set_defaults(func=build)

    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return args.func(args)
    except (ConfigError, ToolError, subprocess_error()) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


def subprocess_error():
    import subprocess

    return subprocess.CalledProcessError


if __name__ == "__main__":
    raise SystemExit(main())
