@echo off
title Beanara Linux downloader
cd /d "%USERPROFILE%\Downloads"
echo Downloading Beanara Linux (about 2.4 GB). Keep this window open. It can take a while.
curl.exe -L --fail -C - -o beanara.part0 https://github.com/cvol25657-sketch/ember-os/releases/download/beanara-1.0-build4/beanara-linux-1.0-x86_64.iso.part0
if errorlevel 1 goto fail
curl.exe -L --fail -C - -o beanara.part1 https://github.com/cvol25657-sketch/ember-os/releases/download/beanara-1.0-build4/beanara-linux-1.0-x86_64.iso.part1
if errorlevel 1 goto fail
echo Joining the parts...
copy /b beanara.part0 + beanara.part1 beanara-linux-1.0-x86_64.iso >nul
if errorlevel 1 goto fail
del beanara.part0 beanara.part1
echo.
echo Done. Your ISO is in your Downloads folder: beanara-linux-1.0-x86_64.iso
pause
exit /b 0
:fail
echo Something went wrong. Check your internet and open this file again, it continues where it stopped.
pause
