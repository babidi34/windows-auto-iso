from __future__ import annotations

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from .config import BuildConfig


def render_templates(config: BuildConfig, templates_dir: Path, output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    env = Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(enabled_extensions=("xml",)),
        keep_trailing_newline=True,
    )

    rendered = {
        "autounattend": ("autounattend.xml.j2", output_dir / "autounattend.xml"),
        "confirm_cmd": ("confirm-format.cmd.j2", output_dir / "confirm-format.cmd"),
        "winpeshl": ("winpeshl.ini.j2", output_dir / "winpeshl.ini"),
        "postinstall": ("postinstall.ps1.j2", output_dir / "postinstall.ps1"),
        "setupcomplete": ("SetupComplete.cmd.j2", output_dir / "SetupComplete.cmd"),
    }

    template_data = dict(config.data)
    keyboards = [config.data["windows"]["keyboard_default"], *config.data["windows"].get("keyboard_alternatives", [])]
    template_data["windows"] = dict(config.data["windows"], keyboard_list=";".join(keyboards))

    for _, (template_name, destination) in rendered.items():
        template = env.get_template(template_name)
        destination.write_text(template.render(**template_data), encoding="utf-8", newline="\n")

    return {key: path for key, (_, path) in rendered.items()}
