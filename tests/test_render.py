from pathlib import Path

from windows_auto_iso.config import load_config
from windows_auto_iso.render import render_templates


ROOT = Path(__file__).resolve().parents[1]


def test_render_outputs_confirmation_and_unattend(tmp_path):
    config = load_config(ROOT / "config" / "windows11-pro-refurb.yml")
    rendered = render_templates(config, ROOT / "templates", tmp_path)

    autounattend = rendered["autounattend"].read_text(encoding="utf-8")
    confirm_cmd = rendered["confirm_cmd"].read_text(encoding="utf-8")
    winpeshl = rendered["winpeshl"].read_text(encoding="utf-8")
    setupcomplete = rendered["setupcomplete"].read_text(encoding="utf-8")

    assert "<WillWipeDisk>true</WillWipeDisk>" in autounattend
    assert "Windows 11 Pro" in autounattend
    assert "VK7JG-NPHTM-C97JM-9MPGT-3V66T" in autounattend
    assert "<WillShowUI>Never</WillShowUI>" in autounattend
    assert "<InputLocale>en-US;fr-FR</InputLocale>" in autounattend
    assert "<ComputerName>*</ComputerName>" in autounattend
    assert "<AutoLogon>" in autounattend
    assert "Atelier123!" in autounattend
    assert "tapez exactement: FORMAT" in confirm_cmd
    assert "%SYSTEMDRIVE%\\confirm-format.cmd" in winpeshl
    assert "postinstall.ps1" in setupcomplete
