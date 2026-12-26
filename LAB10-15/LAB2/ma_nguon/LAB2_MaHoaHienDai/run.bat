@echo off
REM Chay LAB2 - Ma hoa doi xung hien dai (frm_Menu)
cd /d "%~dp0"
java -Dfile.encoding=UTF-8 -cp "target\classes;lib\mssql-jdbc-12.8.1.jre11.jar;lib\bcprov-jdk18on-1.78.1.jar" week_02.frm_Menu
