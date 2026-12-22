#!/bin/bash
# Build Evalve Linux 1.0: Linux Mint 22 (Cinnamon) packages on an Ubuntu 24.04 base. Run as root with internet.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=/var/tmp/evalve-build
ROOT=$WORK/root ; ISO=$WORK/iso ; OUT=$WORK/evalve-linux-1.0-amd64.iso
UBU=http://archive.ubuntu.com/ubuntu
MINT=http://packages.linuxmint.com
export DEBIAN_FRONTEND=noninteractive LC_ALL=C
unmount() { for m in dev/pts dev proc sys; do umount -l "${ROOT:?}/$m" 2>/dev/null || true; done; }
trap unmount EXIT
sh_() { chroot "$ROOT" "$@"; }
try() { for p in "$@"; do sh_ apt-get -y install "$p" || echo "SKIPPED optional package: $p"; done; }

mkdir -p "$WORK"
[ -f "$ROOT/etc/os-release" ] || debootstrap --variant=minbase noble "$ROOT" "$UBU"
cp /etc/resolv.conf "$ROOT/etc/resolv.conf"
mount -t proc proc "$ROOT/proc"; mount -t sysfs sys "$ROOT/sys"
mount --bind /dev "$ROOT/dev"; mount --bind /dev/pts "$ROOT/dev/pts"
printf '#!/bin/sh\nexit 101\n' > "$ROOT/usr/sbin/policy-rc.d"; chmod +x "$ROOT/usr/sbin/policy-rc.d"

cat > "$ROOT/etc/apt/sources.list" <<S
deb $UBU noble main restricted universe multiverse
deb $UBU noble-updates main restricted universe multiverse
deb http://security.ubuntu.com/ubuntu noble-security main restricted universe multiverse
S
sh_ apt-get update
sh_ apt-get -y install ca-certificates gnupg curl

# --- Linux Mint repository ---
KEY=$(curl -fsSL $MINT/pool/main/l/linuxmint-keyring/ | grep -o 'linuxmint-keyring_[0-9.]*_all\.deb' | sort -uV | tail -1)
curl -fsSL -o "$ROOT/tmp/keyring.deb" "$MINT/pool/main/l/linuxmint-keyring/$KEY"
sh_ dpkg -i /tmp/keyring.deb
echo "deb $MINT wilma main upstream import backport" > "$ROOT/etc/apt/sources.list.d/mint.list"
cat > "$ROOT/etc/apt/preferences.d/evalve.pref" <<'P'
Package: *
Pin: origin packages.linuxmint.com
Pin-Priority: 700

Package: firefox* thunderbird* chromium* snapd
Pin: release o=Ubuntu
Pin-Priority: -1
P
sh_ apt-get update
sh_ apt-get -y dist-upgrade

# --- required packages: the build fails if any of these fail ---
sh_ apt-get -y install \
  linux-generic linux-firmware casper systemd-sysv sudo locales keyboard-configuration \
  plymouth plymouth-theme-spinner network-manager network-manager-gnome wpasupplicant \
  pipewire-audio pavucontrol xserver-xorg xserver-xorg-video-all xserver-xorg-input-all \
  cinnamon lightdm slick-greeter nemo nemo-fileroller xed xreader gnome-terminal \
  gnome-calculator gnome-system-monitor gnome-screenshot file-roller blueman \
  calamares os-prober cryptsetup-initramfs btrfs-progs dosfstools e2fsprogs parted gparted \
  grub-pc-bin grub-efi-amd64-bin grub2-common efibootmgr \
  fonts-noto-core fonts-noto-color-emoji fonts-hack curl nano git htop \
  virt-manager qemu-system-x86 qemu-utils libvirt-daemon-system libvirt-clients ovmf dnsmasq-base \
  dconf-cli flatpak gnome-software gnome-software-plugin-flatpak \
  vlc transmission-gtk libreoffice-writer libreoffice-calc libreoffice-gtk3

