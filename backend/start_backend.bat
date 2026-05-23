@echo off
cd /d %~dp0

echo Checking venv...

IF NOT EXIST venv\Scripts\activate (
    echo ERROR: venv not found
    pause
    exit /b
)

echo Activating venv...
call venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt

echo Starting backend...

set MODE=dev

IF "%MODE%"=="dev" (
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug
) ELSE (
    uvicorn app.main:app --host 0.0.0.0 --port 8000
)

pause