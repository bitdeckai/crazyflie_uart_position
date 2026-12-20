@echo off
rem Usage: .\flash.bat stlink bolt
rem        .\flash.bat jlink cf21bl --dry-run
rem Choose stlink or jlink and cf2, cf21bl or bolt. Only output\*.bin is used.
rem STM32F405 application only. Remove propellers and disconnect motor power.
python -B "%~dp0flash.py" %*
exit /b %errorlevel%
