@echo off
rem PowerShell examples from the project root (replace cf2 with your model):
rem   .\build.bat cf2           Build and package firmware
rem   .\ota.bat cf2 --dry-run   Check ZIP and BIN offline
rem
rem For a real flash, close CFclient, remove propellers and disconnect motor power.
rem Put only the target in bootloader mode. Run one command and confirm the model:
rem   .\ota.bat cf2             Crazyflie 2.0 / 2.1
rem   .\ota.bat cf21bl          Crazyflie 2.1 Brushless
rem   .\ota.bat bolt            Crazyflie Bolt
rem
rem Lighthouse V7 only: normal power-on, not cold boot. Verify the radio URI.
rem   .\ota.bat lighthouse --dry-run
rem   .\ota.bat lighthouse
rem   .\ota.bat lighthouse --uri radio://0/80/2M/E7E7E7E701
python -B "%~dp0ota.py" %*
exit /b %errorlevel%
