# Windows Auto ISO

![Windows Auto ISO](assets/windows-iso-auto.png)

Build reproducible, unattended Windows 11 Pro ISO images for PC refurbishment workflows.

This project starts from an official Microsoft Windows ISO, injects a generated `autounattend.xml`, adds a mandatory destructive-action confirmation screen, and rebuilds a bootable ISO that can be tested in VirtualBox before use on real machines.

> Safety first: the generated ISO wipes the target disk. The boot flow requires the operator to type `FORMAT` before Windows Setup can start.

## What It Does

| Area | Behavior |
| --- | --- |
| Source ISO | Uses an official Microsoft Windows 11 ISO provided locally by the operator. |
| Edition | Installs Windows 11 Pro. |
| Activation | Uses the public generic Pro install key only to select the edition. It does not activate Windows. |
| Locale | Installs Windows in French (`fr-FR`). |
| Keyboard | Uses QWERTY `en-US` by default and keeps AZERTY `fr-FR` available. |
| Disk layout | Wipes disk `0` and creates a UEFI/GPT Windows layout. |
| Safety prompt | Requires typing `FORMAT` in WinPE before setup starts. |
| Builder | Python CLI with YAML configuration and Jinja2 templates. |
| Test target | VirtualBox helper script for GUI or headless validation. |

## Available Profiles

### Workshop ISO

`config/windows11-pro-refurb.yml`

Use this profile for workshop preparation and validation.

- Creates a temporary local administrator account named `atelier`.
- Enables AutoLogon so the install reaches the Windows desktop automatically.
- Uses the documented temporary password `Atelier123!`.
- Does not run customer sysprep at the end.

This password is intentionally public and non-secret. Do not use this ISO as a customer handoff image.

### Customer ISO

`config/windows11-pro-client.yml`

Use this profile for final customer delivery preparation.

- Disables AutoLogon.
- Runs `sysprep /oobe /generalize /shutdown` at the end of post-install.
- Leaves the machine ready for the customer first-run experience.

## Repository Layout

```text
config/                 YAML build profiles
scripts/                VirtualBox test helper
src/windows_auto_iso/   Python builder CLI
templates/              Jinja2 templates rendered into Windows setup files
tests/                  Pytest coverage for config and rendering
TEST_PLAN.md            Manual and automated validation checklist
```

Local-only directories are intentionally ignored by Git:

```text
iso/                    Official Microsoft ISO input
output/                 Generated ISO images
work/                   Temporary extraction/build workspace
```

## Requirements

Install the Linux tools used to extract, patch, and rebuild Windows ISO images:

```bash
sudo apt install genisoimage wimtools p7zip-full virtualbox python3-venv
```

The builder also works with a normal Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
pip install -r requirements.txt
```

## Prepare The Source ISO

Download a Windows 11 ISO from Microsoft and place it here:

```text
iso/Win11_Official.iso
```

The ISO is not committed to Git. Keep it local.

## Validate The Configuration

```bash
source .venv/bin/activate
pytest
winiso validate --config config/windows11-pro-refurb.yml
winiso validate --config config/windows11-pro-client.yml
```

To inspect the rendered Windows setup files without building an ISO:

```bash
winiso render \
  --config config/windows11-pro-refurb.yml \
  --output-dir work/rendered
```

## Build ISO Images

Workshop image:

```bash
winiso build \
  --config config/windows11-pro-refurb.yml \
  --source-iso iso/Win11_Official.iso \
  --output output/windows11-pro-atelier-auto.iso
```

Customer OOBE image:

```bash
winiso build \
  --config config/windows11-pro-client.yml \
  --source-iso iso/Win11_Official.iso \
  --output output/windows11-pro-client-oobe-auto.iso
```

At the end of each build, the CLI prints the generated ISO path and its SHA256 hash.

## Test In VirtualBox

Start a GUI VM with the workshop ISO:

```bash
scripts/test_virtualbox.sh output/windows11-pro-atelier-auto.iso
```

Start a GUI VM with the customer ISO:

```bash
scripts/test_virtualbox.sh output/windows11-pro-client-oobe-auto.iso
```

Run headless if needed:

```bash
VM_START_TYPE=headless scripts/test_virtualbox.sh output/windows11-pro-client-oobe-auto.iso
```

Expected flow:

1. Press a key only at the first `Press any key to boot from CD or DVD` prompt.
2. Type exactly `FORMAT` at the warning screen.
3. Do not press a key during later reboots.
4. Workshop ISO should finish at the Windows desktop as `atelier`.
5. Customer ISO should finish prepared for OOBE/customer first run.

Clean up the test VM:

```bash
VBoxManage controlvm win11-autoiso-test poweroff || true
VBoxManage unregistervm win11-autoiso-test --delete
rm -rf work
```

## Safety Model

The ISO intentionally performs destructive disk operations. The safety layers are:

- The Windows boot prompt is preserved, so setup reboots continue from disk unless the operator presses a key again.
- WinPE starts `confirm-format.cmd` before Windows Setup.
- Setup starts only when the operator types the configured confirmation text exactly: `FORMAT`.
- The target disk is explicit in YAML: `install.disk_number: 0`.

Always test in a VM before using a generated image on physical hardware.

## Windows Licensing

The project uses Microsoft's public generic Windows 11 Pro installation key:

```text
VK7JG-NPHTM-C97JM-9MPGT-3V66T
```

This key is not a secret and does not activate Windows. It only avoids the setup product-key prompt and selects the Pro edition. Refurbished PCs with a valid embedded OEM/digital Windows 11 Pro license should activate after installation and internet access.

## Maintenance Notes

- Keep generated ISO files out of Git.
- Keep official Microsoft ISO files out of Git.
- Do not add real product keys, customer data, or private credentials to YAML files.
- Update tests when changing templates or validation rules.
- Rebuild both profiles after template changes.
- Validate both profiles in VirtualBox before workshop use.

## License

MIT License. See `LICENSE`.
