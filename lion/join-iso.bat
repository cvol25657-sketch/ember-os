@echo off
rem Joins the downloaded parts into one ISO. Keep all parts in this folder.
copy /b lion-linux-1.0-amd64.iso.part0 + lion-linux-1.0-amd64.iso.part1 + lion-linux-1.0-amd64.iso.part2 lion-linux-1.0-amd64.iso
pause
