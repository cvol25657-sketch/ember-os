#!/bin/bash
# Build Ember OS: a KDE Plasma live ISO on an Ubuntu 24.04 base. Run as root.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=/var/tmp/ember-build
ROOT=$WORK/root ; ISO=$WORK/iso ; OUT=$WORK/ember-os-1.0-amd64.iso
MIRROR=${MIRROR:-http://archive.ubuntu.com/ubuntu}
export DEBIAN_FRONTEND=noninteractive LC_ALL=C

unmount() { for m in dev/pts dev proc sys; do umount -l "${ROOT:?}/$m" 2>/dev/null || true; done; }
trap unmount EXIT

mkdir -p "$WORK"
[ -f "$ROOT/etc/os-release" ] || debootstrap --variant=minbase noble "$ROOT" "$MIRROR"

cat > "$ROOT/etc/apt/sources.list" <<S
deb $MIRROR noble main restricted universe multiverse
deb $MIRROR noble-updates main restricted universe multiverse
deb http://security.ubuntu.com/ubuntu noble-security main restricted universe multiverse
S
cp /etc/resolv.conf "$ROOT/etc/resolv.conf"
mount -t proc proc "$ROOT/proc"; mount -t sysfs sys "$ROOT/sys"
mount --bind /dev "$ROOT/dev"; mount --bind /dev/pts "$ROOT/dev/pts"
printf '#!/bin/sh\nexit 101\n' > "$ROOT/usr/sbin/policy-rc.d"; chmod +x "$ROOT/usr/sbin/policy-rc.d"

chroot "$ROOT" apt-get update
chroot "$ROOT" apt-get -y dist-upgrade
chroot "$ROOT" apt-get -y install \
  linux-generic linux-firmware casper plymouth plymouth-theme-spinner systemd-sysv sudo locales keyboard-configuration \
  plasma-desktop plasma-workspace plasma-workspace-wayland sddm sddm-theme-breeze \
  plasma-nm plasma-pa powerdevil bluedevil kscreen kde-config-gtk-style kde-config-sddm \
  breeze breeze-gtk-theme systemsettings plasma-discover plasma-systemmonitor \
  konsole dolphin kate ark gwenview okular kde-spectacle kcalc falkon vlc partitionmanager \
  network-manager wpasupplicant pipewire-audio xserver-xorg xserver-xorg-video-all \
  calamares os-prober cryptsetup-initramfs btrfs-progs dosfstools e2fsprogs parted \
  grub-pc-bin grub-efi-amd64-bin grub2-common efibootmgr \
  fonts-noto-core fonts-noto-color-emoji fonts-hack curl nano git htop

cp -a --no-preserve=ownership "$HERE/overlay/." "$ROOT/"
. "$HERE/shared/add.sh"; add_shared "$ROOT" ember
chroot "$ROOT" /usr/local/sbin/ember-setup

chroot "$ROOT" update-initramfs -u
chroot "$ROOT" apt-get clean
chroot "$ROOT" dpkg-query -W -f '${Package} ${Version}\n' > "$WORK/packages.txt"
rm -f "${ROOT:?}/usr/sbin/policy-rc.d" "${ROOT:?}/var/lib/dbus/machine-id"
: > "$ROOT/etc/machine-id"
ln -sf ../run/systemd/resolve/stub-resolv.conf "$ROOT/etc/resolv.conf"
unmount

rm -rf "${ISO:?}"; mkdir -p "$ISO/casper" "$ISO/boot/grub" "$ISO/.disk"
cp "$(ls "$ROOT"/boot/vmlinuz-* | sort -V | tail -1)" "$ISO/casper/vmlinuz"
cp "$(ls "$ROOT"/boot/initrd.img-* | sort -V | tail -1)" "$ISO/casper/initrd"
mksquashfs "$ROOT" "$ISO/casper/filesystem.squashfs" -comp xz -b 1M -noappend -no-progress -wildcards -e 'var/lib/apt/lists/*' 'tmp/*'
du -sx --block-size=1 "$ROOT" | cut -f1 > "$ISO/casper/filesystem.size"
echo "Ember OS 1.0 amd64" > "$ISO/.disk/info"
cat > "$ISO/boot/grub/grub.cfg" <<'G'
set default=0
set timeout_style=hidden
set timeout=1
insmod all_video
menuentry "Ember OS 1.0 (live)" {
  echo "Loading Ember OS. This can take a few minutes..."
  linux /casper/vmlinuz boot=casper quiet splash ---
  initrd /casper/initrd
}
menuentry "Ember OS 1.0 (safe graphics)" {
  echo "Loading Ember OS. This can take a few minutes..."
  linux /casper/vmlinuz boot=casper nomodeset ---
  initrd /casper/initrd
}
G
grub-mkrescue -o "$OUT" "$ISO" -- -volid EMBEROS
(cd "$WORK" && sha256sum "$(basename "$OUT")" | tee "$OUT.sha256")
