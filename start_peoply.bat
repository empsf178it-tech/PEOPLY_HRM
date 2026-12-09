@echo off
setlocal
cd /d "%~dp0"

echo ============================================
echo   PEOPLY HRMS - One-Click Local Launcher
echo ============================================

if not exist ".env" (
    echo [1/4] Creating .env with SQLite mode...
    copy /Y ".env.example" ".env" >nul
    powershell -Command "(Get-Content '.env') -replace '^DB_ENGINE=mysql', 'DB_ENGINE=sqlite' | Set-Content '.env'"
)

if not exist "backend\.venv\Scripts\python.exe" (
    echo [2/4] Creating Python virtual environment...
    python -m venv backend\.venv
    if errorlevel 1 (
        echo ERROR: Python is not installed or not in PATH.
        pause
        exit /b 1
    )
    echo Installing dependencies (first run only)...
    backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
) else (
    backend\.venv\Scripts\python.exe -c "import django" 2>nul
    if errorlevel 1 (
        echo [2/4] Rebuilding virtual environment for this PC...
        rmdir /s /q backend\.venv
        python -m venv backend\.venv
        backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
    )
)

findstr /B /C:"DB_ENGINE=sqlite" ".env" >nul
if not errorlevel 1 (
    if not exist "backend\db.sqlite3" (
        echo [3/4] Setting up local SQLite database and demo users...
        backend\.venv\Scripts\python.exe backend\manage.py migrate
        backend\.venv\Scripts\python.exe backend\manage.py seed_data
    )
)

echo [4/4] Starting Backend (8000) and Frontend (5500)...
start "PEOPLY Backend" cmd /k "backend\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000"
start "PEOPLY Frontend" cmd /k "backend\.venv\Scripts\python.exe -m http.server 5500 -d frontend"

timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:5500/auth/login.html"

echo.
echo PEOPLY is running! Close the two server windows when done.
pause
