@echo off
echo Installing SenseRevive dependencies...
py -m pip install -r requirements.txt
if errorlevel 1 py -m pip install --user -r requirements.txt
echo.
echo Done. Now run:  run.bat   (or:  py start.py )
pause
