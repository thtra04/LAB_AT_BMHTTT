@echo off
REM Chay LAB5 - Ham bam, Chung chi X.509, BCrypt (frm_Menu)
cd /d "%~dp0"
java -Dfile.encoding=UTF-8 -cp "target\classes;lib\*" week_05.frm_Menu
