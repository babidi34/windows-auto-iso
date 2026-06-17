#!/usr/bin/env bash
set -euo pipefail

VM_NAME="${VM_NAME:-win11-autoiso-test}"
ISO_PATH="${1:-output/windows11-pro-atelier-auto.iso}"
DISK_PATH="${DISK_PATH:-work/${VM_NAME}.vdi}"
DISK_SIZE_MB="${DISK_SIZE_MB:-65536}"
VM_START_TYPE="${VM_START_TYPE:-gui}"

if [[ ! -f "$ISO_PATH" ]]; then
  printf 'ISO not found: %s\n' "$ISO_PATH" >&2
  exit 1
fi

mkdir -p "$(dirname "$DISK_PATH")"

if VBoxManage showvminfo "$VM_NAME" >/dev/null 2>&1; then
  printf 'VM already exists: %s\n' "$VM_NAME" >&2
  printf 'Delete it first with: VBoxManage unregistervm %s --delete\n' "$VM_NAME" >&2
  exit 1
fi

VBoxManage createvm --name "$VM_NAME" --ostype Windows11_64 --register
VBoxManage modifyvm "$VM_NAME" --memory 8192 --cpus 4 --firmware efi --vram 128 --graphicscontroller vboxsvga
VBoxManage modifyvm "$VM_NAME" --boot1 dvd --boot2 disk --boot3 none --boot4 none
VBoxManage modifyvm "$VM_NAME" --nic1 nat
VBoxManage modifyvm "$VM_NAME" --tpm-type 2.0 || true
VBoxManage createhd --filename "$DISK_PATH" --size "$DISK_SIZE_MB" --format VDI
VBoxManage storagectl "$VM_NAME" --name SATA --add sata --controller IntelAhci
VBoxManage storageattach "$VM_NAME" --storagectl SATA --port 0 --device 0 --type hdd --medium "$DISK_PATH"
VBoxManage storageattach "$VM_NAME" --storagectl SATA --port 1 --device 0 --type dvddrive --medium "$ISO_PATH"

printf 'Starting VM: %s\n' "$VM_NAME"
printf 'Expected first screen: format warning. Type FORMAT to continue.\n'
VBoxManage startvm "$VM_NAME" --type "$VM_START_TYPE"
