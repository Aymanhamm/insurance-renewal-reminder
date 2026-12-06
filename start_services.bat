@echo off
echo Starting Django development server...
start "" cmd /k "cd /d %~dp0 && python manage.py runserver"

echo Starting Celery worker...
start "" cmd /k "cd /d %~dp0 && celery -A reminder_sys worker --loglevel=info"

echo Starting Celery beat...
start "" cmd /k "cd /d %~dp0 && celery -A reminder_sys beat --loglevel=info"

echo All services started. Press any key to exit.
pause
