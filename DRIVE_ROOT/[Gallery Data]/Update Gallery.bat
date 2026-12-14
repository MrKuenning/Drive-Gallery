@echo off
rem Drive Gallery v1.8.2
cd /d "%~dp0"
if exist "build_gallery.exe" (
    start "" "build_gallery.exe"
) else (
    where pythonw >nul 2>&1
    if errorlevel 1 (
        python build_gallery.py
        pause
    ) else (
        start "" pythonw build_gallery.py
    )
)
