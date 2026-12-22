@echo off
rem Joins the downloaded parts into one ISO. Keep all parts in this folder.
copy /b beanara-linux-1.0-amd64.iso.part0 + beanara-linux-1.0-amd64.iso.part1 + beanara-linux-1.0-amd64.iso.part2 beanara-linux-1.0-amd64.iso
pause
