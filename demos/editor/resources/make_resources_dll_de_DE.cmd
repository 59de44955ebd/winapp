@echo off

cd /d %~dp0

python -m winapp.tools.rc_compile resources_de_DE.rc ..\resources_de_DE.dll

if "%ERRORLEVEL%" NEQ "0" pause
