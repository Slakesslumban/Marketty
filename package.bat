@echo off
REM Run this on your corporate laptop after filling in your Bot App ID
REM It creates the teams-app.zip ready to upload to Teams

echo Enter your Bot App ID from dev.botframework.com:
set /p APP_ID=App ID: 

powershell -Command "(Get-Content manifest.json) -replace 'YOUR_BOT_APP_ID_HERE', '%APP_ID%' | Set-Content manifest.json"
echo Updated manifest.json with App ID: %APP_ID%

powershell -Command "Compress-Archive -Force -Path manifest.json, color.png, outline.png -DestinationPath teams-app.zip"
echo.
echo Done! teams-app.zip is ready.
echo.
echo Now in Microsoft Teams:
echo   1. Click Apps (bottom left)
echo   2. Manage your apps
echo   3. Upload an app  
echo   4. Upload a custom app
echo   5. Select teams-app.zip
pause
