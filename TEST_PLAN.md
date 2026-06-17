# Test Plan

Use this checklist before trusting a generated ISO on physical hardware.

## Automated Checks

```bash
source .venv/bin/activate
pip install -e .
pytest
winiso validate --config config/windows11-pro-refurb.yml
winiso validate --config config/windows11-pro-client.yml
```

Expected results:

- YAML profiles are valid.
- Rendered setup contains `WillWipeDisk=true`.
- Rendered setup contains the public generic Windows Pro install key.
- Rendered setup contains `InputLocale=en-US;fr-FR`.
- Workshop profile renders AutoLogon for `atelier`.
- Customer profile does not render AutoLogon.
- Confirmation prompt requires `FORMAT`.
- `$OEM$` post-install scripts are present.

## Build Checks

Place the official Microsoft ISO at:

```text
iso/Win11_Official.iso
```

Build both images:

```bash
winiso build \
  --config config/windows11-pro-refurb.yml \
  --source-iso iso/Win11_Official.iso \
  --output output/windows11-pro-atelier-auto.iso

winiso build \
  --config config/windows11-pro-client.yml \
  --source-iso iso/Win11_Official.iso \
  --output output/windows11-pro-client-oobe-auto.iso
```

Expected results:

- Both ISO files are created under `output/`.
- The CLI prints a SHA256 hash for each ISO.
- The build workspace can be safely deleted afterward with `rm -rf work`.

## VirtualBox Checks

Workshop ISO:

```bash
scripts/test_virtualbox.sh output/windows11-pro-atelier-auto.iso
```

Customer ISO:

```bash
scripts/test_virtualbox.sh output/windows11-pro-client-oobe-auto.iso
```

Required manual checks:

1. Boot the VM and type anything except `FORMAT`; the VM must shut down without starting Windows Setup.
2. Boot again, type `FORMAT`, and confirm Windows Setup starts automatically.
3. Press a key only on the first optical boot prompt; do not press a key on setup reboots.
4. Confirm Windows installs as Windows 11 Pro.
5. Confirm the disk is partitioned as UEFI/GPT.
6. Confirm French Windows locale with default `ENG US` keyboard and optional `FRA` keyboard.
7. Workshop ISO: confirm it reaches the desktop automatically as `atelier`.
8. Customer ISO: confirm it finishes in the expected OOBE/customer handoff state.

Clean up:

```bash
VBoxManage controlvm win11-autoiso-test poweroff || true
VBoxManage unregistervm win11-autoiso-test --delete
rm -rf work
```

## Physical Hardware Checks

Before using a real refurbished laptop:

- Confirm the correct device is selected.
- Confirm the machine has no customer data left to recover.
- Confirm the embedded/digital license matches Windows 11 Pro.
- Keep the machine connected to the internet after install for activation.

Activation check inside Windows:

```powershell
slmgr /xpr
```

Expected result: Windows reports permanent activation or a valid digital license after activation completes.
