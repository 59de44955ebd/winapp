@echo off

set BASE=%~1

set INCLUDE=%~dp0;%PATH%
set PATH=%~dp0

rc /fo "%BASE%.res" "%BASE%.rc"
if "%ERRORLEVEL%" NEQ "0" (
	pause
	exit
)

link /dll /NOENTRY /MACHINE:X86 "%BASE%.res" /OUT:"%BASE%.dll" >nul
if "%ERRORLEVEL%" NEQ "0" (
	pause
	exit
)

del "%BASE%.res" 2>nul
