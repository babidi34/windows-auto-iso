from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


class ToolError(RuntimeError):
    pass


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise ToolError(f"Required tool not found in PATH: {name}")
    return path


def run(command: list[str], dry_run: bool = False) -> None:
    printable = " ".join(command)
    if dry_run:
        print(f"DRY-RUN: {printable}")
        return
    subprocess.run(command, check=True)


def extract_iso(source_iso: Path, iso_root: Path, dry_run: bool = False) -> None:
    require_tool("7z")
    iso_root.mkdir(parents=True, exist_ok=True)
    run(["7z", "x", "-y", f"-o{iso_root}", str(source_iso)], dry_run=dry_run)


def patch_boot_wim(boot_wim: Path, confirm_cmd: Path, winpeshl_ini: Path, dry_run: bool = False) -> None:
    require_tool("wimlib-imagex")
    commands_file = boot_wim.parent / "wim-update.txt"
    commands = "\n".join(
        [
            f"add {confirm_cmd} /confirm-format.cmd",
            f"add {winpeshl_ini} /Windows/System32/winpeshl.ini",
        ]
    ) + "\n"
    commands_file.write_text(commands, encoding="utf-8")
    command = ["wimlib-imagex", "update", str(boot_wim), "2"]
    if dry_run:
        run(command, dry_run=True)
        return
    subprocess.run(command, input=commands, text=True, check=True)


def inject_setup_files(
    iso_root: Path,
    autounattend: Path,
    postinstall: Path,
    setupcomplete: Path,
) -> None:
    scripts_dir = iso_root / "sources" / "$OEM$" / "$$" / "Setup" / "Scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(autounattend, iso_root / "autounattend.xml")
    shutil.copy2(postinstall, scripts_dir / "postinstall.ps1")
    shutil.copy2(setupcomplete, scripts_dir / "SetupComplete.cmd")


def rebuild_iso(
    iso_root: Path,
    output_iso: Path,
    volume_id: str = "CCCOMA_X64FRE_FR-FR_DV9",
    dry_run: bool = False,
) -> None:
    require_tool("genisoimage")
    output_iso.parent.mkdir(parents=True, exist_ok=True)
    bios_boot = iso_root / "boot" / "etfsboot.com"
    efi_boot_name = "efisys.bin"
    efi_boot = iso_root / "efi" / "microsoft" / "boot" / efi_boot_name
    if not dry_run:
        for path in (bios_boot, efi_boot):
            if not path.exists():
                raise ToolError(f"Required boot file not found after ISO extraction: {path}")
    run(
        [
            "genisoimage",
            "-iso-level",
            "3",
            "-udf",
            "-allow-limited-size",
            "-J",
            "-joliet-long",
            "-D",
            "-N",
            "-relaxed-filenames",
            "-volid",
            volume_id,
            "-b",
            "boot/etfsboot.com",
            "-no-emul-boot",
            "-boot-load-size",
            "8",
            "-boot-info-table",
            "-eltorito-alt-boot",
            "-e",
            f"efi/microsoft/boot/{efi_boot_name}",
            "-no-emul-boot",
            "-o",
            str(output_iso),
            str(iso_root),
        ],
        dry_run=dry_run,
    )
