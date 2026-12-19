@echo off
cd /d %~dp0
setlocal EnableDelayedExpansion

REM Config
set APP_NAME=Dialog App
set APP_DIR=.
set EXE_NAME=dialog.exe
set DATA_DIR=data

REM Cleanup dist folder
rd /s /q "dist\%APP_NAME%" 2>nul

REM OPTIONAL: "Compile" winapp constants and functions - saves some KB of memory and speeds up app loading.
rd /s /q "%TMP%\winapp" 2>nul
for /F "delims=" %%a in ('python -c "import winapp;print(winapp.__path__[0])"') do set "WINAPP_DIR=%%a"
xcopy /e "%WINAPP_DIR%" "%TMP%\winapp\" >nul
python -m winapp.tools.compile_const "%TMP%\winapp" "%APP_DIR%"
python -m winapp.tools.compile_dlls "%TMP%\winapp" "%APP_DIR%"

echo.
echo ****************************************
echo Running pyinstaller...
echo ****************************************
pyinstaller --noupx -w -n "%APP_NAME%" -i NONE -r "resources.dll" -D "main.py" -p "%TMP%" --contents-directory %DATA_DIR% ^
--exclude-module comtypes ^
--exclude-module calendar ^
--exclude-module compression ^
--exclude-module email ^
--exclude-module http ^
--exclude-module inspect ^
--exclude-module urllib ^
--exclude-module zipfile

ren "dist\%APP_NAME%\%APP_NAME%.exe" "%EXE_NAME%"
rd /s /q "%TMP%\winapp" 2>nul

echo.
echo ****************************************
echo Optimizing dist folder...
echo ****************************************
del "dist\%APP_NAME%\%DATA_DIR%\api-ms-win-*.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\ucrtbase.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\VCRUNTIME140_1.dll" 2>nul

del "dist\%APP_NAME%\%DATA_DIR%\libcrypto-3.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\libssl-3.dll" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\select.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\unicodedata.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_bz2.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_decimal.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_hashlib.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_lzma.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_queue.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_socket.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_wmi.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_ssl.pyd" 2>nul
del "dist\%APP_NAME%\%DATA_DIR%\_zstd.pyd" 2>nul

:done
echo.
echo ****************************************
echo Done.
echo ****************************************
echo.
if "%NOPAUSE%" == "" pause

endlocal
