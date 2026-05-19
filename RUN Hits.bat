@echo off
title H.I.T.S. Enterprise Mainframe Launcher
color 0B

echo ==========================================================
echo        H.I.T.S. ENTERPRISE MAINFRAME - LAUNCHER
echo ==========================================================
echo.
echo [1] Checking and installing required Python libraries...
py -m pip install flask flask-sqlalchemy werkzeug flask-login
echo.
echo     - Dependencies verified.
echo.

echo [2] Booting up the Flask MVC Server...
echo ==========================================================
echo SERVER IS RUNNING! DO NOT CLOSE THIS BLACK WINDOW!
echo To shut down the mainframe, press CTRL + C.
echo ==========================================================
echo.

:: Open the browser with a 5-second delay so the server has time to start
start "" cmd /c "timeout /t 5 >nul & start http://127.0.0.1:5000"

:: Start the Python server using the guaranteed 'py' command
py app.py

pause