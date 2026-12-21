# sourced by both build scripts: wallpapers, intro movie, first-run and Settings entry.  usage: add_shared ROOT aqua|ember
add_shared() {
  local root=$1 kind=$2 s; s=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
  python3 "$s/art.py" "$root"
  mkdir -p "$root/usr/share/os-intro" "$root/usr/local/bin" "$root/etc/skel/.config/autostart" \
           "$root/usr/share/applications" "$root/usr/share/systemsettings/externalmodules" "$root/usr/share/plasma/systemsettings/externalmodules"
  python3 "$s/movie.py" "$kind" "$root/usr/share/os-intro/intro.mp4"
  install -m755 "$s/os-intro" "$s/os-firstrun" "$root/usr/local/bin/"
  cp "$s/os-firstrun.desktop" "$root/etc/skel/.config/autostart/"
  for d in usr/share/applications usr/share/systemsettings/externalmodules usr/share/plasma/systemsettings/externalmodules; do cp "$s/os-intro.desktop" "$root/$d/"; done
}