# --- Mint extras: nice to have, skipped if unavailable ---
try mint-themes mint-y-icons mint-artwork mintupdate mintsources xviewer pix \
  rhythmbox gnome-disk-utility timeshift keepassxc simple-scan drawing gnome-font-viewer baobab

# --- Firefox: a real .deb (Ubuntu's is a snap, which cannot work in a live ISO) ---
if ! sh_ apt-get -y install firefox || [ ! -x "$ROOT/usr/bin/firefox" ]; then
  echo "Mint repository has no firefox, using Mozilla's repository"
  mkdir -p "$ROOT/etc/apt/keyrings"
  curl -fsSL https://packages.mozilla.org/apt/repo-signing-key.gpg -o "$ROOT/etc/apt/keyrings/packages.mozilla.org.asc"
  echo "deb [signed-by=/etc/apt/keyrings/packages.mozilla.org.asc] https://packages.mozilla.org/apt mozilla main" > "$ROOT/etc/apt/sources.list.d/mozilla.list"
  printf 'Package: *\nPin: origin packages.mozilla.org\nPin-Priority: 1000\n' > "$ROOT/etc/apt/preferences.d/mozilla.pref"
  sh_ apt-get update
  sh_ apt-get -y install firefox
fi
[ -x "$ROOT/usr/bin/firefox" ] && ! sh_ dpkg -s snapd >/dev/null 2>&1

cp -a --no-preserve=ownership "$HERE/overlay/." "$ROOT/"
sh_ /usr/local/sbin/evalve-setup
sh_ update-initramfs -u
sh_ apt-get clean
sh_ dpkg-query -W -f '${Package} ${Version}\n' > "$WORK/packages.txt"
rm -f "${ROOT:?}/usr/sbin/policy-rc.d" "${ROOT:?}/var/lib/dbus/machine-id"
: > "$ROOT/etc/machine-id"
ln -sf ../run/systemd/resolve/stub-resolv.conf "$ROOT/etc/resolv.conf"
unmount

rm -rf "${ISO:?}"; mkdir -p "$ISO/casper" "$ISO/boot/grub" "$ISO/.disk"
cp "$(ls "$ROOT"/boot/vmlinuz-* | sort -V | tail -1)" "$ISO/casper/vmlinuz"
cp "$(ls "$ROOT"/boot/initrd.img-* | sort -V | tail -1)" "$ISO/casper/initrd"
mksquashfs "$ROOT" "$ISO/casper/filesystem.squashfs" -comp xz -b 1M -Xdict-size 100% -noappend -no-progress -wildcards -e 'var/lib/apt/lists/*' 'tmp/*' 'var/cache/apt/*'
du -sx --block-size=1 "$ROOT" | cut -f1 > "$ISO/casper/filesystem.size"
echo "Evalve Linux 1.0 amd64" > "$ISO/.disk/info"
cat > "$ISO/boot/grub/grub.cfg" <<'G'
set default=0
set timeout_style=hidden
set timeout=1
insmod all_video
menuentry "Evalve Linux 1.0 (live)" {
  echo "Loading Evalve Linux. This can take a few minutes..."
  linux /casper/vmlinuz boot=casper quiet splash ---
  initrd /casper/initrd
}
menuentry "Evalve Linux 1.0 (safe graphics)" {
  echo "Loading Evalve Linux. This can take a few minutes..."
  linux /casper/vmlinuz boot=casper nomodeset ---
  initrd /casper/initrd
}
menuentry "Evalve Linux 1.0 (show boot messages)" {
  linux /casper/vmlinuz boot=casper ---
  initrd /casper/initrd
}
G
grub-mkrescue -o "$OUT" "$ISO" -- -volid EVALVELINUX
(cd "$WORK" && sha256sum "$(basename "$OUT")" | tee "$OUT.sha256")
ls -l "$OUT"
