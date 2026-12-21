@echo off
rem Joins the downloaded parts into one ISO. Keep all parts in this folder.
copy /b evalve-linux-1.0-amd64.iso.part0 + evalve-linux-1.0-amd64.iso.part1 + evalve-linux-1.0-amd64.iso.part2 evalve-linux-1.0-amd64.iso
pause
