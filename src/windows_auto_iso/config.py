from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class BuildConfig:
    data: dict[str, Any]

    @property
    def image_name(self) -> str:
        return str(self.data["windows"]["image_name"])

    @property
    def disk_number(self) -> int:
        return int(self.data["install"]["disk_number"])

    @property
    def confirmation_text(self) -> str:
        return str(self.data["confirmation"]["required_text"])


def load_config(path: Path) -> BuildConfig:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    validate_config(data)
    return BuildConfig(data=data)


def validate_config(data: dict[str, Any]) -> None:
    required_sections = ["windows", "install", "user", "oobe", "postinstall", "confirmation"]
    for section in required_sections:
        if section not in data or not isinstance(data[section], dict):
            raise ConfigError(f"Missing required section: {section}")

    required_values = [
        ("windows", "image_name"),
        ("windows", "install_product_key"),
        ("windows", "locale"),
        ("windows", "keyboard_default"),
        ("windows", "keyboard_alternatives"),
        ("windows", "timezone"),
        ("windows", "hostname_prefix"),
        ("install", "disk_number"),
        ("install", "wipe_disk"),
        ("install", "partition_layout"),
        ("install", "install_to_partition"),
        ("user", "name"),
        ("confirmation", "required_text"),
        ("confirmation", "warning_title"),
        ("confirmation", "warning_lines"),
    ]
    for section, key in required_values:
        if key not in data[section]:
            raise ConfigError(f"Missing required value: {section}.{key}")

    if data["install"]["partition_layout"] != "uefi_gpt":
        raise ConfigError("Only install.partition_layout=uefi_gpt is supported for Windows 11")

    if not isinstance(data["windows"]["keyboard_alternatives"], list):
        raise ConfigError("windows.keyboard_alternatives must be a list")

    if data["install"]["wipe_disk"] is not True:
        raise ConfigError("This builder expects install.wipe_disk=true; use another profile for non-destructive installs")

    confirmation_text = str(data["confirmation"]["required_text"])
    if not confirmation_text or any(char.isspace() for char in confirmation_text):
        raise ConfigError("confirmation.required_text must be a single non-empty word")

    password = str(data["user"].get("password", ""))
    if data["user"].get("autologon") is True and not password:
        raise ConfigError("user.password is required when user.autologon=true")

    pro_generic_key = "VK7JG-NPHTM-C97JM-9MPGT-3V66T"
    if str(data["windows"]["install_product_key"]) != pro_generic_key:
        raise ConfigError("windows.install_product_key must be the public generic Windows Pro install key")
