@echo off
echo Starting Chrome with remote debugging enabled...
echo Close any existing Chrome windows first!
echo.
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\selenium-chrome-profile"
echo.
echo Chrome started with remote debugging on port 9222
echo You can now login to Gmail and then run: python zomato_email_downloader.py
pause
