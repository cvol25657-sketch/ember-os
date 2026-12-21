#!/bin/bash
# Build Aqua OS: a KDE Plasma 6 live ISO on Debian 13 (trixie). Run as root.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=/var/tmp/aqua-build
ROOT=$WORK/root ; ISO=$WORK/iso ; OUT=$WORK/aqua-os-1.0-amd64.iso
MIRROR=${MIRROR:-http://deb.debian.org/debian}
export DEBIAN_FRONTEND=noninteractive LC_ALL=C
unmount() { for m in dev/pts dev proc sys; do umount -l "${ROOT:?}/$m" 2>/dev/null || true; done; }
trap unmount EXIT
mkdir -p "$WORK"
[ -f "$ROOT/etc/os-release" ] || debootstrap --variant=minbase --keyring=/usr/share/keyrings/debian-archive-keyring.gpg trixie "$ROOT" "$MIRROR"
cat > "$ROOT/etc/apt/sources.list" <<S
deb $MIRROR trixie main contrib non-free-firmware
deb $MIRROR trixie-updates main contrib non-free-firmware
deb http://security.debian.org/debian-security trixie-security main contrib non-free-firmware
S
cp /etc/resolv.conf "$ROOT/etc/resolv.conf"
mount -t proc proc "$ROOT/proc"; mount -t sysfs sys "$ROOT/sys"
mount --bind /dev "$ROOT/dev"; mount --bind /dev/pts "$ROOT/dev/pts"
printf '#!/bin/sh\nexit 101\n' > "$ROOT/usr/sbin/policy-rc.d"; chmod +x "$ROOT/usr/sbin/policy-rc.d"
chroot "$ROOT" apt-get update
chroot "$ROOT" apt-get -y install \
  linux-image-amd64 firmware-linux firmware-iwlwifi firmware-realtek live-boot live-config live-config-systemd systemd-sysv sudo locales \
  keyboard-configuration plymouth libglib2.0-bin \
  plasma-desktop plasma-workspace sddm sddm-theme-breeze plasma-nm plasma-pa powerdevil kscreen bluedevil \
  breeze breeze-gtk-theme kde-config-gtk-style systemsettings plasma-discover plasma-systemmonitor \
  qml6-module-org-kde-plasma-plasma5support qml6-module-org-kde-kirigami \
  konsole dolphin kate ark gwenview okular kde-spectacle kcalc firefox-esr vlc partitionmanager \
  network-manager wpasupplicant pipewire-audio xserver-xorg \
  calamares os-prober cryptsetup-initramfs btrfs-progs dosfstools e2fsprogs parted \
  grub-pc-bin grub-efi-amd64-bin grub2-common efibootmgr fonts-noto-core fonts-noto-color-emoji curl nano htop
cp -a --no-preserve=ownership "$HERE/overlay/." "$ROOT/"
python3 "$HERE/colors.py" "$ROOT"
. "$HERE/../shared/add.sh"; add_shared "$ROOT" aqua
python3 "$HERE/logo.py" "$ROOT"
chroot "$ROOT" /usr/local/sbin/aqua-setup
chroot "$ROOT" update-initramfs -u
chroot "$ROOT" apt-get clean
rm -f "${ROOT:?}/usr/sbin/policy-rc.d"; : > "$ROOT/etc/machine-id"
unmount
rm -rf "${ISO:?}"; mkdir -p "$ISO/live" "$ISO/boot/grub"
cp "$(ls "$ROOT"/boot/vmlinuz-* | sort -V | tail -1)" "$ISO/live/vmlinuz"
cp "$(ls "$ROOT"/boot/initrd.img-* | sort -V | tail -1)" "$ISO/live/initrd.img"
mksquashfs "$ROOT" "$ISO/live/filesystem.squashfs" -comp xz -b 1M -noappend -no-progress -wildcards -e 'var/lib/apt/lists/*' 'tmp/*'
cat > "$ISO/boot/grub/grub.cfg" <<'G'
set default=0
set timeout_style=hidden
set timeout=1
insmod all_video
menuentry "Aqua OS 1.0 (live)" {
  echo "Loading Aqua OS. This can take a few minutes..."
  linux /live/vmlinuz boot=live components username=aqua hostname=aqua quiet splash
  initrd /live/initrd.img
}
menuentry "Aqua OS 1.0 (safe graphics)" {
  linux /live/vmlinuz boot=live components username=aqua hostname=aqua nomodeset
  initrd /live/initrd.img
}
G
grub-mkrescue -o "$OUT" "$ISO" -- -volid AQUAOS
(cd "$WORK" && sha256sum "$(basename "$OUT")" | tee "$OUT.sha256")
