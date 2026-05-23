@echo off
cd /d %~dp0

echo Starting frontend...
cd vite-project

npm run dev

pause