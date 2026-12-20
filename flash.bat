@echo off
rem PowerShell: run from the project root. Replace bolt with cf2 or cf21bl as needed.
rem   .\build.bat bolt                  Build output\bolt.bin first
rem   .\flash.bat --help                Show flash.py options
rem   .\flash.bat stlink bolt --dry-run Check the BIN without connecting
rem   .\flash.bat jlink bolt --dry-run  Preview J-Link commands offline
rem
rem Real SWD flash: remove propellers, disconnect motor power and connect only
rem the matching STM32F405 board with a 16 KiB bootloader. Type the model to confirm.
rem   .\flash.bat stlink bolt           Requires STM32_Programmer_CLI.exe on PATH
rem   .\flash.bat jlink bolt            Requires JLink.exe on PATH
python -B "%~dp0flash.py" %*
exit /b %errorlevel%
