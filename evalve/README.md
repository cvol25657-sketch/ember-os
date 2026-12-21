# Evalve Linux 1.0
Linux Mint 22 packages (Cinnamon desktop) on an Ubuntu 24.04 base. Live and installable, x86_64.

Included: Firefox, LibreOffice, Rhythmbox, KeePassXC, Timeshift, VLC, Transmission, GParted, the Mint tools, and
"Evalve VM Manager" (virt-manager with QEMU/KVM, the VMware-style app for running other systems).

Download from the Releases page. Secure Boot must be off. "Erase disk" in the installer wipes the drive.
Evalve-Launcher.bat (Windows) installs QEMU and starts the ISO from your Downloads folder.
Build: run `sudo bash build.sh` on Ubuntu 24.04 or use the GitHub workflow.

Evalve Store (GNOME Software) installs apps from the Ubuntu/Mint repositories and from Flathub. It needs an internet connection.
