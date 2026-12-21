# Ember OS 1.0 (Spark)
A KDE Plasma 5.27 live/installable distro on an Ubuntu 24.04 LTS base (x86_64).

## Download
Get `ember-os-1.0-amd64.iso` from the Releases page of this repository.

## Build the ISO
On Ubuntu 24.04 (a VM is fine), with about 25 GB free:

    sudo apt install debootstrap squashfs-tools xorriso grub-pc-bin grub-efi-amd64-bin grub-common mtools python3-pil
    git clone https://github.com/cvol25657-sketch/ember-os && cd ember-os
    sudo bash build.sh

Result: /var/tmp/ember-build/ember-os-1.0-amd64.iso

## Try it
- VirtualBox / virt-manager: new Linux (Ubuntu 64-bit) VM, 4 GB RAM, 30 GB disk, attach the ISO.
- USB stick: write the ISO with balenaEtcher, or Rufus in DD mode. This erases the stick.

The live session logs in by itself and opens the installer. Press Esc during startup for the boot menu.
"Erase disk" wipes the chosen drive, so back up first and try a VM before real hardware.

## Make it yours
- Apps: the package list in build.sh
- Wallpaper, logo, colors: make-art.py (run `python3 make-art.py` after editing)
- System files: anything under overlay/ is copied into the OS

## Limits
- Secure Boot is not supported; turn it off in firmware settings.
- In virtual machines, Ember uses software rendering and turns desktop effects off.
