@echo off
cd /d "%~dp0"
start "" /b "..\cw-env\Scripts\python.exe" editor_sync.py
start "" http://127.0.0.1:8732
"..\cw-env\Scripts\python.exe" console.py --cloud
pause
