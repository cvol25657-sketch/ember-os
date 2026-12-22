@echo off
title Beanara Emu
set "Q=%ProgramFiles%\qemu"
if not exist "%Q%\qemu-system-x86_64.exe" (
  echo Installing the QEMU emulator. Say yes if Windows asks.
  winget install -e --id SoftwareFreedomConservancy.QEMU
)
if not exist "%Q%\qemu-system-x86_64.exe" (
  echo QEMU did not install. Take a picture of this window.
  pause & exit /b 1
)
set "ISO="
for /f "delims=" %%F in ('dir /b /o-d "%USERPROFILE%\Downloads\beanara-linux*.iso" 2^>nul') do if not defined ISO set "ISO=%USERPROFILE%\Downloads\%%F"
if not defined ISO (
  echo Put the Beanara ISO in your Downloads folder, then open this again.
  pause & exit /b 1
)
set "DISK=%USERPROFILE%\beanara-disk.qcow2"
if not exist "%DISK%" "%Q%\qemu-img.exe" create -f qcow2 "%DISK%" 30G
echo Starting Beanara Linux. Keep this window open.
"%Q%\qemu-system-x86_64.exe" -accel whpx,kernel-irqchip=off -accel tcg -m 4096 -smp 2 -vga virtio -usb -device usb-tablet -nic user,model=virtio-net-pci -drive "file=%DISK%,if=none,id=hd" -device virtio-blk-pci,drive=hd,bootindex=0 -drive "file=%ISO%,if=none,id=cd,media=cdrom,readonly=on" -device ide-cd,drive=cd,bootindex=1
if errorlevel 1 echo Something went wrong. Take a picture of this window.
pause
