@echo off
REM Chay LAB1 - Ma hoa co dien (frm_Menu)
cd /d "%~dp0"
java -Dfile.encoding=UTF-8 -cp "target\classes;lib\mssql-jdbc-12.8.1.jre11.jar" week_01.frm_Menu
