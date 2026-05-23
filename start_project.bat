@echo off

echo Starting backend...
start cmd /k "cd backend && venv\Scripts\python -m uvicorn app.main:app --reload"

echo Starting frontend...
start cmd /k "cd frontend\vite-project && npm run dev"

pause