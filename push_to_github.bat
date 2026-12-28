@echo off
echo ===================================================
echo   CURE AI CARE - Auto Push to GitHub Repository
echo ===================================================

cd /d "%~dp0"

echo Staging changes...
"C:\Program Files\Git\cmd\git.exe" add .

echo Creating commit...
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c-%%a-%%b)
for /f "tokens=1-2 delims=/:" %%a in ("%TIME%") do (set mytime=%%a:%%b)
"C:\Program Files\Git\cmd\git.exe" commit -m "Auto update: %mydate% %mytime%"

echo Pushing to GitHub (jeevankb-cse/AI-Healthcare-in-Rural-area)...
"C:\Program Files\Git\cmd\git.exe" push origin main

echo ===================================================
echo Successfully pushed latest changes to GitHub!
echo ===================================================
pause
