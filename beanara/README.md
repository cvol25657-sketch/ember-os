# Beanara Linux 1.0
A NixOS-based live and installer ISO (x86_64) with the XFCE desktop. Not Debian based.
Included: Firefox, VLC, GParted, KeePassXC, a calculator, git, and the Calamares graphical installer.
Secure Boot must be off. "Erase disk" in the installer wipes the drive you choose.
Build: the GitHub workflow runs `nix-build '<nixpkgs/nixos>' -A config.system.build.isoImage -I nixos-config=beanara/iso.nix`.
Art: `python3 make-art.py` regenerates the logo, menu icon and wallpaper in assets/.
