@echo off
echo Installing Redis for Windows...
echo.

echo Step 1: Downloading Redis for Windows...
powershell -Command "Invoke-WebRequest -Uri 'https://github.com/microsoftarchive/redis/releases/download/win-3.0.504/Redis-x64-3.0.504.msi' -OutFile 'Redis-x64-3.0.504.msi'"

echo Step 2: Installing Redis...
msiexec /i Redis-x64-3.0.504.msi /quiet

echo Step 3: Starting Redis service...
net start Redis

echo Step 4: Testing Redis connection...
redis-cli ping

echo.
echo Redis installation complete!
echo You can now start Celery with: celery -A reminder_sys worker --loglevel=info
echo.
pause

