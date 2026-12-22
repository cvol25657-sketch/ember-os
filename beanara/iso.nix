# Beanara Linux 1.0: a NixOS-based live and installer ISO with the XFCE desktop.
{ config, pkgs, lib, modulesPath, ... }:
let
  wall = ./assets/beanara-wallpaper.png;
  icons = pkgs.runCommand "beanara-icons" { } ''
    mkdir -p $out/share/icons/hicolor/256x256/apps $out/share/icons/hicolor/128x128/apps $out/share/pixmaps
    cp ${./assets/beanara-logo.png} $out/share/icons/hicolor/256x256/apps/beanara-logo.png
    cp ${./assets/beanara-menu.png} $out/share/icons/hicolor/128x128/apps/beanara.png
    cp ${./assets/beanara-menu.png} $out/share/pixmaps/beanara.png
  '';
  monitors = [ "eDP-1" "eDP1" "HDMI-1" "HDMI1" "DP-1" "DP1" "VGA-1" "VGA1" "Virtual-1" "Virtual1"
               "Virtual-0" "DVI-I-1" "LVDS-1" "LVDS1" "default" ];
  monitorXml = m: ''
        <property name="monitor${m}" type="empty">
          <property name="workspace0" type="empty">
            <property name="color-style" type="int" value="0"/>
            <property name="image-style" type="int" value="5"/>
            <property name="last-image" type="string" value="${wall}"/>
          </property>
        </property>
  '';
  desktopXml = ''
    <?xml version="1.0" encoding="UTF-8"?>
    <channel name="xfce4-desktop" version="1.0">
      <property name="backdrop" type="empty">
        <property name="screen0" type="empty">
    ${lib.concatMapStrings monitorXml monitors}
        </property>
      </property>
    </channel>
  '';
  panelXml = ''
    <?xml version="1.0" encoding="UTF-8"?>
    <channel name="xfce4-panel" version="1.0">
      <property name="configver" type="int" value="2"/>
      <property name="panels" type="array">
        <value type="int" value="1"/>
        <property name="panel-1" type="empty">
          <property name="position" type="string" value="p=8;x=0;y=0"/>
          <property name="length" type="uint" value="100"/>
          <property name="position-locked" type="bool" value="true"/>
          <property name="size" type="uint" value="38"/>
          <property name="plugin-ids" type="array">
            <value type="int" value="1"/>
            <value type="int" value="2"/>
            <value type="int" value="3"/>
            <value type="int" value="4"/>
            <value type="int" value="5"/>
          </property>
        </property>
      </property>
      <property name="plugins" type="empty">
        <property name="plugin-1" type="string" value="applicationsmenu">
          <property name="button-icon" type="string" value="beanara"/>
          <property name="show-button-title" type="bool" value="false"/>
        </property>
        <property name="plugin-2" type="string" value="tasklist">
          <property name="grouping" type="uint" value="1"/>
        </property>
        <property name="plugin-3" type="string" value="separator">
          <property name="expand" type="bool" value="true"/>
          <property name="style" type="uint" value="0"/>
        </property>
        <property name="plugin-4" type="string" value="systray"/>
        <property name="plugin-5" type="string" value="clock"/>
      </property>
    </channel>
  '';
  xfceConf = pkgs.runCommand "beanara-xfce-conf" { } ''
    d=$out/xfce4/xfconf/xfce-perchannel-xml
    mkdir -p $d
    cat > $d/xfce4-desktop.xml <<'XML'
    ${desktopXml}
    XML
    cat > $d/xfce4-panel.xml <<'XML'
    ${panelXml}
    XML
  '';
in
{
  imports = [ "${modulesPath}/installer/cd-dvd/installation-cd-graphical-calamares.nix" ];

  # --- identity ---
  system.nixos.distroName = "Beanara Linux";
  system.nixos.distroId = "beanara";
  networking.hostName = lib.mkForce "beanara";
  isoImage.isoName = lib.mkForce "beanara-linux-1.0-x86_64.iso";
  isoImage.volumeID = lib.mkForce "BEANARA";
  isoImage.prependToMenuLabel = "Beanara Linux - ";
  isoImage.squashfsCompression = "xz -Xdict-size 100%";
  boot.loader.timeout = lib.mkForce 1;
  boot.kernelParams = [ "quiet" "loglevel=3" ];

  # --- desktop ---
  services.xserver.enable = true;
  services.xserver.desktopManager.xfce.enable = true;
  services.displayManager.defaultSession = "xfce";
  services.xserver.displayManager.lightdm = {
    enable = true;
    background = wall;
  };
  virtualisation.virtualbox.guest.enable = true;

  # Beanara wallpaper and start menu logo for the live user
  systemd.tmpfiles.rules = [
    "d /home/nixos/.config 0755 nixos users -"
    "C+ /home/nixos/.config/xfce4 - - - - ${xfceConf}/xfce4"
    "Z /home/nixos/.config - nixos users -"
  ];

  # --- apps ---
  programs.firefox.enable = true;
  environment.systemPackages = with pkgs; [
    icons vlc gparted keepassxc galculator git htop file-roller
  ];
}
