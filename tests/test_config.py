from pathlib import Path

import pytest

from windows_auto_iso.config import ConfigError, load_config, validate_config


ROOT = Path(__file__).resolve().parents[1]


def test_example_config_is_valid():
    config = load_config(ROOT / "config" / "windows11-pro-refurb.yml")
    assert config.image_name == "Windows 11 Pro"
    assert config.disk_number == 0
    assert config.confirmation_text == "FORMAT"


def test_client_config_is_valid():
    config = load_config(ROOT / "config" / "windows11-pro-client.yml")
    assert config.data["postinstall"]["sysprep_for_customer"] is True


def test_autologon_requires_password():
    data = load_config(ROOT / "config" / "windows11-pro-refurb.yml").data
    data = {key: dict(value) for key, value in data.items()}
    data["user"]["password"] = ""
    data["user"]["autologon"] = True
    with pytest.raises(ConfigError, match="user.password is required"):
        validate_config(data)
