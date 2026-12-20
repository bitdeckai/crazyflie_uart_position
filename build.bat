@echo off
rem Build commands (PowerShell):
rem   .\build.bat          Interactive menu
rem   .\build.bat cf2      Crazyflie 2.0 / 2.1
rem   .\build.bat cf21bl   Crazyflie 2.1 Brushless
rem   .\build.bat bolt     Crazyflie Bolt
rem   .\build.bat all      Build cf2, cf21bl, then bolt
rem Output: .\output\*.bin (SWD) and *.zip (STM32-only OTA)

setlocal EnableExtensions DisableDelayedExpansion
set "targets="
set "interactive="
if not "%~2"=="" goto usage
if "%~1"=="" goto menu
if /i "%~1"=="cf2" set "targets=cf2"
if /i "%~1"=="cf21bl" set "targets=cf21bl"
if /i "%~1"=="bolt" set "targets=bolt"
if /i "%~1"=="all" set "targets=cf2 cf21bl bolt"
if defined targets goto start

:usage
echo Usage: build.bat [cf2^|cf21bl^|bolt^|all] 1>&2
exit /b 2

:menu
set "interactive=1"
choice /c 1234 /m "1: cf2  2: cf21bl  3: bolt  4: all"
if errorlevel 255 exit /b 1
if errorlevel 4 (set "targets=cf2 cf21bl bolt") else if errorlevel 3 (set "targets=bolt") else if errorlevel 2 (set "targets=cf21bl") else if errorlevel 1 (set "targets=cf2")
if not defined targets exit /b 1

:start
set "bash=%~dp0msys64\usr\bin\bash.exe"
set "HOME=/home/build"
set "MSYSTEM=MSYS"
set "CHERE_INVOKING=1"
set "MSYS2_PATH_TYPE=inherit"
set "MSYS=winsymlinks:sys"
rem Normalize Windows GCC dependency files before Kbuild runs fixdep.
set "fixcmd=cmd_and_fixdep=$(echo-cmd) $(cmd_$(1)); sed -i -e 's/\r$$//' -e 's|\([A-Za-z]\):/|/\L\1\E/|g' $(depfile); scripts/basic/fixdep $(depfile) $@ '$(make-cmd)' > $(dot-target).tmp; rm -f $(depfile); mv -f $(dot-target).tmp $(dot-target).cmd;"
pushd "%~dp0crazyflie-firmware" || exit /b 1
if not exist "..\output\" mkdir "..\output" || goto failed
for %%T in (%targets%) do (
    echo === Building %%T ===
    "%bash%" -lc "make %%T_defconfig && make -j8 \"$fixcmd\" CFLAGS_cpx_external_router.o=-Wno-error=unused-const-variable" || goto failed
    python -B "..\package_ota.py" %%T || goto failed
    echo Saved output\%%T.bin and output\%%T.zip
)
popd
if defined interactive pause
exit /b 0

:failed
popd
echo Build failed. 1>&2
if defined interactive pause
exit /b 1
